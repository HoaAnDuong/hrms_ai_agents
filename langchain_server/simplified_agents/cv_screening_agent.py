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
import chromadb # Import chromadb
from chromadb.utils import embedding_functions # Import embedding_functions

# Add description
CV_SCREENING_AGENT_DESCRIPTION = """
This agent specializes in screening candidate CVs for recruitment within the ERPNext system. Its capabilities include:
- Receiving and processing CV files (PDF, DOCX).
- Extracting key information from CVs.
- Comparing extracted CV information against job requirements (using LLM logic).
- Proposing candidate rankings or classifications.
- Saving screening results and candidate data to ERPNext (Job Applicant DocType).
- Performing web searches and scraping content.
- Reading various file types (PDF, DOCX, CSV).
- Querying a vector database for relevant context.
"""

# Import relevant tools from existing files
# Import relevant tools
from tools.erpnext_tools import (
    erpnext_tools_list,
    erpnext_get_doctype_structure,
)

from tools.file_processing_tools import (
    file_processing_tools_list,
    read_pdf_tool,
    read_docx_tool,
)

from agentic_tools.recruitment_agent.recruitment_core_tools import (
    create_job_applicant_records,
    update_job_applicant_records,
    get_job_applicant_details,
    list_job_applicants,
    delete_job_applicant_record,
    create_job_opening_records,
    update_job_opening_records,
    get_job_opening_details,
    list_job_openings,
    delete_job_opening_record,
    create_job_offer_records,
    update_job_offer_records,
    get_job_offer_details,
    list_job_offers,
    delete_job_offer_record,
    create_appointment_letter_records,
    update_appointment_letter_records,
    get_appointment_letter_details,
    list_appointment_letters,
    delete_appointment_letter_record,
)
from agentic_tools.recruitment_agent.interview_tools import (
    create_interview_records,
    update_interview_records,
    get_interview_details,
    list_interviews,
    delete_interview_record,
    create_interview_feedback_records,
    update_interview_feedback_records,
    get_interview_feedback_details,
    list_interview_feedback,
    delete_interview_feedback_record,
)

# Import tools from their respective modules using absolute paths relative to langchain_server
from tools.web_tools import web_tools_list
from tools.vector_db_tools import vector_db_tools_list, query_vector_db_tool, add_text_to_vector_db_tool # Import the new tool

# Global configuration for scraping (copied from original agent)
MAX_SCRAPED_PAGES = 3 # Set a reasonable default limit

# Combine tools for this agent
cv_screening_tools = [
    *erpnext_tools_list,
    *web_tools_list,
    *file_processing_tools_list,
    *vector_db_tools_list, # Includes query_vector_db_tool and add_text_to_vector_db_tool
    read_pdf_tool,
    read_docx_tool,
    create_job_applicant_records,
    update_job_applicant_records,
    get_job_applicant_details,
    list_job_applicants,
    delete_job_applicant_record,
    create_job_opening_records,
    update_job_opening_records,
    get_job_opening_details,
    list_job_openings,
    delete_job_opening_record,
    create_job_offer_records,
    update_job_offer_records,
    get_job_offer_details,
    list_job_offers,
    delete_job_offer_record,
    create_appointment_letter_records,
    update_appointment_letter_records,
    get_appointment_letter_details,
    list_appointment_letters,
    delete_appointment_letter_record,
    create_interview_records,
    update_interview_records,
    get_interview_details,
    list_interviews,
    delete_interview_record,
    create_interview_feedback_records,
    update_interview_feedback_records,
    get_interview_feedback_details,
    list_interview_feedback,
    delete_interview_feedback_record,
]

# Create a map for easy tool lookup by name during plan execution
cv_screening_tools_map = {tool.name: tool for tool in cv_screening_tools}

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
    print("WARNING: GEMINI_API_KEY not found. Simplified CV Screening agent will not function properly.")

# --- System Prompt for Simplified CV Screening Agent ---

