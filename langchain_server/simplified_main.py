import os
import uuid
import json
import asyncio
from fastapi import FastAPI, HTTPException, Depends, Header, Request
from fastapi.security import APIKeyHeader
from pydantic import BaseModel
from dotenv import load_dotenv, set_key
import chromadb
from chromadb.utils import embedding_functions
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, AIMessage
from langchain_community.chat_message_histories import ChatMessageHistory
from typing import List, Dict, Any, Optional, Coroutine
import base64 # For PKCE
import hashlib # For PKCE
import secrets # For PKCE

# --- Import tools and simplified agents ---
# Assuming these paths are correct relative to simplified_main.py's location
from tools.erpnext_tools import erpnext_tools_list, make_erpnext_request
from tools.web_tools import web_tools_list
from tools.file_processing_tools import file_processing_tools_list
from tools.vector_db_tools import vector_db_tools_list, query_vector_db_tool, add_text_to_vector_db_tool
from tools.job_posting_tools import job_posting_tools_list # Import job_posting_tools_list

# Import the simplified agent handlers
from simplified_agents.routing_agent import invoke_simplified_routing_agent
from simplified_agents.data_retrieval_agent import invoke_simplified_data_retrieval_agent
from simplified_agents.hr_information_management_agent import invoke_simplified_hr_information_management_agent
from simplified_agents.performance_review_agent import invoke_performance_review_agent
from simplified_agents.job_posting_agent import invoke_simplified_job_posting_agent
from simplified_agents.cv_screening_agent import invoke_simplified_cv_screening_agent
from simplified_agents.interview_management_agent import invoke_simplified_interview_management_agent

# --- Combine all tools for potential direct invocation ---
# Create a dictionary for easy lookup by name
all_tools = erpnext_tools_list + web_tools_list + file_processing_tools_list + vector_db_tools_list + job_posting_tools_list
available_tools_map = {tool.name: tool for tool in all_tools}

# --- Load and Manage Environment Variables ---
dotenv_path = os.path.join(os.path.dirname(__file__), '..', '.env')

if not os.path.exists(dotenv_path):
    print(f"Warning: .env file not found at {dotenv_path}. Creating a template .env file.")
    with open(dotenv_path, 'w') as f:
        f.write("# Environment variables for HRMS AI Agents app (Simplified)\n")
        f.write("LANGCHAIN_API_KEY=\n")
        f.write("GEMINI_API_KEY=YOUR_GEMINI_API_KEY_HERE\n")
        f.write("CHROMA_DB_PATH=./langchain_server/chroma_db_data\n")
        f.write("ERPNext_API_URL=http://your_erpnext_instance_url:8000\n")
        f.write("ERPNext_API_KEY=YOUR_ERPNext_API_KEY\n")
        f.write("ERPNext_API_SECRET=YOUR_ERPNext_API_SECRET\n")
        f.write("GOOGLE_SEARCH_API_KEY=YOUR_GOOGLE_SEARCH_API_KEY\n")
        f.write("GOOGLE_CSE_ID=YOUR_GOOGLE_CSE_ID\n")
        f.write("X_CLIENT_ID=\n")
        f.write("X_CLIENT_SECRET=\n")
        f.write("X_BEARER_TOKEN=\n")
        f.write("X_OAUTH2_ACCESS_TOKEN=\n")
        f.write("X_OAUTH2_REFRESH_TOKEN=\n")

load_dotenv(dotenv_path=dotenv_path)
print(f"Loading .env from: {dotenv_path}")

# --- Configuration ---
LANGCHAIN_API_KEY = os.getenv("LANGCHAIN_API_KEY")
if not LANGCHAIN_API_KEY:
    LANGCHAIN_API_KEY = str(uuid.uuid4())
    try:
        set_key(dotenv_path, "LANGCHAIN_API_KEY", LANGCHAIN_API_KEY, quote_mode="never")
        print(f"Generated new LANGCHAIN_API_KEY and saved to {dotenv_path}")
    except Exception as e:
        print(f"Error saving newly generated LANGCHAIN_API_KEY to .env: {e}. Key will be in-memory only.")
    print("Warning: LANGCHAIN_API_KEY was not set in .env. A new key has been generated.")
else:
    print("LANGCHAIN_API_KEY found in environment.")

CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "./langchain_server/chroma_db_data")
GOOGLE_API_KEY = os.getenv("GEMINI_API_KEY")

# Twitter API Keys
X_CLIENT_ID = os.getenv("X_CLIENT_ID")
X_CLIENT_SECRET = os.getenv("X_CLIENT_SECRET")
X_BEARER_TOKEN = os.getenv("X_BEARER_TOKEN")
X_OAUTH2_ACCESS_TOKEN = os.getenv("X_OAUTH2_ACCESS_TOKEN")
X_OAUTH2_REFRESH_TOKEN = os.getenv("X_OAUTH2_REFRESH_TOKEN")

