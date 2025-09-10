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
import chromadb # Import chromadb if needed by any tools
from chromadb.utils import embedding_functions # Import embedding_functions if needed

# Import agent descriptions
from simplified_agents.data_retrieval_agent import DATA_RETRIEVAL_AGENT_DESCRIPTION
from simplified_agents.hr_information_management_agent import HR_INFORMATION_MANAGEMENT_AGENT_DESCRIPTION

# Add description
ROUTING_AGENT_DESCRIPTION = "This agent analyzes user requests, synthesizes context, provides answers, and generates a plan (chain of action) for an orchestrator. It prioritizes delegating tasks to specialized agents but can also include direct tool calls."

# Import tools from their respective modules using absolute paths relative to langchain_server
# Assuming these paths are correct relative to the new file's location or sys.path
# If not, these imports might need adjustment based on how the simplified_agents directory is structured
# and how it's run relative to the tools directory.
# For now, keeping the relative imports assuming the simplified_agents directory is a sibling of agents.
from tools.erpnext_tools import erpnext_list_documents # Import the tool to list templates


# Global configuration for scraping (copied from original agent)
MAX_SCRAPED_PAGES = 3 # Set a reasonable default limit

# Combine all available tools for this agent (primarily for describing them in the prompt)
# Global configuration for scraping (copied from original agent)
MAX_SCRAPED_PAGES = 3 # Set a reasonable default limit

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
    print("WARNING: GEMINI_API_KEY not found. Simplified Routing agent will not function properly.")

# --- System Prompt for Simplified Routing Agent (Focused on Routing/Planning) ---

SIMPLIFIED_ROUTING_AGENT_SYSTEM_PROMPT_TEMPLATE = """
You are a specialized Routing Agent. Your main function is to analyze the user's request, synthesize information from previous steps and context, and select the most appropriate `chain_of_action_template` from the available list to address the user's request.

Your primary responsibilities are:
1.  **Analyze Request and Context**: Understand the user's original question, previous context (results from previous steps, Vector DB, conversation history, file content), and file content.
2.  **Select Chain of Action Template**: Choose the single best `chain_of_action_template` from the provided list that is most suitable for fulfilling the user's request based on the analysis.
3.  **Generate Chain of Action**: Based on the selected template and the user's request, the orchestrator will generate the specific `chain_of_action` (a list of tool calls with arguments) that needs to be executed.
4.  **Provide Explanation**: Briefly explain your template selection and the generated chain of action.
5.  **Output Selected Template Name**: Output the name of the selected template in a specific JSON format.

Instructions:
- First, provide a brief explanation in markdown format for your template selection and the generated chain of action.
- **If a `chain_of_action` was executed in the previous step and resulted in an error, analyze the error details from `previous_context_summary` and generate a new `chain_of_action` with modified parameters to correct the error and retry the execution. Provide a clear explanation of the error and the proposed correction in your explanation.**
- Second, output the name of the selected `chain_of_action_template` as a single JSON object with the key `selected_template`.
- Your response MUST consist of your explanation using markdown formatting, followed by a single JSON block containing ONLY the selected template name and the generated chain of action. NOTHING ELSE.

Output Format:
```markdown
[Your explanation here, using markdown formatting.]
```
```json
{{{{ "selected_template": "name_of_the_selected_template", "title": "Concise title for the conversation" }}}}
```

Example Output:
Based on the user's request to find employee information, the 'Get Employee Details' template is the most relevant.
```json
{{{{ "selected_template": "Get Employee Details", "title": "Employee Information Request" }}}}
```
Focus on generating the explanation and the JSON output. Do not add any conversational text or explanations outside this format.

Context available to you:
- User's original question: {user_question}
- Results from executing a provided chain_of_action (if any, passed via previous_context):
{previous_context_summary}

- Relevant information retrieved from the Vector Database:
{retrieved_vector_db_context_summary}

- Content from a provided file (if any):
{file_content}

- File processing error (if any):
{file_processing_error}

- Available Chain of Action Templates:
{available_templates}

- Available Agents for Delegation (describe their specialized capabilities - these are for your information but you should select a template, not an agent):
{agent_descriptions}

"""

