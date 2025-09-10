# -*- coding: utf-8 -*-
# Copyright (c) 2025, Hoa An Duong and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
import requests
import json
import os
import uuid # Added for potential future use or consistency with old API
from frappe.utils.password import get_decrypted_password
from frappe.model.document import Document # Added for Conversation/Chain of Action docs
import datetime # Added for standard datetime
import traceback # Added for error handling

# Helper function to get Langchain server settings
def get_langchain_settings():
	"""Fetches Langchain Server URL and API key from AI Agent Settings and .env."""
	settings = frappe.get_single("AI Agent Settings")
	langchain_server_url = settings.langchain_server_url

	# Manually read LANGCHAIN_API_KEY from .env file
	langchain_api_key = None
	# Assuming the .env file is at the app root, one level up from hrms_ai_agents
	dotenv_path = os.path.join(frappe.get_app_path("hrms_ai_agents"), "..", ".env")

	if os.path.exists(dotenv_path):
		with open(dotenv_path, 'r') as f:
			for line in f:
				line = line.strip()
				if line and not line.startswith('#'):
					key_value = line.split('=', 1)
					if len(key_value) == 2:
						key = key_value[0].strip()
						# Split value at the first '#' to remove inline comments
						value_part = key_value[1].split('#', 1)[0]
						# Strip leading/trailing whitespace and potential quotes
						value = value_part.strip().strip('"').strip("'")
						if key == "LANGCHAIN_API_KEY":
							langchain_api_key = value
							break # Found the key, stop reading

	if not langchain_server_url:
		frappe.throw("Langchain Server URL is not configured in AI Agent Settings.")

	if not langchain_api_key:
		frappe.log_warning("LANGCHAIN_API_KEY not found in .env file.", "Langchain API Call")
		# Depending on requirements, you might want to throw an error here
		# frappe.throw("LANGCHAIN_API_KEY not found in .env file.")

	return langchain_server_url, langchain_api_key


# Helper function to manage conversation creation/loading
def get_or_create_conversation(session_id: str | None, user: str, new_conversation: bool) -> Document:
	"""Gets an existing conversation or creates a new one."""
	conversation = None
	if session_id and not new_conversation:
		if frappe.db.exists("Conversation", session_id):
			conversation = frappe.get_doc("Conversation", session_id)
			# Security Check: Ensure the user owns the conversation
			if conversation.user != user:
				frappe.throw(f"User '{user}' does not have permission to access conversation '{session_id}' owned by '{conversation.user}'.", frappe.PermissionError)
		else:
			# If session_id provided but doesn't exist, log it and force new conversation
			frappe.log_error(f"Conversation with session_id '{session_id}' not found for user '{user}'. Creating a new one.", "Conversation Lookup")
			new_conversation = True # Force creation below

	if not conversation or new_conversation:
		conversation = frappe.new_doc("Conversation")
		conversation.user = user
		# Let autoname handle session_id generation if it's truly a new conversation
		# If session_id was provided but doesn't exist, we let autoname create a *new* ID
		# to avoid potential ID clashes or unintended overwrites if the original ID appears later.
		conversation.insert(ignore_permissions=True) # Insert to get the name (session_id)
		frappe.db.commit() # Commit immediately to ensure the conversation exists for subsequent operations
		print(f"Created new conversation with ID: {conversation.name}")

	return conversation


def call_langchain_server(endpoint: str, payload: dict):
	"""Helper to call the Langchain server with necessary headers and error handling."""
	langchain_url, langchain_api_key = get_langchain_settings()

	full_url = f"{langchain_url.rstrip('/')}{endpoint}"

	headers = {
		"Content-Type": "application/json",
	}
	if langchain_api_key:
		headers["X-API-Key"] = langchain_api_key

	try:
		print(f"Calling Langchain server endpoint: {full_url}")
		response = requests.post(full_url, headers=headers, data=json.dumps(payload), timeout=300) # Increased timeout
		response.raise_for_status() # Raise an exception for bad status codes (4xx or 5xx)
		return response.json()
	except requests.exceptions.RequestException as e:
		error_message = f"Error connecting to Langchain server at {full_url}: {e}"
		if hasattr(e, 'response') and e.response is not None:
			try:
				error_details_from_server = e.response.json()
				error_message += f" - Server Response: {json.dumps(error_details_from_server)}"
			except json.JSONDecodeError:
				error_message += f" - Server Response: {e.response.text}"
		frappe.throw(error_message, title="AI Server Connection Error")
	except Exception as e:
		frappe.log_error(frappe.get_traceback(), "Langchain API Call Unexpected Error")
		frappe.throw(f"An unexpected error occurred during API call: {e}", title="Unexpected Error")