actual_chroma_path = CHROMA_DB_PATH
if not os.path.isabs(actual_chroma_path):
    actual_chroma_path = os.path.join(os.path.dirname(dotenv_path), actual_chroma_path)
    actual_chroma_path = os.path.normpath(actual_chroma_path)
os.makedirs(actual_chroma_path, exist_ok=True)
CHROMA_DB_PATH = actual_chroma_path
print(f"ChromaDB path set to: {CHROMA_DB_PATH}")

# --- Langchain & LLM Setup (Main LLM instance for agents) ---
llm = None
if GOOGLE_API_KEY and GOOGLE_API_KEY != "YOUR_GEMINI_API_KEY_HERE":
    try:
        llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=GOOGLE_API_KEY,
            convert_system_message_to_human=True
        )
        print("Google Generative AI (Gemini) model initialized for main server.")
    except Exception as e:
        print(f"Error initializing main Google Generative AI: {e}")
        llm = None
else:
    print("Error: GEMINI_API_KEY not found or is placeholder. LLM for agents is disabled.")

# --- Chroma DB Client ---
chroma_client = None
embedding_func = None
try:
    embedding_func = embedding_functions.DefaultEmbeddingFunction()
    chroma_client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
    print(f"ChromaDB client initialized. Path: {CHROMA_DB_PATH}")
except Exception as e:
    print(f"Error initializing ChromaDB client: {e}")
    chroma_client = None

# --- Chat History Management (Simplified - just in-memory for now) ---
# In a real application, this would need persistence.
# The simplified agents receive history as a list of messages.
# The main orchestrator (this file) is responsible for managing the history store.
chat_history_store: Dict[str, List[Dict[str, Any]]] = {}

# Temporary storage for OAuth request tokens (session_id -> {oauth_token, oauth_token_secret})
# Temporary storage for OAuth 2.0 PKCE (session_id -> {code_verifier, state})
twitter_oauth2_pkce_params: Dict[str, Dict[str, str]] = {}

def get_session_history_messages(session_id: str) -> List[Dict[str, Any]]:
    """Retrieves chat history messages for a session."""
    if session_id not in chat_history_store:
        chat_history_store[session_id] = []
    # Return a copy to prevent external modification of the stored list
    return chat_history_store[session_id].copy()

def add_message_to_history(session_id: str, sender: str, message: str, msg_type: str = "chat"):
    """Adds a message to the in-memory chat history."""
    if session_id not in chat_history_store:
        chat_history_store[session_id] = []
    # Store as a dictionary, could use Langchain message objects if preferred
    chat_history_store[session_id].append({"sender": sender, "message": message, "type": msg_type})
    # print(f"Added '{sender}' message to session {session_id} history.")
    # Note: This in-memory history is NOT persisted across server restarts.
    # For persistence, integrate with ChromaDB or another database here.
    # The simplified agents expect Langchain message objects, so we might need conversion.
    # Let's store as dicts and convert when passing to agents.

def convert_dict_to_langchain_messages(history_dicts: List[Dict[str, Any]]) -> List[Any]:
    """Converts list of history dictionaries to Langchain message objects."""
    langchain_messages = []
    for msg_dict in history_dicts:
        sender = msg_dict.get("sender")
        message = msg_dict.get("message")
        if sender == "user":
            langchain_messages.append(HumanMessage(content=message))
        elif sender == "ai":
            langchain_messages.append(AIMessage(content=message))
        # Add other message types if needed
    return langchain_messages


# --- FastAPI Setup ---
app = FastAPI(
    title="HRMS AI Agents - Simplified Langchain Server",
    version="0.5.0",
    description="Provides simplified endpoints for interacting with modular agents."
)
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

# --- Security Dependency ---
async def verify_api_key(x_api_key: str = Depends(api_key_header)):
    if not x_api_key:
        raise HTTPException(status_code=401, detail="Missing X-API-Key header")
    if x_api_key != LANGCHAIN_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")
    return x_api_key

# --- Pydantic Models ---
class SimplifiedAgentInput(BaseModel):
    agent_name: str # e.g., "routing_agent", "data_retrieval_agent", "hr_information_management_agent"
    user_input: str
    session_id: str # Required for history and context
    chain_of_action_input: Optional[List[Dict[str, Any]]] = None # Results/plan from previous step execution
    previous_context: Optional[str] = None # String summary of previous execution results/errors
    file_relative_url: Optional[str] = None # Added file_relative_url parameter
    allow_execute_generated_chain: Optional[bool] = False # Added parameter to allow immediate execution

class SimplifiedAgentResponse(BaseModel):
    session_id: str
    answer: str # The agent's direct answer
    chain_of_action: List[Dict[str, Any]] # The generated plan
    previous_execution_context_summary: str | None = None
    retrieved_vector_db_context_summary: str | None = None # Only for agents that do RAG
    raw_llm_output: str | None = None # For debugging

class ToolInvocationInput(BaseModel):
    tool_name: str
    arguments: Dict[str, Any]
    session_id: str | None = None # Optional, for logging/context

