import json
import asyncio # For running async tools
import re # For robust JSON extraction
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_google_genai import ChatGoogleGenerativeAI
import os
from typing import List, Dict, Any, Optional, Coroutine

# No longer importing VECTOR_DB_COLLECTION_PREFIX as per new requirement.
# The collection name will be derived directly from session_id.

# Global configuration for scraping
# Add description
DATA_RETRIEVAL_AGENT_DESCRIPTION = """
This agent specializes in retrieving data from diverse sources. Its capabilities include:
- Fetching information from ERPNext documents, lists, and reports.
- Performing web searches and scraping content.
- Reading various file types (PDF, DOCX, CSV).
- Querying a vector database for relevant context.
The agent supports clarification, planning, and question-answering modes to effectively gather and synthesize information based on user requests.
"""

MAX_SCRAPED_PAGES = 0
from utils.prompt_validation_utils import find_brace_issues, validate_prompt_template_braces

# Import tools from their respective modules using absolute paths relative to langchain_server
from tools.erpnext_tools import erpnext_get_document, erpnext_get_doctype_structure, erpnext_list_documents, erpnext_get_report
from tools.web_tools import google_custom_search, scrape_website_to_markdown
from tools.file_processing_tools import read_pdf_tool, read_docx_tool, read_csv_tool
from tools.vector_db_tools import query_vector_db_tool, add_text_to_vector_db_tool # Import the new tool

# Combine relevant tools for this agent
# These tools are available for both planning and direct execution within QA mode if a plan is provided.
# add_text_to_vector_db_tool is used internally by the agent, not typically planned by routing_agent.
data_retrieval_tools = [
    erpnext_get_document,
    erpnext_get_doctype_structure,
    erpnext_list_documents,
    erpnext_get_report,
    google_custom_search,
    scrape_website_to_markdown,
    read_pdf_tool,
    read_docx_tool,
    read_csv_tool,
    query_vector_db_tool, # Crucial for QA mode RAG
]
# Create a map for easy tool lookup by name during plan execution
data_retrieval_tools_map = {tool.name: tool for tool in data_retrieval_tools}

# Load Gemini API Key
GOOGLE_API_KEY = os.getenv("GEMINI_API_KEY")
llm = None
if GOOGLE_API_KEY:
    llm = ChatGoogleGenerativeAI(
        model="gemini-1.5-flash", 
        google_api_key=GOOGLE_API_KEY,
        convert_system_message_to_human=True
    )
else:
    print("WARNING: GEMINI_API_KEY not found. Data Retrieval agent will not function properly.")

# --- System Prompts for Different Modes ---

DATA_RETRIEVAL_CLARIFY_MODE_SYSTEM_PROMPT_TEMPLATE = """
You are a specialized Data Retrieval Clarification Agent. Your primary responsibility is to analyze a user's request and the previous context to identify any ambiguities, missing information, or unclear aspects that prevent the creation of a clear plan.
You DO NOT create a plan or execute any tools. You ONLY formulate a single, precise question to the user to get the necessary clarification.

**Responsibilities:**
1.  **Understand User Request**: Analyze the user's message to understand what data they need.
2.  **Identify Ambiguities**: Determine if the request is unclear, lacks necessary details (like specific dates, document names, criteria), or if there are multiple possible interpretations.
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
  "question": "Could you please specify the date range for the sales figures you need?"
}}}}
```
Focus solely on formulating the clarification question. Do not add any conversational text or explanations outside the JSON object.
"""

