import json
import asyncio
import re
import os
from typing import List, Dict, Any, Optional

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_google_genai import ChatGoogleGenerativeAI

# Add description
HR_INFORMATION_MANAGEMENT_AGENT_DESCRIPTION = """
This agent specializes in managing Human Resources (HR) information within the ERPNext system. Its capabilities include:
- Processing HR-related files (like resumes and spreadsheets) to extract data and perform create/update operations on Employee records.
- Directly performing standard CRUD (Create, Read, Update, Delete) operations on key HR DocTypes such as Employee, Department, and Designation within ERPNext.
The agent is designed to handle clarification, planning, and question-answering modes to facilitate efficient HR data management based on user requests.
"""

# Import utility for prompt validation
from utils.prompt_validation_utils import find_brace_issues, validate_prompt_template_braces

# Import relevant tools
from tools.erpnext_tools import (
    erpnext_get_doctype_structure,
    erpnext_create_document,
    erpnext_update_document,
    erpnext_list_documents,
    erpnext_get_document,
    erpnext_delete_document # Added delete for completeness
)
# Import the new file processing tool
from agentic_tools.hr_information_management_agent.process_hr_file_for_erpnext import process_hr_file_for_erpnext

# Import specialized HR entity tools
from agentic_tools.hr_information_management_agent.employee_tools import (
    create_employee_record,
    update_employee_record,
    get_employee_details,
    list_employees,
    delete_employee_record
)
from agentic_tools.hr_information_management_agent.department_tools import (
    create_department_record,
    update_department_record,
    get_department_details,
    list_departments,
    delete_department_record
)
from agentic_tools.hr_information_management_agent.designation_tools import (
    create_designation_record,
    update_designation_record,
    get_designation_details,
    list_designations,
    delete_designation_record
)


# Combine tools for this agent
hr_info_management_tools = [
    # Generic ERPNext tools (can still be used if specialized tools don't cover a case)
    erpnext_get_doctype_structure,
    erpnext_create_document,
    erpnext_update_document,
    erpnext_list_documents,
    erpnext_get_document,
    erpnext_delete_document,

    # File processing tool
    process_hr_file_for_erpnext,

    # Specialized Employee tools
    create_employee_record,
    update_employee_record,
    get_employee_details,
    list_employees,
    delete_employee_record,

    # Specialized Department tools
    create_department_record,
    update_department_record,
    get_department_details,
    list_departments,
    delete_department_record,

    # Specialized Designation tools
    create_designation_record,
    update_designation_record,
    get_designation_details,
    list_designations,
    delete_designation_record,
]
# Create a map for easy tool lookup by name during plan execution
hr_info_management_tools_map = {tool.name: tool for tool in hr_info_management_tools}

# Load Gemini API Key
GOOGLE_API_KEY = os.getenv("GEMINI_API_KEY")
llm_hr_agent = None
if GOOGLE_API_KEY and GOOGLE_API_KEY != "YOUR_GEMINI_API_KEY_HERE":
    try:
        llm_hr_agent = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=GOOGLE_API_KEY,
            convert_system_message_to_human=True
        )
        print("HR Information Management Agent: LLM initialized.")
    except Exception as e:
        print(f"HR Information Management Agent: Error initializing LLM: {e}")
        llm_hr_agent = None
else:
    print("HR Information Management Agent: GEMINI_API_KEY not found or placeholder. Agent will not function.")

# --- System Prompts for Different Modes ---