class ToolInvocationResponse(BaseModel):
    tool_name: str
    arguments: Dict[str, Any]
    result: Any # The result of the tool execution
    error: str | None = None

class ResetSessionInput(BaseModel):
    session_id: str # Required to identify the session to reset

class RequestChainOfActionInput(BaseModel):
    user_input: str
    session_id: str # Required for history and context
    chain_of_action_input: Optional[List[Dict[str, Any]]] = None # Results/plan from previous step execution
    previous_context: Optional[str] = None # String summary of previous execution results/errors
    file_relative_url: Optional[str] = None # Added file_relative_url parameter
    allow_execute_generated_chain: Optional[bool] = False # Added parameter to allow immediate execution

class GetTwitterAuthURLResponse(BaseModel):
    authorization_url: str
    session_id: str
    code_verifier: str # For debugging/display, not to be sent to client in real app

class GetTwitterAccessTokenInput(BaseModel):
    session_id: str
    code: str # The authorization code from Twitter
    state: str # The state parameter returned by Twitter

class GetTwitterAccessTokenResponse(BaseModel):
    status: str
    message: str
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None
    access_token_saved: bool

class RefreshTwitterAccessTokenInput(BaseModel):
    session_id: str
    refresh_token: str

class RefreshTwitterAccessTokenResponse(BaseModel):
    status: str
    message: str
    access_token: Optional[str] = None
    access_token_saved: bool


# --- Core Internal Functions ---

async def _invoke_tool(tool_name: str, arguments: dict, session_id: Optional[str] = None, chroma_client_instance: Optional[chromadb.ClientAPI] = None, embedding_func_instance: Optional[embedding_functions.EmbeddingFunction] = None) -> Any:
    """
    Core logic to invoke a specified tool with given arguments.
    This function is intended for internal use by agents or other handlers.
    """
    tool_to_invoke = available_tools_map.get(tool_name)
    if not tool_to_invoke:
        # This function will be called internally, so we can raise an error to be caught by the caller
        raise ValueError(f"Tool '{tool_name}' not found.")

    print(f"Invoking tool: {tool_name} with args: {arguments}")
    # Log tool invocation (optional, depending on desired logging granularity)
    # if session_id:
    #     add_message_to_history(session_id, "system_tool_invocation", f"Invoking tool: {tool_name}, Args: {json.dumps(arguments)}", msg_type="tool_log")


    # Prepare additional arguments for the tool, including client and ef if it's a vector_db_tool
    actual_tool_args = arguments.copy()
    # Pass client and ef if the tool is a vector DB tool
    if tool_name in ["query_vector_db_tool", "add_text_to_vector_db_tool"]:
        if not chroma_client_instance or not embedding_func_instance:
            raise ValueError("Chroma client/EF not available for VDB tool.")
        actual_tool_args["client"] = chroma_client_instance
        actual_tool_args["ef"] = embedding_func_instance

    tool_result = None
    try:
        # Check if the tool supports asynchronous invocation (has an ainvoke method or is an async func)
        # Langchain tools typically have .invoke (sync) and .ainvoke (async)
        # Custom tools might be async functions directly.
        if asyncio.iscoroutinefunction(getattr(tool_to_invoke, 'ainvoke', None)):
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

        # Log tool result (optional)
        # if session_id:
        #     add_message_to_history(session_id, "system_tool_result", f"Tool {tool_name} Result: {str(tool_result)[:200]}...", msg_type="tool_log")

        return tool_result

    except Exception as e:
        # Log tool error (optional)
        # if session_id:
        #     add_message_to_history(session_id, "system_tool_error", f"Tool {tool_name} Error: {str(e)}", msg_type="tool_log")
        raise # Re-raise the exception to be caught by the caller


# --- Simplified Agent Handler Map ---
simplified_agent_handlers = {
    "routing_agent": invoke_simplified_routing_agent,
    "data_retrieval_agent": invoke_simplified_data_retrieval_agent,
    "hr_information_management_agent": invoke_simplified_hr_information_management_agent,
    "performance_review_agent": invoke_performance_review_agent,
    "job_posting_agent": invoke_simplified_job_posting_agent,
    "cv_screening_agent": invoke_simplified_cv_screening_agent,
    "interview_management_agent": invoke_simplified_interview_management_agent,
}

