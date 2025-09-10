# -*- coding: utf-8 -*-
# Copyright (c) 2025, Hoa An Duong and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
import requests
import json
import uuid
import os
# Removed: from dotenv import load_dotenv # No longer using python-dotenv
from frappe.utils.password import get_decrypted_password
from frappe.model.document import Document

# Helper function to get settings and API keys
def get_ai_agent_settings():
	"""Fetches AI Agent Settings and API keys from .env."""
	settings = frappe.get_single("AI Agent Settings") # Still need settings for URLs
	n8n_webhook_url = settings.n8n_webhook_url # Assuming n8n URL is still in settings

	# Manually read LANGCHAIN_API_KEY from .env file
	langchain_api_key = None
	dotenv_path = os.path.join(frappe.get_app_path("hrms_ai_agents"), "..", ".env") # Path to app root .env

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
						# Strip leading/trailing whitespace from the value part
						value = value_part.strip()
						if key == "LANGCHAIN_API_KEY":
							# Strip potential quotes (' or ") from the cleaned value
							langchain_api_key = value.strip('"').strip("'")
							break # Found the key, stop reading

	if not langchain_api_key:
		frappe.log_warning("LANGCHAIN_API_KEY not found in .env file.", "AI Agent Settings")
		# Decide how to handle missing key - maybe throw error or use a default

	return settings.langchain_server_url, langchain_api_key, n8n_webhook_url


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
		# If session_id was provided but not found, we let autoname create a *new* ID
		# to avoid potential ID clashes or unintended overwrites if the original ID appears later.
		conversation.insert(ignore_permissions=True) # Insert to get the name (session_id)
		frappe.db.commit() # Commit immediately to ensure the conversation exists for subsequent operations
		print(f"Created new conversation with ID: {conversation.name}")

	return conversation


@frappe.whitelist()
def send_message_to_ai_agent(message: str, session_id: str | None = None, new_conversation: bool = False, flow_preference: str = "direct"):
	"""
	Handles incoming chat messages, manages conversation history in ERPNext,
	interacts with the Langchain server (for direct chat or planning),
	and saves the response/plan.

	:param message: The message string from the user.
	:param session_id: Optional session ID for maintaining conversation context.
	:param new_conversation: Boolean flag to force creation of a new conversation.
	:param flow_preference: User/frontend preference ('direct' for immediate reply, 'plan' to request a plan via n8n/Langchain planning).
	:return: Dictionary containing the AI agent's response, session ID, vector DB reference, and potentially a plan ID.
	"""
	conversation = None # Initialize conversation to None
	try:
		langchain_url, langchain_api_key, n8n_webhook_url = get_ai_agent_settings()

		if not langchain_url:
			frappe.throw("Langchain Server URL is not configured in AI Agent Settings.")

		# --- Conversation Management ---
		user = frappe.session.user
		conversation = get_or_create_conversation(session_id, user, new_conversation)
		current_session_id = conversation.name # Use the actual name assigned by Frappe

		# Add user message to the conversation document
		conversation.append("messages", {
			"sender": "User",
			"message": message,
			"timestamp": frappe.utils.now_datetime()
		})
		# Set title if it's the first message
		if not conversation.title:
			conversation.title = message[:140] # Use first part of message as title
		conversation.save(ignore_permissions=True)
		frappe.db.commit() # Commit user message before calling external service

		# --- Determine Interaction Flow ---
		# For now, we primarily use the Langchain '/chat' endpoint which can return replies or plans.
		# The 'flow_preference' might influence prompts or logic within Langchain later.
		# If flow_preference == 'plan', we might eventually call a dedicated planning endpoint or n8n directly.

		# --- Call Langchain Server ---
		endpoint = f"{langchain_url.rstrip('/')}/chat" # Use the versatile /chat endpoint

		headers = {
			"Content-Type": "application/json",
		}
		# Use X-API-Key header as expected by the Langchain server
		if langchain_api_key:
			headers["X-API-Key"] = langchain_api_key

		payload = {
			"message": message,
			"session_id": current_session_id # Pass the ERPNext conversation name
		}

		print(f"Calling Langchain: {endpoint} for session {current_session_id}")
		response = requests.post(endpoint, headers=headers, data=json.dumps(payload), timeout=180) # Longer timeout for AI
		response.raise_for_status() # Raise an exception for bad status codes (4xx or 5xx)

		langchain_response = response.json()
		ai_reply_text = langchain_response.get("reply") # May be null if it's a plan
		vector_db_ref = langchain_response.get("vector_db_ref")
		response_type = langchain_response.get("response_type", "reply") # Default to reply
		plan_steps = langchain_response.get("plan") # List of TaskStep dictionaries

		# --- Process Langchain Response ---
		chain_of_action_name = None
		if response_type == "plan" and plan_steps:
			# AI returned a plan, create a Chain of Action
			if not ai_reply_text: # Provide default text if LLM didn't
				ai_reply_text = "I have created a plan for your request. Please review and approve the proposed actions."

			# Create and add the Chain of Action child document
			chain_of_action = conversation.append("chain_of_actions", {
				"status": "Pending" # Initial status
			})
			chain_of_action_name = chain_of_action.name # Get the name of the child row

			for step_data in plan_steps:
				chain_of_action.append("actions", {
					"step_number": step_data.get("step_number"),
					"action_type": step_data.get("action"),
					"details": json.dumps(step_data.get("details")) if isinstance(step_data.get("details"), dict) else step_data.get("details"),
					"status": "Pending" # Initial status for each step
				})
			print(f"Created Chain of Action '{chain_of_action_name}' with {len(plan_steps)} steps for conversation '{current_session_id}'.")

		elif not ai_reply_text:
			# Handle cases where no reply and no plan is received
			ai_reply_text = "AI agent did not provide a specific reply or plan."
			print(f"Warning: No reply or plan received from Langchain for session {current_session_id}")


		# Add AI message/plan proposal to the conversation document
		conversation.append("messages", {
			"sender": "AI",
			"message": ai_reply_text, # Store the text reply or plan proposal message
			"timestamp": frappe.utils.now_datetime()
		})

		# Update vector_db_ref if provided and not already set
		if vector_db_ref and not conversation.vector_db_ref:
			conversation.vector_db_ref = vector_db_ref

		conversation.save(ignore_permissions=True)
		frappe.db.commit() # Commit the final state

		# --- Return Response to Frontend ---
		return {
			"reply": ai_reply_text,
			"session_id": current_session_id,
			"vector_db_ref": conversation.vector_db_ref,
			"response_type": response_type,
			"plan_id": chain_of_action_name # ID of the created Chain of Action row, if any
		}

	except frappe.exceptions.PermissionError as e:
		frappe.log_error(f"Permission Error in AI Agent API: {e}", "AI Agent Permission Error")
		frappe.throw(str(e), title="Permission Denied")

	except requests.exceptions.RequestException as e:
		error_message = f"Error connecting to AI server: {e}"
		frappe.log_error(error_message, "Langchain API Connection Error")
		# Add error message to conversation if possible
		if conversation:
			try:
				conversation.append("messages", {"sender": "AI", "message": f"Error: Failed to connect to AI server. Please check configuration. Details: {e}", "timestamp": frappe.utils.now_datetime()})
				conversation.save(ignore_permissions=True)
				frappe.db.commit()
			except Exception as save_err:
				frappe.log_error(f"Failed to save error message to conversation {conversation.name}: {save_err}", "Conversation Save Error")
		frappe.throw(f"Failed to connect to AI server. Please check settings. Details: {e}", title="AI Server Connection Error")

	except Exception as e:
		frappe.log_error(frappe.get_traceback(), "AI Agent API Unexpected Error")
		error_message = f"An unexpected error occurred: {e}"
		# Add error message to conversation if possible
		if conversation:
			try:
				conversation.append("messages", {"sender": "AI", "message": f"Error: An unexpected error occurred processing your request. Details: {e}", "timestamp": frappe.utils.now_datetime()})
				conversation.save(ignore_permissions=True)
				frappe.db.commit()
			except Exception as save_err:
				frappe.log_error(f"Failed to save error message to conversation {conversation.name}: {save_err}", "Conversation Save Error")
		frappe.throw(error_message, title="Unexpected Error")