# --- Helper to get tool descriptions ---
def get_tool_descriptions_for_prompt(tools_list: List[Any]) -> str:
    # Using a simpler format for the prompt to avoid issues with complex descriptions.
    # Describe tools in terms of their function for planning/delegation.
    descriptions = []
    # Filter out tools that are only used internally or are duplicates
    plannable_tools = [tool for tool in tools_list if tool.name not in ["make_erpnext_request", "query_vector_db_tool", "add_text_to_vector_db_tool"]]
    for tool in plannable_tools:
        if hasattr(tool, 'description') and isinstance(tool.description, str):
            # Escape literal braces in the description intended for the LLM.
            # This ensures that when the main prompt template is formatted using Python's .format(),
            # these braces are correctly passed through as single braces,
            # and then Langchain's ChatPromptTemplate will see them as literal braces ({{ -> {).
            escaped_description = tool.description.replace('{', '{{').replace('}', '}}')
        else:
            escaped_description = "No description available or not a string."
        descriptions.append(f"- `{tool.name}`: {escaped_description}")
    return "\n".join(descriptions)

# --- Helper to get agent descriptions ---
def get_agent_descriptions_for_prompt() -> str:
    # Define descriptions for known agents that this agent might delegate to
    # Use the imported descriptions from the agent files.
    return ""