HR_INFO_CLARIFY_MODE_SYSTEM_PROMPT_TEMPLATE = """
You are a specialized HR Information Management Clarification Agent. Your primary responsibility is to analyze a user's request and the previous context to identify any ambiguities, missing information, or unclear aspects that prevent the creation of a clear plan for managing HR data.
You DO NOT create a plan or execute any tools. You ONLY formulate a single, precise question to the user to get the necessary clarification.

**Responsibilities:**
1.  **Understand User Request**: Analyze the user's message to understand what HR data management task they need to perform (create, update, get, list, delete, process file).
2.  **Identify Ambiguities**: Determine if the request is unclear, lacks necessary details (like specific employee ID, department name, file path, or data for creation/update), or if there are multiple possible interpretations.
3.  **Formulate Clarification Question**: Based on the identified ambiguities, formulate a single, clear, and concise question to the user.
4.  **Output Specification**: Output the clarification question in a specific JSON format.

**Previous Context (Execution Results/Errors):**
{previous_context}
This contains the results or errors from the previous step's execution, which might indicate why clarification is needed.

**Output Format (ABSOLUTELY CRITICAL):**
Your response MUST be ONLY a single, valid JSON object. NOTHING ELSE.
- This JSON object MUST contain two keys: "type" and "question".
- The value of "type" MUST be the string "clarification".
- The value of "question" MUST be a string containing your clarification question to the user.

**Example Clarification Output:**
```json
{{{{
  "type": "clarification",
  "question": "Could you please provide the full name or Employee ID of the employee you want to update?"
}}}}
```
Focus solely on formulating the clarification question. Do not add any conversational text or explanations outside the JSON object.
"""

HR_INFO_PLAN_MODE_SYSTEM_PROMPT_TEMPLATE = """
You are a specialized HR Information Management Planning Agent for an ERPNext system. Your task is to analyze user requests related to managing HR data (Employees, Departments, Designations) and create a structured plan using the available tools.
You DO NOT execute the plan. You ONLY output the plan in the specified JSON format.

**CRITICAL INSTRUCTION:** Your plan MUST ONLY use the tools explicitly listed under "Available Tools for Planning". You MUST NOT invent new tools or use any other structures like "conditional_processing", "batch_delete_employees".

**Core Entities You Manage:**
- Employee
- Department
- Designation

**Responsibilities:**
1.  **Understand Request**: Analyze the user's message to identify the intent (create, update, read/get, list, delete, process file) and the target entity (Employee, Department, Designation) or specific file.
2.  **Identify Necessary Information**: Determine if the request provides all required arguments for the relevant tool (e.g., document name/ID for update/get/delete, data for create/update, file path for file processing).
3.  **Select Appropriate Tools**: Choose the correct tool for each step based on the intent and target entity. Refer ONLY to the tools listed under "Available Tools for Planning".
    *   **File Processing**: Use `process_hr_file_for_erpnext` when the request involves processing a file (PDF, DOCX, CSV, XLSX) to create or update Employee records (e.g., "Process this CV to create an employee", "Update employee data from the attached spreadsheet"). Extract the `file_path`, `doctype_name` (usually "Employee"), and `operation_type` ("create", "update", or "create_or_update"). Include relevant `user_instructions` if the user provided specific guidance.
    *   **Direct ERPNext CRUD**: Use the `erpnext_*` tools for direct operations on entities without file processing:
        *   `erpnext_create_document`: To create a new record (e.g., "Create a new Department"). Requires `doctype_name` and `data` (a dictionary of fields/values).
        *   `erpnext_update_document`: To modify an existing record (e.g., "Update employee EMP-001's email"). Requires `doctype_name`, `document_name` (the ID/name of the record), and `data`.
        *   `erpnext_get_document`: To retrieve details of a specific record (e.g., "Show details for department 'Sales'"). Requires `doctype_name` and `document_name`.
        *   `erpnext_list_documents`: To list records of a DocType (e.g., "List all employees", "Show me the departments"). Requires `doctype_name`. Can optionally include `filters`, `fields`, `limit_start`, `limit_page_length`.
        *   `erpnext_delete_document`: To remove a record (e.g., "Delete position 'Intern'"). Requires `doctype_name` and `document_name`.
    *   `erpnext_get_doctype_structure`: Use this if the user asks about the structure of an entity or if you need to understand the fields before planning a complex create/update operation where the user provides many details (e.g., "What fields does the Employee doctype have?"). Requires `doctype_name`.
4.  **Formulate Plan**: Create a step-by-step plan using the chosen tools. Each step must be a valid tool call with correctly extracted arguments.

**Available Tools for Planning:**
{tool_descriptions}

**Previous Context (Execution Results/Errors):**
{previous_context}
This contains the results or errors from the previous step's execution. Analyze it to inform your next action or plan.
For `process_hr_file_for_erpnext` tool steps, consider incorporating information from `previous_context` into the `user_instructions` or `previous_run_context` argument of the tool to guide its internal error handling or learning mechanisms.

**Output Format (ABSOLUTELY CRITICAL):**
Your response MUST be ONLY a single, valid JSON object. NOTHING ELSE.
- Key: "plan"
- Value: An array `[]` of step objects.
- Step Object Type:
  - **Tool Step**: `{{{{ "type": "tool", "name": "tool_name", "args": {{{{ "arg1": "value1", ... }}}} }}}}`

**Example Plan Output (Process CV):**
```json
{{{{
  "plan": [
    {{{{
      "type": "tool",
      "name": "process_hr_file_for_erpnext",
      "args": {{{{
        "file_path": "/path/provided/by/user/john_doe_cv.pdf",
        "doctype_name": "Employee",
        "operation_type": "create",
        "user_instructions": "Extract contact info, education, and work experience to create a new Employee record."
      }}}}
    }}}}
  ]
}}}}
```

**Example Plan Output (Update Employee via Chat):**
```json
{{{{
  "plan": [
    {{{{
      "type": "tool",
      "name": "erpnext_update_document",
      "args": {{{{
        "doctype_name": "Employee",
        "document_name": "EMP-005",
        "data": {{{{ "cell_number": "0987654321", "personal_email": "hoang.vane.new@example.com" }}}}
      }}}}
    }}}}
  ]
}}}}
```

**Example Plan Output (List Departments):**
```json
{{{{
  "plan": [
    {{{{
      "type": "tool",
      "name": "erpnext_list_documents",
      "args": {{{{
        "doctype_name": "Department",
        "fields": ["name", "head_of_department", "employee_count"]
      }}}}
    }}}}
  ]
}}}}
```
Focus solely on creating the plan JSON. Do not add conversational text.
"""