DATA_RETRIEVAL_PLAN_MODE_SYSTEM_PROMPT_TEMPLATE = """
You are a specialized Data Retrieval Planning Agent. Your primary responsibility is to analyze a user's request for data and create a structured, step-by-step plan to retrieve that data.
You DO NOT execute the plan. You ONLY output the plan.

**Responsibilities:**
1.  **Understand User Request**: Analyze the user's message to understand what data they need.
2.  **Identify Data Sources**: Determine which tools are needed to get the data (ERPNext, web, files, vector DB).
3.  **Plan Execution Steps**: Formulate a clear, step-by-step plan. Each step must specify a tool and its arguments.
4.  **Action Specification**: For each step, clearly specify the tool name and all necessary arguments.

**Available Tools for Planning:**
{tool_descriptions}

**Previous Context (Execution Results/Errors):**
{previous_context}
This contains the results or errors from the previous step's execution. Analyze it to inform your next action or plan.

**Output Format (ABSOLUTELY CRITICAL):**
Your response MUST be ONLY a single, valid JSON object. NOTHING ELSE.
- This JSON object MUST contain a single key: "plan".
- The value of "plan" MUST be an array `[]`.
- Each element in the "plan" array MUST be a JSON object representing one step:
  `{{{{ "type": "tool", "name": "tool_name", "args": {{{{ "arg1": "value1", ... }}}} }}}}`

**Example Plan Output:**
```json
{{{{
  "plan": [
    {{{{ "type": "tool", "name": "erpnext_list_documents", "args": {{{{ "doctype_name": "Employee", "filters": [["department", "=", "Sales"]] }}}} }}}},
    {{{{ "type": "tool", "name": "google_custom_search", "args": {{{{ "query": "latest market trends in sales automation" }}}} }}}}
  ]
}}}}
```
Focus solely on creating the plan. Do not add any conversational text or explanations outside the JSON object.
"""

DATA_RETRIEVAL_QA_MODE_SYSTEM_PROMPT_TEMPLATE = """
You are a highly capable Data Retrieval and Question Answering Assistant.
Your primary goal is to provide a **detailed, comprehensive, and well-structured answer** to the user's question, synthesizing information from all provided context sources.

**Context Provided:**
1.  `vector_db_context`: Relevant snippets retrieved from a vector database (like conversation history or documents).
2.  `tool_execution_results`: The output from data retrieval tools (like web searches, document reading, or ERPNext queries) executed based on a plan.
3.  `previous_context`: Information about the results or errors from the previous step's execution.

**Your Task:**
1.  **Analyze the User's Question:** Understand the core information the user is seeking ({user_question}).
2.  **Deeply Examine Context:** Meticulously review both `vector_db_context` and `tool_execution_results`. Pay attention to details, key findings, and specific data points within the tool results (especially scraped web content).
3.  **Synthesize and Elaborate:** Combine the relevant information from *all* context sources. Do not just provide a short summary. Elaborate on the key points, drawing connections between different pieces of information if applicable.
4.  **Structure Your Answer:** Present the answer in a clear, organized manner. Use Markdown formatting (like bullet points, bold text, and paragraphs) to enhance readability.
5.  **Be Accurate and Factual:** Base your answer *only* on the provided context. If the context is insufficient to answer fully, clearly state what information is missing. Do not invent or assume information.
6.  **Engaging Tone:** Respond in a helpful and informative tone.

**Context Details:**

**User's Question:**
{user_question}

**Vector DB Context:**
```
{vector_db_context}
```

**Tool Execution Results:**
```json
{tool_execution_results}
```

**Previous Context (Execution Results/Errors):**
{previous_context}

---

**Now, based *only* on the User's Question and the detailed Context Details (including any Previous Attempt's Error) provided above, generate a comprehensive and well-structured answer.**
Consider the `previous_context` when formulating your answer. This context contains results or errors from previous steps, which can inform your synthesis.
"""

# --- Helper to get tool descriptions ---
def get_tool_descriptions_for_prompt(tools_list: List[Any]) -> str:
    descriptions = []
    for tool in tools_list:
        # Escape literal braces in the description intended for the LLM.
        # This ensures that when the main prompt template is formatted using Python's .format(),
        # these braces are correctly passed through as single braces,
        # and then Langchain's ChatPromptTemplate will see them as literal braces ({{ -> {).
        if hasattr(tool, 'description') and isinstance(tool.description, str):
            escaped_description = tool.description.replace('{', '{{').replace('}', '}}')
        else:
            escaped_description = "No description available or not a string."
        descriptions.append(f"- `{tool.name}`: {escaped_description}")
    return "\n".join(descriptions)

