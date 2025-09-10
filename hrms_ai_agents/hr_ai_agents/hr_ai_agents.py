# -*- coding: utf-8 -*-
from __future__ import unicode_literals
# import frappe

# Module definition for HR AI Agents
# This file helps Frappe recognize the module and its associated DocTypes.

# You can define module properties here if needed, e.g.:
# module_name = "HR AI Agents"
# module_icon = "octicon octicon-hubot"
# module_color = "grey"
# app_icon = "octicon octicon-hubot"
# app_color = "grey"
# app_description = "AI-powered agents for HRMS tasks."

# It's also a place where you might list doctypes for the module if not using desktop.py
# For example, if you had a function to get items for a desktop icon:
# def get_data():
# 	return [
# 		{
# 			"label": _("AI Conversations"),
# 			"icon": "octicon octicon-comment-discussion",
# 			"items": [
# 				{
# 					"type": "doctype",
# 					"name": "Conversation",
# 					"label": _("Conversations"),
# 					"description": _("Manage AI conversations."),
# 				},
# 				# Add other doctypes here if they should appear under this section
# 			]
# 		}
# 	]

# For now, the existence of this file and the doctype folder structure,
# along with modules.txt, should help Frappe recognize the module.
# The primary way Frappe discovers DocTypes is by their folder structure
# (app_name/module_name/doctype/doctype_name/doctype_name.json)
# and the 'module' property within the doctype_name.json file.

# Ensure the .json files for Conversation, Chain of Action, and Action
# have "module": "HR AI Agents" set correctly.