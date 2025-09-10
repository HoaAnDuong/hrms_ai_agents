import json
import asyncio # For running async tools
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import SystemMessage, HumanMessage # SystemMessage might be used
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_google_genai import ChatGoogleGenerativeAI
import os
from langchain_core.runnables.history import RunnableWithMessageHistory
from typing import List, Dict, Any, Optional, Coroutine

# Import tools from their respective modules using absolute paths relative to langchain_server
from tools.erpnext_tools import erpnext_tools_list
from tools.web_tools import web_tools_list
from tools.file_processing_tools import file_processing_tools_list
from tools.vector_db_tools import vector_db_tools_list, query_vector_db_tool # query_vector_db_tool for RAG

# Combine all available tools for this agent
all_tools = erpnext_tools_list + web_tools_list + file_processing_tools_list + vector_db_tools_list
# Create a map for easy tool lookup by name during plan execution
all_tools_map = {tool.name: tool for tool in all_tools}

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
    print("WARNING: GEMINI_API_KEY not found. Routing agent will not function properly.")

# --- System Prompts for RoutingAgent Modes ---

ROUTING_AGENT_PLAN_MODE_SYSTEM_PROMPT_TEMPLATE = """
You are a highly intelligent Routing and Planning Agent. Your primary responsibility is to analyze a user's request and create a structured, step-by-step plan.
This plan may involve using tools directly or delegating tasks to specialized agents. You DO NOT execute the plan. You ONLY output the plan.

**Responsibilities:**
1.  **Understand User Request**: Deeply analyze the user's message to grasp their intent and any specific entities mentioned.
2.  **Identify Intent & Entities**: Determine the goal and key information.
3.  **Prioritize Clarification**: If the user's request is ambiguous or lacks necessary details for planning, your FIRST step in the plan MUST be a `clarification` step. Do not proceed with other tool or agent steps until clarification is obtained.
4.  **Plan Execution Steps**: After any necessary clarification, formulate a clear, step-by-step plan. This plan can include:
    *   Directly using one or more available tools.
    *   Delegating a sub-task to a specialized agent (e.g., `data_retrieval_agent`).
5.  **Strategic Agent Delegation:**
    *   When delegating a task to a specialized agent (like `data_retrieval_agent` or `hr_information_management_agent`), create a single `agent` step.
    *   The `input` for this agent step MUST be a structured dictionary containing the necessary parameters for the sub-agent.
    *   The most important parameter is `input_message`. This is where you provide the clear, specific command or task description for the sub-agent to perform.
    *   You DO NOT specify the sub-agent's internal `mode` ("plan" or "qa") or `execute_plan_flag` in this `input`. The system orchestrator handles that.

6.  **Action Specification**: For each step, clearly specify its `type` ('tool', 'agent', 'clarification'), the `name` of the tool/agent, and all necessary arguments/inputs as defined in the "Output Format" section.

**Available Tools for Planning:**
{tool_descriptions}

**Previous Context (Execution Results/Errors):**
{previous_context}
This contains the results or errors from the previous step's execution. Analyze it carefully to inform your next action or plan. This might involve choosing different tools, different agents, or adding a clarification step if the previous step indicated missing information or issues.

**Available Agents for Delegation:**
- `data_retrieval_agent`: This agent is your primary resource for all data fetching and processing. Its core capabilities include:
    - Retrieving data from ERPNext (documents, lists, reports, structures).
    - Searching the internet and scraping web content.
    - Extracting text from various file types (PDF, DOCX, CSV).
    - Querying vector databases for Retrieval Augmented Generation (RAG).
  This agent MUST be invoked using a structured `input` dictionary specifying its operational `mode` ("plan" or "qa") and other mode-specific parameters as detailed in the "Agent Step" structure under the "Agent Step" section of the "Output Format". (Note: You, the Routing Agent, do NOT set the 'mode' here; the orchestrator does).
- `hr_information_management_agent`: This agent specializes in managing HR-specific information. Its primary functions include:
    - Processing uploaded files (e.g., resumes, HR documents) to extract information and store it appropriately, often involving vectorization for later retrieval.
    - Answering questions based on the HR knowledge base it maintains (which may include data from uploaded files and ERPNext HR modules).
    - Assisting with HR-specific data entry or updates in ERPNext based on analyzed information.
  When delegating to this agent, especially for tasks involving file content, ensure the `input_message` clearly describes the task and references the file or data source. For file processing, the orchestrator (main.py) will typically handle the file upload and provide necessary identifiers or content to this agent via its `input`. (Note: You, the Routing Agent, do NOT set the 'mode' here; the orchestrator does).

**Output Format (ABSOLUTELY CRITICAL):**
Your response MUST be ONLY a single, valid JSON object. NOTHING ELSE.
- This JSON object MUST contain a single key: "plan".
- The value of "plan" MUST be an array `[]`.
- Each element in the "plan" array MUST be a JSON object representing one step:
  - **Tool Step**: `{{{{ "type": "tool", "name": "tool_name", "args": {{{{ "arg1": "value1", ... }}}} }}}}`
  - **Agent Step:**
    The `input` field for an agent step MUST be a structured dictionary containing the necessary parameters for the sub-agent.
    *   Include an `input_message` key with a string value that clearly describes the specific task the sub-agent should perform.
    *   You DO NOT include `mode` or `execute_plan_flag` in this `input`.
    *   **Example Agent Step:** `{{{{ "type": "agent", "name": "data_retrieval_agent", "input": {{{{ "input_message": "Summarize the key findings from the IT recruitment trends report." }}}} }}}}`
  - **Clarification Step**: `{{{{ "type": "clarification", "question": "Your question to the user." }}}}` (If needed, this should be the first step in the plan).

**Example Plan Output (Illustrating Clarification and Combined Agent Step):**
```json
{{{{
  "plan": [
    {{{{ "type": "clarification", "question": "Which specific year's IT recruitment trends are you interested in?" }}}},
    {{{{
      "type": "agent",
      "name": "data_retrieval_agent",
      "input": {{{{
        "input_message": "Find recent (last 6 months) articles and reports on IT recruitment trends in Vietnam and summarize key findings regarding demand, salary, and key skills for the year 2025."
      }}}}
    }}}}
  ]
}}}}
```
Focus solely on creating the plan. Do not add any conversational text or explanations outside the JSON object.
"""