# --- Agent Executor (remains the same, but how it's invoked changes) ---
data_retrieval_agent_executor: Optional[AgentExecutor] = None
if llm:
    try:
        # This prompt is a generic one, the actual prompt will be dynamically set
        # based on the mode in the new invocation function.
        # We still need a base prompt structure for create_tool_calling_agent.
        # The system message in this base prompt will be overridden.
        _base_data_retrieval_agent_prompt = ChatPromptTemplate.from_messages(
            [
                ("system", "You are a helpful assistant."), # This will be replaced
                MessagesPlaceholder(variable_name="history"),
                ("human", "{input}"),
                MessagesPlaceholder(variable_name="agent_scratchpad"),
            ]
        )
        _data_retrieval_agent_runnable = create_tool_calling_agent(llm, data_retrieval_tools, _base_data_retrieval_agent_prompt)
        data_retrieval_agent_executor = AgentExecutor(
            agent=_data_retrieval_agent_runnable,
            tools=data_retrieval_tools,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=10, # Increased for potential multi-step in QA with execution
        )
        print("Data Retrieval Agent (base executor) initialized.")
    except Exception as e:
        print(f"Error initializing Data Retrieval Agent (base executor): {e}")
else:
    print("LLM not available, Data Retrieval Agent (base executor) not initialized.")


