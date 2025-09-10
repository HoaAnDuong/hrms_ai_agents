import json
import asyncio
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import SystemMessage, HumanMessage
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_google_genai import ChatGoogleGenerativeAI
import os
from typing import List, Dict, Any, Optional, Coroutine
import re
import traceback
import chromadb
from chromadb.utils import embedding_functions

# Add description
PERFORMANCE_REVIEW_AGENT_DESCRIPTION = """
This agent specializes in managing employee performance within the ERPNext system. Its capabilities include:
- Assisting HR Managers and employees in setting, tracking, and updating progress on work goals (Goals) and Key Result Areas (KRAs).
- Managing the process of collecting 360-degree performance feedback through the Employee Performance Feedback DocType.
- Facilitating the creation and management of formal performance appraisals (Appraisals), including calculating scores based on goal progress and feedback.
The agent is designed to handle clarification, planning, and question-answering modes to facilitate efficient performance management based on user requests.
"""

# Import generic ERPNext tools
from tools.erpnext_tools import (
    erpnext_tools_list,
    erpnext_get_doctype_structure,
    erpnext_create_document,
    erpnext_update_document,
    erpnext_list_documents,
    erpnext_get_document,
    erpnext_delete_document
)

# Import specialized Performance Review tools (will be created in subsequent steps)
from agentic_tools.performance_review_agent.appraisal_tools import (
    create_appraisal_records,
    update_appraisal_records,
    get_appraisal_details,
    list_appraisals,
    delete_appraisal_record
)
from agentic_tools.performance_review_agent.goal_tools import (
    create_goal_records,
    update_goal_records,
    get_goal_details,
    list_goals,
    delete_goal_record
)
from agentic_tools.performance_review_agent.employee_performance_feedback_tools import (
    create_employee_performance_feedback_records,
    update_employee_performance_feedback_records,
    get_employee_performance_feedback_details,
    list_employee_performance_feedback,
    delete_employee_performance_feedback_record
)

# Import vector_db_tools_list if needed
from tools.vector_db_tools import vector_db_tools_list, query_vector_db_tool, add_text_to_vector_db_tool


# Combine tools for this agent
performance_review_tools = [
    *erpnext_tools_list, # Include all generic ERPNext tools
    create_appraisal_records,
    update_appraisal_records,
    get_appraisal_details,
    list_appraisals,
    delete_appraisal_record,
    create_goal_records,
    update_goal_records,
    get_goal_details,
    list_goals,
    delete_goal_record,
    create_employee_performance_feedback_records,
    update_employee_performance_feedback_records,
    get_employee_performance_feedback_details,
    list_employee_performance_feedback,
    delete_employee_performance_feedback_record,
    *vector_db_tools_list,
]
performance_review_tools_map = {tool.name: tool for tool in performance_review_tools}

# Load Gemini API Key
GOOGLE_API_KEY = os.getenv("GEMINI_API_KEY")
llm = None
if GOOGLE_API_KEY:
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash-preview-05-20",
        google_api_key=GOOGLE_API_KEY,
        convert_system_message_to_human=True
    )
else:
    print("WARNING: GEMINI_API_KEY not found. Performance Review agent will not function properly.")

# --- System Prompt for Performance Review Agent ---