@frappe.whitelist()
def invoke_tool_endpoint(tool_name: str, arguments: dict, session_id: str | None = None):
	"""
	Calls the /invoke_tool endpoint on the simplified Langchain server.

	:param tool_name: The name of the tool to invoke.
	:param arguments: A dictionary of arguments for the tool.
	:param session_id: Optional session ID for context/logging on the server side.
	:return: The result from the Langchain server's /invoke_tool endpoint.
	"""
	payload = {
		"tool_name": tool_name,
		"arguments": arguments,
		"session_id": session_id
	}
	return call_langchain_server("/invoke_tool", payload)


@frappe.whitelist()
def invoke_agent_endpoint(agent_name: str, user_input: str, session_id: str | None = None, chain_of_action_input: list | None = None, previous_context: str | None = None, new_conversation: bool = False, file_relative_url: str | None = None, add_user_message: bool = True, execute_latest_plan: bool = False):
	"""
	Handles invoking a simplified agent, manages conversation history,
	and saves the response/plan received from the Langchain server.
	Allows controlling whether the user message is added to history and whether to execute the latest plan generated by the same agent.

	:param agent_name: The name of the simplified agent handler to invoke.
	:param user_input: The user's input message.
	:param session_id: Optional session ID for maintaining conversation context.
	:param chain_of_action_input: Optional list of dictionaries representing results/plan from previous step execution.
	:param previous_context: Optional string summary of previous execution results/errors.
	:param new_conversation: Boolean flag to force creation of a new conversation.
	:param file_relative_url: Optional relative URL of a file to be used as context.
	:return: Dictionary containing the AI agent's response, session ID, vector DB reference, and potentially a plan ID.
	"""
	conversation = None # Initialize conversation to None
	# --- Conversation Management ---
	user = frappe.session.user
	conversation = get_or_create_conversation(session_id, user, new_conversation)
	current_session_id = conversation.name # Use the actual name assigned by Frappe

	# Add user message to the conversation document if requested
	if add_user_message:
		conversation.append("messages", {
			"sender": frappe.session.user, # Use actual username as sender
			"message": user_input,
			"timestamp": datetime.datetime.now(),
			"is_user": True # Mark as user message
		})
		# Set title if it's the first message
		if not conversation.title:
			conversation.title = user_input[:140] # Use first part of message as title
		
		# If requested, find the latest plan by the same agent in the conversation history and use it as input
	if execute_latest_plan:
		print(f"Attempting to find and execute latest plan by agent '{agent_name}' for session '{current_session_id}'.")
		latest_plan_found = None
		# Iterate through messages in reverse (latest first)
		print(conversation)
		for message in reversed(conversation.messages):
			# Check if it's an AI message, sender matches the agent name, and has a chain_of_action linked
			# print(message.sender == agent_name.replace('_', ' ').title())
			if message.sender == agent_name.replace('_', ' ').title():
				try:
					# Get the Chain of Action document
					coa_doc = frappe.get_doc("Chain of Action", message.chain_of_action)
					# Parse the description field which contains the plan steps as JSON string
					print(coa_doc.description)
					latest_plan_found = json.loads(coa_doc.description)
					print(f"Found latest plan '{coa_doc.name}' by agent '{agent_name}' to execute.")
					break # Found the latest plan, exit the loop
				except Exception as e:
					frappe.throw(f"Error retrieving or parsing Chain of Action '{message.chain_of_action}': {e}", "Execute Latest Plan Error")
					# Continue searching if this specific plan has an issue

		if latest_plan_found:
			chain_of_action_input = latest_plan_found
			print("Using found plan as chain_of_action_input.")
		else:
			print(f"No executable plan found for agent '{agent_name}' in session '{current_session_id}'. Proceeding without input chain.")
	
	
	# --- Call Langchain Server ---
	payload_to_lc = {
		"agent_name": agent_name,
		"user_input": user_input,
		"session_id": current_session_id, # Pass the ERPNext conversation name
		"chain_of_action_input": chain_of_action_input,
		"previous_context": previous_context,
		"file_relative_url": file_relative_url # Added file_relative_url to payload
	}

	print(payload_to_lc)

	# Use the helper function to call the Langchain server
	langchain_response = call_langchain_server("/invoke_agent", payload_to_lc)

	# Langchain server is expected to return a dictionary with 'answer' and 'chain_of_action' keys
	ai_reply_text = langchain_response.get("answer") # The direct answer from the agent
	plan_steps = langchain_response.get("chain_of_action") # The generated plan (list of steps)
	vector_db_ref = langchain_response.get("retrieved_vector_db_context_summary") # Assuming this field exists in the response
	# response_type is not explicitly returned by the new simplified endpoints,
	# we infer it based on the presence of plan_steps.
	response_type = "plan" if plan_steps and isinstance(plan_steps, list) and len(plan_steps) > 0 else "reply"


	# --- Process Langchain Response ---
	chain_of_action_name = None
	if response_type == "plan":
		# AI returned a plan, create a Chain of Action document
		if not ai_reply_text: # Provide default text if LLM didn't provide an answer alongside the plan
			ai_reply_text = "I have created a plan for your request. Please review and approve the proposed actions."

		# Create a new standalone Chain of Action document
		new_coa_doc = frappe.new_doc("Chain of Action")
		new_coa_doc.conversation = current_session_id # Link back to the parent conversation
		new_coa_doc.status = "Pending" # Initial status for the plan
		new_coa_doc.description = json.dumps(plan_steps, default=str) # Store the generated plan steps as a JSON string

		# Process the structured plan steps received from Langchain and add to the child table
		for i, step_data in enumerate(plan_steps): # step_data is a dict from the Langchain response's "chain_of_action" list

			step_number_val = step_data.get("step_number")
			if step_number_val is None: # If not explicitly in step_data
				step_number_val = i + 1 # Use 1-based index from enumeration

			lc_step_type = step_data.get("type")  # e.g., "tool", "agent", "clarification"
			lc_step_name = step_data.get("name")  # e.g., "erpnext_get_doctype_structure", "data_retrieval_agent"

			erp_action_type_str = ""
			if lc_step_type == "tool":
				erp_action_type_str = lc_step_name if lc_step_name else "unknown_tool"
			elif lc_step_type == "agent":
				erp_action_type_str = f"agent:{lc_step_name}" if lc_step_name else "unknown_agent"
			elif lc_step_type == "clarification":
				erp_action_type_str = "clarification"
			elif lc_step_type == "error_detail":
				erp_action_type_str = "error_processing_step"
			else:
				erp_action_type_str = str(lc_step_type) if lc_step_type is not None else "unknown_step"

			# Truncate if too long for Frappe Data field (max 140)
			if len(erp_action_type_str) > 140:
				erp_action_type_str = erp_action_type_str[:137] + "..."

			# Store the raw JSON of the step details
			details_json_for_doctype = json.dumps(step_data, default=str) # Dump the whole step_data dict

			# Append to the 'actions' child table of the new Chain of Action document
			new_coa_doc.append("actions", {
				"step_number": step_number_val,
				"action_type": erp_action_type_str,
				"details": details_json_for_doctype, # This should be a JSON string
				"status": "Pending"
			})

		# Insert the new standalone Chain of Action document
		new_coa_doc.insert(ignore_permissions=True)
		chain_of_action_name = new_coa_doc.name # Get the name of the created document
		print(f"Created standalone Chain of Action '{chain_of_action_name}' linked to conversation '{current_session_id}' with {len(plan_steps)} steps.")

	elif ai_reply_text is None:
		# Handle cases where no reply and no plan is received
		ai_reply_text = "AI agent did not provide a specific reply or plan."
		print(f"Warning: No reply or plan received from Langchain for session {current_session_id}")


	# Determine AI sender name based on agent_name
	ai_sender_name = agent_name.replace('_', ' ').title() if agent_name else "AI"

	# Add AI message/plan proposal to the conversation document
	ai_message_doc = conversation.append("messages", {
		"sender": ai_sender_name, # Use agent name as sender
		"message": ai_reply_text, # Store the text reply or plan proposal message
		"timestamp": datetime.datetime.now(),
		"is_user": False # Mark as AI message
	})

	# Link the Chain of Action to the AI's message if a CoA was created
	if chain_of_action_name and ai_message_doc:
		try:
			# The ai_message_doc is a child table row, not a full Doc.
			# We need to find it in the conversation.messages list and update it.
			# This assumes ai_message_doc.name is available and unique for this save cycle.
			# A more robust way might be to iterate and match on timestamp or content if name isn't reliable before save.
			# However, append usually returns the object that will be saved.
			# Let's assume direct modification works before save.
			ai_message_doc.chain_of_action = chain_of_action_name
			print(f"Linked Chain of Action '{chain_of_action_name}' to AI message '{ai_message_doc.name}' in conversation '{current_session_id}'.")
		except Exception as e_link_msg:
			print(f"Failed to link Chain of Action '{chain_of_action_name}' to message in conversation '{current_session_id}': {e_link_msg}", "CoA Message Link Error")


	# Update vector_db_ref if provided and not already set
	if vector_db_ref and not conversation.vector_db_ref:
		conversation.vector_db_ref = vector_db_ref

	conversation.save()
	frappe.db.commit() # Commit the final state

	# --- Return Response to Frontend ---
	return {
		"reply": ai_reply_text,
		"session_id": current_session_id,
		"vector_db_ref": conversation.vector_db_ref,
		"response_type": response_type, # Indicate if it was a reply or plan
		"plan_id": chain_of_action_name # ID of the created Chain of Action document, if any
	}