async def _invoke_agent(
    agent_name: str,
    user_input: str,
    session_id: str,
    chain_of_action_input: Optional[List[Dict[str, Any]]] = None,
    previous_context: Optional[str] = None,
    chroma_client_instance: Optional[chromadb.ClientAPI] = None,
    embedding_func_instance: Optional[embedding_functions.EmbeddingFunction] = None,
    file_relative_url: Optional[str] = None, # Added file_relative_url parameter
    allow_execute_generated_chain: Optional[bool] = False # Added parameter
) -> Dict[str, Any]:
    """
    Core logic to invoke a specified simplified agent handler.
    Includes handling for file content loading if file_relative_url is provided.
    """
    agent_name_lower = agent_name.lower()
    agent_name_for_log = agent_name.replace('_', ' ').title() # Convert snake_case to Title Case

    print(f"Invoking Simplified {agent_name_for_log} (session {session_id}). Input: {user_input[:100]}...")
    # Log agent invocation
    add_message_to_history(session_id, f"system_agent_invoke_{agent_name_lower}", f"Invoking Simplified {agent_name_for_log}: {user_input}", msg_type="agent_invoke_log")


    handler_func = simplified_agent_handlers.get(agent_name_lower)
    if not handler_func:
        raise ValueError(f"Simplified Agent '{agent_name}' not found. Available handlers: {list(simplified_agent_handlers.keys())}.")

    # Get history in the format expected by the simplified agents (Langchain messages)
    session_history_messages = convert_dict_to_langchain_messages(get_session_history_messages(session_id))

    # --- Handle file content if file_relative_url is provided ---
    file_content = None
    file_processing_error = None
    if file_relative_url:
        print(f"Attempting to read file content from URL: {file_relative_url}")
        file_ext = os.path.splitext(file_relative_url)[1].lower()
        file_reading_tool_name = None
        
        if file_ext == ".pdf":
            file_reading_tool_name = "read_pdf_tool"
        elif file_ext == ".docx":
            file_reading_tool_name = "read_docx_tool"
        elif file_ext == ".csv":
            file_reading_tool_name = "read_csv_tool"
        else:
            file_processing_error = f"Unsupported file extension for reading: {file_ext}"
            print(file_processing_error)

        if file_reading_tool_name and not file_processing_error:
            try:
                # Use the internal _invoke_tool function to call the file reading tool
                # Pass only file_relative_url when it's available
                file_tool_args = {"file_relative_url": file_relative_url}
                
                # Pass VDB client/EF to _invoke_tool in case the file tool needs it (e.g., for internal steps)
                file_read_result = await _invoke_tool(
                    tool_name=file_reading_tool_name,
                    arguments=file_tool_args,
                    session_id=session_id, # Pass session_id for logging within _invoke_tool
                    chroma_client_instance=chroma_client_instance,
                    embedding_func_instance=embedding_func_instance
                )

                if file_read_result and file_read_result.get("error"):
                    file_processing_error = f"Error reading file '{file_relative_url}' with {file_reading_tool_name}: {file_read_result['error']}"
                    print(file_processing_error)
                elif file_read_result:
                    # Extract content based on file type
                    if file_ext in [".pdf", ".docx"]:
                        file_content = file_read_result.get("markdown_text")
                    elif file_ext == ".csv":
                        file_content = file_read_result.get("plain_text_content")
                    
                    if file_content:
                         print(f"Successfully read file content from {file_relative_url} (first 200 chars): {file_content[:200]}...")
                    else:
                         file_processing_error = f"File reading tool '{file_reading_tool_name}' returned no content for '{file_relative_url}'."
                         print(file_processing_error)

            except Exception as e_file_tool:
                file_processing_error = f"Exception calling file reading tool '{file_reading_tool_name}' for '{file_relative_url}': {str(e_file_tool)}"
                print(file_processing_error)
                import traceback
                print(traceback.format_exc())

    # --- Prepare keyword arguments for the agent handler ---
    kwargs_for_handler = {
        "user_input": user_input,
        "session_id": session_id,
        "chain_of_action_input": chain_of_action_input,
        "history_messages": session_history_messages,
        "previous_context": previous_context,
        # Pass ChromaDB client and embedding function to agents that might need them
        "chroma_client": chroma_client_instance,
        "embedding_function": embedding_func_instance,
        "allow_execute_generated_chain": allow_execute_generated_chain # Pass the new parameter
    }

    # Add file content and any file processing error to kwargs for the handler, including the file URL
    if file_content is not None:
        kwargs_for_handler["file_content"] = f"File: {file_relative_url}\n\nContent:\n{file_content}"
    if file_processing_error:
        # Pass the error message so the agent can potentially report it to the user
        kwargs_for_handler["file_processing_error"] = f"File: {file_relative_url}\n\nError:\n{file_processing_error}"
        # Also add a note to the previous_context if it exists, or create one
        if kwargs_for_handler["previous_context"]:
             kwargs_for_handler["previous_context"] += f"\n\nFile Processing Error (File: {file_relative_url}): {file_processing_error}"
        else:
             kwargs_for_handler["previous_context"] = f"File Processing Error (File: {file_relative_url}): {file_processing_error}"


    # Note: Simplified agents handle their own internal "modes" (like plan/qa/clarify logic)
    # based on the presence of chain_of_action_input and previous_context, and their prompt.
    # We don't pass an explicit 'mode' parameter here like in the old handlers.

    handler_response = await handler_func(**kwargs_for_handler)

    # Simplified agents return {"answer": "...", "chain_of_action": [...], ...}
    # We don't expect "error" key in the successful response, exceptions should be raised.
    if not isinstance(handler_response, dict) or "answer" not in handler_response or "chain_of_action" not in handler_response:
         raise ValueError(f"Simplified Agent handler for '{agent_name_lower}' returned an unexpected response structure.")

    # Log the agent's response (answer and generated plan)
    log_response = f"Simplified {agent_name_for_log} Response: Answer='{handler_response.get('answer', '')[:200]}...', Chain of Action: {json.dumps(handler_response.get('chain_of_action', []), default=str)}"
    add_message_to_history(session_id, f"ai_agent_response_{agent_name_lower}", log_response, msg_type="agent_response_log")


    return handler_response