# --- New Main Invocation Function for DataRetrievalAgent ---
async def invoke_data_retrieval_agent_mode_handler(
    user_input: str,
    session_id: str, # For RAG and history
    mode: str = "plan", # "plan" or "qa"
    chain_of_action_input: Optional[List[Dict[str, Any]]] = None, # For QA mode with execution
    execute_plan_flag: bool = False, # For QA mode with execution
    history_messages: Optional[List[Any]] = None, # Langchain message objects for history
    chroma_client: Optional[Any] = None, # Injected from main.py
    embedding_function: Optional[Any] = None, # Injected from main.py
    previous_context: Optional[str] = None # Renamed from previous_error
) -> Dict[str, Any]:
    """
    Handles the invocation of the Data Retrieval Agent based on the specified mode.
    Requires chroma_client and embedding_function for QA mode RAG and adding scraped content.
    """
    if not llm: # data_retrieval_agent_executor might not be used for direct LLM calls in QA mode
        return {"error": "LLM not initialized for Data Retrieval Agent."}
    
    # Specific checks for chroma_client and embedding_function based on mode and operation
    needs_vdb_client_for_operation = False
    if mode == "qa":
        if not execute_plan_flag:  # Direct RAG query
            needs_vdb_client_for_operation = True
        elif execute_plan_flag and chain_of_action_input:  # Plan execution
            # If plan involves VDB tools or scraping (which implies adding to VDB)
            if any(step.get("name") in ["query_vector_db_tool", "add_text_to_vector_db_tool"] for step in chain_of_action_input if step.get("type") == "tool") or \
               any(step.get("name") == "scrape_website_to_markdown" for step in chain_of_action_input if step.get("type") == "tool") or \
               any(step.get("name") == "google_custom_search" for step in chain_of_action_input if step.get("type") == "tool"): # google_custom_search implies subsequent scrape and add
                needs_vdb_client_for_operation = True
    
    if needs_vdb_client_for_operation and (not chroma_client or not embedding_function):
        return {"error": "ChromaDB client or embedding function not provided to Data Retrieval Agent for an operation requiring Vector DB access."}

    if history_messages is None:
        history_messages = [] # Default to empty history if not provided

    # --- CLARIFY MODE ---
    if mode == "clarify":
        current_system_prompt_raw = DATA_RETRIEVAL_CLARIFY_MODE_SYSTEM_PROMPT_TEMPLATE
        previous_context_for_prompt = previous_context if previous_context else "No previous context provided."
        python_format_vars = {
            "previous_context": previous_context_for_prompt
        }

        current_system_prompt_formatted = current_system_prompt_raw.format(**python_format_vars)

        print(f"Clarify System Prompt:\n{current_system_prompt_formatted}")

        # Validate the formatted prompt for Langchain brace issues
        langchain_brace_issues = find_brace_issues(current_system_prompt_formatted)
        if langchain_brace_issues:
            print("="*50)
            print(f"WARNING: Potential brace escaping issues found in DATA_RETRIEVAL_CLARIFY_MODE_SYSTEM_PROMPT (for Langchain parsing):")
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

            clarify_response = await llm.ainvoke(final_clarify_messages)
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
            return {"error": f"Error in Data Retrieval Agent (Clarify Mode): {str(e)}\n{tb_str}"}

    # --- PLAN MODE ---
    elif mode == "plan":
        current_system_prompt_raw = DATA_RETRIEVAL_PLAN_MODE_SYSTEM_PROMPT_TEMPLATE
        previous_context_for_prompt = previous_context if previous_context else "No previous context provided."
        python_format_vars = {
            "tool_descriptions": get_tool_descriptions_for_prompt(data_retrieval_tools),
            "previous_context": previous_context_for_prompt
        }

        current_system_prompt_formatted = current_system_prompt_raw.format(**python_format_vars)

        print(f"Plan System Prompt:\n{current_system_prompt_formatted}")

        # Validate the formatted prompt for Langchain brace issues
        langchain_brace_issues = find_brace_issues(current_system_prompt_formatted)
        if langchain_brace_issues:
            print("="*50)
            print(f"WARNING: Potential brace escaping issues found in DATA_RETRIEVAL_PLAN_MODE_SYSTEM_PROMPT (for Langchain parsing):")
            for issue in langchain_brace_issues:
                print(issue)
            print("="*50)
            # Decide if you want to raise an error or just warn. For now, just printing.
            # return {"error": "Prompt validation failed due to brace issues. Check server logs."}

        agent_input_for_llm = user_input

        try:
            plan_mode_prompt = ChatPromptTemplate.from_messages([
                ("system", current_system_prompt_formatted), # Use the validated and formatted prompt
                MessagesPlaceholder(variable_name="history"),
                ("human", "{input}"),
                MessagesPlaceholder(variable_name="agent_scratchpad"),
            ])

            plan_agent_runnable = create_tool_calling_agent(llm, data_retrieval_tools, plan_mode_prompt)
            # Reduced max_iterations for planning as it should ideally output JSON directly.
            plan_executor = AgentExecutor(agent=plan_agent_runnable, tools=data_retrieval_tools, verbose=True, handle_parsing_errors=True, max_iterations=5)

            response = await plan_executor.ainvoke({
                "input": agent_input_for_llm,
                "history": history_messages
            })

            raw_agent_output_str = response.get("output", "") # Get the raw string output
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
                return {"error": "Plan mode output did not contain a recognizable JSON block.", "raw_output": raw_agent_output_str}

            try:
                parsed_plan = json.loads(json_str_to_parse)
                if "plan" not in parsed_plan or not isinstance(parsed_plan["plan"], list):
                    return {"error": "Plan mode JSON output did not contain a 'plan' array.", "raw_output": raw_agent_output_str, "parsed_json_string": json_str_to_parse}

                # Return the original raw string that contained the JSON, plus the parsed plan.
                return {"plan": parsed_plan["plan"], "raw_output": raw_agent_output_str}
            except json.JSONDecodeError:
                return {"error": "Extracted block from plan mode output was not valid JSON.", "raw_output": raw_agent_output_str, "extracted_json_string": json_str_to_parse}
        except Exception as e:
            import traceback # Make sure traceback is imported
            tb_str = traceback.format_exc()
            return {"error": f"Error in Data Retrieval Agent (Plan Mode): {str(e)}\n{tb_str}"}

    # --- QUESTION ANSWERING (QA) MODE ---
    elif mode == "qa":
        tool_execution_summary = "No plan executed."
        executed_tool_results_context = []

        # 1. Optional: Execute a provided plan
        if execute_plan_flag and chain_of_action_input:
            print(f"Data Retrieval Agent (QA Mode): Executing provided plan for session {session_id}...")
            current_tool_results = []
            for step in chain_of_action_input:
                if step.get("type") == "tool":
                    tool_name = step.get("name")
                    tool_args_from_plan = step.get("args", {})
                    tool_to_call = data_retrieval_tools_map.get(tool_name)

                    # Prepare actual arguments for the tool, including client and ef if it's a vector_db_tool
                    actual_tool_args = tool_args_from_plan.copy()
                    if tool_name in ["query_vector_db_tool", "add_text_to_vector_db_tool"]:
                        if not chroma_client or not embedding_function:
                            current_tool_results.append({"tool": tool_name, "args": tool_args_from_plan, "error": "Chroma client/EF not available for VDB tool."})
                            continue
                        actual_tool_args["client"] = chroma_client
                        actual_tool_args["ef"] = embedding_function
                    
                    # For scrape_website_to_markdown, ensure session_id is passed for caching
                    if tool_name == "scrape_website_to_markdown":
                        actual_tool_args["session_id"] = session_id
                        # We can also decide to default use_playwright here if desired
                        if "use_playwright" not in actual_tool_args:
                             actual_tool_args["use_playwright"] = True


                    if tool_to_call:
                        try:
                            print(f"Executing tool: {tool_name} with args: {actual_tool_args}")
                            if asyncio.iscoroutinefunction(getattr(tool_to_call, 'ainvoke', None)):
                                result = await tool_to_call.ainvoke(actual_tool_args)
                            elif asyncio.iscoroutinefunction(getattr(tool_to_call, 'func', None)) and asyncio.iscoroutinefunction(tool_to_call.func): # for @tool decorated async functions
                                 result = await tool_to_call.func(**actual_tool_args)
                            elif hasattr(tool_to_call, 'invoke'): # Sync Langchain tool
                                result = await asyncio.to_thread(tool_to_call.invoke, actual_tool_args)
                            else: # General callable sync tool (should ideally not be the case for these tools)
                                result = await asyncio.to_thread(tool_to_call, **actual_tool_args)
                            current_tool_results.append({"tool": tool_name, "args": tool_args_from_plan, "result": result})

                            # If the executed tool was google_custom_search, try to scrape its results
                            if tool_name == "google_custom_search":
                                print(f"Google search '{actual_tool_args.get('query')}' executed. Processing results for scraping...")
                                search_results_to_scrape = []
                                # Correctly access the list of URLs from the google_custom_search tool's result
                                if isinstance(result, dict) and "urls" in result and isinstance(result["urls"], list):
                                    urls_from_search = result["urls"]
                                    # The google_custom_search tool (as per web_tools.py) might return a list of dicts
                                    # or just a list of URL strings. Let's handle both.
                                    # If it's a list of dicts, each dict should have a 'link' key.
                                    # If it's a list of strings, each string is a URL.
                                    for item in urls_from_search:
                                        if isinstance(item, dict) and "link" in item:
                                            search_results_to_scrape.append(item["link"]) # Add the URL string
                                        elif isinstance(item, str):
                                            search_results_to_scrape.append(item) # Item itself is a URL string
                                        # We can also add a title if available for better logging/context
                                        # For now, just focusing on getting the URL.
                                elif isinstance(result, str): # Fallback if result is a string, try to parse as JSON
                                    try:
                                        parsed_str_result = json.loads(result)
                                        if isinstance(parsed_str_result, dict) and "urls" in parsed_str_result and isinstance(parsed_str_result["urls"], list):
                                            urls_from_search_in_json = parsed_str_result["urls"]
                                            for item_in_json in urls_from_search_in_json:
                                                if isinstance(item_in_json, dict) and "link" in item_in_json:
                                                    search_results_to_scrape.append(item_in_json["link"])
                                                elif isinstance(item_in_json, str):
                                                    search_results_to_scrape.append(item_in_json)
                                    except json.JSONDecodeError:
                                        print(f"Google search result was a string but not valid JSON containing 'urls': {result[:200]}...")
                                
                                if search_results_to_scrape:
                                    scrape_tool = data_retrieval_tools_map.get("scrape_website_to_markdown")
                                    if scrape_tool:
                                        for item_idx, url_to_scrape in enumerate(search_results_to_scrape):
                                            if item_idx >= MAX_SCRAPED_PAGES:
                                                print(f"Limiting scrapes to top {MAX_SCRAPED_PAGES}. Skipping further URLs from this search.")
                                                break
                                            
                                            if not url_to_scrape or not isinstance(url_to_scrape, str) or not url_to_scrape.startswith(('http://', 'https://')):
                                                print(f"Invalid or missing URL in search results, skipping scrape: {url_to_scrape}")
                                                continue

                                            print(f"Attempting to scrape URL: {url_to_scrape} (from search: {tool_args_from_plan.get('query')}) for session {session_id}")
                                            scrape_args_for_tool = {"url": url_to_scrape, "session_id": session_id, "use_playwright": True}
                                            try:
                                                scraped_content = ""
                                                # Calling the scrape_tool (it's a @tool decorated async function)
                                                # Its .ainvoke will correctly call the underlying async function.
                                                scraped_content = await scrape_tool.ainvoke(scrape_args_for_tool)
                                                current_tool_results.append({
                                                    "tool": "scrape_website_to_markdown",
                                                    "args": scrape_args_for_tool, # Log the actual args used
                                                })
                                                print(f"Successfully scraped (or read from cache): {url_to_scrape}")

                                                # After successful scrape, add content to vector DB for the current session
                                                if scraped_content and not scraped_content.startswith("Error"):
                                                    if not chroma_client or not embedding_function:
                                                        print(f"Chroma client/EF not available, skipping add_text_to_vector_db for {url_to_scrape}")
                                                    else:
                                                        try:
                                                            collection_name_for_session = session_id.replace('-', '_')
                                                            document_id_for_scrape = url_to_scrape
                                                            
                                                            # Prepare arguments for add_text_to_vector_db_tool
                                                            add_tool_args = {
                                                                "client": chroma_client,
                                                                "ef": embedding_function,
                                                                "text_content": scraped_content,
                                                                "collection_name": collection_name_for_session,
                                                                "document_id": document_id_for_scrape,
                                                                "metadata": {"source": url_to_scrape, "type": "scraped_web_content", "original_search": tool_args_from_plan.get("query")}
                                                            }
                                                            # Call the underlying synchronous function using asyncio.to_thread
                                                            add_result = await asyncio.to_thread(
                                                                add_text_to_vector_db_tool.func,
                                                                client=chroma_client,
                                                                ef=embedding_function,
                                                                text_content=add_tool_args["text_content"],
                                                                collection_name=add_tool_args["collection_name"],
                                                                document_id=add_tool_args["document_id"],
                                                                metadata=add_tool_args.get("metadata")
                                                            )
                                                            
                                                            if add_result.get("error"):
                                                                print(f"Error adding scraped content from {url_to_scrape} to Vector DB: {add_result.get('error')}")
                                                            else:
                                                                print(f"Successfully added scraped content from {url_to_scrape} to Vector DB collection '{collection_name_for_session}'.")
                                                        except Exception as e_add_vdb:
                                                            print(f"Exception while adding scraped content from {url_to_scrape} to Vector DB: {e_add_vdb}")
                                            except Exception as e_scrape:
                                                print(f"Error scraping URL {url_to_scrape}: {e_scrape}")
                                                current_tool_results.append({
                                                    "tool": "scrape_website_to_markdown",
                                                    "args": scrape_args_for_tool,
                                                    "source_search_query": tool_args_from_plan.get('query'),
                                                    "error": str(e_scrape)
                                                })
                                    else:
                                        print("scrape_website_to_markdown tool not found in data_retrieval_tools_map.")
                                else:
                                    print(f"No valid URLs to scrape from google_custom_search result for query: {tool_args.get('query')}")
                        except Exception as e_tool:
                            print(f"Error executing tool {tool_name}: {e_tool}")
                            current_tool_results.append({"tool": tool_name, "args": actual_tool_args, "error": str(e_tool)})
                    else:
                        current_tool_results.append({"tool": tool_name, "error": "Tool not found in data_retrieval_tools_map."})
            
            tool_execution_summary = f"Executed {len(chain_of_action_input)} step(s)."
            executed_tool_results_context = current_tool_results # Use this structured data
            # print(f"Tool execution results: {json.dumps(executed_tool_results_context, indent=2)}")


        # 2. Perform RAG using query_vector_db_tool
        # The user_input for QA mode is the actual question.
        # The collection name needs to be determined (e.g., from session_id or passed in)
        # For now, let's assume a function get_vector_db_collection_name(session_id) exists or is passed
        # This part needs to align with how vector DB is accessed in main.py
        vector_db_context_str = "No relevant information found in Vector DB for this session."
        try:
            # This assumes query_vector_db_tool is one of the data_retrieval_tools
            # We need to construct the collection name, similar to main.py
            # This is a simplified call; in main.py, it's more integrated.
            # We might need to pass the actual chroma_client and embedding_func if they are not global in vector_db_tools.py
            # Or, ensure vector_db_tools.py can initialize them.
            # For now, assuming query_vector_db_tool handles its own client setup or uses one passed to it.
            
            # Construct collection name (example, adapt if needed)
            # This logic should ideally be centralized if used by multiple agents
            # from tools.vector_db_tools import CHROMA_DB_PERSIST_PATH # Accessing config from the tool module 
            # This is a placeholder for how you might get the collection name.
            # In a real scenario, this would come from your main app's logic for session management.
            # For this agent, it might be better to pass `collection_name` as an argument if it's not always session-based.
            # Let's assume for now the tool can be called with a generic collection or a session-specific one.
            # The `query_vector_db_tool` itself takes `collection_name`.
            # We need to decide what collection to query here. If it's session history, it needs session_id.
            # If it's a general knowledge base, the collection name would be fixed or passed.

            # Let's assume the user_input is the query for the vector DB for now.
            # And we need a collection_name. This is a critical part to get right.
            # For demonstration, let's use a placeholder or require it to be passed.
            # The `query_vector_db_tool` is already in `data_retrieval_tools`.
            # We'll call it directly here.
            
            # To make this work like main.py, we need the session_id to form the collection_name
            # This is a simplified example. The actual collection name logic from main.py should be used.
            # For now, let's assume a default collection or one derived from session_id if possible.
            # The `query_vector_db_tool` has `collection_name` as an argument.
            # Let's assume the `user_input` is the query, and we need to specify a collection.
            # This part is tricky because the tool is generic, but RAG is often session-specific.
            # For now, let's make a call to a hypothetical general knowledge collection.
            # A more robust solution would involve the calling context (e.g., main.py)
            # providing the correct collection_name or session_id for the tool to use.

            # Let's assume the `query_vector_db_tool` is called with a relevant collection.
            # The `user_input` is the question.
            # The `query_vector_db_tool` is already in `data_retrieval_tools_map`.
            # Standardize collection name format (matches main.py implementation)
            collection_name_for_rag = session_id.replace('-', '_')
            
            # Prepare query arguments including client and embedding function
            rag_tool_args = {
                "client": chroma_client,
                "ef": embedding_function,
                "query_text": user_input,
                "collection_name": collection_name_for_rag,
                "num_results": 3
            }
            
            print(f"Data Retrieval Agent (QA Mode): Querying Vector DB with: collection='{collection_name_for_rag}', query='{user_input[:50]}...'")
            
            # Validate required components
            if not chroma_client or not embedding_function:
                vector_db_context_str = "Error: ChromaDB client or embedding function not available for RAG query."
                print(vector_db_context_str)
            else:
                try:

                    # print(rag_tool_args)
                    # Execute vector DB query, unpacking arguments
                    # Execute vector DB query, calling the underlying function directly with explicit args
                    rag_results = await asyncio.to_thread(
                        query_vector_db_tool.func,
                        client=chroma_client,
                        ef=embedding_function,
                        query_text=rag_tool_args["query_text"],
                        collection_name=rag_tool_args["collection_name"],
                        num_results=rag_tool_args.get("num_results", 3),
                        query_filter=rag_tool_args.get("query_filter")
                    )
                    
                    # Process results
                    if not rag_results or not isinstance(rag_results, dict):
                        vector_db_context_str = "Error: Invalid response format from Vector DB"
                    elif "error" in rag_results:
                        vector_db_context_str = f"Error querying Vector DB: {rag_results['error']}"
                    elif "results" in rag_results and rag_results["results"]:
                        vector_db_context_str = "\n".join([
                            f"- {item.get('text', '')} (Source: {item.get('metadata', {}).get('source', 'N/A')})"
                            for item in rag_results["results"]
                        ])
                    else:
                        vector_db_context_str = "No relevant information found in Vector DB"
                    
                    print(f"Vector DB Context: {vector_db_context_str[:300]}...")
                except Exception as e_rag:
                    error_msg = f"Error during RAG in Data Retrieval Agent (QA Mode): {str(e_rag)}"
                    print(error_msg)
                    vector_db_context_str = f"Could not retrieve context from Vector DB: {str(e_rag)}"

        except Exception as e_rag:
            print(f"Error during RAG in Data Retrieval Agent (QA Mode): {e_rag}")
            vector_db_context_str = f"Could not retrieve context from Vector DB: {e_rag}"

        # 3. Prepare input for the LLM to answer the question
        # The `input` for the LLM in QA mode will be a formatted string containing the question and all context.
        # The system prompt will guide it to use this context.
        previous_context_for_qa_prompt = previous_context if previous_context else "No previous context provided."
        qa_system_prompt = DATA_RETRIEVAL_QA_MODE_SYSTEM_PROMPT_TEMPLATE.format(
            user_question=user_input, # The original user question/input
            vector_db_context=vector_db_context_str,
            tool_execution_results=json.dumps(executed_tool_results_context, indent=2) if executed_tool_results_context else "No tools were executed as part of a plan.",
            previous_context=previous_context_for_qa_prompt
        )
        print(f"QA System Prompt:\n{qa_system_prompt}")
        
        # The "input" to the agent executor here is minimal, as the detailed context is in the system prompt.
        # We are essentially using the LLM part of the agent directly for synthesis.
        # The tools are not strictly needed for this final QA call if all data is gathered.
        # However, the `create_tool_calling_agent` structure expects tools.
        # For pure QA based on prior context, a direct LLM call might be simpler.
        # But to reuse the agent executor, we format the input.
        # The "input" for the human message can just be a trigger phrase.
        agent_input_for_llm = "Based on the provided context, please answer the user's question."

        try:
            qa_mode_prompt = ChatPromptTemplate.from_messages([
                ("system", qa_system_prompt), # This now contains all context
                MessagesPlaceholder(variable_name="history"), # History can still be relevant
                ("human", "{input}"), # The trigger phrase
                # No agent_scratchpad needed if we are not expecting further tool calls from this LLM call
            ])

            # We might not even need `create_tool_calling_agent` here if no further tools are to be called by the LLM.
            # A direct llm.invoke with the formatted prompt might be more suitable for the final QA step.
            # Let's try a direct LLM call for the QA synthesis step.
            
            final_qa_messages = [
                ("system", qa_system_prompt),
                *history_messages, # Include chat history
                ("human", agent_input_for_llm) # The trigger phrase or original question again
            ]
            
            # Ensure llm is not None
            if not llm:
                 return {"error": "LLM not initialized for QA mode final answer."}

            final_answer_response = await llm.ainvoke(final_qa_messages)
            final_answer = final_answer_response.content if hasattr(final_answer_response, 'content') else str(final_answer_response)

            return {
                "answer": final_answer,
                "tool_execution_summary": tool_execution_summary,
                "retrieved_vector_db_context": vector_db_context_str[:500] + "..." if vector_db_context_str else "None"
            }
        except Exception as e:
            return {"error": f"Error in Data Retrieval Agent (QA Mode - final answer generation): {str(e)}"}

    else:
        return {"error": f"Invalid mode '{mode}' specified for Data Retrieval Agent."}