@frappe.whitelist()
def reset_session_endpoint(session_id: str):
	"""
	Resets the session on the Langchain server and clears conversation messages in Frappe.

	:param session_id: The session ID (Conversation document name) to reset.
	"""
	if not session_id:
		frappe.throw("Session ID is required to reset the session.")

	# 1. Call the Langchain server's /reset_session endpoint
	payload_to_lc = {
		"session_id": session_id
	}
	print(f"Calling Langchain server to reset session: {session_id}")
	try:
		langchain_response = call_langchain_server("/reset_session", payload_to_lc)
		print(f"Langchain server reset session response: {langchain_response}")
	except Exception as e:
		# Log the error but don't necessarily stop the Frappe side cleanup
		print(f"Failed to call Langchain server /reset_session for session {session_id}: {e}", "Reset Session API")
		# Decide if you want to re-raise or continue with local cleanup
		# frappe.throw(f"Failed to reset session on AI server: {e}")


	# 2. Delete all messages in the corresponding Conversation document
	try:
		if frappe.db.exists("Conversation", session_id):
			conversation = frappe.get_doc("Conversation", session_id)
			# Clear the messages child table
			conversation.set("messages", [])
			# Optionally reset title or other fields if needed for a "clean" state
			# conversation.title = None # Or set to a default like "New Conversation"
			conversation.save()
			frappe.db.commit()
			print(f"Cleared messages for conversation: {session_id}")
			return {"success": True, "message": f"Session {session_id} reset and messages cleared."}
		else:
			frappe.log_warning(f"Conversation with session_id '{session_id}' not found for message cleanup.", "Reset Session API")
			return {"success": False, "message": f"Conversation {session_id} not found, but attempted server reset."}

	except Exception as e:
		frappe.log_error(frappe.get_traceback(), f"Failed to clear messages for session {session_id}")
		frappe.throw(f"An error occurred while clearing conversation messages: {e}")