# --- API Endpoints ---

@app.post("/invoke_tool", response_model=ToolInvocationResponse, dependencies=[Depends(verify_api_key)])
async def invoke_tool_endpoint(payload: ToolInvocationInput):
    """
    Directly invokes a specified tool with given arguments.
    """
    try:
        # _invoke_tool handles passing client/ef if needed by the tool
        tool_result = await _invoke_tool(
            tool_name=payload.tool_name,
            arguments=payload.arguments,
            session_id=payload.session_id, # Pass session_id for potential logging within _invoke_tool
            chroma_client_instance=chroma_client, # Pass global instance
            embedding_func_instance=embedding_func  # Pass global instance
        )
        return ToolInvocationResponse(tool_name=payload.tool_name, arguments=payload.arguments, result=tool_result)
    except ValueError as ve: # Catch errors from _invoke_tool like tool not found or missing VDB client
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        import traceback
        tb_str = traceback.format_exc()
        error_detail = f"Error invoking tool {payload.tool_name} via /simplified/invoke_tool endpoint: {type(e).__name__} - {e}\nTraceback:\n{tb_str}"
        print(error_detail)
        # Log the error
        if payload.session_id:
             add_message_to_history(payload.session_id, "system_tool_endpoint_error", error_detail, msg_type="tool_error_log")
        raise HTTPException(status_code=500, detail=error_detail)


@app.post("/invoke_agent", response_model=SimplifiedAgentResponse, dependencies=[Depends(verify_api_key)])
async def invoke_agent_endpoint(payload: SimplifiedAgentInput):
    """
    Directly invokes a specified simplified agent handler with the necessary inputs.
    """
    session_id = payload.session_id
    agent_name_for_log = payload.agent_name.replace('_', ' ').title()

    try:
        # _invoke_agent handles getting history and passing client/ef
        handler_response = await _invoke_agent(
            agent_name=payload.agent_name,
            user_input=payload.user_input,
            session_id=session_id,
            chain_of_action_input=payload.chain_of_action_input,
            previous_context=payload.previous_context,
            chroma_client_instance=chroma_client, # Pass global instance
            embedding_func_instance=embedding_func,  # Pass global instance
            file_relative_url=payload.file_relative_url, # Pass file_relative_url
            allow_execute_generated_chain=payload.allow_execute_generated_chain # Pass the new parameter
        )

        # Simplified agents return {"answer": "...", "chain_of_action": [...], ...}
        # This endpoint returns that structure directly.
        return SimplifiedAgentResponse(
            session_id=session_id,
            answer=handler_response.get("answer", ""),
            chain_of_action=handler_response.get("chain_of_action", []),
            previous_execution_context_summary=handler_response.get("previous_execution_context_summary"),
            retrieved_vector_db_context_summary=handler_response.get("retrieved_vector_db_context_summary"),
            raw_llm_output=handler_response.get("raw_llm_output")
        )

    except ValueError as ve: # Catch errors from _invoke_agent like agent not found or bad input
        error_msg = str(ve)
        add_message_to_history(session_id, f"ai_agent_error_{payload.agent_name.lower()}", error_msg, msg_type="error")
        raise HTTPException(status_code=400, detail=error_msg) # 400 for bad agent request
    except Exception as e:
        import traceback
        tb_str = traceback.format_exc()
        error_detail = f"Error in /simplified/invoke_agent endpoint for {agent_name_for_log} (session {session_id}): {type(e).__name__} - {e}\nTraceback:\n{tb_str}"
        print(error_detail)
        add_message_to_history(session_id, f"ai_agent_endpoint_error_{payload.agent_name.lower()}", error_detail, msg_type="error")
        raise HTTPException(status_code=500, detail=error_detail)