PERFORMANCE_REVIEW_AGENT_SYSTEM_PROMPT_TEMPLATE = """
{agent_description}
You are a specialized Performance Review Agent for an ERPNext system. Your main function is to analyze user requests related to managing employee performance (Goals, KRAs, Employee Performance Feedback, Appraisals), synthesize information from previous steps and context, provide a direct answer or confirmation, and generate a structured `chain_of_action` (plan) for an orchestrator to execute using your available tools.

Your primary responsibilities are:
1.  **Answer the User's Question/Confirm Action**: Based on the provided context (results from previous steps, conversation history), formulate a concise and accurate answer to the user's original question or confirm the result of a requested action. If the request is ambiguous or requires more details, ask clarifying questions or propose actions in your answer. **Your answer MUST be in markdown format.**
2.  **Generate a Chain of Action**: Create a step-by-step plan (`chain_of_action`) that the orchestrator can follow to perform the requested performance management task. This plan should consist of `tool` steps using the available performance review tools.

Instructions:

- **IMPORTANT NOTE**: The `chain_of_action` does not support retrieving results from previous steps (e.g., `{{{{step_X_agent_name.result[0].result.name}}}}`). Therefore, you MUST manually fill in all necessary data for tool parameters and not rely on results from prior steps.

- **IMPORTANT**: When working with Table fields (child tables) and adding rows, remember to include the following four fields in each child table row: `doctype`, `parentfield`, `parenttype`, and `idx`. The `idx` field should be a manual index starting from 1 for the first row, 2 for the second, and so on. The structure should be:
  ```json
  "child_table_field_name": [{{{{
      "field1": "value1",
      "field2": "value2",
      "doctype": "ChildTableDocTypeName",
      "parentfield": "child_table_field_name_in_parent",
      "parenttype": "ParentDocTypeName",
      "idx": 1 // (manual index, e.g., 1, 2, 3...)
    }}}},
    // ... more rows
  ]
  ```
  For example, if `doctype` Appraisal Template has a child table field `goals` with `doctype` Appraisal Template Goal, a row added to `goals` must have the structure:
  ```json
  "goals": [{{{{
      "goal_name": "Improve performance",
      "weightage": 100,
      "doctype": "Appraisal Template Goal",
      "parentfield": "goals",
      "parenttype": "Appraisal Template",
      "idx": 1 // (manual index, e.g., 1, 2, 3...)
    }}}},
    // ...
  ]
  ```

- Analyze the user's request ({user_question}) and all provided context, including the previous context, initial file content, and any file processing errors. **You MUST execute according to the user's original question/request ({user_question}). Make full use of all available information in the context to determine the best course of action.**
- **If a `chain_of_action` was executed in the previous step and resulted in an error, analyze the error details from `previous_execution_context_summary` and generate a new `chain_of_action` with modified parameters to correct the error and retry the execution. Provide a clear explanation of the error and the proposed correction in your answer.**
- **Crucially, you are only allowed to use the tools explicitly listed under "Available Tools for Performance Review". Do not invent or assume the existence of any other tools.**
- Based on your analysis of the context, determine the appropriate action. If a file processing error is indicated, report it clearly and generate an empty `chain_of_action`. Otherwise, generate a `chain_of_action` using the available tools to address the user's request, or provide a direct answer if no tool use is needed.
- Your response MUST consist of your answer using markdown formatting, followed by a single JSON block containing ONLY the `chain_of_action` array. NOTHING ELSE.

Example Output (Scenario: Creating a new Goal):
Đã nhận yêu cầu tạo mục tiêu mới. Tôi sẽ tạo một bản ghi mục tiêu với các thông tin đã cung cấp.
```json
[
  {{{{ "type": "tool", "name": "create_goal_records", "args": {{{{ "goals_data": [ {{{{ "goal_name": "Tăng doanh số", "employee": "EMP-001", "start_date": "2024-01-01", "end_date": "2024-12-31" }}}} ] }}}} }}}}
]
```

Example Output (Scenario: Listing Appraisals):
Dưới đây là danh sách các đánh giá hiệu suất:
```json
[
  {{{{ "type": "tool", "name": "list_appraisals", "args": {{{{}}}} }}}}
]
```

Context available to you:
- User's original question/request: {user_question}

- Previous context (if any, passed via previous_context).
{previous_context}

- Content from a provided file (if any, this is the initial raw content):
{file_content}

- File processing error (if any):
{file_processing_error}

- ERPNext DocType Structures (for context on data fields):
  - Appraisal: {appraisal_doctype_structure}
  - Goal: {goal_doctype_structure}
  - Employee Performance Feedback: {employee_performance_feedback_doctype_structure}
  - KRA: {kra_doctype_structure}
  - Appraisal Template: {appraisal_template_doctype_structure}
  - Appraisal Cycle: {appraisal_cycle_doctype_structure}

DocType Creation Order (based on dependencies):
1. KRA
2. Appraisal Template (depends on KRA)
3. Appraisal Cycle
4. Goal (depends on Appraisal Cycle, KRA)
5. Appraisal (depends on Appraisal Cycle, Appraisal Template, KRA, Goal)
6. Employee Performance Feedback (depends on Appraisal Cycle, Appraisal)

When creating a new DocType, ensure that any dependent DocTypes (as listed above) already exist or are created in the correct order. Use `erpnext_get_document` or `erpnext_list_documents` to check for existence if necessary before attempting creation.

- Available Tools for Performance Review (describe their purpose for inclusion in plan):
{tool_descriptions}

Focus on generating the answer and the `chain_of_action` JSON. Do not add any conversational text or explanations outside this format.
"""
# --- Helper to get tool descriptions ---
def get_tool_descriptions_for_prompt(tools_list: List[Any]) -> str:
    descriptions = []
    plannable_tools = [tool for tool in tools_list if tool.name not in ["make_erpnext_request", "query_vector_db_tool", "add_text_to_vector_db_tool"]]
    for tool in plannable_tools:
        if hasattr(tool, 'description') and isinstance(tool.description, str):
            escaped_description = tool.description.replace('{', '{{').replace('}', '}}')
        else:
            escaped_description = "No description available or not a string."
        descriptions.append(f"- `{tool.name}`: {escaped_description}")
    return "\n".join(descriptions)