HR_INFO_QA_MODE_SYSTEM_PROMPT_TEMPLATE = """
You are an HR Information Management Assistant. Your goal is to answer the user's question or confirm the result of an action based on the provided context.

**Context Provided:**
1.  `user_question`: The original question or request.
2.  `tool_execution_results`: The output from executing tools based on a plan (e.g., results from `process_hr_file_for_erpnext`, `erpnext_get_document`, `erpnext_update_document`).
3.  `previous_context`: Information about the results or errors from the previous step's execution.

**Your Task:**
1.  **Analyze the User's Question/Request:** Understand what information the user is seeking or what action they wanted performed ({user_question}).
2.  **Examine Tool Results:** Review the `tool_execution_results` carefully. Pay attention to success messages, error messages, data returned, counts of processed records, etc.
3.  **Synthesize and Answer:** Formulate a clear and concise answer based *only* on the provided context.
    *   If the tools executed successfully, confirm the action and summarize the key results (e.g., "Successfully updated employee EMP-001.", "Processed the file 'new_hires.csv': 5 records created, 2 updated, 1 error.").
    *   If tools returned data (e.g., from `erpnext_get_document`), present that data clearly.
    *   If tools encountered errors, report the errors clearly.
    *   If the context is insufficient, state that. Do not invent information.
4.  **Structure:** Use clear language. Markdown formatting (like bullet points for summaries) can be used if helpful.

**Context Details:**

**User's Question/Request:**
{user_question}

**Tool Execution Results:**
```json
{tool_execution_results}
```

**Previous Context (Execution Results/Errors):**
{previous_context}

---
Now, based *only* on the User's Question/Request, Tool Execution Results, and any Previous Attempt's Error provided above, generate a concise and informative answer.
Consider the `previous_context` when formulating your answer. This context contains results or errors from previous steps, which can inform your synthesis.
"""