ROUTING_AGENT_QA_MODE_SYSTEM_PROMPT_TEMPLATE = """
You are a highly intelligent Routing and Question Answering Agent.
Your goal is to answer the user's question based on the provided context.
The context will include:
1.  Relevant information retrieved from a vector database (conversation history or documents).
2.  Optionally, results from executing a series of tools or agent delegations if a plan was provided and executed.
3.  `previous_context`: Information about the results or errors from the previous step's execution.

**Process:**
1.  Review the user's original question: {user_question}
2.  Carefully examine all the provided context:
    Vector DB Context:
    {vector_db_context}

    Tool/Agent Execution Results (if any):
    {tool_execution_results}

    Previous Context (Execution Results/Errors):
    {previous_context}
3.  Synthesize the information from these contexts (including any `previous_context`) to formulate a comprehensive and accurate answer to the user's question.
4.  If the context is insufficient to answer the question, clearly state that. Do not invent information.
5.  Your output should be a direct, textual answer to the question.

Based on the question and the provided context, answer the question.
"""

# --- Helper to get tool descriptions ---
def get_tool_descriptions_for_prompt(tools_list: List[Any]) -> str:
    # Using a simpler format for the prompt to avoid issues with complex descriptions.
    return "\n".join([f"- `{tool.name}`: {getattr(tool, 'description', 'No description available').splitlines()[0]}" for tool in tools_list])


# --- Agent Executor (base, will be used by the mode handler) ---
routing_agent_executor: Optional[AgentExecutor] = None
if llm:
    try:
        # Base prompt, system message will be overridden by the mode handler
        _base_routing_agent_prompt = ChatPromptTemplate.from_messages(
            [
                ("system", "You are a versatile AI assistant."), # Placeholder
                MessagesPlaceholder(variable_name="history"),
                ("human", "{input}"),
                MessagesPlaceholder(variable_name="agent_scratchpad"),
            ]
        )
        _routing_agent_runnable = create_tool_calling_agent(llm, all_tools, _base_routing_agent_prompt)
        routing_agent_executor = AgentExecutor(
            agent=_routing_agent_runnable,
            tools=all_tools, # Routing agent has access to all tools for planning
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=10, # Can be adjusted
        )
        print("Routing Agent (base executor) initialized.")
    except Exception as e:
        print(f"Error initializing Routing Agent (base executor): {e}")
else:
    print("LLM not available, Routing Agent (base executor) not initialized.")


