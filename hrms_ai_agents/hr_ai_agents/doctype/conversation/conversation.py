# -*- coding: utf-8 -*-
# Copyright (c) 2025, Hoa An Duong and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe.model.document import Document
import uuid
from frappe.utils import now_datetime
from typing import Optional

# Import the API function
from hrms_ai_agents.hr_ai_agents.doctype.chain_of_action.api import get_routing_agent_template

class Conversation(Document):
	def autoname(self):
		# Use session_id if provided, otherwise generate a UUID
		if not self.session_id:
			self.session_id = str(uuid.uuid4())
		self.name = self.session_id

	# Optional: Add methods for adding messages, etc.
	def add_message(self, sender, message_text):
		self.append("messages", {
			"sender": sender,
			"message": message_text,
			# timestamp will be set automatically
		})

		# Decide if saving immediately is always desired, might be better to save explicitly after adding multiple messages
		# self.save()

	def send_routing_message(self, user_input: str, file_relative_url: Optional[str] = None):
		# Create a new Message document
		user_message_doc = frappe.new_doc("Message")
		user_message_doc.sender = frappe.session.user # Or a more specific sender name
		user_message_doc.message = user_input
		user_message_doc.timestamp = now_datetime()
		user_message_doc.is_user = 1

		# Append the new message to the conversation's messages table
		self.append("messages", user_message_doc)
		self.save()

		# Call the routing agent API
		response = get_routing_agent_template(user_input=user_input, file_relative_url=file_relative_url)
		answer = response.get("answer")
		selected_template = response.get("selected_template")
		conversation_title = response.get("title") # Extract the new title field

		print(selected_template)
		print(conversation_title)

		if answer:
			# Set the conversation title if available and not already set
			if conversation_title:
				self.title = conversation_title

			# Create a new Chain of Action document
			chain_of_action_doc = frappe.new_doc("Chain of Action")
			chain_of_action_doc.conversation = self.name
			chain_of_action_doc.status = "Pending" # Or another initial status
			if selected_template:
				chain_of_action_doc.template = selected_template
				chain_of_action_doc.description = f"Chain of Action based on template: {selected_template}"
			else:
				chain_of_action_doc.description = "Chain of Action without a specific template"

			# if user_input: chain_of_action.current_message = user_input
			# if file_relative_url: chain_of_action.current_file_relative_url = file_relative_url

			chain_of_action_doc.insert() # Save the Chain of Action document

			# Create a new Message document
			message_doc = frappe.new_doc("Message")
			message_doc.sender = "Routing Agent" # Or a more specific sender name
			message_doc.message = answer
			message_doc.timestamp = now_datetime()
			message_doc.is_user = 0
			message_doc.chain_of_action = chain_of_action_doc.name # Link to the Chain of Action
			# message_doc.insert() # Messages are typically appended to the conversation and saved with it

			# Append the new message to the conversation's messages table
			self.append("messages", message_doc)

			# Save the conversation to persist the new message and chain of action link
			self.save()
			frappe.db.commit() # Commit the changes to the database

			doc = frappe.get_doc("Chain of Action", chain_of_action_doc.name)
			res = doc.execute_step(user_message=user_message, file_relative_url=file_relative_url)
			doc.save()
			frappe.db.commit()

			return {
				"message_name": message_doc.name,
				"chain_of_action_name": chain_of_action_doc.name,
				"answer": answer,
				"selected_template": selected_template,
				"title": conversation_title # Include the title in the response
			}
		return {}

@frappe.whitelist()
def send_routing_message_endpoint(doc_name: str, user_input: str, file_relative_url: Optional[str] = None):
	"""
	Endpoint to send a message to the routing agent and create a Chain of Action.
	"""
	try:
		conversation_doc = frappe.get_doc("Conversation", doc_name)
		result = conversation_doc.send_routing_message(user_input=user_input, file_relative_url=file_relative_url)
		conversation_doc.save()
		frappe.db.commit()
		return result
	except Exception as e:
		frappe.log_error(frappe.get_traceback(), "Send Routing Message Endpoint Error")
		return {"error": str(e)}