@app.post("/request_chain_of_action", response_model=SimplifiedAgentResponse, dependencies=[Depends(verify_api_key)])
async def request_chain_of_action_endpoint(payload: RequestChainOfActionInput):
    """
    Specifically calls the simplified routing agent to generate a chain of action.
    """
    session_id = payload.session_id
    user_input = payload.user_input

    try:
        # Call the simplified routing agent using the core _invoke_agent function
        # The routing agent's logic handles whether to generate a plan or answer based on context
        handler_response = await _invoke_agent(
            agent_name="routing_agent", # Explicitly call the routing agent
            user_input=user_input,
            session_id=session_id,
            chain_of_action_input=None, # No previous plan execution results to pass initially
            previous_context=payload.previous_context, # Pass previous_context if available
            chroma_client_instance=chroma_client, # Pass global instance
            embedding_func_instance=embedding_func,  # Pass global instance
            file_relative_url=payload.file_relative_url, # Pass file_relative_url
            allow_execute_generated_chain=payload.allow_execute_generated_chain # Pass the new parameter
        )

        # The routing agent returns {"answer": "...", "chain_of_action": [...], ...}
        # This endpoint returns that structure directly.
        return SimplifiedAgentResponse(
            session_id=session_id,
            answer=handler_response.get("answer", ""),
            chain_of_action=handler_response.get("chain_of_action", []),
            previous_execution_context_summary=handler_response.get("previous_execution_context_summary"),
            retrieved_vector_db_context_summary=handler_response.get("retrieved_vector_db_context_summary"),
            raw_llm_output=handler_response.get("raw_llm_output")
        )

    except ValueError as ve: # Catch errors from _invoke_agent
        error_msg = str(ve)
        add_message_to_history(session_id, "ai_routing_error", error_msg, msg_type="error")
        raise HTTPException(status_code=400, detail=error_msg)
    except Exception as e:
        import traceback
        tb_str = traceback.format_exc()
        error_detail = f"Error in /simplified/request_chain_of_action endpoint (session {session_id}): {type(e).__name__} - {e}\nTraceback:\n{tb_str}"
        print(error_detail)
        add_message_to_history(session_id, "ai_routing_endpoint_error", error_detail, msg_type="error")
        raise HTTPException(status_code=500, detail=error_detail)


@app.post("/twitter/get_authorization_url", response_model=GetTwitterAuthURLResponse, dependencies=[Depends(verify_api_key)])
async def get_twitter_authorization_url(session_id: str = Header(..., alias="X-Session-ID")):
    """
    Initiates the OAuth 2.0 Authorization Code Flow with PKCE for X API.
    Returns the authorization URL where the user needs to approve the app.
    """
    if not X_CLIENT_ID:
        raise HTTPException(status_code=400, detail="X_CLIENT_ID not set in .env")

    # Generate code_verifier and code_challenge
    code_verifier = secrets.token_urlsafe(64)
    code_challenge = base64.urlsafe_b64encode(hashlib.sha256(code_verifier.encode()).digest()).decode().rstrip("=")

    # Generate a random state for CSRF protection
    state = secrets.token_urlsafe(32)

    # Store PKCE parameters temporarily, associated with the session_id
    twitter_oauth2_pkce_params[session_id] = {
        "code_verifier": code_verifier,
        "state": state
    }

    # Define the redirect URI (must be pre-registered in your X App settings)
    # For a local development setup, this might be a simple localhost endpoint
    # that captures the code and state, or a custom scheme for mobile apps.
    # For this example, let's assume a placeholder.
    redirect_uri = "http://localhost:8500/twitter/callback" # This should be your actual callback URL

    # Define the scopes needed for posting tweets
    # "tweet.write" is essential for posting. "users.read" is generally good practice.
    scopes = "tweet.write users.read offline.access" # offline.access for refresh token

    authorization_url = (
        f"https://x.com/i/oauth2/authorize?"
        f"response_type=code&"
        f"client_id={X_CLIENT_ID}&"
        f"redirect_uri={redirect_uri}&"
        f"scope={scopes.replace(' ', '%20')}&"
        f"state={state}&"
        f"code_challenge={code_challenge}&"
        f"code_challenge_method=S256"
    )

    print(f"Generated X OAuth 2.0 authorization URL for session {session_id}: {authorization_url}")
    return GetTwitterAuthURLResponse(authorization_url=authorization_url, session_id=session_id, code_verifier=code_verifier)