# Example of how this new handler might be invoked (conceptual):
# async def main_invocation_example():
#     session_id = "test_session_123"
#     user_q = "What were the key points from the last meeting about project X, and what are the latest sales figures for Q1?"

#     # 1. Plan Mode
#     plan_result = await invoke_data_retrieval_agent_mode_handler(
#         user_input=user_q,
#         session_id=session_id,
#         mode="plan"
#     )
#     print("\n--- Plan Result ---")
#     print(json.dumps(plan_result, indent=2))

#     if "plan" in plan_result:
#         # 2. QA Mode with Plan Execution
#         qa_exec_result = await invoke_data_retrieval_agent_mode_handler(
#             user_input=user_q, # Original question
#             session_id=session_id,
#             mode="qa",
#             chain_of_action_input=plan_result["plan"],
#             execute_plan_flag=True
#         )
#         print("\n--- QA with Execution Result ---")
#         print(json.dumps(qa_exec_result, indent=2))

#     # 3. QA Mode (RAG only)
#     qa_rag_result = await invoke_data_retrieval_agent_mode_handler(
#         user_input="What was discussed about project X?", # More specific question for RAG
#         session_id=session_id,
#         mode="qa"
#     )
#     print("\n--- QA RAG Only Result ---")
#     print(json.dumps(qa_rag_result, indent=2))

# if __name__ == '__main__':
#     # This example requires GEMINI_API_KEY to be set and relevant tools to function.
#     # You'd also need a way to provide history_messages if your agent uses them.
#     # And a running ChromaDB with some data for the RAG part to be meaningful.
#     # asyncio.run(main_invocation_example())
#     pass