SIMPLIFIED_CV_SCREENING_AGENT_SYSTEM_PROMPT_TEMPLATE = """
{agent_description}
You are a specialized CV Screening Agent for an ERPNext system. Your main function is to analyze user requests related to screening candidate CVs, synthesize information from previous steps and context, provide a direct answer or confirmation, and generate a structured `chain_of_action` (plan) for an orchestrator to execute using your available tools.

Your primary responsibilities are:
1.  **Answer the User's Question/Confirm Action**: Based on the provided context (results from previous steps, conversation history, Vector DB, file content), formulate a concise and accurate answer to the user's original question or confirm the result of a requested action. **Crucially, if the `vector_db_context` contains information, you MUST synthesize, summarize, and incorporate this information into your answer, using specific data points and evidence from the context. Always cite the source(s) from the `vector_db_context` for the information you use.** If the request is ambiguous or requires more details, ask clarifying questions or propose actions in your answer. **Your answer MUST be in markdown format.**
2.  **Generate a Chain of Action**: Create a step-by-step plan (`chain_of_action`) that the orchestrator can follow to perform the requested CV screening task. This plan should consist of `tool` steps using the available CV screening tools.

Instructions:

- **IMPORTANT NOTE**: The `chain_of_action` does not support retrieving results from previous steps (e.g., `{{{{step_X_agent_name.result[0].result.name}}}}`). Therefore, you MUST manually fill in all necessary data for tool parameters and not rely on results from prior steps.

- **IMPORTANT**: When working with child tables (Table fields) and adding rows, remember to include the following four fields in each child table row: `doctype`, `parentfield`, `parenttype`, and `idx`. The `idx` field should be a manual index starting from 1 for the first row, 2 for the second, and so on. The structure should be:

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

  For example, if `doctype` Interview has a child table field `interview_details` with `doctype` Interview Detail, a row added to `interview_details` must have the structure:

  "interview_details": [{{{{
      "interviewer": "user@example.com",
      "doctype": "Interview Detail",
      "parentfield": "interview_details",
      "parenttype": "Interview",
      "idx": 1 // (manual index, e.g., 1, 2, 3...)
    }}}},
    // ...
  ]

- Analyze the user's request ({user_question}) and all provided context, including the previous context, initial file content (if a CV file was provided), file processing errors, and relevant Vector DB context. **You MUST execute according to the user's original question/request ({user_question}). Make full use of all available information in the context to determine the best course of action.**
- **If a `chain_of_action` was executed in the previous step and resulted in an error, analyze the error details from `previous_execution_context_summary` and generate a new `chain_of_action` with modified parameters to correct the error and retry the execution. Provide a clear explanation of the error and the proposed correction in your answer.**
- **Crucially, you are only allowed to use the tools explicitly listed under "Available Tools for CV Screening". Do not invent or assume the existence of any other tools.**
- Based on your analysis of the context, determine the appropriate action. If a file processing error is indicated, report it clearly and generate an empty `chain_of_action`. Otherwise, generate a `chain_of_action` using the available tools to address the user's request, or provide a direct answer if no tool use is needed.
- Your response MUST consist of your answer using markdown formatting, followed by a single JSON block containing ONLY the `chain_of_action` array. NOTHING ELSE.

Output Format:
[Your answer here, using markdown formatting. Include clarifying questions or proposed actions here if needed.]
```json
[
  {{{{ "type": "tool", "name": "tool_name", "args": {{...}} }}}},
  ...
]
```

Example Output (Scenario: Reading a PDF CV):
Answer: Đã nhận yêu cầu đọc CV. Tôi sẽ đọc nội dung file PDF và trích xuất thông tin.
```json
[
  {{{{ "type": "tool", "name": "read_pdf_tool", "args": {{{{ "file_path": "path/to/your/cv.pdf" }}}} }}}}
]
```

Example Output (Scenario: Creating a Job Applicant record after screening):
Answer: Đã sàng lọc CV và sẵn sàng tạo hồ sơ ứng viên.
```json
[
  {{{{ "type": "tool", "name": "create_job_applicant_records", "args": {{{{ "applicants_data": [ {{{{ "applicant_name": "Jane Doe", "email": "jane.doe@example.com", "job_opening": "Software Engineer" }}}} ] }}}} }}}}
]
```

Context available to you:
- User's original question/request: {user_question}

- Previous context (if any, passed via previous_context).
{previous_context}

- Relevant information retrieved from the Vector Database (Synthesize, summarize, and incorporate this information into your answer, citing sources):
{vector_db_context}

- Content from a provided file (if any, this is the initial raw content):
{file_content}

- File processing error (if any):
{file_processing_error}

- ERPNext DocType Structures (for context on data fields):
  - Job Applicant: {job_applicant_doctype_structure}
  - Job Opening: {job_opening_doctype_structure}
  - Job Offer: {job_offer_doctype_structure}
  - Appointment Letter: {appointment_letter_doctype_structure}
  - Interview: {interview_doctype_structure}
  - Interview Feedback: {interview_feedback_doctype_structure}
  - Employee Referral: {employee_referral_doctype_structure}
  - Interview Type: {interview_type_doctype_structure}
  - Interview Round: {interview_round_doctype_structure}

DocType Creation Order (based on dependencies):
1. Job Opening
2. Job Applicant (depends on Job Opening)
3. Interview (depends on Job Applicant, Interview Round)
4. Interview Feedback (depends on Interview, Job Applicant)
5. Job Offer (depends on Job Applicant)
6. Appointment Letter (depends on Job Applicant)

When creating a new DocType, ensure that any dependent DocTypes (as listed above) already exist or are created in the correct order. Use `erpnext_get_document` or `erpnext_list_documents` to check for existence if necessary before attempting creation.

- Available Tools for CV Screening (describe their purpose for inclusion in plan):
{tool_descriptions}

Focus on generating the answer and the `chain_of_action` JSON. Do not add any conversational text or explanations outside this format.
"""