@frappe.whitelist()
def execute_chain_of_action(chain_of_action_name: str):
	"""
	Placeholder function to approve and trigger the execution of a planned chain of action.
	Actual execution logic (calling n8n, tools, etc.) needs to be implemented.

	:param chain_of_action_name: The name (ID) of the standalone Chain of Action document to execute.
	:return: Status message.
	"""
	try:
		# Load the standalone Chain of Action document
		chain_of_action_doc = frappe.get_doc("Chain of Action", chain_of_action_name)

		# Security Check: Ensure user has write permission on the Chain of Action document
		# This implicitly checks ownership or role permissions defined in chain_of_action.json
		if not chain_of_action_doc.has_permission("write"):
			frappe.throw(f"You do not have permission to execute Chain of Action '{chain_of_action_name}'.", frappe.PermissionError)

		# Check current status
		if chain_of_action_doc.status != "Pending":
			frappe.throw(f"Chain of Action '{chain_of_action_name}' is not pending approval (current status: {chain_of_action_doc.status}).")

		# --- TODO: Implement Execution Logic ---
		# 1. Update Chain of Action status to "Approved" or "Executing"
		chain_of_action_doc.status = "Executing" # Or "Approved" if execution is async
		print(f"Marking Chain of Action '{chain_of_action_name}' as '{chain_of_action_doc.status}'")

		# 2. Iterate through actions in chain_of_action_doc.actions (which is the child table)
		# 3. For each action:
		#    - Update action status to "Executing"
		#    - Determine how to execute based on action.action_type
		#    - Call n8n webhook, internal Frappe functions, Tool Server, etc.
		#    - Handle success/failure, update action status ("Completed", "Failed") and result
		#    - If an action fails, decide whether to stop the sequence.
		# 4. Update overall Chain of Action status to "Completed" or "Failed"

		# Placeholder: Just log the actions for now
		print(f"Executing actions for Chain of Action '{chain_of_action_name}':")
		all_succeeded = True
		for action in chain_of_action_doc.actions:
			print(f"  - Step {action.step_number}: {action.action_type} - Details: {action.details}")
			# Simulate execution
			action.status = "Completed" # Mark as completed for now
			action.result = "Simulated execution successful."
			print(f"    -> Status: {action.status}")

		# Update overall status based on simulated execution
		chain_of_action_doc.status = "Completed" if all_succeeded else "Failed"
		print(f"Chain of Action '{chain_of_action_name}' final status: {chain_of_action_doc.status}")

		# Save the standalone Chain of Action document
		chain_of_action_doc.save(ignore_permissions=True) # ignore_permissions might be needed depending on context
		frappe.db.commit()

		return {
			"status": "success",
			"message": f"Chain of Action '{chain_of_action_name}' marked as '{chain_of_action_doc.status}'. Execution simulation complete.",
			"final_status": chain_of_action_doc.status
		}

	except frappe.exceptions.DoesNotExistError:
		frappe.throw(f"Chain of Action '{chain_of_action_name}' not found.")
	except frappe.exceptions.PermissionError as e:
		frappe.throw(str(e), title="Permission Denied")
	except Exception as e:
		frappe.log_error(frappe.get_traceback(), "Chain of Action Execution Error")
		frappe.throw(f"An unexpected error occurred during chain of action execution: {e}")


