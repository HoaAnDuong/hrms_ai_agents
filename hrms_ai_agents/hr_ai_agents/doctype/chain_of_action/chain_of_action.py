# Copyright (c) 2025, Hoa An Duong and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


import frappe
from frappe.model.document import Document
from .api import invoke_agent_endpoint, invoke_tool_endpoint # Import API functions
import json # Needed to parse parameters

import re

def decode_escaped_string_with_regex(encoded_string):
    """
    Decodes a string where Unicode escape sequences (e.g., \\uXXXX) and
    escaped newline characters (e.g., \\n) are present as literal characters.
    This function uses regex to handle Unicode escapes and then replaces newlines.
    """
    # Step 1: Replace \\uXXXX with actual Unicode characters using regex.
    # The regex r'\\u([0-9a-fA-F]{4})' matches \\u followed by four hex digits.
    # The replacement function converts the captured hex code to a Unicode character.
    def replace_unicode_escape(match):
        hex_code = match.group(1)
        return chr(int(hex_code, 16))

    decoded_unicode = re.sub(r'\\\\u([0-9a-fA-F]{4})', replace_unicode_escape, encoded_string)
    decoded_unicode = re.sub(r'\\u([0-9a-fA-F]{4})', replace_unicode_escape, decoded_unicode)
    # Step 2: Replace literal \\n with actual newline characters.
    decoded_final = decoded_unicode.replace('\\n', '\n')
    # decoded_final = decoded_unicode.replace('\\', '')

    return decoded_final