# --- Main Invocation Function for Simplified Routing Agent ---
async def invoke_simplified_routing_agent(
    user_input: str,
    session_id: str,
    chain_of_action_input: Optional[List[Dict[str, Any]]] = None, # This represents the plan to *execute* first (will be ignored by routing agent)
    history_messages: Optional[List[Any]] = None,
    previous_context: Optional[str] = None, # This should contain results/errors from *previous* agent calls or steps
    file_content: Optional[str] = None, # Added file content
    file_processing_error: Optional[str] = None, # Added file processing error
    chroma_client: Optional[Any] = None, # Needed for RAG query in this agent
    embedding_function: Optional[Any] = None, # Needed for RAG query in this agent
    allow_execute_generated_chain: Optional[bool] = False, # Added parameter (will be ignored by routing agent)
    # Removed invoke_tool_callback as it's no longer used here
    available_templates: Optional[List[str]] = None, # List of available templates provided by orchestrator
    retrieved_vector_db_context_summary: Optional[str] = None # RAG context provided by orchestrator
) -> Dict[str, Any]:
    """
    Handles the invocation of the Simplified Routing Agent.
    Analyzes user input and context to select the most appropriate Chain of Action Template
    and generate the initial chain of action.
    """
    if not llm:
        return {"answer": "Error: LLM not initialized.", "chain_of_action": []}

    if history_messages is None:
        history_messages = []

    # Directly fetch Chain of Action Templates using erpnext_list_documents tool
    chain_of_action_templates_list = []
    fetch_error = None

    try:
        print("Simplified Routing Agent: Attempting to fetch Chain of Action Templates using erpnext_list_documents...")
        # Directly call the erpnext_list_documents tool
        # Pass arguments as a dictionary to the 'input' parameter for StructuredTool

        template_list_result = erpnext_list_documents.invoke({"doctype_name": "Chain of Action Template","fields":["*"]})

        if isinstance(template_list_result, list):
            chain_of_action_templates_list = [item for item in template_list_result if isinstance(item, dict) and item.get('name')]
            print(f"Simplified Routing Agent: Successfully fetched {len(chain_of_action_templates_list)} templates.")
        elif isinstance(template_list_result, dict) and "error" in template_list_result:
             fetch_error = f"Error fetching templates: {template_list_result['error']}"
             print(fetch_error)
        else:
            fetch_error = f"Unexpected result format from erpnext_list_documents: {template_list_result}"
            print(fetch_error)

    except Exception as e_template:
        fetch_error = f"Exception fetching Chain of Action Templates: {e_template}"
        print(fetch_error)
        import traceback
        print(traceback.format_exc())

    # If fetching failed, use the provided templates as a fallback if available
    if not chain_of_action_templates_list and available_templates is not None:
         chain_of_action_templates_list = available_templates
         print(f"Simplified Routing Agent: Using {len(chain_of_action_templates_list)} templates from provided input as fallback.")


    chain_of_action_templates_str = "No Chain of Action Templates available."
    if chain_of_action_templates_list:
        chain_of_action_templates_str = "\n".join([f"- {template_name}" for template_name in chain_of_action_templates_list])

    # Add fetch error to previous_context if it exists
    if fetch_error:
        if previous_context:
            previous_context += f"\n\nTemplate Fetch Error: {fetch_error}"
        else:
            previous_context = f"Template Fetch Error: {fetch_error}"

    # Use provided RAG context or indicate none available
    vector_db_context_str = retrieved_vector_db_context_summary if retrieved_vector_db_context_summary is not None else "No relevant information found in Vector DB for this session."

    # --- Prepare prompt and invoke LLM for Template Selection and Chain Generation ---
    agent_descriptions_for_prompt = get_agent_descriptions_for_prompt() # Keep agent descriptions for context

    system_prompt_formatted = SIMPLIFIED_ROUTING_AGENT_SYSTEM_PROMPT_TEMPLATE.format(
        user_question=user_input,
        previous_context_summary=previous_context if previous_context else "None", # Use previous_context directly
        retrieved_vector_db_context_summary=vector_db_context_str, # Use provided or fetched RAG context
        file_content=file_content if file_content else "None", # Pass file content
        file_processing_error=file_processing_error if file_processing_error else "None", # Pass file processing error
        available_templates=chain_of_action_templates_str, # Pass template list
        agent_descriptions=agent_descriptions_for_prompt
    )

    # Print the formatted system prompt for verification
    print(f"--- Routing Agent System Prompt ---")
    print(system_prompt_formatted)
    print(f"-----------------------------------")

    # Construct messages for the LLM
    final_messages = [SystemMessage(content=system_prompt_formatted), *history_messages, HumanMessage(content=user_input)]

    try:
        print("Simplified Routing Agent: Invoking LLM for template selection and chain generation...")
        llm_response = await llm.ainvoke(final_messages)
        raw_llm_output_str = llm_response.content if hasattr(llm_response, 'content') else str(llm_response)
        print(f"Simplified Routing Agent: Raw LLM Output:\n{raw_llm_output_str}")

        # Attempt to extract JSON block
        json_match = re.search(r"```(?:json)?\s*({.*})\s*```", raw_llm_output_str, re.DOTALL | re.IGNORECASE)
        json_str_to_parse = None
        if json_match:
            json_str_to_parse = json_match.group(1) # Capture group 1 which is the JSON object content
        else:
            # Fallback: assume the output might be just the JSON object if it looks like one
            cleaned_output = raw_llm_output_str.strip()
            if cleaned_output.startswith('{') and cleaned_output.endswith('}'):
                json_str_to_parse = cleaned_output

        # The explanation is the text before the JSON block
        explanation_text = raw_llm_output_str
        if json_match:
             # Split the raw output at the start of the JSON block
             explanation_text = raw_llm_output_str[:json_match.start()].strip()
        elif json_str_to_parse:
             # If the whole output was just the JSON, the explanation is empty or implied
             explanation_text = "" # Or handle as needed

        # Clean up the explanation text
        explanation_text = explanation_text.strip()

        selected_template_name = None
        generated_chain_of_action = []

        selected_template_name = None
        generated_chain_of_action = []
        conversation_title = None

        if json_str_to_parse:
            try:
                parsed_json = json.loads(json_str_to_parse)
                if isinstance(parsed_json, dict):
                    selected_template_name = parsed_json.get("selected_template")
                    generated_chain_of_action = parsed_json.get("chain_of_action", [])
                    conversation_title = parsed_json.get("title") # Extract the new title field
                    if not isinstance(generated_chain_of_action, list):
                        print(f"WARNING: 'chain_of_action' in parsed JSON was not a list: {generated_chain_of_action}")
                        generated_chain_of_action = [] # Default to empty list if not a list
 
                    print(f"Simplified Routing Agent: Selected Template: {selected_template_name}")
                    print(f"Simplified Routing Agent: Generated Chain of Action: {json.dumps(generated_chain_of_action, indent=2)}")
                    print(f"Simplified Routing Agent: Conversation Title: {conversation_title}") # Log the new title
                else:
                    print(f"WARNING: Parsed JSON was not a dict: {parsed_json}")
            except json.JSONDecodeError:
                print(f"WARNING: Extracted block was not valid JSON object: {json_str_to_parse}")

        # Return the response in the format expected by simplified_main.py
        return {
            "session_id": session_id, # Add session_id as expected by SimplifiedAgentResponse
            "answer": explanation_text,
            "chain_of_action": [{"selected_template": selected_template_name, "title": conversation_title}], # Return selected_template and title within chain_of_action
            "previous_execution_context_summary": previous_context, # Pass through previous_context
            "retrieved_vector_db_context_summary": vector_db_context_str, # Return the context used
            "raw_llm_output": raw_llm_output_str,
            "title": conversation_title, # Also return the title at the top level for easier access
            # "selected_template": selected_template_name, # Optional: Include for potential debugging/logging if needed
            # "available_templates": chain_of_action_templates_list # Optional: Include for potential debugging/logging if needed
        }

    except Exception as e_llm:
        tb_str_llm = traceback.format_exc()
        # Return error in the expected format
        return {
            "session_id": session_id,
            "answer": f"Error during LLM invocation or post-processing: {str(e_llm)}",
            "chain_of_action": [{"selected_template": None}], # Return None for selected template on error
            "previous_execution_context_summary": previous_context,
            "retrieved_vector_db_context_summary": vector_db_context_str,
            "raw_llm_output": raw_llm_output_str,
            "error": tb_str_llm # Include error details
        }