@frappe.whitelist()
def request_chain_of_action_plan(message: str, session_id: str | None = None, new_conversation: bool = False):
	"""
	Sends a message to the Langchain server to generate a Chain of Action plan.
	If a plan is returned, it's stored in the Conversation document.

	:param message: The user's message/request for planning.
	:param session_id: Optional session ID for the conversation. If provided, the plan is added to this conversation.
	:param new_conversation: Boolean flag to force creation of a new conversation.
	:return: Dictionary with AI response, session ID, and plan ID if created.
	"""
	conversation = None
	try:
		langchain_url, langchain_api_key, _ = get_ai_agent_settings()

		if not langchain_url:
			frappe.throw("Langchain Server URL is not configured in AI Agent Settings.")

		# --- Conversation Management ---
		# get_or_create_conversation will load the existing conversation if session_id is valid
		# and new_conversation is False, or create a new one.
		user = frappe.session.user
		conversation = get_or_create_conversation(session_id, user, new_conversation)
		current_session_id = conversation.name # This is the definitive session_id to use

		# Add user message indicating a plan request
		user_message_doc = conversation.append("messages", {
			"sender": "User",
			"message": f"{message}",
			"timestamp": frappe.utils.now_datetime()
		})
		if not conversation.title: # Set title if conversation is new
			conversation.title = f"Plan request: {message[:120]}"
		# Save immediately to record the user's request message before external call
		conversation.save(ignore_permissions=True)
		frappe.db.commit()

		# --- Call Langchain Server for Planning ---
		endpoint = f"{langchain_url.rstrip('/')}/generate_chain_of_action_plan"
		headers = {"Content-Type": "application/json"}
		if langchain_api_key:
			headers["X-API-Key"] = langchain_api_key

		payload_to_lc = {
			"message": message,
			"session_id": current_session_id # Use the session_id from the (potentially loaded/created) conversation
		}

		print(f"Requesting Chain of Action plan from Langchain: {endpoint} for session {current_session_id} using credential {langchain_api_key}")
		response = requests.post(endpoint, headers=headers, data=json.dumps(payload_to_lc), timeout=180)
		response.raise_for_status()
		langchain_response = response.json()

		ai_reply_text = langchain_response.get("reply")
		vector_db_ref = langchain_response.get("vector_db_ref")
		response_type_from_lc = langchain_response.get("response_type", "reply")
		plan_steps = langchain_response.get("plan") # Structured plan
		error_message_from_lc = langchain_response.get("error_message")

		chain_of_action_doc_name = None # To store the name of the created Chain of Action child doc
		ai_message_for_user_log = "" # The message to log as AI's response in the conversation

		if response_type_from_lc == "plan" and plan_steps:
			ai_message_for_user_log = ai_reply_text or "I have generated a plan for your request. Please review the proposed actions below."

			# Create a new standalone Chain of Action document
			new_coa_doc = frappe.new_doc("Chain of Action")
			new_coa_doc.conversation = current_session_id # Link back to the parent conversation
			new_coa_doc.status = "Pending"
			new_coa_doc.description = ai_message_for_user_log # Store the textual plan description

			# Process the structured plan steps received from Langchain and add to the child table
			for i, step_data in enumerate(plan_steps): # step_data is a dict from the Langchain response's "plan" list

				step_number_val = step_data.get("step_number")
				if step_number_val is None: # If not explicitly in step_data (e.g. if main.py didn't add it)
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
				elif lc_step_type == "error_detail": # As defined in main.py for TaskStep error conversion
					erp_action_type_str = "error_processing_step"
				else:
					erp_action_type_str = str(lc_step_type) if lc_step_type is not None else "unknown_step"

				# Truncate if too long for Frappe Data field (max 140)
				if len(erp_action_type_str) > 140:
					erp_action_type_str = erp_action_type_str[:137] + "..."

				# The 'details' field in ERPNext Action DocType should store the parameters of the step.
				# 'raw_json_step' from TaskStep (if present in step_data) contains the JSON string of the original step dict.
				details_json_for_doctype = step_data.get("raw_json_step")

				# Fallback if 'raw_json_step' is missing or not a valid JSON string representation
				if not isinstance(details_json_for_doctype, str) or not (details_json_for_doctype.strip().startswith('{') or details_json_for_doctype.strip().startswith('[')):
					# Reconstruct the original step parameters dictionary from step_data's fields
					# This assumes step_data might be the simpler structure from user feedback OR a TaskStep dict missing raw_json_step
					original_step_params = {}
					if lc_step_type is not None: original_step_params["type"] = lc_step_type
					if lc_step_name is not None: original_step_params["name"] = lc_step_name

					if lc_step_type == "tool":
						if step_data.get("args") is not None: original_step_params["args"] = step_data.get("args")
					elif lc_step_type == "agent":
						# Agent steps can have 'input', 'task' & 'args' (for task), or 'message'
						if step_data.get("input") is not None: original_step_params["input"] = step_data.get("input")
						if step_data.get("task") is not None: original_step_params["task"] = step_data.get("task")
						# 'args' in step_data could be for the agent's task or generic if TaskStep model was used
						if step_data.get("args") is not None: original_step_params["args"] = step_data.get("args")
						if step_data.get("message") is not None: original_step_params["message"] = step_data.get("message")
					elif lc_step_type == "clarification":
						if step_data.get("question") is not None: original_step_params["question"] = step_data.get("question")
					# For "error_detail", the original_step_data_string would ideally come from raw_json_step or be reconstructed
					# but if raw_json_step is bad, this reconstruction is the best effort.

					if original_step_params:
						details_json_for_doctype = json.dumps(original_step_params)
					else:
						# Last resort: if no specific fields found, dump the step_data itself (excluding known wrapper fields)
						temp_dict_for_details = step_data.copy()
						temp_dict_for_details.pop("step_number", None)
						temp_dict_for_details.pop("raw_json_step", None) # Avoid if it was present but invalid
						details_json_for_doctype = json.dumps(temp_dict_for_details)

				if details_json_for_doctype is None: # Should not happen with fallbacks
					details_json_for_doctype = "{}"

				# Append to the 'actions' child table of the new Chain of Action document
				new_coa_doc.append("actions", {
					"step_number": step_number_val,
					"action_type": erp_action_type_str,
					"details": details_json_for_doctype, # This should be a JSON string
					"status": "Pending"
				})

			# Insert the new standalone Chain of Action document
			new_coa_doc.insert(ignore_permissions=True) # ignore_permissions might be needed
			chain_of_action_doc_name = new_coa_doc.name # Get the name of the created document
			print(f"Created standalone Chain of Action '{chain_of_action_doc_name}' linked to conversation '{current_session_id}' with {len(plan_steps)} steps.")

		elif error_message_from_lc:
			ai_message_for_user_log = f"Error from AI planner: {error_message_from_lc}"
			print(f"Error received from Langchain /generate_chain_of_action_plan for session {current_session_id}: {error_message_from_lc}")
		
		elif ai_reply_text: # Langchain returned a simple reply, not a structured plan
			ai_message_for_user_log = ai_reply_text
			print(f"Received a simple reply instead of a plan for session {current_session_id}: {ai_reply_text}")
		
		else: # No plan, no error, no reply text
			ai_message_for_user_log = "The AI agent did not return a plan or a specific reply for your request."
			print(f"Warning: No plan, error, or reply text received from Langchain for plan request session {current_session_id}")

		# Add AI's response (plan proposal text, simple reply, or error) to messages table
		ai_message_doc = conversation.append("messages", {
			"sender": "AI",
			"message": ai_message_for_user_log,
			"timestamp": frappe.utils.now_datetime()
		})

		# Link the Chain of Action to the user's request message if a CoA was created
		if chain_of_action_doc_name and user_message_doc:
			try:
				# The user_message_doc is a child table row, not a full Doc.
				# We need to find it in the conversation.messages list and update it.
				# This assumes user_message_doc.name is available and unique for this save cycle.
				# A more robust way might be to iterate and match on timestamp or content if name isn't reliable before save.
				# However, append usually returns the object that will be saved.
				# Let's assume direct modification works before save.
				user_message_doc.chain_of_action = chain_of_action_doc_name
				print(f"Linked Chain of Action '{chain_of_action_doc_name}' to user message '{user_message_doc.name}' in conversation '{current_session_id}'.")
			except Exception as e_link_msg:
				frappe.log_error(f"Failed to link Chain of Action '{chain_of_action_doc_name}' to message in conversation '{current_session_id}': {e_link_msg}", "CoA Message Link Error")
		if vector_db_ref and not conversation.vector_db_ref: # Update vector_db_ref if provided
			conversation.vector_db_ref = vector_db_ref
		
		conversation.save(ignore_permissions=True) # Save conversation with new AI message and potentially new Chain of Action
		frappe.db.commit()

		return {
			"reply": ai_message_for_user_log, # Return the message logged for the user
			"session_id": current_session_id,
			"vector_db_ref": conversation.vector_db_ref,
			"response_type": response_type_from_lc, # Reflects what Langchain returned ("plan", "reply", "error")
			"plan_id": chain_of_action_doc_name # Name of the Chain of Action child doc in ERPNext, if created
		}

	except frappe.exceptions.PermissionError as e:
		frappe.log_error(f"Permission Error in request_chain_of_action_plan: {e}", "AI Agent Permission Error")
		frappe.throw(str(e), title="Permission Denied")
	except requests.exceptions.RequestException as e:
		detailed_error_message_for_log = str(e)
		user_facing_error_detail = str(e) # Default user-facing message

		if hasattr(e, 'response') and e.response is not None:
			try:
				# Try to get JSON response for more details (FastAPI often returns JSON errors)
				error_details_from_server = e.response.json()
				detailed_error_message_for_log = f"{e} - Server Response: {json.dumps(error_details_from_server)}"
			except json.JSONDecodeError:
				# Fallback to text if response is not JSON
				detailed_error_message_for_log = f"{e} - Server Response: {e.response.text}"

			if e.response.status_code == 401:
				user_facing_error_detail = (
					f"401 Unauthorized access to AI server at {e.request.url if e.request else 'Unknown URL'}. "
					"Please verify the LANGCHAIN_API_KEY in frappe-bench/apps/hrms_ai_agents/.env "
					"matches the key expected by the Langchain server."
				)
				# Log the key being used (or lack thereof) for debugging.
				# WARNING: Logging API keys is a security risk. Remove or obfuscate for production.
				langchain_url_debug, langchain_api_key_debug, _ = get_ai_agent_settings() # Re-fetch for logging
				if langchain_api_key_debug:
					# Log only a portion of the key for some obfuscation, or the full key for explicit debugging
					# For explicit debugging as requested:
					key_to_log = langchain_api_key_debug
					# For slight obfuscation, you might use:
					# key_to_log = f"{langchain_api_key_debug[:4]}...{langchain_api_key_debug[-4:]}" if len(langchain_api_key_debug) > 8 else langchain_api_key_debug
				else:
					key_to_log = "MISSING or not read correctly"
				detailed_error_message_for_log += f" (API Key from .env: '{key_to_log}')" # Keep this for detailed log
			elif hasattr(e.response, 'status_code'):
				user_facing_error_detail = f"{e.response.status_code} Client Error for URL: {e.request.url if e.request else 'Unknown URL'}."
		
		# Truncate detailed_error_message_for_log if it's too long for Frappe's Error Log title
		# The Error Log 'title' field is typically limited (e.g., 140 chars).
		# We'll log a summary and the full detail in the 'error' field of the Error Log if possible,
		# but frappe.log_error primarily uses the first arg for the title.
		log_title = detailed_error_message_for_log
		if len(log_title) > 130: # Leave some room for prefixes/suffixes Frappe might add
			log_title = log_title[:130] + "..."

		frappe.log_error(log_title, "Langchain Plan Request Error") # This uses log_title for Error Log's 'title'

		if conversation: # Try to log error to conversation
			try:
				conversation.append("messages", {"sender": "AI", "message": f"Error: Failed to connect to AI server for planning. Details: {user_facing_error_detail}", "timestamp": frappe.utils.now_datetime()})
				conversation.save(ignore_permissions=True)
				frappe.db.commit()
			except Exception as save_err:
				frappe.log_error(f"Failed to save connection error to conversation {conversation.name if conversation else 'unknown'}: {save_err}", "Conversation Save Error")
		frappe.throw(f"Failed to connect to AI server for planning. Details: {user_facing_error_detail}", title="AI Server Connection Error")
	except Exception as e:
		frappe.log_error(frappe.get_traceback(), "Request Chain of Action Plan Unexpected Error")
		error_msg = f"An unexpected error occurred while requesting a plan: {e}"
		if conversation: # Try to log error to conversation
			try:
				# conversation.append("messages", {"sender": "AI", "message": f"Error: An unexpected error occurred processing your plan request. Details: {e}", "timestamp": frappe.utils.now_datetime()})
				conversation.save()
				frappe.db.commit()
			except Exception as save_err:
				frappe.log_error(f"Failed to save unexpected error to conversation {conversation.name if conversation else 'unknown'}: {save_err}", "Conversation Save Error")
		frappe.throw(error_msg, title="Unexpected Error")