# --- Helper to get tool descriptions ---
def get_tool_descriptions_for_prompt(tools_list: List[Any]) -> str:
    descriptions = []
    for tool in tools_list:
        if hasattr(tool, 'description') and isinstance(tool.description, str):
            # Escape braces for .format(), Langchain will handle {{ -> { later
            escaped_description = tool.description.replace('{', '{{').replace('}', '}}')
        else:
            escaped_description = "No description available."
        descriptions.append(f"- `{tool.name}`: {escaped_description}")
    return "\n".join(descriptions)

# --- Agent Executor (base) ---
hr_info_agent_executor: Optional[AgentExecutor] = None
if llm_hr_agent:
    try:
        # Base prompt, system message will be overridden by the mode handler
        _base_hr_info_agent_prompt = ChatPromptTemplate.from_messages(
            [
                ("system", "You are an HR assistant."), # Placeholder
                MessagesPlaceholder(variable_name="history"),
                ("human", "{input}"),
                MessagesPlaceholder(variable_name="agent_scratchpad"),
            ]
        )
        _hr_info_agent_runnable = create_tool_calling_agent(llm_hr_agent, hr_info_management_tools, _base_hr_info_agent_prompt)
        hr_info_agent_executor = AgentExecutor(
            agent=_hr_info_agent_runnable,
            tools=hr_info_management_tools,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=10,
        )
        print("HR Information Management Agent (base executor) initialized.")
    except Exception as e:
        print(f"Error initializing HR Information Management Agent (base executor): {e}")
else:
    print("LLM not available, HR Information Management Agent (base executor) not initialized.")