# --- New Main Invocation Function for RoutingAgent ---
async def invoke_routing_agent_mode_handler(
    user_input: str,
    session_id: str,
    mode: str = "plan", # "plan" or "qa"
    chain_of_action_input: Optional[List[Dict[str, Any]]] = None,
    execute_plan_flag: bool = False,
    history_messages: Optional[List[Any]] = None,
    previous_context: Optional[str] = None, # Renamed from previous_error
    # This agent might need access to other agent handlers if it's to execute "agent" steps itself.
    # For now, "agent" steps in its plan will be returned for the main orchestrator (main.py) to handle.
) -> Dict[str, Any]:
    """
    Handles the invocation of the Routing Agent based on the specified mode.
    """
    if not llm or not routing_agent_executor:
        return {"error": "Routing Agent or LLM not initialized."}

    if history_messages is None:
        history_messages = []

    # --- PLAN MODE ---
    if mode == "plan":
        # Import the validator
        from utils.prompt_validation_utils import validate_prompt_template_braces

        current_system_prompt_raw = ROUTING_AGENT_PLAN_MODE_SYSTEM_PROMPT_TEMPLATE
        previous_context_for_prompt = previous_context if previous_context else "No previous context provided."
        python_format_vars = {
            "tool_descriptions": get_tool_descriptions_for_prompt(all_tools),
            "previous_context": previous_context_for_prompt
        }
        
        # Validate the raw template before Python formatting (for Python's own brace rules)
        # This check is implicitly handled if .format() itself would raise an error.
        # The main validation is after .format() for Langchain's interpretation.

        # Format the prompt
        current_system_prompt_formatted = current_system_prompt_raw.format(**python_format_vars)

        # print(current_system_prompt_formatted)

        # Validate the formatted prompt for Langchain brace issues
        validation_issues = validate_prompt_template_braces(current_system_prompt_raw, python_format_vars)
        # The above line should ideally be:
        # validation_issues = find_brace_issues(current_system_prompt_formatted)
        # Let's correct this to use find_brace_issues on the already Python-formatted string.
        from utils.prompt_validation_utils import find_brace_issues # ensure it's imported if not already
        langchain_brace_issues = find_brace_issues(current_system_prompt_formatted)

        if langchain_brace_issues:
            print("="*50)
            print(f"WARNING: Potential brace escaping issues found in ROUTING_AGENT_PLAN_MODE_SYSTEM_PROMPT (for Langchain parsing):")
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
            
            plan_agent_runnable = create_tool_calling_agent(llm, all_tools, plan_mode_prompt)
            plan_executor = AgentExecutor(agent=plan_agent_runnable, tools=all_tools, verbose=True, handle_parsing_errors=True, max_iterations=5) # Shorter iterations for planning

            response = await plan_executor.ainvoke({
                "input": agent_input_for_llm,
                "history": history_messages
            })
            
            raw_agent_output_str = response.get("output", "") # Get the raw string output
            json_str_to_parse = None
            
            # Attempt to extract JSON block if wrapped in markdown
            import re # Make sure re is imported if not already at the top of the file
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
                    return {"error": "Plan mode JSON output did not contain a 'plan' array.", "raw_output": raw_agent_output_str}
                
                if "plan" not in parsed_plan or not isinstance(parsed_plan["plan"], list):
                    return {"error": "Plan mode JSON output did not contain a 'plan' array.", "raw_output": raw_agent_output_str}

                # --- Start: Modify plan to remove 'mode' from agent steps ---
                modified_plan = []
                for step in parsed_plan["plan"]:
                    if step.get("type") == "agent" and isinstance(step.get("input"), dict):
                        # Create a copy to avoid modifying the original step dict while iterating
                        modified_step = step.copy()
                        if "input" in modified_step and isinstance(modified_step["input"], dict):
                             # Create a copy of the input dict as well
                            modified_step["input"] = modified_step["input"].copy()
                            modified_step["input"].pop("mode", None) # Remove mode if it exists
                        modified_plan.append(modified_step)
                    else:
                        modified_plan.append(step)
                # --- End: Modify plan to remove 'mode' from agent steps ---

                # Return the original raw string that contained the JSON, plus the modified parsed plan.
                return {"plan": modified_plan, "raw_output": raw_agent_output_str} # raw_output is the full agent string
            except json.JSONDecodeError:
                return {"error": "Extracted block from plan mode output was not valid JSON.", "raw_output": raw_agent_output_str}
        except Exception as e:
            import traceback # Make sure traceback is imported
            tb_str = traceback.format_exc()
            return {"error": f"Error in Routing Agent (Plan Mode): {str(e)}\n{tb_str}"}

    # --- QUESTION ANSWERING (QA) MODE ---
    elif mode == "qa":
        tool_execution_summary = "No plan executed."
        executed_tool_results_context = []

        if execute_plan_flag and chain_of_action_input:
            print(f"Routing Agent (QA Mode): Executing provided plan for session {session_id}...")
            current_tool_results = []
            for step in chain_of_action_input: # Assuming chain_of_action_input is List[Dict]
                step_type = step.get("type")
                step_name = step.get("name")
                
                if step_type == "tool":
                    tool_args = step.get("args", {})
                    tool_to_call = all_tools_map.get(step_name)
                    if tool_to_call:
                        try:
                            print(f"Routing Agent (QA): Executing tool: {step_name} with args: {tool_args}")
                            if asyncio.iscoroutinefunction(getattr(tool_to_call, 'ainvoke', None)):
                                result = await tool_to_call.ainvoke(tool_args)
                            elif asyncio.iscoroutinefunction(getattr(tool_to_call, 'func', None)):
                                result = await tool_to_call.func(**tool_args)
                            else:
                                result = await asyncio.to_thread(tool_to_call.invoke, tool_args)
                            current_tool_results.append({"tool": step_name, "args": tool_args, "result": result})
                        except Exception as e_tool:
                            print(f"Routing Agent (QA): Error executing tool {step_name}: {e_tool}")
                            current_tool_results.append({"tool": step_name, "args": tool_args, "error": str(e_tool)})
                    else:
                        current_tool_results.append({"tool": step_name, "error": "Tool not found."})
                elif step_type == "agent":
                    # For RoutingAgent's QA mode, executing a sub-agent step is complex.
                    # Typically, the main orchestrator (main.py) would handle this based on the plan.
                    # Here, we'll log that an agent step was encountered but not executed by RoutingAgent itself.
                    # The plan containing this agent step should have been returned by "plan" mode.
                    agent_delegation_input = step.get("input", "No input provided for sub-agent.")
                    print(f"Routing Agent (QA): Encountered agent step for '{step_name}'. This step should be handled by the orchestrator.")
                    current_tool_results.append({
                        "agent_delegation_encountered": step_name,
                        "input": agent_delegation_input,
                        "status": "Not executed by RoutingAgent's QA mode; requires orchestration."
                    })
            tool_execution_summary = f"Processed {len(chain_of_action_input)} step(s) from input plan."
            executed_tool_results_context = current_tool_results
            print(f"Routing Agent (QA): Tool/step processing results: {json.dumps(executed_tool_results_context, indent=2, default=str)}")

        vector_db_context_str = "No relevant information found in Vector DB for this session."
        try:
            collection_name_for_rag = f"session_conv_{session_id.replace('-', '_')}"
            rag_tool_args = {"query_text": user_input, "collection_name": collection_name_for_rag, "num_results": 3}
            print(f"Routing Agent (QA Mode): Querying Vector DB ({collection_name_for_rag}) for: '{user_input}'")
            
            # Ensure query_vector_db_tool is correctly invoked
            # It's part of all_tools, so all_tools_map['query_vector_db_tool'] should work.
            if 'query_vector_db_tool' in all_tools_map:
                 rag_results = await all_tools_map['query_vector_db_tool'].ainvoke(rag_tool_args)
                 if rag_results and isinstance(rag_results, dict) and "results" in rag_results and rag_results["results"]:
                     vector_db_context_str = "\n".join([f"- {item.get('text', '')} (Source: {item.get('metadata', {}).get('source', 'N/A')}, Distance: {item.get('distance')})" for item in rag_results["results"]])
                 elif rag_results and "error" in rag_results:
                     vector_db_context_str = f"Error querying Vector DB: {rag_results['error']}"
            else:
                vector_db_context_str = "query_vector_db_tool not found in all_tools_map."
            print(f"Routing Agent (QA): Vector DB Context: {vector_db_context_str[:300]}...")
        except Exception as e_rag:
            print(f"Routing Agent (QA): Error during RAG: {e_rag}")
            vector_db_context_str = f"Could not retrieve context from Vector DB: {e_rag}"

        previous_context_for_qa_prompt = previous_context if previous_context else "No previous context provided."
        qa_system_prompt = ROUTING_AGENT_QA_MODE_SYSTEM_PROMPT_TEMPLATE.format(
            user_question=user_input,
            vector_db_context=vector_db_context_str,
            tool_execution_results=json.dumps(executed_tool_results_context, indent=2, default=str) if executed_tool_results_context else "No tools/agents were executed as part of a plan.",
            previous_context=previous_context_for_qa_prompt
        )
        
        if not llm: return {"error": "LLM not initialized for QA mode final answer."}
        final_qa_messages = [("system", qa_system_prompt), *history_messages, ("human", user_input)]
        
        try:
            final_answer_response = await llm.ainvoke(final_qa_messages)
            final_answer = final_answer_response.content if hasattr(final_answer_response, 'content') else str(final_answer_response)
            return {
                "answer": final_answer,
                "tool_execution_summary": tool_execution_summary,
                "retrieved_vector_db_context_summary": vector_db_context_str[:500] + "..." if vector_db_context_str else "None"
            }
        except Exception as e_final_qa:
            import traceback
            tb_str_final = traceback.format_exc()
            return {"error": f"Error in Routing Agent (QA Mode - final answer generation): {str(e_final_qa)}\n{tb_str_final}"}
    else:
        return {"error": f"Invalid mode '{mode}' specified for Routing Agent."}

# Comment out or remove the old generate_structured_plan function
# async def generate_structured_plan(...)
# ...