@frappe.whitelist()
def execute_step_in_chain(chain_of_action_doc_name: str, step_number_to_execute: int, user_response: str | None = None, mode: str | None = "plan"):
	"""
	Executes a specific step in a given Chain of Action document by calling the Langchain server.

	:param chain_of_action_doc_name: The name of the 'Chain of Action' document in ERPNext.
	:param step_number_to_execute: The 1-based index of the action step to execute.
	:param user_response: Optional user's response if the step being executed is a pending clarification.
	:return: Dictionary containing the result from the Langchain server, including the updated chain.
	"""
	chain_of_action_doc = None
	try:
		langchain_url, langchain_api_key, _ = get_ai_agent_settings()
		if not langchain_url:
			frappe.throw("Langchain Server URL is not configured in AI Agent Settings.")

		# 1. Load the Chain of Action document from ERPNext
		if not frappe.db.exists("Chain of Action", chain_of_action_doc_name):
			frappe.throw(f"Chain of Action document '{chain_of_action_doc_name}' not found.", frappe.DoesNotExistError)
		
		chain_of_action_doc = frappe.get_doc("Chain of Action", chain_of_action_doc_name)

		# Security Check (optional, depends on how permissions are set on Doctype)
		# if not chain_of_action_doc.has_permission("write"):
		#     frappe.throw(f"You do not have permission to modify Chain of Action '{chain_of_action_doc_name}'.", frappe.PermissionError)

		# 2. Prepare the chain_of_action payload for the Langchain server
		langchain_task_steps = []
		target_step_erp_action = None # The ERPNext action row for the step to execute

		# --- Start: Build previous_context string ---
		previous_context_lines = [] # Start with an empty list
		for action_row in chain_of_action_doc.actions:
			if action_row.step_number < step_number_to_execute:
				# Only include the result if the step is a completed clarification step
				try:
					step_details_dict = json.loads(action_row.details) if action_row.details else {}
					if step_details_dict.get("type") == "clarification" and action_row.result is not None:
						previous_context_lines.append(f"Step {action_row.step_number} (Clarification Result): {str(action_row.result)}")
				except json.JSONDecodeError:
					# Log error but continue, don't include unparseable details
					frappe.log_error(f"JSONDecodeError parsing details for action step {action_row.step_number} in CoA {chain_of_action_doc_name} for context building: {action_row.details}", "CoA Step Execution Context")
			elif action_row.step_number == step_number_to_execute:
			# 	try:
			# 		step_details_dict = json.loads(action_row.details) if action_row.details else {}
			# 		if action_row.result is not None:
			# 			previous_context_lines.append(f"Step {action_row.step_number} (Current Step Result): {str(action_row.result)}")
			# 	except json.JSONDecodeError:
			# 		# Log error but continue, don't include unparseable details
			# 		frappe.log_error(f"JSONDecodeError parsing details for action step {action_row.step_number} in CoA {chain_of_action_doc_name} for context building: {action_row.details}", "CoA Step Execution Context")
				target_step_erp_action = action_row
			# Steps after the current one are not included in previous_context

		previous_context_string = "\n---\n".join(previous_context_lines) # Join with a separator
		# --- End: Build previous_context string ---


		for action_row in chain_of_action_doc.actions:
			print(action_row)

			try:
				# 'details' field in ERPNext Action DocType stores the JSON string of the original Langchain step
				step_details_dict = json.loads(action_row.details) if action_row.details else {}
			except json.JSONDecodeError:
				frappe.log_error(f"Could not parse JSON details for action step {action_row.step_number} in CoA {chain_of_action_doc_name}: {action_row.details}", "CoA Step Execution")
				step_details_dict = {"type": "error_parsing_details", "original_details": action_row.details}


			# Reconstruct the TaskStep model structure expected by Langchain server's /execute_chain_of_action
			# This needs to align with the Pydantic TaskStep model in langchain_server/main.py
			current_status = action_row.status or "Pending"
			current_result_erp = action_row.result # This field stores both result and error in ERPNext

			task_step_result = None
			task_step_error = None

			if current_status == "Failed": # Assuming "Failed" status means current_result_erp is an error message
				task_step_error = current_result_erp
			else:
				task_step_result = current_result_erp
				# If the result was from a previous clarification that was successful,
				# it might be in task_step_result. Langchain's TaskStep model has distinct result/error.

			task_step = {
				"step_number": action_row.step_number,
				"type": step_details_dict.get("type"),
				"name": step_details_dict.get("name"),
				"args": step_details_dict.get("args"),
				"input": step_details_dict.get("input"),
				"task": step_details_dict.get("task"),
				"message": step_details_dict.get("message"),
				"question": step_details_dict.get("question"),
				"raw_json_step": action_row.details,
				"status": current_status,
				"result": task_step_result, # This will be None if status was Failed
				"error": task_step_error   # This will be None if status was not Failed
			}

			# Add the original 'mode' from details to the agent step input if it exists
			if task_step.get("type") == "agent" and isinstance(step_details_dict.get("input"), dict) and isinstance(task_step.get("input"), dict):
				original_input_from_details = step_details_dict.get("input")
				if isinstance(original_input_from_details, dict) and "mode" in original_input_from_details:
					task_step["input"]["mode"] = original_input_from_details["mode"]
					# print(f"Added original mode '{task_step['input']['mode']}' to input for agent step {action_row.step_number} in payload to Langchain.")

			# If this is the step being executed and it's an agent step, add the step number to its input
			# If this is the step being executed and it's an agent step, add the step number and mode to its input
			
			if action_row.step_number == step_number_to_execute and action_row.action_type and action_row.action_type.startswith("agent:"):
				if isinstance(task_step.get("input"), dict):
					task_step["input"]["step"] = step_number_to_execute
					# Add the mode parameter to the input for the executed step
					if mode is not None:
						task_step["input"]["mode"] = mode
						print(f"Added step number {step_number_to_execute} and mode '{mode}' to input for agent step {step_number_to_execute} in payload to Langchain.")
					else:
						# If mode is None (should default to "plan" in signature, but defensive check)
						task_step["input"]["mode"] = "plan"
						print(f"Added step number {step_number_to_execute} and default mode 'plan' to input for agent step {step_number_to_execute} in payload to Langchain.")

					# If this is a QA agent step, find the plan from a previous step's plan_result and add it to the input
					if mode == "qa":
						previous_plan_steps = None
						# Iterate through previous steps to find a plan_result
						plan_result_dict = json.loads(action_row.plan_result)
						# Check if the plan_result contains a valid 'plan' list
						if isinstance(plan_result_dict, dict) and "plan" in plan_result_dict and isinstance(plan_result_dict["plan"], list):
							plan_result_dict = plan_result_dict["plan"]
							print(f"Found plan from step {action_row.step_number} for QA step {step_number_to_execute}.")
						
						task_step["input"]["mode"] = "qa"
						task_step["input"]["execute_plan_flag"] = True
						task_step["input"]["chain_of_action_input"] = plan_result_dict		

						# Add the found plan to the input of the current QA step
						if previous_plan_steps is not None:
							task_step["input"]["plan_to_qa"] = previous_plan_steps
							print(f"Added 'plan_to_qa' to input for QA step {step_number_to_execute}.")
						else:
							print(f"Warning: No valid plan_result found in previous steps for QA step {step_number_to_execute}. QA agent may lack necessary context.")
				else:
					print(f"Warning: Agent step {step_number_to_execute} has non-dict input: {task_step.get('input')}. Cannot add step number or mode.")
			langchain_task_steps.append(task_step)
			print(langchain_task_steps)

		if not target_step_erp_action:
			frappe.throw(f"Step number {step_number_to_execute} not found in Chain of Action '{chain_of_action_doc_name}'.")

		# # 3. Handle user_response for clarification steps
		# current_step_to_execute_lc_model = next((s for s in langchain_task_steps if s["step_number"] == step_number_to_execute), None)

		# if user_response is not None and target_step_erp_action and \
		#    	current_step_to_execute_lc_model and current_step_to_execute_lc_model.get("type") == "clarification":
		# 	print(f"User response '{user_response}' received for clarification step {step_number_to_execute}. Marking as Completed in ERPNext.")

		# # Update ERPNext Action row directly
		# target_step_erp_action.user_response = user_response
		# target_step_erp_action.status = "Completed"
		# target_step_erp_action.result = f"Clarification provided by user: {user_response}"

		# # Update the Langchain payload model to reflect this pre-emptive completion
		# current_step_to_execute_lc_model["result"] = user_response # Langchain server expects user's answer in 'result'
		# current_step_to_execute_lc_model["status"] = "completed"    # Inform Langchain it's already resolved
		# current_step_to_execute_lc_model["error"] = None            # Clear any previous error
		# current_step_to_execute_lc_model["question"] = None       # The question is now considered answered



		# 4. Call Langchain server's /execute_chain_of_action endpoint
		lc_endpoint = f"{langchain_url.rstrip('/')}/execute_chain_of_action"
		headers = {"Content-Type": "application/json"}
		if langchain_api_key:
			headers["X-API-Key"] = langchain_api_key

		# Determine the chain of action to send to Langchain
		# If mode is 'qa', use the plan_result from the current step as the chain_of_action input
		# Otherwise, use the reconstructed chain from ERPNext details
		coa_payload_for_lc = langchain_task_steps # Default to the reconstructed chain


		payload_to_lc = {
			"chain_of_action": coa_payload_for_lc, # Use the determined payload
			"current_step": step_number_to_execute,
			"session_id": chain_of_action_doc.conversation, # Use conversation ID as session_id for Langchain
			"previous_context": previous_context_string, # Add the generated context here
			"mode": mode # Add the execution mode
		}

		print(f"Calling Langchain server to execute step {step_number_to_execute} for CoA '{chain_of_action_doc_name}' (Session: {chain_of_action_doc.conversation})")
		print(f"Previous Context sent to Langchain:\n{previous_context_string}") # Log the context being sent

		# Print the actual chain of action being sent to Langchain if mode is 'qa'
		if mode == "qa":
			print("\n--- Chain of Action Input for QA Step ---")
			print(json.dumps(payload_to_lc.get("chain_of_action"), indent=2, default=str))
			print("-----------------------------------------\n")

		lc_response_raw = requests.post(lc_endpoint, headers=headers, data=json.dumps(payload_to_lc), timeout=300) # Longer timeout for execution
		lc_response_raw.raise_for_status()
		lc_response_data = lc_response_raw.json()

		# 5. Process response and update ERPNext Chain of Action document
		updated_lc_chain = lc_response_data.get("plan") # Langchain returns the updated chain in 'plan' field
		if not updated_lc_chain or not isinstance(updated_lc_chain, list):
			frappe.throw("Langchain server did not return an updated chain of action.")

		overall_coa_status = chain_of_action_doc.status # Keep current unless changed
		all_steps_completed = True

		for lc_step_update in updated_lc_chain:
			step_num_updated = lc_step_update.get("step_number")
			erp_action_to_update = next((a for a in chain_of_action_doc.actions if a.step_number == step_num_updated), None)
			
			if erp_action_to_update:
				new_status_from_lc = lc_step_update.get("status")
				lc_result_data = lc_step_update.get("result")
				lc_error_data = lc_step_update.get("error")
				lc_question_data = lc_step_update.get("question")

				# Only apply detailed logic if this is the step that was executed
				if erp_action_to_update.step_number == step_number_to_execute:
					is_pre_completed_clarification = False
					try:
						action_details_dict = json.loads(erp_action_to_update.details) if erp_action_to_update.details else {}
						if action_details_dict.get("type") == "clarification" and erp_action_to_update.user_response:
							is_pre_completed_clarification = True
					except json.JSONDecodeError:
						frappe.log_error(f"JSONDecodeError parsing details for step {erp_action_to_update.step_number} in CoA {chain_of_action_doc_name} during response processing: {erp_action_to_update.details}")

					if is_pre_completed_clarification:
						erp_action_to_update.status = "Completed"
						# Result and user_response are already set correctly before LC call
						print(f"Step {erp_action_to_update.step_number} (clarification with user_response) maintained as 'Completed' in ERPNext.")
					elif new_status_from_lc == "completed" or new_status_from_lc == "step_completed":
						# If Langchain says "completed", ERPNext status becomes "Completed".
						erp_action_to_update.status = "Completed"
						# --- Start: Logic to save result to specific fields for the executed step ---
						original_details_dict_for_result = {}
						try:
							if erp_action_to_update.details:
								original_details_dict_for_result = json.loads(erp_action_to_update.details)
						except json.JSONDecodeError:
							frappe.log_error(f"JSONDecodeError parsing details for step {erp_action_to_update.step_number} in CoA {chain_of_action_doc_name} for result saving: {erp_action_to_update.details}")

						step_type_for_result = original_details_dict_for_result.get("type")
						agent_mode_for_result = None
						if step_type_for_result == "agent" and isinstance(original_details_dict_for_result.get("input"), dict):
							agent_mode_for_result = original_details_dict_for_result.get("input", {}).get("mode")

						# Determine the step type based on the original details
						step_type_from_details = original_details_dict_for_result.get("type")
						# The executed mode is passed as a parameter to this function
						executed_mode = mode # Use the mode parameter directly

						# DO NOT CLEAR specific result fields (clarify_result, plan_result, qa_result)
						# Clear only the general result field for the executed step before saving the new result
						erp_action_to_update.result = None

						if lc_error_data:
							# If there's an error, store it in the general result field
							erp_action_to_update.result = str(lc_error_data)
							# Status should probably be Failed if there's an error, even if LC said completed?
							# Let's stick to LC status for now, but log the error.
							frappe.log_warning(f"Langchain returned 'completed' status for step {step_num_updated} but also provided an error: {lc_error_data}", "CoA Execution - Completed with Error")
						elif lc_result_data is not None:
							# Determine which field to save the result to based on the *executed* mode
							if executed_mode == "clarify":
								# Clarification result is often a string, but could be structured JSON from LC
								erp_action_to_update.clarify_result = json.dumps(lc_result_data, default=str) if isinstance(lc_result_data, (dict, list)) else str(lc_result_data)
							elif executed_mode == "plan":
								# Plan results are often structured (list of steps), store as JSON string
								erp_action_to_update.plan_result = json.dumps(lc_result_data, default=str) if isinstance(lc_result_data, (dict, list)) else str(lc_result_data)
							elif executed_mode == "qa":
								# QA results often contain an 'answer' key, store as JSON string
								erp_action_to_update.qa_result = json.dumps(lc_result_data, default=str) if isinstance(lc_result_data, (dict, list)) else str(lc_result_data)
								
								conversation_doc = frappe.get_doc("Conversation", chain_of_action_doc.conversation)
								conversation_doc.append("messages", {
									"sender": "AI",
									"message": lc_result_data["answer"],
									"timestamp": frappe.utils.now_datetime()
								})
								conversation_doc.save()
								frappe.db.commit()
							elif step_type_from_details == "clarification":
								# If it was originally a clarification step (but executed without a specific mode, e.g., via main execute button)
								# Let's prioritize the user_response if it exists, otherwise use LC result.
								if erp_action_to_update.user_response:
									erp_action_to_update.clarify_result = erp_action_to_update.user_response
								else:
									erp_action_to_update.clarify_result = json.dumps(lc_result_data, default=str) if isinstance(lc_result_data, (dict, list)) else str(lc_result_data)
							else:
								# For other types (tool) or if mode is not explicitly clarify/plan/qa, use the general result field
								erp_action_to_update.result = json.dumps(lc_result_data, default=str) if isinstance(lc_result_data, (dict, list)) else str(lc_result_data)

						# Clear user_response if this step was not a pre-completed clarification
						# and is now being marked as completed based on Langchain's response.
						# Note: user_response is handled separately for pre-completed clarification steps.
						# If this was an agent step executed with a mode, user_response should be cleared.
						if hasattr(erp_action_to_update, 'user_response') and step_type_from_details != "clarification":
							erp_action_to_update.user_response = None
						# --- End: Logic to save result to specific fields ---

					elif lc_error_data: # This case is now only hit if new_status_from_lc was NOT "completed"
						erp_action_to_update.status = "Failed"
						erp_action_to_update.result = str(lc_error_data) # Store error in general result field
						# Clear specific result fields on failure
						erp_action_to_update.clarify_result = None
						erp_action_to_update.plan_result = None
						erp_action_to_update.qa_result = None
						if hasattr(erp_action_to_update, 'user_response'):
							erp_action_to_update.user_response = None
					elif new_status_from_lc == "clarification_needed":
						erp_action_to_update.status = "Pending" # Status in ERPNext remains Pending for clarification
						# Store the question in clarify_result.
						question_to_store = lc_question_data or (lc_result_data.get("question") if isinstance(lc_result_data, dict) else "Clarification required.")
						erp_action_to_update.clarify_result = question_to_store
						# Clear other result fields and user_response
						erp_action_to_update.plan_result = None
						erp_action_to_update.qa_result = None
						erp_action_to_update.result = None
						if hasattr(erp_action_to_update, 'user_response'):
							erp_action_to_update.user_response = None
					elif new_status_from_lc and new_status_from_lc.capitalize() in ["Pending", "Executing", "Skipped"]: # "Failed" is handled by lc_error_data
						erp_action_to_update.status = new_status_from_lc.capitalize()
						# Keep general result if LC provided one, otherwise clear
						if isinstance(lc_result_data, (dict, list)):
							erp_action_to_update.result = json.dumps(lc_result_data, default=str)
						elif lc_result_data is not None:
							erp_action_to_update.result = str(lc_result_data)
						else:
							erp_action_to_update.result = None # Explicitly clear if no result for these statuses
						if hasattr(erp_action_to_update, 'user_response'):
							erp_action_to_update.user_response = None

					else:
						frappe.log_warning(f"Unknown status '{new_status_from_lc}' from Langchain for executed step {step_num_updated}. Current error: '{lc_error_data}'. Setting to Pending.", "CoA Execution")
						erp_action_to_update.status = "Pending"
						# Store details about the unknown status in the general result field
						erp_action_to_update.result = json.dumps({"original_lc_status": new_status_from_lc, "original_lc_result": lc_result_data, "status_detail": "Unknown status from Langchain."})
						# Clear specific result fields and user_response
						# erp_action_to_update.clarify_result = None
						# erp_action_to_update.plan_result = None
						# erp_action_to_update.qa_result = None
						if hasattr(erp_action_to_update, 'user_response'):
							erp_action_to_update.user_response = None
				else:
					# For steps not executed in this call, only update if Langchain provides new status/result/error.
					# We should NOT clear specific result fields (clarify_result, plan_result, qa_result)
					# for non-executed steps if they were populated by a previous execution of that step.
					# We only update the general 'result' field and status if provided by LC.
					if new_status_from_lc and isinstance(new_status_from_lc, str): erp_action_to_update.status = new_status_from_lc.capitalize()

					# Only update general result/error if explicitly provided by LC for non-executed steps
					if lc_error_data is not None:
						erp_action_to_update.result = str(lc_error_data)
						# If LC reports an error for a non-executed step, mark it as Failed
						if erp_action_to_update.status != "Failed": erp_action_to_update.status = "Failed"
						# Do NOT clear specific result fields here.
					elif lc_result_data is not None:
						# For non-executed steps, update the general result field if provided.
						erp_action_to_update.result = json.dumps(lc_result_data, default=str) if isinstance(lc_result_data, (dict, list)) else str(lc_result_data)
						# Do NOT clear specific result fields here.
					# If lc_result_data is None and lc_error_data is None, do not change erp_action_to_update.result

					# Also update question and user_response if provided by LC for non-executed steps (unlikely but possible)
					if lc_question_data is not None:
						# If LC provides a question for a non-executed step, it might be a clarification step.
						# Store it in clarify_result.
						erp_action_to_update.clarify_result = lc_question_data
						# Clear other result fields if a question is provided for this step
						erp_action_to_update.plan_result = None
						erp_action_to_update.qa_result = None
						erp_action_to_update.result = None
						if hasattr(erp_action_to_update, 'user_response'):
							erp_action_to_update.user_response = None
						# If a question is provided, status should probably be Pending
						if erp_action_to_update.status != "Pending": erp_action_to_update.status = "Pending"

					if hasattr(erp_action_to_update, 'user_response') and lc_step_update.get('user_response') is not None:
						# If LC provides user_response for a non-executed step, update it.
						erp_action_to_update.user_response = lc_step_update.get('user_response')
						# If user_response is provided, status should probably be Completed
						if erp_action_to_update.status != "Completed": erp_action_to_update.status = "Completed"
						# If user_response is provided, the clarification is resolved, store in clarify_result
						erp_action_to_update.clarify_result = erp_action_to_update.user_response
						# Clear other result fields
						erp_action_to_update.plan_result = None
						erp_action_to_update.qa_result = None
						erp_action_to_update.result = None


				# Determine overall CoA status based on updated ERPNext action statuses

		# After updating all ERPNext action rows based on lc_step_updates, determine overall CoA status
		# The document's child table (chain_of_action_doc.actions) has been updated in memory.
		# We will use this in-memory state for overall status calculation.
		all_steps_completed_or_skipped = True
		current_overall_status = "Pending" # Default if no other overriding status

		if any(a.status == "Failed" for a in chain_of_action_doc.actions):
			current_overall_status = "Failed"
		elif any(a.status == "Executing" for a in chain_of_action_doc.actions):
			current_overall_status = "Executing"
		elif any(a.status == "Pending" for a in chain_of_action_doc.actions): # This includes steps pending clarification
			current_overall_status = "Pending" # Or "Executing" if preferred when some are pending
		else: # All steps must be Completed or Skipped
			for action_row in chain_of_action_doc.actions:
				if action_row.status not in ["Completed", "Skipped"]:
					all_steps_completed_or_skipped = False
					break
			if all_steps_completed_or_skipped:
				current_overall_status = "Completed"
			# If it's not Failed, not Executing, not Pending, and not all Completed/Skipped,
			# it might be an "Approved" or "Rejected" state that was manually set. Preserve it.
			elif chain_of_action_doc.status in ["Approved", "Rejected"]:
				current_overall_status = chain_of_action_doc.status
			else: # Fallback if in an unexpected combination of states
				current_overall_status = "Executing"


		chain_of_action_doc.status = current_overall_status
		chain_of_action_doc.save(ignore_permissions=True)
		frappe.db.commit()

		# Add a message to the parent conversation log
		# Only add a message if the executed step is a 'qa' mode step (based on original details)
		# and it completed successfully (based on Langchain response), using the 'answer' from the result.
		executed_step_info_lc = next((s for s in updated_lc_chain if s["step_number"] == step_number_to_execute), None)
		target_step_erp_action = next((a for a in chain_of_action_doc.actions if a.step_number == step_number_to_execute), None) # Get the original ERPNext action row

		# --- Start: Logic to create sub-Chain of Action and link if agent plan step completed ---
		if target_step_erp_action:
			try:
				# Parse the original details to check if it was an agent plan step
				original_details_dict = json.loads(target_step_erp_action.details) if target_step_erp_action.details else {}
				is_agent_plan_step = (
					isinstance(original_details_dict, dict) and
					original_details_dict.get("type") == "agent" and
					isinstance(original_details_dict.get("input"), dict) and
					original_details_dict.get("input", {}).get("mode") == "plan"
				)

				# Check if the step completed successfully and has a result
				if is_agent_plan_step and target_step_erp_action.status == "Completed" and target_step_erp_action.result:
					print(f"Executed step {step_number_to_execute} was a completed agent 'plan' step. Attempting to create sub-Chain of Action.")
					try:
						# Parse the result to get the sub-plan
						plan_mode_output_dict = json.loads(target_step_erp_action.result)
						sub_plan_steps = plan_mode_output_dict.get("plan")

						if isinstance(sub_plan_steps, list) and sub_plan_steps:
							# Create a new standalone Chain of Action document for the sub-plan
							new_sub_coa_doc = frappe.new_doc("Chain of Action")
							new_sub_coa_doc.conversation = chain_of_action_doc.conversation # Link to the same conversation
							# Link back to the parent CoA (requires 'parent_chain_of_action' field in Chain of Action doctype)
							if hasattr(new_sub_coa_doc, 'parent_chain_of_action'):
								new_sub_coa_doc.parent_chain_of_action = chain_of_action_doc.name
							else:
								frappe.log_warning("Chain of Action doctype does not have 'parent_chain_of_action' field. Cannot link sub-CoA to parent CoA.", "CoA Linking Warning")

							new_sub_coa_doc.status = "Pending" # Initial status for the sub-plan
							new_sub_coa_doc.description = f"Sub-plan generated by step {step_number_to_execute} ('{original_details_dict.get('name', 'Agent')}' in plan mode) of Chain of Action '{chain_of_action_doc.name}'."

							# Add steps from the sub-plan
							for i, sub_step_data in enumerate(sub_plan_steps):
								sub_step_number_val = sub_step_data.get("step_number", i + 1)
								sub_lc_step_type = sub_step_data.get("type")
								sub_lc_step_name = sub_step_data.get("name")

								sub_erp_action_type_str = ""
								if sub_lc_step_type == "tool":
									sub_erp_action_type_str = sub_lc_step_name if sub_lc_step_name else "unknown_tool"
								elif sub_lc_step_type == "agent":
									sub_erp_action_type_str = f"agent:{sub_lc_step_name}" if sub_lc_step_name else "unknown_agent"
								elif sub_lc_step_type == "clarification":
									sub_erp_action_type_str = "clarification"
								elif sub_lc_step_type == "error_detail":
									sub_erp_action_type_str = "error_processing_step"
								else:
									sub_erp_action_type_str = str(sub_lc_step_type) if sub_lc_step_type is not None else "unknown_step"

								if len(sub_erp_action_type_str) > 140:
									sub_erp_action_type_str = sub_erp_action_type_str[:137] + "..."

								# Store the raw JSON of the sub-step details
								sub_details_json_for_doctype = json.dumps(sub_step_data, default=str) # Dump the whole sub_step_data dict

								new_sub_coa_doc.append("actions", {
									"step_number": sub_step_number_val,
									"action_type": sub_erp_action_type_str,
									"details": sub_details_json_for_doctype,
									"status": "Pending"
								})

							# Insert the new sub-Chain of Action document
							new_sub_coa_doc.insert(ignore_permissions=True)
							new_sub_coa_doc_name = new_sub_coa_doc.name
							print(f"Created new sub-Chain of Action '{new_sub_coa_doc_name}' for step {step_number_to_execute} of parent CoA '{chain_of_action_doc.name}'.")

							# Link the original Action document to the new sub-Chain of Action document
							# This requires the 'generated_chain_of_action' field to exist in the Action doctype
							if hasattr(target_step_erp_action, 'generated_chain_of_action'):
								target_step_erp_action.generated_chain_of_action = new_sub_coa_doc_name
								# Save the parent Chain of Action document again to persist this link
								chain_of_action_doc.save(ignore_permissions=True)
								frappe.db.commit()
								print(f"Linked Action step {step_number_to_execute} in CoA '{chain_of_action_doc.name}' to sub-CoA '{new_sub_coa_doc_name}'.")
							else:
								frappe.log_warning(f"Action doctype does not have 'generated_chain_of_action' field. Cannot link step {step_number_to_execute} to sub-CoA '{new_sub_coa_doc_name}'.", "CoA Linking Warning")


						elif isinstance(sub_plan_steps, list) and not sub_plan_steps:
							 print(f"Agent 'plan' step {step_number_to_execute} completed but returned an empty plan.")
						else:
							 print(f"Agent 'plan' step {step_number_to_execute} completed but result did not contain a valid 'plan' list. Result: {target_step_erp_action.result}")

					except json.JSONDecodeError:
						frappe.log_error(f"Could not parse result of completed agent 'plan' step {step_number_to_execute} in CoA {chain_of_action_doc.name} as JSON: {target_step_erp_action.result}", "CoA Sub-Plan Creation Error")
					except Exception as e_sub_coa:
						frappe.log_error(frappe.get_traceback(), f"Error creating sub-Chain of Action for step {step_number_to_execute} in CoA {chain_of_action_doc.name}")
						# Optionally update the action status to indicate an issue with sub-CoA creation?
						# target_step_erp_action.status = "Completed with Issues"
						# target_step_erp_action.result = f"Completed, but failed to create sub-Chain of Action: {e_sub_coa}"
						# chain_of_action_doc.save(ignore_permissions=True)
						# frappe.db.commit()

			except json.JSONDecodeError:
				frappe.log_error(f"JSONDecodeError parsing details for step {step_number_to_execute} in CoA {chain_of_action_doc.name} during sub-CoA check: {target_step_erp_action.details}")
			except Exception as e_check_step:
				 frappe.log_error(frappe.get_traceback(), f"Error checking step {step_number_to_execute} for sub-CoA creation in CoA {chain_of_action_doc.name}")

		# --- End: Logic to create sub-Chain of Action and link if agent plan step completed ---


		# Add a message to the parent conversation log
		# Only add a message if the executed step is a 'qa' mode step (based on original details)
		# and it completed successfully (based on Langchain response), using the 'answer' from the result.
		# Re-fetch executed_step_info_lc as it might have been modified in the sub-CoA creation logic block
		executed_step_info_lc = next((s for s in updated_lc_chain if s["step_number"] == step_number_to_execute), None)
		# target_step_erp_action is already fetched above

		if chain_of_action_doc.conversation and executed_step_info_lc and target_step_erp_action:
			step_status_lc = executed_step_info_lc.get('status')
			step_result_lc = executed_step_info_lc.get('result')

			# Parse the original details from the ERPNext document to check the input mode
			original_details_dict = {}
			try:
				if target_step_erp_action.details:
					original_details_dict = json.loads(target_step_erp_action.details)
			except json.JSONDecodeError:
				frappe.log_error(f"JSONDecodeError parsing original details for step {step_number_to_execute} in CoA {chain_of_action_doc_name} for AI message check: {target_step_erp_action.details}")
				# If details can't be parsed, we can't check the input mode, so don't send AI message based on this criteria.

			# Check conditions:
			# 1. Langchain status is completed
			# 2. Original details have input.mode == "qa"
			is_qa_mode_step = (
				isinstance(original_details_dict, dict) and
				isinstance(original_details_dict.get("input"), dict) and
				original_details_dict.get("input", {}).get("mode") == "qa"
			)

			# Check if the executed step is an agent step executed in QA mode
			is_executed_qa_agent_step = (
				target_step_erp_action.action_type and target_step_erp_action.action_type.startswith('agent:') and mode == "qa"
			)

			# Add a message to the parent conversation log if this was a completed QA step
			if step_status_lc == 'completed' and is_executed_qa_agent_step:
				conversation_doc = frappe.get_doc("Conversation", chain_of_action_doc.conversation)

				qa_message_content = None # Content to add to the conversation
				message_source = "plan_result" # Default source as requested

				# 1. Prioritize using the entire plan_result (as requested by user)
				if target_step_erp_action.plan_result:
					try:
						# Use the entire plan_result content
						plan_result_content = target_step_erp_action.plan_result
						# Attempt to pretty-print if it's valid JSON
						try:
							json_content = json.loads(plan_result_content)
							qa_message_content = json.dumps(json_content, indent=2, default=str)
						except json.JSONDecodeError:
							# If not JSON, use the raw string content
							qa_message_content = plan_result_content

						print(f"Using entire plan_result for QA step {step_number_to_execute} message.")

					except Exception as e_plan_result:
						frappe.log_error(frappe.get_traceback(), f"Error processing plan_result for QA step {step_number_to_execute}")
						qa_message_content = f"Error processing plan_result: {e_plan_result}" # Use error message if processing fails
						message_source = "plan_result_error"


				# 2. If plan_result was not available or processing failed, check for direct result or error
				if qa_message_content is None:
					message_source = "result" # Switch source tracking

					# Attempt to extract the 'answer' from the Langchain result (lc_result_data)
					if lc_result_data is not None:
						if isinstance(lc_result_data, str):
							try:
								result_dict = json.loads(lc_result_data)
								if isinstance(result_dict, dict) and 'answer' in result_dict:
									qa_message_content = result_dict.get('answer')
								else:
									# If not a dict with 'answer', use the raw string result
									qa_message_content = str(lc_result_data)
							except json.JSONDecodeError:
								# If result is string but not JSON, use the raw string
								qa_message_content = str(lc_result_data)
						elif isinstance(lc_result_data, dict) and 'answer' in lc_result_data:
							qa_message_content = lc_result_data.get('answer')
						else:
							# If result is not string or dict, use its string representation
							qa_message_content = str(lc_result_data)

					# If no message content from result, check for error
					if qa_message_content is None and lc_error_data is not None:
						qa_message_content = f"Error during QA execution: {str(lc_error_data)}"
						message_source = "error"


				# 3. If message content was found, append it to the conversation
				if qa_message_content is not None:
					conversation_doc.append("messages", {
						"sender": "AI",
						"message": qa_message_content,
						"timestamp": frappe.utils.now_datetime()
					})
					conversation_doc.save(ignore_permissions=True)
					frappe.db.commit()
					print(f"Added AI message to conversation from QA step {step_number_to_execute} (Source: {message_source}).")
				else:
					# Log a warning if it was a completed QA step but no message content could be determined
					frappe.log_warning(f"Completed QA step {step_number_to_execute} in CoA {chain_of_action_doc_name} (executed in 'qa' mode) did not yield any message content from plan_result, result, or error.", "CoA Execution - QA Message Missing")


		return {
			"status": "success",
			"message": f"Step {step_number_to_execute} of Chain of Action '{chain_of_action_doc_name}' processed.",
			"langchain_response": lc_response_data, # Return the full response from Langchain server
			"chain_of_action_status": overall_coa_status
		}

	except frappe.exceptions.DoesNotExistError as e:
		frappe.log_error(frappe.get_traceback(), "Execute Step in Chain - DoesNotExistError")
		frappe.throw(str(e))
	except frappe.exceptions.PermissionError as e:
		frappe.log_error(frappe.get_traceback(), "Execute Step in Chain - PermissionError")
		frappe.throw(str(e))
	except requests.exceptions.RequestException as e:
		error_message = f"Error connecting to Langchain server: {e}"
		if hasattr(e, 'response') and e.response is not None:
			try:
				error_details_from_server = e.response.json()
				error_message += f" - Server Response: {json.dumps(error_details_from_server)}"
			except json.JSONDecodeError:
				error_message += f" - Server Response: {e.response.text}"

		frappe.log_error(error_message, "Langchain Step Execution Connection Error")
		if chain_of_action_doc_name: # Try to update ERPNext doc even on connection error
			try:
				# Reload to avoid timestamp issues if doc was modified in memory before error
				coa_doc_for_error = frappe.get_doc("Chain of Action", chain_of_action_doc_name)
				action_to_update_on_error = next((a for a in coa_doc_for_error.actions if a.step_number == step_number_to_execute), None)
				if action_to_update_on_error:
					action_to_update_on_error.status = "Failed"
					action_to_update_on_error.result = f"Connection Error: {e}"
				coa_doc_for_error.status = "Failed"
				coa_doc_for_error.save(ignore_permissions=True)
				frappe.db.commit()
			except Exception as e_save:
				frappe.log_error(f"Failed to save error status to CoA {chain_of_action_doc_name} after connection error: {e_save}")
		frappe.throw(error_message, title="AI Server Connection Error")
	except Exception as e:
		frappe.log_error(frappe.get_traceback(), "Execute Step in Chain - Unexpected Error")
		if chain_of_action_doc_name: # Try to update ERPNext doc
			try:
				coa_doc_for_error = frappe.get_doc("Chain of Action", chain_of_action_doc_name)
				action_to_update_on_error = next((a for a in coa_doc_for_error.actions if a.step_number == step_number_to_execute), None)
				if action_to_update_on_error:
					action_to_update_on_error.status = "Failed"
					action_to_update_on_error.result = f"Unexpected Error: {e}"
				coa_doc_for_error.status = "Failed"
				coa_doc_for_error.save(ignore_permissions=True)
				frappe.db.commit()
			except Exception as e_save:
				frappe.log_error(f"Failed to save error status to CoA {chain_of_action_doc_name} after unexpected error: {e_save}")
		frappe.throw(f"An unexpected error occurred: {e}", title="Unexpected Error")