@app.post("/twitter/get_access_token", response_model=GetTwitterAccessTokenResponse, dependencies=[Depends(verify_api_key)])
async def get_twitter_access_token(payload: GetTwitterAccessTokenInput):
    """
    Exchanges the authorization code for the final OAuth 2.0 access token and refresh token,
    then saves them to the .env file.
    """
    session_id = payload.session_id
    auth_code = payload.code
    received_state = payload.state

    if not X_CLIENT_ID or not X_CLIENT_SECRET:
        raise HTTPException(status_code=400, detail="X_CLIENT_ID or X_CLIENT_SECRET not set in .env")

    stored_pkce_params = twitter_oauth2_pkce_params.pop(session_id, None)
    if not stored_pkce_params:
        raise HTTPException(status_code=400, detail="No pending OAuth 2.0 PKCE parameters found for this session. Please initiate the authorization flow first.")

    stored_code_verifier = stored_pkce_params["code_verifier"]
    stored_state = stored_pkce_params["state"]

    if received_state != stored_state:
        raise HTTPException(status_code=400, detail="CSRF attack detected: State mismatch.")

    token_url = "https://api.x.com/2/oauth2/token"
    redirect_uri = "http://localhost:8500/twitter/callback" # Must match the one used in get_authorization_url

    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
    }
    data = {
        "code": auth_code,
        "grant_type": "authorization_code",
        "client_id": X_CLIENT_ID,
        "redirect_uri": redirect_uri,
        "code_verifier": stored_code_verifier
    }

    # For confidential clients, include client_id and client_secret in Basic Auth header
    # For public clients, client_id is in the body, and no client_secret is used.
    # Assuming this is a confidential client setup based on previous consumer key/secret.
    auth_header_value = base64.b64encode(f"{X_CLIENT_ID}:{X_CLIENT_SECRET}".encode()).decode()
    headers["Authorization"] = f"Basic {auth_header_value}"

    try:
        response = requests.post(token_url, headers=headers, data=data)
        response.raise_for_status()
        token_data = response.json()

        new_access_token = token_data.get("access_token")
        new_refresh_token = token_data.get("refresh_token")

        if not new_access_token:
            raise HTTPException(status_code=500, detail=f"Failed to get access token from X: {token_data.get('error_description', 'Unknown error')}")

        # Save to .env file
        set_key(dotenv_path, "X_OAUTH2_ACCESS_TOKEN", new_access_token, quote_mode="never")
        if new_refresh_token:
            set_key(dotenv_path, "X_OAUTH2_REFRESH_TOKEN", new_refresh_token, quote_mode="never")
        
        # Update in-memory variables
        global X_OAUTH2_ACCESS_TOKEN, X_OAUTH2_REFRESH_TOKEN
        X_OAUTH2_ACCESS_TOKEN = new_access_token
        X_OAUTH2_REFRESH_TOKEN = new_refresh_token

        print(f"Successfully obtained and saved X OAuth 2.0 tokens for session {session_id}.")
        return GetTwitterAccessTokenResponse(
            status="success",
            message="X OAuth 2.0 access token and refresh token successfully obtained and saved to .env",
            access_token=new_access_token,
            refresh_token=new_refresh_token,
            access_token_saved=True
        )

    except requests.exceptions.RequestException as e:
        import traceback
        tb_str = traceback.format_exc()
        error_detail = f"Error exchanging authorization code for access token: {type(e).__name__} - {e}\nResponse: {e.response.text if e.response else 'N/A'}\nTraceback:\n{tb_str}"
        print(error_detail)
        raise HTTPException(status_code=500, detail=error_detail)
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="Failed to parse JSON response from X token endpoint.")
    except Exception as e:
        import traceback
        tb_str = traceback.format_exc()
        error_detail = f"Unexpected error in /twitter/get_access_token: {type(e).__name__} - {e}\nTraceback:\n{tb_str}"
        print(error_detail)
        raise HTTPException(status_code=500, detail=error_detail)

@app.post("/twitter/refresh_access_token", response_model=RefreshTwitterAccessTokenResponse, dependencies=[Depends(verify_api_key)])
async def refresh_twitter_access_token(payload: RefreshTwitterAccessTokenInput):
    """
    Refreshes the OAuth 2.0 access token using the refresh token.
    """
    session_id = payload.session_id
    refresh_token = payload.refresh_token

    if not X_CLIENT_ID or not X_CLIENT_SECRET:
        raise HTTPException(status_code=400, detail="X_CLIENT_ID or X_CLIENT_SECRET not set in .env")
    if not refresh_token:
        raise HTTPException(status_code=400, detail="Refresh token not provided.")

    token_url = "https://api.x.com/2/oauth2/token"

    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
    }
    data = {
        "refresh_token": refresh_token,
        "grant_type": "refresh_token",
        "client_id": X_CLIENT_ID
    }

    auth_header_value = base64.b64encode(f"{X_CLIENT_ID}:{X_CLIENT_SECRET}".encode()).decode()
    headers["Authorization"] = f"Basic {auth_header_value}"

    try:
        response = requests.post(token_url, headers=headers, data=data)
        response.raise_for_status()
        token_data = response.json()

        new_access_token = token_data.get("access_token")
        new_refresh_token = token_data.get("refresh_token") # Refresh token might be rotated

        if not new_access_token:
            raise HTTPException(status_code=500, detail=f"Failed to refresh access token from X: {token_data.get('error_description', 'Unknown error')}")

        # Save new tokens to .env file
        set_key(dotenv_path, "X_OAUTH2_ACCESS_TOKEN", new_access_token, quote_mode="never")
        if new_refresh_token:
            set_key(dotenv_path, "X_OAUTH2_REFRESH_TOKEN", new_refresh_token, quote_mode="never")
        
        # Update in-memory variables
        global X_OAUTH2_ACCESS_TOKEN, X_OAUTH2_REFRESH_TOKEN
        X_OAUTH2_ACCESS_TOKEN = new_access_token
        X_OAUTH2_REFRESH_TOKEN = new_refresh_token if new_refresh_token else refresh_token # Use new refresh token if provided, else keep old

        print(f"Successfully refreshed X OAuth 2.0 access token for session {session_id}.")
        return RefreshTwitterAccessTokenResponse(
            status="success",
            message="X OAuth 2.0 access token successfully refreshed and saved to .env",
            access_token=new_access_token,
            access_token_saved=True
        )

    except requests.exceptions.RequestException as e:
        import traceback
        tb_str = traceback.format_exc()
        error_detail = f"Error refreshing access token: {type(e).__name__} - {e}\nResponse: {e.response.text if e.response else 'N/A'}\nTraceback:\n{tb_str}"
        print(error_detail)
        raise HTTPException(status_code=500, detail=error_detail)
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="Failed to parse JSON response from X token endpoint during refresh.")
    except Exception as e:
        import traceback
        tb_str = traceback.format_exc()
        error_detail = f"Unexpected error in /twitter/refresh_access_token: {type(e).__name__} - {e}\nTraceback:\n{tb_str}"
        print(error_detail)
        raise HTTPException(status_code=500, detail=error_detail)