# --- Helper to get tool descriptions ---
def get_tool_descriptions_for_prompt(tools_list: List[Any]) -> str:
    descriptions = []
    # Exclude internal tools like make_erpnext_request_simplified if it's not a public tool
    plannable_tools = [tool for tool in tools_list if tool.name not in ["make_erpnext_request_simplified", "add_text_to_vector_db_tool"]]
    for tool in plannable_tools:
        if hasattr(tool, 'description') and isinstance(tool.description, str):
            escaped_description = tool.description.replace('{', '{{').replace('}', '}}')
        else:
            escaped_description = "No description available or not a string."
        descriptions.append(f"- `{tool.name}`: {escaped_description}")
    return "\n".join(descriptions)

# --- Internal Tool Invocation Logic (Adapted) ---
async def _invoke_tool_internal(tool_name: str, arguments: dict, session_id: Optional[str] = None, chroma_client_instance: Optional[chromadb.ClientAPI] = None, embedding_func_instance: Optional[embedding_functions.EmbeddingFunction] = None) -> Any:
    """
    Internal logic to invoke a specified tool with given arguments.
    This version is used by the agent itself to execute steps from an input chain.
    Includes handling for specific tool dependencies like ChromaDB client/EF and post-execution logic (like scraping after search).
    """
    tool_to_invoke = cv_screening_tools_map.get(tool_name)
    if not tool_to_invoke:
        raise ValueError(f"Tool '{tool_name}' not found in cv_screening_tools_map.")

    print(f"Simplified CV Screening Agent: Internal tool invocation: {tool_name} with args: {arguments}")

    # Prepare actual arguments for the tool, including client and ef if it's a vector_db_tool
    actual_tool_args = arguments.copy()

    # Pass client and ef if the tool is a vector DB tool
    if tool_name in ["query_vector_db_tool", "add_text_to_vector_db_tool"]:
        if not chroma_client_instance or not embedding_func_instance:
            raise ValueError("Chroma client/EF not available for VDB tool.")
        actual_tool_args["client"] = chroma_client_instance
        actual_tool_args["ef"] = embedding_func_instance

    # For scrape_website_to_markdown, ensure session_id is passed for caching
    if tool_name == "scrape_website_to_markdown":
        actual_tool_args["session_id"] = session_id
        # We can also decide to default use_playwright here if desired
        if "use_playwright" not in actual_tool_args:
            actual_tool_args["use_playwright"] = True

    tool_result = None
    try:
        # Handle vector DB tools specifically by calling their underlying function with explicit args
        if tool_name in ["query_vector_db_tool", "add_text_to_vector_db_tool"]:
             if not chroma_client_instance or not embedding_func_instance:
                  raise ValueError(f"Chroma client/EF not available for VDB tool '{tool_name}'.")
             # Extract VDB specific args *excluding* client and ef, which are passed explicitly
             vdb_specific_args = {k: actual_tool_args.pop(k) for k in ['query_text', 'collection_name', 'num_results', 'document_id', 'text_content', 'metadata'] if k in actual_tool_args}

             # Call the underlying function directly, passing client and ef explicitly
             if asyncio.iscoroutinefunction(getattr(tool_to_invoke, 'func', None)):
                  # Pass client and ef as explicit arguments, followed by other VDB args and remaining args as kwargs
                  # Remove client and ef from actual_tool_args before unpacking to avoid TypeError
                  tool_result = await tool_to_invoke.func(
                      client=chroma_client_instance,
                      ef=embedding_func_instance,
                      **vdb_specific_args,
                      **actual_tool_args # Pass any remaining args
                  )
             else: # Assume sync function if not async
                  # Remove client and ef from actual_tool_args before unpacking to avoid TypeError
                  actual_tool_args.pop("client", None)
                  actual_tool_args.pop("ef", None)
                  tool_result = await asyncio.to_thread(
                      tool_to_invoke.func,
                      client=chroma_client_instance,
                      ef=embedding_func_instance,
                      **vdb_specific_args,
                      **actual_tool_args # Pass any remaining args
                  )

        # Handle other tools using generic invocation methods
        # Note: This block is now for tools *other than* the explicitly handled VDB tools above.
        elif asyncio.iscoroutinefunction(getattr(tool_to_invoke, 'ainvoke', None)):
           tool_result = await tool_to_invoke.ainvoke(actual_tool_args)
        elif asyncio.iscoroutinefunction(getattr(tool_to_invoke, '_arun', None)): # Older Langchain async method
           tool_result = await tool_to_invoke._arun(**actual_tool_args) # _arun often takes kwargs
        elif asyncio.iscoroutinefunction(getattr(tool_to_invoke, 'func', None)) and asyncio.iscoroutinefunction(tool_to_invoke.func): # for @tool decorated async functions
           tool_result = await tool_to_invoke.func(**actual_tool_args)
        elif hasattr(tool_to_invoke, 'invoke'): # Sync Langchain tool
           tool_result = await asyncio.to_thread(tool_to_invoke.invoke, actual_tool_args)
        elif callable(tool_to_invoke):  # General callable sync tool
          tool_result = await asyncio.to_thread(tool_to_invoke, **actual_tool_args)
        else:
          raise ValueError(f"Tool '{tool_name}' is not a recognized callable or Langchain tool type.")

        print(f"Simplified CV Screening Agent: Internal tool '{tool_name}' executed successfully.")

        # --- Post-execution logic: Handle scraping after google_custom_search ---
        if tool_name == "google_custom_search":
            print(f"Google search '{actual_tool_args.get('query')}' executed. Processing results for scraping...")
            search_results_to_scrape = []
            # Correctly access the list of URLs from the google_custom_search tool's result
            if isinstance(tool_result, dict) and "urls" in tool_result and isinstance(tool_result["urls"], list):
                urls_from_search = tool_result["urls"]
                for item in urls_from_search:
                    if isinstance(item, dict) and "link" in item:
                        search_results_to_scrape.append(item["link"]) # Add the URL string
                    elif isinstance(item, str):
                        search_results_to_scrape.append(item) # Item itself is a URL string
            elif isinstance(tool_result, str): # Fallback if result is a string, try to parse as JSON
                try:
                    parsed_str_result = json.loads(tool_result)
                    if isinstance(parsed_str_result, dict) and "urls" in parsed_str_result and isinstance(parsed_str_result["urls"], list):
                        urls_from_search_in_json = parsed_str_result["urls"]
                        for item_in_json in urls_from_search_in_json:
                            if isinstance(item_in_json, dict) and "link" in item_in_json:
                                search_results_to_scrape.append(item_in_json["link"])
                            elif isinstance(item_in_json, str):
                                search_results_to_scrape.append(item_in_json)
                except json.JSONDecodeError:
                    print(f"Google search result was a string but not valid JSON containing 'urls': {tool_result[:200]}...")

            # Collect results into a list that will be returned
            execution_sequence_results = [
                {"tool": tool_name, "args": arguments, "result": tool_result} # Original search result
            ]

            if search_results_to_scrape:
                scrape_tool_name = "scrape_website_to_markdown"
                if scrape_tool_name in cv_screening_tools_map:
                    for item_idx, url_to_scrape in enumerate(search_results_to_scrape):
                        if item_idx >= MAX_SCRAPED_PAGES:
                            print(f"Limiting scrapes to top {MAX_SCRAPED_PAGES}. Skipping further URLs from this search.")
                            break

                        if not url_to_scrape or not isinstance(url_to_scrape, str) or not url_to_scrape.startswith(('http://', 'https://')):
                            print(f"Invalid or missing URL in search results, skipping scrape: {url_to_scrape}")
                            continue

                        print(f"Attempting to scrape URL: {url_to_scrape} (from search: {arguments.get('query')}) for session {session_id}")
                        scrape_args_for_tool = {"url": url_to_scrape, "session_id": session_id, "use_playwright": True}
                        try:
                            scraped_content_result = await _invoke_tool_internal(
                                tool_name=scrape_tool_name,
                                arguments=scrape_args_for_tool,
                                session_id=session_id,
                                chroma_client_instance=chroma_client_instance,
                                embedding_func_instance=embedding_func_instance
                            )
                            # Append scrape result directly to the sequence results
                            execution_sequence_results.append({
                                "tool": scrape_tool_name,
                                "args": scrape_args_for_tool,
                                "result": scraped_content_result
                            })

                            if isinstance(scraped_content_result, str) and not scraped_content_result.startswith("Error"):
                                add_tool_name = "add_text_to_vector_db_tool"
                                if add_tool_name in cv_screening_tools_map:
                                    print(f"Attempting to add scraped content from {url_to_scrape} to Vector DB.")
                                    add_tool_args = {
                                        "text_content": scraped_content_result,
                                        "collection_name": session_id.replace('-', '_'),
                                        "document_id": url_to_scrape,
                                        "metadata": {"source": url_to_scrape, "type": "scraped_web_content", "original_search": arguments.get("query")}
                                    }
                                    add_result = await _invoke_tool_internal(
                                        tool_name=add_tool_name,
                                        arguments=add_tool_args,
                                        session_id=session_id,
                                        chroma_client_instance=chroma_client_instance,
                                        embedding_func_instance=embedding_func_instance
                                    )
                                    # Append add result directly to the sequence results
                                    execution_sequence_results.append({
                                        "tool": add_tool_name,
                                        "args": add_tool_args,
                                        "result": add_result
                                    })
                                else:
                                    print(f"{add_tool_name} tool not found in cv_screening_tools_map. Cannot add scraped content to VDB.")
                            elif isinstance(scraped_content_result, dict) and "error" in scraped_content_result:
                                print(f"Scraping failed for {url_to_scrape}, skipping add to VDB.")
                            else:
                                print(f"Scraped content from {url_to_scrape} was empty or unexpected format, skipping add to VDB.")

                        except Exception as e_scrape:
                            print(f"Error during internal scrape/add process for URL {url_to_scrape}: {e_scrape}")
                            # Append error result directly to the sequence results
                            execution_sequence_results.append({
                                "tool": scrape_tool_name,
                                "args": scrape_args_for_tool,
                                "source_search_query": arguments.get('query'),
                                "error": str(e_scrape),
                                "traceback": traceback.format_exc()
                            })
                else:
                    print(f"{scrape_tool_name} tool not found in cv_screening_tools_map. Cannot scrape search results.")
            else:
                print(f"No valid URLs to scrape from google_custom_search result for query: {arguments.get('query')}")

            # Return the sequence of results
            return execution_sequence_results

        # If not google_custom_search, return the single result as before
        return tool_result

    except Exception as e:
        tb_str = traceback.format_exc()
        error_detail = f"Simplified CV Screening Agent: Error invoking tool '{tool_name}' internally: {type(e).__name__} - {e}\nTraceback:\n{tb_str}"
        print(error_detail)
        # Return an error structure instead of re-raising, so the agent can process it
        return {"tool": tool_name, "args": arguments, "error": str(e), "traceback": tb_str}