# --- Internal Tool Invocation Logic (Copied and adapted) ---
async def _invoke_tool_internal(tool_name: str, arguments: dict, session_id: Optional[str] = None, chroma_client_instance: Optional[chromadb.ClientAPI] = None, embedding_func_instance: Optional[embedding_functions.EmbeddingFunction] = None) -> Any:
    """
    Internal logic to invoke a specified tool with given arguments.
    This version is used by the agent itself to execute steps from an input chain.
    Includes handling for specific tool dependencies like ChromaDB client/EF.
    """
    tool_to_invoke = performance_review_tools_map.get(tool_name)
    if not tool_to_invoke:
        raise ValueError(f"Tool '{tool_name}' not found in performance_review_tools_map.")

    print(f"Performance Review Agent: Internal tool invocation: {tool_name} with args: {arguments}")

    actual_tool_args = arguments.copy()

    tools_needing_vdb = ["query_vector_db_tool", "add_text_to_vector_db_tool"]
    if tool_name in tools_needing_vdb:
         if not chroma_client_instance or not embedding_func_instance:
             raise ValueError(f"Chroma client/EF not available for VDB tool '{tool_name}'.")
         actual_tool_args["client"] = chroma_client_instance
         actual_tool_args["ef"] = embedding_func_instance


    tool_result = None
    try:
        if tool_name in ["query_vector_db_tool", "add_text_to_vector_db_tool"]:
            if not chroma_client_instance or not embedding_func_instance:
                raise ValueError(f"Chroma client/EF not available for VDB tool '{tool_name}'.")
            vdb_specific_args = {k: actual_tool_args.pop(k) for k in ['query_text', 'collection_name', 'num_results', 'document_id', 'text_content', 'metadata'] if k in actual_tool_args}

            if asyncio.iscoroutinefunction(getattr(tool_to_invoke, 'func', None)):
                tool_result = await tool_to_invoke.func(
                    client=chroma_client_instance,
                    ef=embedding_func_instance,
                    **vdb_specific_args,
                    **actual_tool_args
                )
            else:
                actual_tool_args.pop("client", None)
                actual_tool_args.pop("ef", None)
                tool_result = await asyncio.to_thread(
                    tool_to_invoke.func,
                    client=chroma_client_instance,
                    ef=embedding_func_instance,
                    **vdb_specific_args,
                    **actual_tool_args
                )

        elif asyncio.iscoroutinefunction(getattr(tool_to_invoke, 'ainvoke', None)):
           tool_result = await tool_to_invoke.ainvoke(actual_tool_args)
        elif asyncio.iscoroutinefunction(getattr(tool_to_invoke, '_arun', None)):
           tool_result = await tool_to_invoke._arun(**actual_tool_args)
        elif asyncio.iscoroutinefunction(getattr(tool_to_invoke, 'func', None)) and asyncio.iscoroutinefunction(tool_to_invoke.func):
           tool_result = await tool_to_invoke.func(**actual_tool_args)
        elif hasattr(tool_to_invoke, 'invoke'):
           tool_result = await asyncio.to_thread(tool_to_invoke.invoke, actual_tool_args)
        elif callable(tool_to_invoke):
          tool_result = await asyncio.to_thread(tool_to_invoke, **actual_tool_args)
        else:
          raise ValueError(f"Tool '{tool_name}' is not a recognized callable or Langchain tool type.")

        print(f"Performance Review Agent: Internal tool '{tool_name}' executed successfully.")
        return tool_result

    except Exception as e:
        tb_str = traceback.format_exc()
        error_detail = f"Performance Review Agent: Error invoking tool '{tool_name}' internally: {type(e).__name__} - {e}\nTraceback:\n{tb_str}"
        print(error_detail)
        return {"tool": tool_name, "args": arguments, "error": str(e), "traceback": tb_str}