class ChainofAction(Document):
	def before_save(self):
		# Check if template is set. If it is, load actions from the template.
		# This will run on both new documents and existing documents when the template is set or changed.
		if self.template:
			# To avoid reloading every time an existing document is saved,
			# we should check if the template field has actually changed.
			# For new documents (__islocal is True), there's no original value,
			# so setting the template for the first time should trigger the load.
			# For existing documents, compare with the value in the database.
			template_has_changed = False
			if self.is_new():
				# New document, template is being set for the first time
				template_has_changed = bool(self.template) # True if template is not None/empty
			else:
				# Existing document, fetch original template value from DB
				original_template = frappe.db.get_value(self.doctype, self.name, "template")
				if self.template != original_template:
					template_has_changed = True

			if template_has_changed:
				self.load_actions_from_template()


	@frappe.whitelist()
	def load_actions_from_template(self, template=None):
		# If a template is provided as an argument, use it. Otherwise, use the document's template field.
		template_name = template if template else self.template

		if not template_name:
			frappe.throw("No template specified to load actions from.")

		# Clear existing actions
		self.actions = []

		# Fetch actions from the selected template
		try:
			template_doc = frappe.get_doc("Chain of Action Template", self.template)
			if template_doc and template_doc.actions:
				for template_action in template_doc.actions:
					# Create a new Action child document
					new_action = self.append("actions", {})
					# Copy fields from template action to new action
					new_action.action_type = template_action.action_type
					new_action.action_code = template_action.action_code
					new_action.parameters = template_action.parameters
					# Copy other relevant fields if any are added later
					# new_action.label = template_action.label # Example of copying another field
					new_action.step_number = template_action.step_number # Ensure step number is copied
					new_action.status = "Pending" # Reset status for new action
					# Do NOT copy result, answer, execution_result, user_response, linked_chain_of_action, etc.
					# These are results of execution, not part of the template.
					# Copy the new fields added to Action DocType
					# Check if the fields exist on the template_action before copying
					new_action.pause_for_user_consideration = template_action.pause_for_user_consideration
					new_action.rollback_step = template_action.rollback_step
					new_action.addition_input = template_action.addition_input
						


			frappe.msgprint(f"Loaded actions from template: {self.template}")
		except frappe.DoesNotExistError:
			frappe.throw(f"Chain of Action Template '{self.template}' not found.")
		except Exception as e:
			frappe.throw(f"Error loading actions from template: {e}")

	@frappe.whitelist()
	def execute_step(self, user_message=None, allow_execute=None, rollback=None, file_relative_url=None, addition_input=None):
		# Use the current_step field from the Chain of Action document
		if self.current_step is None:
			frappe.msgprint("Chain of Action has not been started. Please set the initial step.")
			return {"status": "not_started"}

		# Find the action corresponding to the current_step number
		current_action = None
		for action in self.actions:
			if action.step_number == self.current_step:
				current_action = action
				break

		if not current_action:
			frappe.throw(f"Action step {self.current_step} not found in the chain.")

		# Determine the message to use: prioritize user_message, then current_message
		message_to_use = None
		if user_message is not None and user_message.strip():
			message_to_use = user_message.strip()
			# Append the user message to the messages child table
			self.append("messages", {
				"doctype": "Message", # type: ignore
				"sender": frappe.session.user, # Assuming sender is the current user
				"message": message_to_use,
				"timestamp": frappe.utils.get_datetime(), # type: ignore
				"is_user": 1,
			})
			self.current_message = user_message
			# If a file_relative_url is provided as input, update the document field
			if file_relative_url is not None:
				self.current_file_relative_url = file_relative_url
			self.save()
		elif self.current_message and self.current_message.strip():
			message_to_use = self.current_message.strip()
			# If a file_relative_url is provided as input, update the document field
			if file_relative_url is not None:
				self.current_file_relative_url = file_relative_url
				self.save() # Save if file_relative_url was updated
		else:
			frappe.throw("User message and current message are both empty. Cannot proceed.")

		# --- Handle steps with pause_for_user_consideration ---
		if current_action.pause_for_user_consideration:
			if current_action.status == "Pending":
				# First time encountering this paused step. Execute it to get the result for user review.
				current_action.status = "Executing" # Mark as executing while waiting for user input
				self.save() # Save the document to include the new message

				# Execute the step with allow_execute_generated_chain=False for agents on first run
				self._execute_single_step(current_action, message_to_use, allow_execute_generated_chain=False, file_relative_url=self.current_file_relative_url, addition_input=addition_input)

				# Return paused status with the result
				response_payload = {"status": "paused_for_user_consideration", "step": self.current_step, "result": current_action.execution_result}
				if current_action.action_type == "agent" and current_action.execution_result:
					try:
						exec_result_data = json.loads(current_action.execution_result)
						response_payload["generated_chain_of_action"] = exec_result_data.get("chain_of_action", [])
					except json.JSONDecodeError:
						frappe.log_error(f"Failed to parse execution_result for step {self.current_step}", "JSON Decode Error") # type: ignore
						response_payload["generated_chain_of_action"] = []
				return response_payload

			elif current_action.status == "Executing":
				# This step is already executing and paused, waiting for user input/decision
				if allow_execute and allow_execute != "false":
					# frappe.throw(f"{allow_execute}")
					# User allowed execution, proceed to execute the step with allow_execute_generated_chain=True
					self._execute_single_step(current_action, message_to_use, allow_execute_generated_chain=False,use_previous_chain=True, file_relative_url=self.current_file_relative_url, addition_input=addition_input)
				else:
					# frappe.throw(f"{allow_execute}")
					self._execute_single_step(current_action, message_to_use, allow_execute_generated_chain=False,use_previous_chain=False, file_relative_url=self.current_file_relative_url, addition_input=addition_input)
					pass
				# If allow_execute is False, check for rollback
				if rollback and rollback != "false":
					print(rollback)
					# Perform rollback logic
					rollback_action = None
					if current_action.rollback_step:
						for action in self.actions:
							if action.step_number == current_action.rollback_step: # type: ignore
								rollback_action = action
								break

					if rollback_action:
						skipping = False
						for action in sorted(self.actions, key=lambda x: x.step_number):
							# if skipping and action.step_number < rollback_action.step_number: # type: ignore
							# 	action.status = "Pending" # Mark steps between as pending
							# elif action.step_number == rollback_action.step_number: # type: ignore
							# 	action.status = "Pending"
							
							action.status = "Pending"

							if action.step_number == self.current_step and current_action.rollback_step == self.current_step:
								action.status = "Executing"

								# action.execution_result = None
						self.current_step = rollback_action.step_number
						frappe.msgprint(f"Rolled back to step {self.current_step}.")
						self.save()
						frappe.db.commit()
						# After rollback, return rolled_back status
						return {"status": "rolled_back", "next_step": self.current_step}
					else:
						frappe.throw(f"Rollback step {current_action.rollback_step} not found.")

				# Mark as completed after successful execution
				current_action.status = "Completed"
				self.current_step += 1
				self.save()

				# Return completed status
				return {"status": "completed", "step": self.current_step -1} # Return the step number that just completed

			else:
				current_action.status = "Completed"
				self.current_step += 1
				self.save()
				# Return completed status
				return {"status": "completed", "step": self.current_step -1} # Return the step number that just completed

		# --- Handle steps without pause_for_user_consideration or already processed steps ---
		# If status is Completed, Failed, Skipped, just return the status.
		if current_action.status in ["Completed", "Failed", "Skipped"]:
			frappe.msgprint(f"Step {self.current_step} is already {current_action.status}.")

			self.current_step += 1
			self.save()

			return {"status": current_action.status, "step": self.current_step}

		# If status is Pending and no pause_for_user_consideration
		if not current_action.pause_for_user_consideration:
			current_action.status = "Executing" # Mark as executing

			self.save()

			# Execute the step with allow_execute_generated_chain=True
			self._execute_single_step(current_action, message_to_use, allow_execute_generated_chain=True, file_relative_url=self.current_file_relative_url, addition_input=addition_input)

			# Mark as completed after successful execution
			current_action.status = "Completed"

			# Increment current_step after successful completion of a non-paused step
			self.current_step += 1

			self.save()

			# Ensure mandatory 'conversation' field is set before saving
			if not self.conversation:
				frappe.throw("Cannot save Chain of Action: Conversation link is missing.", frappe.ValidationError)

			# Return completed status
			return {"status": "completed", "step": self.current_step - 1} # Return the step number that just completed


		# If we reach here, it means the current_action is in an unexpected state (e.g., Executing without pause_for_user_consideration)
		# This should ideally not happen with the current logic, but as a fallback:
		frappe.log_error(f"Unexpected state for step {self.current_step}: Status {current_action.status}, Pause: {current_action.pause_for_user_consideration}", "Unexpected Chain of Action State") # type: ignore
		return {"status": "error", "step": self.current_step, "message": "Unexpected state encountered."}

	def _execute_single_step(self, action, message_to_use, allow_execute_generated_chain, use_previous_chain=False, file_relative_url=None, addition_input=None):
		# Helper method to execute a single action step

		# Build previous_context from completed steps
		previous_context = ""
		for act in self.actions:
			if True: # type: ignore
				# Attempt to parse execution_result to handle potential nested JSON with escaped Unicode
				try:
					parsed_result = json.loads(act.execution_result)
					# Re-serialize with ensure_ascii=False to get correct Unicode in the nested structure
					formatted_result = json.dumps(parsed_result, indent=2, ensure_ascii=False)
				except (json.JSONDecodeError, TypeError):
					# If it's not valid JSON or None, use the raw string representation
					formatted_result = str(act.execution_result) if act.execution_result is not None else ""

				context_entry = {
					"step": act.step_number,
					"type": act.action_type,
					"name": act.action_code,
					"result": decode_escaped_string_with_regex(act.execution_result) if act.execution_result else None # Use the formatted result
				}
				if act.action_type == "agent" and act.answer:
					context_entry["answer"] = act.answer
				# Ensure the outer JSON also handles Unicode correctly
				# Format the context entry as plain text
				previous_context += f"Step {act.step_number} ({act.action_type} {act.action_code}):\n"
				for key, value in context_entry.items():
					# Handle potential multi-line results by indenting subsequent lines
					formatted_value = str(value).replace('\n', '\n    ')
					previous_context += f"  {key}: {formatted_value}\n"

		for act in self.messages:
			if True: # type: ignore
				# Attempt to parse execution_result to handle potential nested JSON with escaped Unicode
				try:
					parsed_result = json.loads(act.result)
					# Re-serialize with ensure_ascii=False to get correct Unicode in the nested structure
					formatted_result = json.dumps(parsed_result, indent=2, ensure_ascii=False)

				except (json.JSONDecodeError, TypeError):
					# If it's not valid JSON or None, use the raw string representation
					formatted_result = str(act.result) if act.result is not None else ""

				context_entry = {
					"sender": act.sender,
					"message": act.message,
					"result": decode_escaped_string_with_regex(act.result) if act.result else None # Use the formatted result
				}
				previous_context += f"{act.sender} ({act.message}):\n"
				for key, value in context_entry.items():
					# Handle potential multi-line results by indenting subsequent lines
					formatted_value = str(value).replace('\n', '\n    ')
					previous_context += f"  {key}: {formatted_value}\n"
		if not previous_context:
			previous_context = "No previous steps completed."

		# Determine input_for_api
		input_for_api = message_to_use
		if action.addition_input: 
			addition_input = action.addition_input
		if addition_input:
			input_for_api = f"{input_for_api}\n{addition_input}"

		# Determine file_relative_url to pass to API
		file_relative_url_to_pass = file_relative_url

		# Invoke agent/tool
		try:
			api_response = None
			if action.action_type == "tool":
				parameters = json.loads(action.parameters) if action.parameters else {}
				api_response = invoke_tool_endpoint(
					tool_name=action.action_code,
					arguments=parameters,
					session_id=self.conversation
				)
				if api_response and api_response.get("error"):
					action.status = "Failed"
					action.execution_result = json.dumps({"error": api_response["error"]}, indent=2)
					self.save()
					frappe.throw(f"Tool execution failed for step {action.step_number}: {api_response['error']}")
				else:
					action.execution_result = json.dumps(api_response.get("result"), indent=2)

			elif action.action_type == "agent":

				chain_of_action = json.loads(action.execution_result).get("chain_of_action") if action.execution_result else None
				
				api_response = invoke_agent_endpoint(
					agent_name=action.action_code,
					user_input=input_for_api,
					session_id=self.conversation,
					previous_context=previous_context,
					file_relative_url=file_relative_url_to_pass,
					allow_execute_generated_chain=allow_execute_generated_chain,
					chain_of_action_input = chain_of_action if use_previous_chain else None
				)
				if api_response and api_response.get("error"):
					action.status = "Failed"
					action.execution_result = json.dumps({"error": api_response["error"]}, indent=2)
					self.save()
					frappe.throw(f"Agent execution failed for step {action.step_number}: {api_response['error']}")
				else:
					action.answer = api_response.get("answer", "")
					action.execution_result = json.dumps(api_response, indent=2) # Store full response
					
					#Append AI message to the messages child table
					self.append("messages", {
						"doctype": "Message",
						"sender": action.action_code,
						"message": action.answer,
						"timestamp": frappe.utils.get_datetime(), # type: ignore
						"is_user": False,
						"result": json.dumps(api_response, indent=2) 
					})

					self.save()

			else:
				action.status = "Failed"
				action.execution_result = json.dumps({"error": f"Unknown action type: {action.action_type}"}, indent=2)
				self.save()
				frappe.throw(f"Unknown action type: {action.action_type}")

			# Note: Status is set by the calling logic (Pending -> Executing -> Completed/Failed)
			# Save is also handled by the calling logic

		except Exception as e:
			action.status = "Failed"
			action.execution_result = json.dumps({"error": str(e)}, indent=2)
			self.save()
			frappe.throw(f"Error executing step {action.step_number}: {e}")

@frappe.whitelist()
def execute_step(doc_name, user_message=None, allow_execute=None, rollback=None, file_relative_url=None, addition_input=None):
	"""
	Fetches a Chain of Action document by name and executes its execute_step method.
	"""
	try:
		doc = frappe.get_doc("Chain of Action", doc_name)
		res = doc.execute_step(user_message=user_message, allow_execute=allow_execute, rollback=rollback, file_relative_url=file_relative_url, addition_input=addition_input)
		doc.save()
		frappe.db.commit()
		return res
	except frappe.DoesNotExistError:
		frappe.throw(f"Chain of Action document '{doc_name}' not found.", frappe.DoesNotExistError)
	except Exception as e:
		frappe.throw(f"Error executing step for Chain of Action '{doc_name}': {e}")