# --- Main Invocation Function for Simplified CV Screening Agent ---
async def invoke_simplified_cv_screening_agent(
    user_input: str,
    session_id: str,
    chain_of_action_input: Optional[List[Dict[str, Any]]] = None,
    history_messages: Optional[List[Any]] = None,
    previous_context: Optional[str] = None,
    file_content: Optional[str] = None, # Raw file content if provided directly
    file_processing_error: Optional[str] = None,
    file_path: Optional[str] = None, # Path to the file if uploaded/referenced
    chroma_client: Optional[Any] = None, # Needed for RAG query and adding scraped content
    embedding_function: Optional[Any] = None, # Needed for RAG query and adding scraped content
    allow_execute_generated_chain: Optional[bool] = False
) -> Dict[str, Any]:
    """
    Handles the invocation of the Simplified CV Screening Agent.
    Executes provided chain_of_action_input (tool steps), answers questions/confirms actions
    based on context (executed results, previous context, RAG), and generates a new chain_of_action (plan).
    """
    if not llm:
        return {"error": "LLM not initialized."}

    if history_messages is None:
        history_messages = []

    executed_input_results = []
    executed_input_summary = "No input chain_of_action provided or executed."

    # --- Step 1: Execute provided chain_of_action_input if available ---
    if chain_of_action_input:
        print(f"Simplified CV Screening Agent: Executing provided chain_of_action ({len(chain_of_action_input)} steps) for session {session_id}...")
        current_tool_results = []
        for i, step in enumerate(chain_of_action_input):
            step_type = step.get("type")
            step_name = step.get("name")
            step_args = step.get("args", {})

            if step_type == "tool":
                try:
                    tool_execution_result = await _invoke_tool_internal( # Renamed variable
                        tool_name=step_name,
                        arguments=step_args,
                        session_id=session_id,
                        chroma_client_instance=chroma_client,
                        embedding_func_instance=embedding_function
                    )
                    # Check if the result is a list (from google_custom_search sequence)
                    if isinstance(tool_execution_result, list):
                        # Extend the current_tool_results with the sequence
                        # Need to add step numbers appropriately
                        start_step_num = len(current_tool_results) + 1
                        for j, seq_result in enumerate(tool_execution_result):
                             # Add step number and type (assuming all are 'tool' in this sequence)
                             seq_result_with_step = seq_result.copy()
                             seq_result_with_step["step"] = start_step_num + j
                             seq_result_with_step["type"] = "tool" # Assuming all are tool steps
                             current_tool_results.append(seq_result_with_step)
                    else:
                        # If it's a single result, append as before
                        current_tool_results.append({"step": len(current_tool_results) + 1, "type": "tool", "name": step_name, "args": step_args, "result": tool_execution_result})

                except Exception as e:
                    # Catch exceptions from _invoke_tool_internal and record them
                    error_info = {"step": len(current_tool_results) + 1, "type": "tool", "name": step_name, "args": step_args, "error": str(e), "traceback": traceback.format_exc()}
                    current_tool_results.append(error_info)
                    print(f"Simplified CV Screening Agent: Error executing step {i+1}: {str(e)}")
            elif step_type == "agent":
                # This agent doesn't execute agent steps from an input chain; note it.
                print(f"Simplified CV Screening Agent: Encountered agent step '{step_name}' in input chain. Skipping execution.")
                current_tool_results.append({"step": i + 1, "type": "agent", "name": step_name, "status": "skipped_by_agent", "detail": "Agent steps in input chain are not executed by this agent."})
            elif step_type == "clarification":
                # Clarification steps in input chain mean they were resolved by the user.
                # Include the user's answer (expected in step['result']) in the context.
                user_answer = step.get("result", "No answer provided.")
                print(f"Simplified CV Screening Agent: Encountered resolved clarification step in input chain. User answer: {user_answer[:100]}...")
                current_tool_results.append({"step": i + 1, "type": "clarification", "question": step.get("question", "N/A"), "user_answer": user_answer, "status": "resolved_by_user"})
            else:
                 print(f"Simplified CV Screening Agent: Encountered unknown step type '{step_type}' in input chain. Skipping.")
                 current_tool_results.append({"step": i + 1, "type": step_type, "status": "skipped_unknown_type", "detail": f"Unknown step type: {step_type}"})


        executed_input_results = current_tool_results
        executed_input_summary = f"Executed {len([r for r in executed_input_results if r.get('status') != 'skipped_by_agent' and r.get('status') != 'skipped_unknown_type'])} step(s) from input chain_of_action."
        print(f"Simplified CV Screening Agent: Input chain execution results: {json.dumps(executed_input_results, indent=2, default=str)}")

    # --- Process executed_input_results to remove sensitive/large data before passing to LLM ---
    processed_executed_results = []
    extracted_cv_text = None
    for result_entry in executed_input_results:
        processed_entry = result_entry.copy()
        tool_name = processed_entry.get("tool") # Use 'name' key as per the structure in the feedback

        if tool_name in ["read_pdf_tool", "read_docx_tool"]:
            # Extract markdown_text and pass it as a separate context item or summarize
            if "result" in processed_entry and isinstance(processed_entry["result"], dict):
                extracted_cv_text = processed_entry["result"].get("markdown_text")
                # Optionally remove the full text from the processed results to save context space
                # processed_entry["result_summary"] = f"Extracted text from file (first 500 chars): {extracted_cv_text[:500]}..." if extracted_cv_text else "No text extracted."
                # if "result" in processed_entry:
                #      del processed_entry["result"] # Remove large result
        elif tool_name == "scrape_website_to_markdown":
            # Remove the large 'result' content and args
            if "result" in processed_entry:
                # Keep a summary or status instead of the full content
                processed_entry["result_summary"] = "Scraped content (removed to save context space)"
                # Optionally add the URL from args for context
                if "args" in processed_entry and isinstance(processed_entry["args"], dict) and "url" in processed_entry["args"]:
                    processed_entry["source_url"] = processed_entry["args"]["url"]
                del processed_entry["result"]
            if "args" in processed_entry:
                del processed_entry["args"]

        elif tool_name == "add_text_to_vector_db_tool":
            # Remove the large 'args' content (text_content)
            if "args" in processed_entry:
                # The user specifically asked to remove 'args' entirely for this tool.
                del processed_entry["args"]
            # The result for add_text_to_vector_db_tool is usually small (status), so keep it.

        # For other tools, keep args and result as is.

        processed_executed_results.append(processed_entry)

    # Combine previous_context, processed_executed_results, and extracted_cv_text for the LLM
    combined_context_for_llm = f"Previous Agent Context: {previous_context if previous_context else 'None'}\n\nResults from Executing Input Chain of Action:\n{json.dumps(processed_executed_results, indent=2, default=str) if processed_executed_results else 'None'}"
    if extracted_cv_text:
        combined_context_for_llm += f"\n\nExtracted CV Content:\n{extracted_cv_text}"


    # --- Step 2: Query Vector DB for RAG context ---
    vector_db_context_str = "No relevant information found in Vector DB for this session."
    # Only attempt RAG if client and embedding function are provided
    if chroma_client and embedding_function:
        try:
            collection_name_for_rag = f"{session_id.replace('-', '_')}"
            # Increased num_results for RAG context
            rag_tool_args = {"query_text": user_input, "collection_name": collection_name_for_rag, "num_results": 10}
            print(f"Simplified CV Screening Agent: Querying Vector DB ({collection_name_for_rag}) for: '{user_input}'")

            # Ensure query_vector_db_tool is correctly invoked
            if 'query_vector_db_tool' in cv_screening_tools_map:
                # Use the internal tool invocation logic for RAG
                rag_results = await _invoke_tool_internal(
                    tool_name='query_vector_db_tool',
                    arguments={
                        "query_text": user_input,
                        "collection_name": collection_name_for_rag,
                    },
                    session_id=session_id,
                    chroma_client_instance=chroma_client,
                    embedding_func_instance=embedding_function
                )

                if rag_results and isinstance(rag_results, dict) and "results" in rag_results and rag_results["results"]:
                    vector_db_context_str = "\n".join([f"- {item.get('text', '')} (Source: {item.get('metadata', {}).get('source', 'N/A')})" for item in rag_results["results"]])
                elif rag_results and "error" in rag_results:
                    vector_db_context_str = f"Error querying Vector DB: {rag_results['error']}"
            else:
                vector_db_context_str = "query_vector_db_tool not found in cv_screening_tools_map."
            print(f"Simplified CV Screening Agent: Vector DB Context: {vector_db_context_str}...") # Log first 500 chars
        except Exception as e_rag:
            print(f"Simplified CV Screening Agent: Error during RAG: {e_rag}")
            vector_db_context_str = f"Could not retrieve context from Vector DB: {e_rag}"
    else:
        vector_db_context_str = "Vector DB client or embedding function not available for RAG."
        print(vector_db_context_str)


    # --- Step 3: Prepare prompt and invoke LLM for Answer and Plan Generation ---
    tool_descriptions_for_prompt = get_tool_descriptions_for_prompt(cv_screening_tools)

    # Fetch relevant DocType structures
    job_applicant_structure = await erpnext_get_doctype_structure.ainvoke({"doctype_name": "Job Applicant"})
    job_opening_structure = await erpnext_get_doctype_structure.ainvoke({"doctype_name": "Job Opening"})
    job_offer_structure = await erpnext_get_doctype_structure.ainvoke({"doctype_name": "Job Offer"})
    appointment_letter_structure = await erpnext_get_doctype_structure.ainvoke({"doctype_name": "Appointment Letter"})
    interview_structure = await erpnext_get_doctype_structure.ainvoke({"doctype_name": "Interview"})
    interview_feedback_structure = await erpnext_get_doctype_structure.ainvoke({"doctype_name": "Interview Feedback"})
    employee_referral_structure = await erpnext_get_doctype_structure.ainvoke({"doctype_name": "Employee Referral"})
    interview_type_structure = await erpnext_get_doctype_structure.ainvoke({"doctype_name": "Interview Type"})
    interview_round_structure = await erpnext_get_doctype_structure.ainvoke({"doctype_name": "Interview Round"})


    system_prompt_formatted = SIMPLIFIED_CV_SCREENING_AGENT_SYSTEM_PROMPT_TEMPLATE.format(
        agent_description=CV_SCREENING_AGENT_DESCRIPTION,
        user_question=user_input,
        previous_context=combined_context_for_llm,
        vector_db_context=vector_db_context_str,
        file_content=file_content if file_content else "None", # Raw content if passed directly
        file_processing_error=file_processing_error if file_processing_error else "None",
        job_applicant_doctype_structure=json.dumps(job_applicant_structure, indent=2, default=str),
        job_opening_doctype_structure=json.dumps(job_opening_structure, indent=2, default=str),
        job_offer_doctype_structure=json.dumps(job_offer_structure, indent=2, default=str),
        appointment_letter_doctype_structure=json.dumps(appointment_letter_structure, indent=2, default=str),
        interview_doctype_structure=json.dumps(interview_structure, indent=2, default=str),
        interview_feedback_doctype_structure=json.dumps(interview_feedback_structure, indent=2, default=str),
        employee_referral_doctype_structure=json.dumps(employee_referral_structure, indent=2, default=str),
        interview_type_doctype_structure=json.dumps(interview_type_structure, indent=2, default=str),
        interview_round_doctype_structure=json.dumps(interview_round_structure, indent=2, default=str),
        tool_descriptions=tool_descriptions_for_prompt,
    )

    print(f"--- CV Screening Agent System Prompt ---")
    print(system_prompt_formatted)
    print(f"---------------------------------------------------")

    if not llm: return {"error": "LLM not initialized for answer and plan generation."}

    final_messages = [SystemMessage(content=system_prompt_formatted), *history_messages, HumanMessage(content=user_input)]

    try:
        print("Simplified CV Screening Agent: Invoking LLM for answer and plan generation...")
        llm_response = await llm.ainvoke(final_messages)
        raw_llm_output_str = llm_response.content if hasattr(llm_response, 'content') else str(llm_response)
        print(f"Simplified CV Screening Agent: Raw LLM Output:\n{raw_llm_output_str}")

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


        # --- Step 3: Save user message and agent response to Vector DB ---
        if chroma_client and embedding_function:
            collection_name_for_saving = f"{session_id.replace('-', '_')}"
            try:
                # Save user message
                user_message_doc_id = f"{session_id}-user-1" # Simple unique ID
                user_message_metadata = {"source": "user", "session_id": session_id, "type": "conversation_history"}
                print(f"Simplified CV Screening Agent: Saving user message to Vector DB collection '{collection_name_for_saving}'...")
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
                print("Simplified CV Screening Agent: User message saved to Vector DB.")

                # Save agent response
                agent_response_doc_id = f"{session_id}-agent-2" # Simple unique ID
                agent_response_metadata = {"source": "agent", "session_id": session_id, "type": "conversation_history"}
                print(f"Simplified CV Screening Agent: Saving agent response to Vector DB collection '{collection_name_for_saving}'...")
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
                print("Simplified CV Screening Agent: Agent response saved to Vector DB.")

            except Exception as e_save_vdb:
                print(f"WARNING: Simplified CV Screening Agent: Failed to save conversation to Vector DB: {e_save_vdb}")
                # Continue execution even if saving fails

        # --- Step 4: Execute generated chain_of_action if allow_execute_generated_chain is True ---
        final_answer = answer_text
        final_chain_of_action = generated_plan
        final_previous_execution_context_summary = json.dumps(executed_input_results, default=str) + "..." if executed_input_results else "None"
        final_retrieved_vector_db_context_summary = vector_db_context_str + "..." if vector_db_context_str else "None"
        final_raw_llm_output = raw_llm_output_str

        if allow_execute_generated_chain and generated_plan:
            print(f"Simplified CV Screening Agent: allow_execute_generated_chain is True. Executing generated chain_of_action ({len(generated_plan)} steps)...")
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
                        # Check if the result is a list (from google_custom_search sequence)
                        if isinstance(tool_execution_result, list):
                            # Extend the executed_generated_results with the sequence
                            start_step_num = len(executed_generated_results) + 1
                            for j, seq_result in enumerate(tool_execution_result):
                                 seq_result_with_step = seq_result.copy()
                                 seq_result_with_step["step"] = start_step_num + j
                                 seq_result_with_step["type"] = "tool"
                                 executed_generated_results.append(seq_result_with_step)
                        else:
                            # If it's a single result, append as before
                            executed_generated_results.append({"step": len(executed_generated_results) + 1, "type": "tool", "name": step_name, "args": step_args, "result": tool_execution_result})

                    except Exception as e:
                        error_info = {"step": len(executed_generated_results) + 1, "type": "tool", "name": step_name, "args": step_args, "error": str(e), "traceback": traceback.format_exc()}
                        executed_generated_results.append(error_info)
                        print(f"Simplified CV Screening Agent: Error executing generated step {i+1}: {str(e)}")
                elif step_type == "agent":
                    print(f"Simplified CV Screening Agent: Encountered agent step '{step_name}' in generated chain. Skipping execution.")
                    executed_generated_results.append({"step": i + 1, "type": "agent", "name": step_name, "status": "skipped_by_agent", "detail": "Agent steps in generated chain are not executed by this agent."})
                elif step_type == "clarification":
                    print(f"Simplified CV Screening Agent: Encountered clarification step in generated chain. Skipping execution.")
                    executed_generated_results.append({"step": i + 1, "type": "clarification", "status": "skipped_by_agent", "detail": "Clarification steps in generated chain are not executed by this agent."})
                else:
                    print(f"Simplified CV Screening Agent: Encountered unknown step type '{step_type}' in generated chain. Skipping.")
                    executed_generated_results.append({"step": i + 1, "type": step_type, "status": "skipped_unknown_type", "detail": f"Unknown step type: {step_type}"})

            # After executing the generated chain, update the previous_execution_context_summary
            # Combine the original input execution results with the newly executed generated results
            combined_executed_results = executed_input_results + executed_generated_results
            final_previous_execution_context_summary = f"Results from Executing Input Chain:\n{json.dumps(executed_input_results, default=str)}...\n\nResults from Executing Generated Chain:\n{json.dumps(executed_generated_results, default=str)}..."

            # The answer and chain_of_action should reflect the state *after* execution.
            # For this agent, executing the generated chain means retrieving data.
            # The agent should then re-evaluate and potentially generate a new answer/plan based on the new data.
            # This would typically involve another LLM call with the updated context.
            # So, we return the *results* of the execution, not a new plan.
            # The 'answer' field can indicate that the chain was executed.
            final_answer += f"\nExecuted the generated chain of action. Results are available in the execution context."
            # final_chain_of_action = [] # Return an empty plan after execution

        return {
            "answer": final_answer,
            "chain_of_action": final_chain_of_action,
            "previous_execution_context_summary": final_previous_execution_context_summary,
            "retrieved_vector_db_context_summary": final_retrieved_vector_db_context_summary,
            "raw_llm_output": final_raw_llm_output
        }


    except Exception as e_llm:
        tb_str_llm = traceback.format_exc()
        return {"error": f"Error during LLM invocation or post-processing: {str(e_llm)}\n{tb_str_llm}"}