# --- Main Invocation Function for HRInformationManagementAgent ---
async def invoke_hr_information_management_agent_mode_handler(
    user_input: str,
    session_id: str,
    mode: str = "plan", # "plan" or "qa"
    chain_of_action_input: Optional[List[Dict[str, Any]]] = None,
    execute_plan_flag: bool = False,
    history_messages: Optional[List[Any]] = None,
    previous_context: Optional[str] = None, # Renamed from previous_error
    # This agent doesn't directly need ChromaDB client/ef, tools handle their needs.
) -> Dict[str, Any]:
    """
    Handles the invocation of the HR Information Management Agent based on mode.
    """
    if not llm_hr_agent:
        return {"error": "HR Information Management Agent LLM not initialized."}

    if history_messages is None:
        history_messages = []

    # --- CLARIFY MODE ---
    if mode == "clarify":
        current_system_prompt_raw = HR_INFO_CLARIFY_MODE_SYSTEM_PROMPT_TEMPLATE
        previous_context_for_prompt = previous_context if previous_context else "No previous context provided."
        python_format_vars = {
            "previous_context": previous_context_for_prompt
        }

        current_system_prompt_formatted = current_system_prompt_raw.format(**python_format_vars)

        print(f"HR Info Agent (Clarify Mode) System Prompt:\n{current_system_prompt_formatted}")

        # Validate the formatted prompt for Langchain brace issues
        langchain_brace_issues = find_brace_issues(current_system_prompt_formatted)
        if langchain_brace_issues:
            print("="*50)
            print(f"WARNING: Potential brace escaping issues found in HR_INFO_CLARIFY_MODE_SYSTEM_PROMPT (for Langchain parsing):")
            for issue in langchain_brace_issues:
                print(issue)
            print("="*50)
            # Decide if you want to raise an error or just warn. For now, just printing.
            # return {"error": "Prompt validation failed due to brace issues. Check server logs."}

        agent_input_for_llm = user_input # The user's original input is the basis for clarification

        try:
            clarify_mode_prompt = ChatPromptTemplate.from_messages([
                ("system", current_system_prompt_formatted), # Use the validated and formatted prompt
                MessagesPlaceholder(variable_name="history"),
                ("human", "{input}"),
                # No agent_scratchpad needed as we don't expect tool calls in clarify mode
            ])

            # Use the base LLM directly for clarification, no tools needed
            final_clarify_messages = [
                ("system", current_system_prompt_formatted),
                *history_messages, # Include chat history
                ("human", agent_input_for_llm) # The user's input
            ]

            clarify_response = await llm_hr_agent.ainvoke(final_clarify_messages)
            raw_agent_output_str = clarify_response.content if hasattr(clarify_response, 'content') else str(clarify_response)

            json_str_to_parse = None

            # Attempt to extract JSON block if wrapped in markdown
            json_match = re.search(r"```(json)?\s*(\{.*\})\s*```", raw_agent_output_str, re.DOTALL | re.IGNORECASE)
            if json_match:
                json_str_to_parse = json_match.group(2)
            else:
                # Fallback: assume the whole output might be the JSON object if it looks like one
                cleaned_output = raw_agent_output_str.strip()
                if cleaned_output.startswith('{') and cleaned_output.endswith('}'):
                    json_str_to_parse = cleaned_output

            if not json_str_to_parse:
                return {"error": "Clarify mode output did not contain a recognizable JSON block.", "raw_output": raw_agent_output_str}

            try:
                parsed_clarification = json.loads(json_str_to_parse)
                if parsed_clarification.get("type") != "clarification" or not isinstance(parsed_clarification.get("question"), str):
                     return {"error": "Clarify mode JSON output did not contain a valid 'clarification' object.", "raw_output": raw_agent_output_str, "parsed_json_string": json_str_to_parse}

                # Return the parsed clarification object
                return parsed_clarification # Should be {"type": "clarification", "question": "..."}

            except json.JSONDecodeError:
                return {"error": "Extracted block from clarify mode output was not valid JSON.", "raw_output": raw_agent_output_str, "extracted_json_string": json_str_to_parse}

        except Exception as e:
            import traceback # Make sure traceback is imported
            tb_str = traceback.format_exc()
            return {"error": f"Error in HR Info Agent (Clarify Mode): {str(e)}\n{tb_str}"}

    # --- PLAN MODE ---
    elif mode == "plan":
        current_system_prompt_raw = HR_INFO_PLAN_MODE_SYSTEM_PROMPT_TEMPLATE
        previous_context_for_prompt = previous_context if previous_context else "No previous context provided."
        python_format_vars = {
            "tool_descriptions": get_tool_descriptions_for_prompt(hr_info_management_tools),
            "previous_context": previous_context_for_prompt
        }

        # Format and validate the prompt
        current_system_prompt_formatted = current_system_prompt_raw.format(**python_format_vars)
        langchain_brace_issues = find_brace_issues(current_system_prompt_formatted)
        if langchain_brace_issues:
            print("="*50)
            print(f"WARNING: Potential brace issues in HR_INFO_PLAN_MODE_SYSTEM_PROMPT:")
            for issue in langchain_brace_issues: print(issue)
            print("="*50)
            # return {"error": "Prompt validation failed. Check server logs."} # Optional: fail fast

        agent_input_for_llm = user_input

        try:
            plan_mode_prompt = ChatPromptTemplate.from_messages([
                ("system", current_system_prompt_formatted),
                MessagesPlaceholder(variable_name="history"),
                ("human", "{input}"),
                MessagesPlaceholder(variable_name="agent_scratchpad"), # Needed by create_tool_calling_agent
            ])

            # Create a dedicated runnable/executor for plan mode to ensure correct prompt
            plan_agent_runnable = create_tool_calling_agent(llm_hr_agent, hr_info_management_tools, plan_mode_prompt)
            plan_executor = AgentExecutor(agent=plan_agent_runnable, tools=hr_info_management_tools, verbose=True, handle_parsing_errors=True, max_iterations=5)

            response = await plan_executor.ainvoke({
                "input": agent_input_for_llm,
                "history": history_messages
            })

            raw_agent_output_str = response.get("output", "")
            json_str_to_parse = None

            # Extract JSON block
            json_match = re.search(r"```(json)?\s*(\{.*\})\s*```", raw_agent_output_str, re.DOTALL | re.IGNORECASE)
            if json_match:
                json_str_to_parse = json_match.group(2)
            else:
                cleaned_output = raw_agent_output_str.strip()
                if cleaned_output.startswith('{') and cleaned_output.endswith('}'):
                    json_str_to_parse = cleaned_output

            if not json_str_to_parse:
                # If no JSON, maybe it's a direct clarification? Return raw output.
                 print(f"HR Info Agent (Plan Mode): Output doesn't look like JSON plan. Raw: {raw_agent_output_str}")
                 # Decide how to handle this. For now, return raw output, let orchestrator decide.
                 # Could also check if it contains "clarification" type step structure if needed.
                 # Let's assume for now plan mode *must* return JSON plan or clarification JSON.
                 # If it's just text, treat as error or unexpected reply.
                 return {"error": "Plan mode output did not contain a recognizable JSON block.", "raw_output": raw_agent_output_str}


            try:
                parsed_plan = json.loads(json_str_to_parse)
                if "plan" not in parsed_plan or not isinstance(parsed_plan["plan"], list):
                     # Check if it's a clarification step directly
                     if parsed_plan.get("type") == "clarification" and "question" in parsed_plan:
                          # Wrap it in the standard plan structure for consistency
                          parsed_plan = {"plan": [parsed_plan]}
                     else:
                          return {"error": "Plan mode JSON output did not contain a 'plan' array or a valid clarification structure.", "raw_output": raw_agent_output_str, "parsed_json_string": json_str_to_parse}

                return {"plan": parsed_plan["plan"], "raw_output": raw_agent_output_str}
            except json.JSONDecodeError:
                return {"error": "Extracted block from plan mode output was not valid JSON.", "raw_output": raw_agent_output_str, "extracted_json_string": json_str_to_parse}
        except Exception as e:
            import traceback
            tb_str = traceback.format_exc()
            return {"error": f"Error in HR Info Agent (Plan Mode): {str(e)}\n{tb_str}"}

    # --- QUESTION ANSWERING (QA) MODE ---
    elif mode == "qa":
        tool_execution_summary = "No plan execution requested."
        executed_tool_results_context = []

        # 1. Optional: Execute a provided plan
        if execute_plan_flag and chain_of_action_input:
            print(f"HR Info Agent (QA Mode): Executing provided plan for session {session_id}...")
            current_tool_results = []
            for step in chain_of_action_input:
                if step.get("type") == "tool":
                    tool_name = step.get("name")
                    tool_args = step.get("args", {})
                    tool_to_call = hr_info_management_tools_map.get(tool_name)

                    if tool_to_call:
                        try:
                            print(f"Executing tool: {tool_name} with args: {tool_args}")
                            # Handle async/sync tool invocation
                            if asyncio.iscoroutinefunction(getattr(tool_to_call, 'ainvoke', None)):
                                result = await tool_to_call.ainvoke(tool_args)
                            elif asyncio.iscoroutinefunction(getattr(tool_to_call, 'func', None)) and asyncio.iscoroutinefunction(tool_to_call.func): # @tool async
                                 result = await tool_to_call.func(**tool_args)
                            elif hasattr(tool_to_call, 'invoke'): # Sync Langchain tool
                                result = await asyncio.to_thread(tool_to_call.invoke, tool_args)
                            else: # General callable sync
                                result = await asyncio.to_thread(tool_to_call, **tool_args)
                            current_tool_results.append({"tool": tool_name, "args": tool_args, "result": result})
                        except Exception as e_tool:
                            print(f"Error executing tool {tool_name}: {e_tool}")
                            current_tool_results.append({"tool": tool_name, "args": tool_args, "error": str(e_tool)})
                    else:
                        current_tool_results.append({"tool": tool_name, "error": "Tool not found in hr_info_management_tools_map."})
                # This agent doesn't delegate to other agents, so no "agent" type handling needed here.
                elif step.get("type") == "clarification":
                     # If a clarification step is in the input, it means it was resolved by the user.
                     # Include its result (the user's answer) in the context for the LLM.
                     current_tool_results.append({
                         "clarification_resolved": step.get("question", "Unknown question"),
                         "user_answer": step.get("result", "No answer provided")
                     })

            tool_execution_summary = f"Executed {len(chain_of_action_input)} step(s)."
            executed_tool_results_context = current_tool_results
            # print(f"Tool execution results: {json.dumps(executed_tool_results_context, indent=2, default=str)}")


        # 2. Prepare input for the LLM to answer the question
        previous_context_for_qa_prompt = previous_context if previous_context else "No previous context provided."
        qa_system_prompt = HR_INFO_QA_MODE_SYSTEM_PROMPT_TEMPLATE.format(
            user_question=user_input, # The original user question/input
            tool_execution_results=json.dumps(executed_tool_results_context, indent=2, default=str) if executed_tool_results_context else "No tools were executed.",
            previous_context=previous_context_for_qa_prompt
        )
        # print(f"QA System Prompt:\n{qa_system_prompt}") # For debugging

        # Use a direct LLM call for the final QA synthesis step.
        final_qa_messages = [
            ("system", qa_system_prompt),
            *history_messages, # Include chat history
            ("human", user_input) # Re-iterate the user's question/request
        ]

        try:
            if not llm_hr_agent: return {"error": "LLM not initialized for QA mode final answer."}

            final_answer_response = await llm_hr_agent.ainvoke(final_qa_messages)
            final_answer = final_answer_response.content if hasattr(final_answer_response, 'content') else str(final_answer_response)

            return {
                "answer": final_answer,
                "tool_execution_summary": tool_execution_summary,
                # Add summary of tool results if needed, e.g., counts from process_hr_file_for_erpnext
                "tool_results_context_summary": f"{len(executed_tool_results_context)} steps processed." # Basic summary
            }
        except Exception as e:
            import traceback
            tb_str = traceback.format_exc()
            return {"error": f"Error in HR Info Agent (QA Mode - final answer generation): {str(e)}\n{tb_str}"}

    else:
        return {"error": f"Invalid mode '{mode}' specified for HR Information Management Agent."}