@frappe.whitelist()
def request_chain_of_action_endpoint(user_input: str, session_id: str | None = None, previous_context: str | None = None, new_conversation: bool = False, file_relative_url: str | None = None):
	"""
	Handles requesting a chain of action plan from the routing agent and executing it.
	Manages conversation history and saves the final response/plan received from the execution.

	:param user_input: The user's input message requesting a plan.
	:param session_id: Optional session ID for maintaining conversation context.
	:param previous_context: Optional string summary of previous execution results/errors (from prior *agent* calls).
	:param new_conversation: Boolean flag to force creation of a new conversation.
	:param file_relative_url: Optional relative URL of a file to be used as context.
	:return: Dictionary containing the final AI agent's response, session ID, vector DB reference, and potentially a plan ID (if the final step generated one).
	"""
	conversation = None # Initialize conversation to None
	# --- Conversation Management ---
	user = frappe.session.user
	conversation = get_or_create_conversation(session_id, user, new_conversation)
	current_session_id = conversation.name # Use the actual name assigned by Frappe

	# Add user message to the conversation document
	conversation.append("messages", {
		"sender": frappe.session.user, # Use actual username as sender
		"message": user_input,
		"timestamp": datetime.datetime.now(),
		"is_user": True # Mark as user message
	})
	# Set title if it's the first message
	if not conversation.title:
		conversation.title = user_input[:140] # Use first part of message as title

	# --- Call Langchain Server to get the Chain of Action ---
	# The initial call to the routing agent gets the top-level plan
	payload_to_lc_initial = {
		"user_input": user_input,
		"session_id": current_session_id, # Pass the ERPNext conversation name
		"previous_context": previous_context, # Pass previous context from prior agent calls
		"file_relative_url": file_relative_url # Added file_relative_url to payload
	}

	print(f"Requesting initial chain_of_action from Routing Agent for session {current_session_id}...")
	langchain_response_initial = call_langchain_server("/request_chain_of_action", payload_to_lc_initial)

	initial_ai_reply_text = langchain_response_initial.get("answer") # The direct answer from the Routing Agent
	plan_steps_to_execute = langchain_response_initial.get("chain_of_action") # The generated plan (list of steps)
	initial_vector_db_ref = langchain_response_initial.get("retrieved_vector_db_context_summary") # From initial Routing Agent call

	# Create a Chain of Action document for the initial plan
	initial_coa_doc = None
	initial_plan_id = None
	if plan_steps_to_execute and isinstance(plan_steps_to_execute, list) and len(plan_steps_to_execute) > 0:
		initial_coa_doc = frappe.new_doc("Chain of Action")
		initial_coa_doc.conversation = current_session_id # Link back to the parent conversation
		initial_coa_doc.status = "Pending" # Initial status for the plan
		initial_coa_doc.description = json.dumps(plan_steps_to_execute, default=str) # Store the generated plan steps as a JSON string

		# Process the structured plan steps received from Langchain and add to the child table
		for i, step_data in enumerate(plan_steps_to_execute):
			step_number_val = step_data.get("step_number")
			if step_number_val is None:
				step_number_val = i + 1

			lc_step_type = step_data.get("type")
			lc_step_name = step_data.get("name")

			erp_action_type_str = ""
			if lc_step_type == "tool":
				erp_action_type_str = lc_step_name if lc_step_name else "unknown_tool"
			elif lc_step_type == "agent":
				erp_action_type_str = f"agent:{lc_step_name}" if lc_step_name else "unknown_agent"
			elif lc_step_type == "clarification":
				erp_action_type_str = "clarification"
			elif lc_step_type == "error_detail":
				erp_action_type_str = "error_processing_step"
			else:
				erp_action_type_str = str(lc_step_type) if lc_step_type is not None else "unknown_step"

			if len(erp_action_type_str) > 140:
				erp_action_type_str = erp_action_type_str[:137] + "..."

			details_json_for_doctype = json.dumps(step_data, default=str)

			initial_coa_doc.append("actions", {
				"step_number": step_number_val,
				"action_type": erp_action_type_str,
				"details": details_json_for_doctype,
				"status": "Pending"
			})

		initial_coa_doc.insert(ignore_permissions=True)
		initial_plan_id = initial_coa_doc.name
		print(f"Created standalone Chain of Action '{initial_plan_id}' linked to conversation '{current_session_id}' with {len(plan_steps_to_execute)} steps.")

	# Add the initial AI message (the plan proposal) to the conversation document
	ai_sender_name = "Routing Agent" # Initial plan comes from the routing agent
	initial_ai_message_doc = conversation.append("messages", {
		"sender": ai_sender_name,
		"message": initial_ai_reply_text if initial_ai_reply_text else "I have created a plan for your request. Please review and approve the proposed actions.", # Use the initial reply or a default message
		"timestamp": datetime.datetime.now(),
		"is_user": False # Mark as AI message
	})

	conversation.save()

	# Link the initial Chain of Action to this message if it was created
	if initial_plan_id and initial_ai_message_doc:
		try:
			initial_ai_message_doc.chain_of_action = initial_plan_id
			print(f"Linked initial Chain of Action '{initial_plan_id}' to AI message '{initial_ai_message_doc.name}' in conversation '{current_session_id}'.")
		except Exception as e_link_initial_plan:
			frappe.log_error(f"Failed to link initial Chain of Action '{initial_plan_id}' to message in conversation '{current_session_id}': {e_link_initial_plan}", "Initial CoA Message Link Error")


	executed_steps_results = [] # To accumulate results for previous_context in subsequent steps
	current_previous_context_for_next_step = None # Context to pass to the *next* step in the chain

	final_response = {
		"reply": initial_ai_reply_text if initial_ai_reply_text else "AI agent did not provide a specific reply or plan.",
		"session_id": current_session_id,
		"vector_db_ref": initial_vector_db_ref,
		"response_type": "reply", # Default to reply
		"plan_id": None, # This will be the ID of the final plan generated, if any
		"execution_status": "completed" # Default status
	}

	if plan_steps_to_execute and isinstance(plan_steps_to_execute, list) and len(plan_steps_to_execute) > 0:
		print(f"Executing received chain_of_action with {len(plan_steps_to_execute)} steps for session {current_session_id}...")

		for i, step_data in enumerate(plan_steps_to_execute):
			step_type = step_data.get("type")
			step_name = step_data.get("name")
			step_args = step_data.get("args", {})
			step_input = step_data.get("input", {}) # For agent steps

			step_result = None
			step_error = None
			step_status = "pending" # Initial status for the step in the execution results
			step_response_type = "reply" # Default for step execution result
			step_plan_id = None
			step_vector_db_ref = None

			try:
				if step_type == "tool":
					print(f"Executing tool step {i+1}/{len(plan_steps_to_execute)}: {step_name} with args {step_args}")
					# Call the internal Frappe API endpoint for tool invocation
					tool_execution_result = invoke_tool_endpoint(tool_name=step_name, arguments=step_args, session_id=current_session_id)
					step_result = tool_execution_result
					step_status = "completed"
					step_response_type = "reply" # Tool execution typically results in data/reply
					print(f"Tool step {i+1} result: {step_result}")
					# The result of the tool becomes the context for the next step(s)
					current_previous_context_for_next_step = step_result

				elif step_type == "agent":
					print(f"Executing agent step {i+1}/{len(plan_steps_to_execute)}: {step_name} with input {step_input} and previous_context (summary): {str(current_previous_context_for_next_step)[:100]}...")
					# Call the internal Frappe API endpoint for agent invocation
					# Pass the accumulated context from previous steps
					agent_call_result = invoke_agent_endpoint(
						agent_name=step_name,
						user_input=step_input.get("user_input", user_input), # Use user_input from step_input if available, otherwise use original
						session_id=current_session_id,
						previous_context=json.dumps(current_previous_context_for_next_step, default=str) if current_previous_context_for_next_step is not None else None, # Pass the result of the *previous* step as context
						new_conversation=False, # Continue existing conversation
						file_relative_url=file_relative_url, # Pass file URL if available
						add_user_message = False,
						execute_latest_plan = False
					)
					step_result = agent_call_result.get("reply") # Get the agent's reply as the step result
					step_status = "completed"
					step_response_type = agent_call_result.get("response_type", "reply")
					step_plan_id = agent_call_result.get("plan_id")
					step_vector_db_ref = agent_call_result.get("vector_db_ref")

					print(f"Agent step {i+1} result (reply): {step_result}")
					print(f"Agent step {i+1} response_type: {step_response_type}, plan_id: {step_plan_id}")

					# The full result of the agent call becomes the context for the next step (if any)
					current_previous_context_for_next_step = agent_call_result

					# Update the final_response with the result of the *last* agent call that returned a reply/plan
					final_response["reply"] = step_result if step_result is not None else final_response["reply"]
					final_response["response_type"] = step_response_type
					final_response["plan_id"] = step_plan_id if step_plan_id is not None else final_response["plan_id"]
					# Update vector_db_ref if the agent call returned one
					if step_vector_db_ref:
						 final_response["vector_db_ref"] = step_vector_db_ref


				elif step_type == "clarification":
					print(f"Encountered clarification step {i+1}/{len(plan_steps_to_execute)}. Cannot automatically execute.")
					step_status = "skipped"
					step_error = "Clarification step requires user input and cannot be automatically executed in this sequence."
					final_response["reply"] = f"Execution stopped at step {i+1} ({step_name}) due to a required clarification."
					final_response["response_type"] = "clarification_required"
					final_response["clarification_step"] = step_data # Return the clarification step details
					final_response["execution_status"] = "stopped_for_clarification"
					# Record the skipped step and break the loop
					executed_steps_results.append({
						"step_number": i + 1,
						"type": step_type,
						"name": step_name,
						"status": step_status,
						"error": step_error,
						"details": step_data # Include the full step data for clarification
					})
					break # Stop executing the rest of the chain

				else:
					print(f"Skipping unknown step type: {step_type} at step {i+1}/{len(plan_steps_to_execute)}")
					step_status = "skipped"
					step_error = f"Unknown step type: {step_type}"
					# Record the skipped step but continue the loop
					executed_steps_results.append({
						"step_number": i + 1,
						"type": step_type,
						"name": step_name,
						"status": step_status,
						"error": step_error,
						"details": step_data # Include the full step data
					})
					continue # Continue to the next step

			except Exception as e:
				step_status = "failed"
				tb_str = traceback.format_exc()
				step_error = f"Error executing step {i+1}/{len(plan_steps_to_execute)} ({step_name}): {str(e)}\n{tb_str}"
				print(step_error)
				# Record the failed step and stop execution
				executed_steps_results.append({
					"step_number": i + 1,
					"type": step_type,
					"name": step_name,
					"args": step_args if step_type == "tool" else None,
					"input": step_input if step_type == "agent" else None,
					"status": step_status,
					"error": step_error,
					"details": step_data # Include the full step data
				})
				final_response["reply"] = f"Execution failed at step {i+1} ({step_name}): {str(e)}"
				final_response["response_type"] = "execution_failed"
				final_response["execution_status"] = "failed"
				break # Stop executing the rest of the chain

			# Record the successful step execution result
			if step_status == "completed":
				executed_steps_results.append({
					"step_number": i + 1,
					"type": step_type,
					"name": step_name,
					"args": step_args if step_type == "tool" else None,
					"input": step_input if step_type == "agent" else None,
					"status": step_status,
					"result": step_result, # Store the actual result (reply for agent, tool output for tool)
					"details": step_data # Include the full step data
				})

		print(f"Chain of Action execution finished for session {current_session_id}. Final status: {final_response['execution_status']}")

	else:
		print(f"No executable chain_of_action received from Langchain for session {current_session_id}. Returning initial reply.")
		# If no plan was received, the initial_ai_reply_text is the final reply.
		final_response["response_type"] = "reply"
		final_response["execution_status"] = "no_plan_received"


	# conversation.save()
	frappe.db.commit() # Commit the final state

	# --- Return Final Response to Frontend ---
	# Include the execution status and detailed results for debugging/frontend display
	final_response["executed_steps_results"] = executed_steps_results
	return final_response