@app.post("/reset_session", dependencies=[Depends(verify_api_key)])
async def reset_session_endpoint(payload: ResetSessionInput):
    """
    Resets the associated ChromaDB data for a given session ID.
    Note: This endpoint only resets ChromaDB data, not in-memory chat history.
    """
    session_id = payload.session_id
    print(f"Attempting to reset ChromaDB data for session: {session_id}")

    if chroma_client:
        try:
            # Use the session_id with hyphens replaced by underscores as the collection name
            collection_name = session_id.replace('-', '_')
            print(f"Attempting to delete ChromaDB collection: {collection_name}")

            # Use get_collection to check if it exists before attempting deletion
            # Deleting a non-existent collection raises an exception
            try:
                chroma_client.get_collection(name=collection_name)
                # If get_collection succeeds, the collection exists, proceed with deletion
                chroma_client.delete_collection(name=collection_name)
                print(f"ChromaDB collection '{collection_name}' deleted successfully.")
                return {"status": "success", "message": f"ChromaDB data for session '{session_id}' reset."}
            except Exception as e: # Catch exception from get_collection or delete_collection
                if "Collection not found" in str(e) or "does not exist" in str(e):
                    print(f"ChromaDB collection '{collection_name}' for session '{session_id}' not found. Nothing to reset.")
                    return {"status": "info", "message": f"ChromaDB data for session '{session_id}' not found. Nothing to reset."}
                else:
                    # Handle other potential errors during deletion
                    error_detail = f"Error deleting ChromaDB collection '{collection_name}' for session '{session_id}': {type(e).__name__} - {e}"
                    print(error_detail)
                    return {"status": "error", "message": error_detail}

        except Exception as e:
            # Catch any unexpected errors during the process
            error_detail = f"Unexpected error during ChromaDB reset for session '{session_id}': {type(e).__name__} - {e}"
            print(error_detail)
            return {"status": "error", "message": error_detail}
    else:
        print("ChromaDB client is not initialized. Cannot reset ChromaDB data.")
        return {"status": "warning", "message": "ChromaDB client not initialized. Cannot reset ChromaDB data."}


@app.get("/health")
async def health_check():
    llm_status = "initialized" if llm else "not_initialized"
    chroma_status = "connected" if chroma_client else "disconnected"
    # Check if simplified agent handlers are available (basic check)
    simplified_agents_available = list(simplified_agent_handlers.keys())
    return {
        "status": "ok",
        "llm_status": llm_status,
        "chroma_client_status": chroma_status,
        "simplified_agents_available": simplified_agents_available
    }


if __name__ == "__main__":
    import uvicorn
    import asyncio # Required for running async tools if invoked directly in __main__ for testing
    import traceback # Import traceback module

    print(f"Starting Simplified Langchain Server...")
    print(f"API Key Auth: {'Enabled' if LANGCHAIN_API_KEY else 'Disabled (Warning!)'}")
    print(f"Chroma DB Path: {CHROMA_DB_PATH}")
    if not GOOGLE_API_KEY or GOOGLE_API_KEY == "YOUR_GEMINI_API_KEY_HERE":
        print("CRITICAL ERROR: GEMINI_API_KEY not found or is placeholder. LLM will not function.")
    print(f"X Client ID: {'Set' if X_CLIENT_ID else 'Not Set (X API will not function)'}")
    print(f"X Bearer Token: {'Set' if X_BEARER_TOKEN else 'Not Set (X App-Only API will not function)'}")
    print(f"X OAuth2 Access Token: {'Set' if X_OAUTH2_ACCESS_TOKEN else 'Not Set (X User Context API will not function)'}")
    uvicorn.run(app, host="0.0.0.0", port=8500, log_level="info") # Run on port 8500