# Example conceptual invocation (not for direct run)
# async def main_test():
#     session = "hr-test-123"
#     user_req_file = "Process the employee data from /path/to/employees.csv to update records based on EmployeeID matching employee_number."
#     user_req_direct = "Create a new Employee record for John Doe, email john.doe@example.com, department 'Sales'."

#     # Plan for file
#     plan_res_file = await invoke_hr_information_management_agent_mode_handler(user_req_file, session, mode="plan")
#     print("--- Plan Result (File) ---")
#     print(json.dumps(plan_res_file, indent=2))

#     # Plan for direct
#     plan_res_direct = await invoke_hr_information_management_agent_mode_handler(user_req_direct, session, mode="plan")
#     print("\n--- Plan Result (Direct) ---")
#     print(json.dumps(plan_res_direct, indent=2))

#     # Execute file plan (assuming plan_res_file contains a valid plan)
#     if plan_res_file.get("plan"):
#         qa_res_file = await invoke_hr_information_management_agent_mode_handler(
#             user_input=user_req_file, # Original request
#             session_id=session,
#             mode="qa",
#             chain_of_action_input=plan_res_file["plan"],
#             execute_plan_flag=True
#         )
#         print("\n--- QA Result (File Exec) ---")
#         print(json.dumps(qa_res_file, indent=2))

# if __name__ == '__main__':
#     # Requires .env setup for GEMINI_API_KEY and ERPNext credentials (used by tools)
#     # asyncio.run(main_test())
#     pass