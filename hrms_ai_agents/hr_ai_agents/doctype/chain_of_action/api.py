# -*- coding: utf-8 -*-
# Copyright (c) 2025, Hoa An Duong and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
import requests
import json
import os
import uuid
from frappe.utils.password import get_decrypted_password
from frappe.model.document import Document
import datetime
import traceback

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
	# Only call the Langchain server, do not process the response further here
	call_langchain_server("/invoke_tool", payload)
	# Return a simple success indicator or the raw response if needed by the caller
	return call_langchain_server("/invoke_tool", payload)


@frappe.whitelist()
def invoke_agent_endpoint(agent_name: str, user_input: str, session_id: str | None = None, chain_of_action_input: list | None = None, previous_context: str | None = None, file_relative_url: str | None = None, allow_execute_generated_chain: bool | None = None):
	"""
	Calls the /invoke_agent endpoint on the simplified Langchain server.

	:param agent_name: The name of the simplified agent handler to invoke.
	:param user_input: The user's input message.
	:param session_id: Optional session ID for maintaining conversation context.
	:param chain_of_action_input: Optional list of dictionaries representing results/plan from previous step execution.
	:param previous_context: Optional string summary of previous execution results/errors.
	:param file_relative_url: Optional relative URL of a file to be used as context.
	:param allow_execute_generated_chain: Optional boolean flag to indicate if the generated chain should be executed.
	:return: A simple success indicator or the raw response if needed by the caller.
	"""
	payload_to_lc = {
		"agent_name": agent_name,
		"user_input": user_input,
		"session_id": session_id,
		"chain_of_action_input": chain_of_action_input,
		"previous_context": previous_context,
		"file_relative_url": file_relative_url,
		"allow_execute_generated_chain": allow_execute_generated_chain # Include the new parameter
	}

	print(payload_to_lc)

	# Only call the Langchain server, do not process the response further here
	
	# Return a simple success indicator or the raw response if needed by the caller
	return call_langchain_server("/invoke_agent", payload_to_lc)
@frappe.whitelist()
def get_routing_agent_template(user_input: str, session_id: str | None = None, file_relative_url: str | None = None):
	"""
	Calls the routing_agent via invoke_agent_endpoint and returns the selected_template.

	:param user_input: The user's input message.
	:param file_relative_url: Optional relative URL of a file to be used as context.
	:return: The selected_template string or None if not found.
	"""
	try:
		# Call the invoke_agent_endpoint with routing_agent
		response = invoke_agent_endpoint(
			agent_name="routing_agent",
			user_input=user_input,
			session_id=session_id or str(uuid.uuid4()), # Generate a UUID if session_id is None
			chain_of_action_input=None,
			previous_context=None,
			file_relative_url=file_relative_url,
			allow_execute_generated_chain=False # Assuming we only want the template, not execution
		)

		# Extract the selected_template from the response
		if response and "chain_of_action" in response and response["chain_of_action"]:
			# Assuming chain_of_action is a list and we need the first item's selected_template
			selected_template = response["chain_of_action"][0].get("selected_template")
			title = response["chain_of_action"][0].get("title")
			return {"selected_template":selected_template,"answer":response.get("answer"),"title":title}
		else:
			# Handle cases where the expected structure is not found
			frappe.log_warning(f"Could not extract selected_template from routing_agent response: {response}", "Get Routing Agent Template")
			return None

	except Exception as e:
		frappe.log_error(frappe.get_traceback(), "Get Routing Agent Template Error")
		frappe.throw(f"An error occurred while calling the routing agent: {e}", title="Routing Agent Error")