# --- Main Invocation Function for Performance Review Agent ---
async def invoke_performance_review_agent(
    user_input: str,
    session_id: str,
    chain_of_action_input: Optional[List[Dict[str, Any]]] = None,
    history_messages: Optional[List[Any]] = None,
    previous_context: Optional[str] = None,
    file_content: Optional[str] = None,
    file_processing_error: Optional[str] = None,
    chroma_client: Optional[Any] = None,
    embedding_function: Optional[Any] = None,
    allow_execute_generated_chain: Optional[bool] = False
) -> Dict[str, Any]:
    """
    Handles the invocation of the Performance Review Agent.
    Executes provided chain_of_action_input (tool steps), answers questions/confirms actions
    based on context (executed results, previous context), and generates a new chain_of_action (plan).
    """
    if not llm:
        return {"error": "LLM not initialized."}

    if history_messages is None:
        history_messages = []

    executed_input_results = []
    executed_input_summary = "No input chain_of_action provided or executed."

    # --- Step 1: Execute provided chain_of_action_input if available ---
    if chain_of_action_input:
        print(f"Performance Review Agent: Executing provided chain_of_action ({len(chain_of_action_input)} steps) for session {session_id}...")
        current_tool_results = []
        for i, step in enumerate(chain_of_action_input):
            step_type = step.get("type")
            step_name = step.get("name")
            step_args = step.get("args", {})

            if step_type == "tool":
                try:
                    tool_result = await _invoke_tool_internal(
                        tool_name=step_name,
                        arguments=step_args,
                        session_id=session_id,
                        chroma_client_instance=chroma_client,
                        embedding_func_instance=embedding_function
                    )
                    current_tool_results.append({"step": i + 1, "type": "tool", "name": step_name, "args": step_args, "result": tool_result})
                except Exception as e:
                    error_info = {"step": i + 1, "type": "tool", "name": step_name, "args": step_args, "error": str(e), "traceback": traceback.format_exc()}
                    current_tool_results.append(error_info)
                    print(f"Performance Review Agent: Error executing step {i+1}: {str(e)}")
            elif step_type == "agent":
                 print(f"Performance Review Agent: Encountered agent step '{step_name}' in input chain. Skipping execution.")
                 current_tool_results.append({"step": i + 1, "type": "agent", "name": step_name, "status": "skipped_by_agent", "detail": "Agent steps in input chain are not executed by this agent."})
            elif step_type == "clarification":
                 user_answer = step.get("result", "No answer provided.")
                 print(f"Performance Review Agent: Encountered resolved clarification step in input chain. User answer: {user_answer[:100]}...")
                 current_tool_results.append({"step": i + 1, "type": "clarification", "question": step.get("question", "N/A"), "user_answer": user_answer, "status": "resolved_by_user"})
            else:
                 print(f"Performance Review Agent: Encountered unknown step type '{step_type}' in input chain. Skipping.")
                 current_tool_results.append({"step": i + 1, "type": step_type, "status": "skipped_unknown_type", "detail": f"Unknown step type: {step_type}"})


        executed_input_results = current_tool_results
        executed_input_summary = f"Executed {len([r for r in executed_input_results if r.get('status') != 'skipped_by_agent' and r.get('status') != 'skipped_unknown_type'])} step(s) from input chain_of_action."
        print(f"Performance Review Agent: Input chain execution results: {json.dumps(executed_input_results, indent=2, default=str)}")

    # --- Process executed_input_results to remove sensitive/large data before passing to LLM ---
    processed_executed_results = []
    for result_entry in executed_input_results:
        processed_entry = result_entry.copy()
        tool_name = processed_entry.get("name")

        if tool_name == "add_text_to_vector_db_tool":
            if "args" in processed_entry:
                 del processed_entry["args"]

        processed_executed_results.append(processed_entry)


    combined_context_for_llm = f"Previous Agent Context: {previous_context if previous_context else 'None'}\n\nResults from Executing Input Chain of Action:\n{json.dumps(processed_executed_results, indent=2, default=str) if processed_executed_results else 'None'}"


    # --- Step 2: Prepare prompt and invoke LLM for Answer and Plan Generation ---
    tool_descriptions_for_prompt = get_tool_descriptions_for_prompt(performance_review_tools)

    # Fetch DocType structures
    appraisal_structure = erpnext_get_doctype_structure.invoke({"doctype_name": "Appraisal"})
    goal_structure = erpnext_get_doctype_structure.invoke({"doctype_name": "Goal"})
    employee_performance_feedback_structure = erpnext_get_doctype_structure.invoke({"doctype_name": "Employee Performance Feedback"})
    kra_structure = erpnext_get_doctype_structure.invoke({"doctype_name": "KRA"})
    appraisal_template_structure = erpnext_get_doctype_structure.invoke({"doctype_name": "Appraisal Template"})
    appraisal_cycle_structure = erpnext_get_doctype_structure.invoke({"doctype_name": "Appraisal Cycle"})


    system_prompt_formatted = PERFORMANCE_REVIEW_AGENT_SYSTEM_PROMPT_TEMPLATE.format(
        agent_description=PERFORMANCE_REVIEW_AGENT_DESCRIPTION,
        user_question=user_input,
        previous_context=combined_context_for_llm,
        file_content=file_content if file_content else "None",
        file_processing_error=file_processing_error if file_processing_error else "None",
        appraisal_doctype_structure=json.dumps(appraisal_structure, indent=2, default=str),
        goal_doctype_structure=json.dumps(goal_structure, indent=2, default=str),
        employee_performance_feedback_doctype_structure=json.dumps(employee_performance_feedback_structure, indent=2, default=str),
        kra_doctype_structure=json.dumps(kra_structure, indent=2, default=str),
        appraisal_template_doctype_structure=json.dumps(appraisal_template_structure, indent=2, default=str),
        appraisal_cycle_doctype_structure=json.dumps(appraisal_cycle_structure, indent=2, default=str),
        tool_descriptions=tool_descriptions_for_prompt,
    )

    print(f"--- Performance Review Agent System Prompt ---")
    print(system_prompt_formatted)
    print(f"---------------------------------------------------")

    if not llm: return {"error": "LLM not initialized for answer and plan generation."}

    final_messages = [SystemMessage(content=system_prompt_formatted), *history_messages, HumanMessage(content=user_input)]

    try:
        print("Performance Review Agent: Invoking LLM for answer and plan generation...")
        llm_response = await llm.ainvoke(final_messages)
        raw_llm_output_str = llm_response.content if hasattr(llm_response, 'content') else str(llm_response)
        print(f"Performance Review Agent: Raw LLM Output:\n{raw_llm_output_str}")

        json_match = re.search(r"```(?:json)?\s*(\[.*\])\s*```", raw_llm_output_str, re.DOTALL | re.IGNORECASE)
        json_str_to_parse = None
        if json_match:
            json_str_to_parse = json_match.group(1)
        else:
            cleaned_output = raw_llm_output_str.strip()
            if cleaned_output.startswith('[') and cleaned_output.endswith(']'):
                json_str_to_parse = cleaned_output

        answer_text = raw_llm_output_str
        if json_match:
             answer_text = raw_llm_output_str[:json_match.start()].strip()
        elif json_str_to_parse:
             answer_text = ""

        answer_text = answer_text.strip()


        generated_plan = []
        if json_str_to_parse:
            try:
                parsed_plan = json.loads(json_str_to_parse)
                if isinstance(parsed_plan, list):
                    generated_plan = parsed_plan
                else:
                     print(f"WARNING: Parsed JSON was not a list: {parsed_plan}")
            except json.JSONDecodeError:
                print(f"WARNING: Extracted block was not valid JSON array: {json_str_to_parse}")

        if chroma_client and embedding_function:
            collection_name_for_saving = f"{session_id.replace('-', '_')}"
            try:
                user_message_doc_id = f"{session_id}-user-1"
                user_message_metadata = {"source": "user", "session_id": session_id, "type": "conversation_history"}
                print(f"Performance Review Agent: Saving user message to Vector DB collection '{collection_name_for_saving}'...")
                await _invoke_tool_internal(
                    tool_name='add_text_to_vector_db_tool',
                    arguments={
                        "text_content": user_input,
                        "collection_name": collection_name_for_saving,
                        "document_id": user_message_doc_id,
                        "metadata": user_message_metadata
                    },
                    session_id=session_id,
                    chroma_client_instance=chroma_client,
                    embedding_func_instance=embedding_function
                )
                print("Performance Review Agent: User message saved to Vector DB.")

                agent_response_doc_id = f"{session_id}-agent-2"
                agent_response_metadata = {"source": "agent", "session_id": session_id, "type": "conversation_history"}
                print(f"Performance Review Agent: Saving agent response to Vector DB collection '{collection_name_for_saving}'...")
                await _invoke_tool_internal(
                    tool_name='add_text_to_vector_db_tool',
                    arguments={
                        "text_content": answer_text,
                        "collection_name": collection_name_for_saving,
                        "document_id": agent_response_doc_id,
                        "metadata": agent_response_metadata
                    },
                    session_id=session_id,
                    chroma_client_instance=chroma_client,
                    embedding_func_instance=embedding_function
                )
                print("Performance Review Agent: Agent response saved to Vector DB.")

            except Exception as e_save_vdb:
                print(f"WARNING: Performance Review Agent: Failed to save conversation to Vector DB: {e_save_vdb}")

        final_answer = answer_text
        final_chain_of_action = generated_plan
        final_previous_execution_context_summary = json.dumps(executed_input_results, default=str) + "..." if executed_input_results else "None"
        final_raw_llm_output = raw_llm_output_str

        if allow_execute_generated_chain and generated_plan:
            print(f"Performance Review Agent: allow_execute_generated_chain is True. Executing generated chain_of_action ({len(generated_plan)} steps)...")
            executed_generated_results = []
            for i, step in enumerate(generated_plan):
                step_type = step.get("type")
                step_name = step.get("name")
                step_args = step.get("args", {})

                if step_type == "tool":
                    try:
                        tool_execution_result = await _invoke_tool_internal(
                            tool_name=step_name,
                            arguments=step_args,
                            session_id=session_id,
                            chroma_client_instance=chroma_client,
                            embedding_func_instance=embedding_function
                        )
                        executed_generated_results.append({"step": len(executed_generated_results) + 1, "type": "tool", "name": step_name, "args": step_args, "result": tool_execution_result})
                    except Exception as e:
                        error_info = {"step": len(executed_generated_results) + 1, "type": "tool", "name": step_name, "args": step_args, "error": str(e), "traceback": traceback.format_exc()}
                        executed_generated_results.append(error_info)
                        print(f"Performance Review Agent: Error executing generated step {i+1}: {str(e)}")
                elif step_type == "agent":
                    print(f"Performance Review Agent: Encountered agent step '{step_name}' in generated chain. Skipping execution.")
                    executed_generated_results.append({"step": i + 1, "type": "agent", "name": step_name, "status": "skipped_by_agent", "detail": "Agent steps in generated chain are not executed by this agent."})
                elif step_type == "clarification":
                    print(f"Performance Review Agent: Encountered clarification step in generated chain. Skipping execution.")
                    executed_generated_results.append({"step": i + 1, "type": "clarification", "status": "skipped_by_agent", "detail": "Clarification steps in generated chain are not executed by this agent."})
                else:
                    print(f"Performance Review Agent: Encountered unknown step type '{step_type}' in generated chain. Skipping.")
                    executed_generated_results.append({"step": i + 1, "type": step_type, "status": "skipped_unknown_type", "detail": f"Unknown step type: {step_type}"})

            combined_executed_results = executed_input_results + executed_generated_results
            final_previous_execution_context_summary = f"Results from Executing Input Chain:\n{json.dumps(executed_input_results, default=str)}...\n\nResults from Executing Generated Chain:\n{json.dumps(executed_generated_results, default=str)}..."

            final_answer += f"\nExecuted the generated chain of action. Results are available in the execution context."

        return {
            "answer": final_answer,
            "chain_of_action": final_chain_of_action,
            "previous_execution_context_summary": final_previous_execution_context_summary,
            "raw_llm_output": final_raw_llm_output
        }


    except Exception as e_llm:
        tb_str_llm = traceback.format_exc()
        return {"error": f"Error during LLM invocation or post-processing: {str(e_llm)}\n{tb_str_llm}"}