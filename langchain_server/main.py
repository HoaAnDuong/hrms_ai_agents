import os
import uuid
import json
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.security import APIKeyHeader
from pydantic import BaseModel
from dotenv import load_dotenv, set_key
import chromadb
from chromadb.utils import embedding_functions
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, AIMessage # SystemMessage might be used by agents
from langchain_community.chat_message_histories import ChatMessageHistory # Updated import
from langchain_core.runnables.history import RunnableWithMessageHistory
from typing import List, Dict, Any, Optional # <--- ADD THIS IMPORT

# --- Import tools and agents from submodules ---
# Changed to direct imports assuming main.py is run from langchain_server directory
from tools.erpnext_tools import erpnext_tools_list, make_erpnext_request
from tools.web_tools import web_tools_list
# Import all tools directly for the /invoke_tool endpoint
from tools.erpnext_tools import erpnext_get_doctype_structure, erpnext_get_document, erpnext_create_document, erpnext_update_document, erpnext_delete_document, erpnext_execute_method
from tools.web_tools import google_custom_search, scrape_website_to_markdown

# Import the new mode handlers for agents
from agents.routing_agent import invoke_routing_agent_mode_handler, routing_agent_executor, all_tools as routing_agent_tools
from agents.data_retrieval_agent import invoke_data_retrieval_agent_mode_handler, data_retrieval_agent_executor
from agentic_tools.hr_information_management_agent.process_hr_file_for_erpnext import process_hr_file_for_erpnext
# Import the HR Information Management Agent handler
from agents.hr_information_management_agent import invoke_hr_information_management_agent_mode_handler


# --- Combine all tools for potential direct invocation ---
# Create a dictionary for easy lookup by name
available_tools_map = {tool.name: tool for tool in routing_agent_tools} # routing_agent_tools contains all tools

# --- Load and Manage Environment Variables ---
dotenv_path = os.path.join(os.path.dirname(__file__), '..', '.env')

if not os.path.exists(dotenv_path):
    print(f"Warning: .env file not found at {dotenv_path}. Creating a template .env file.")
    with open(dotenv_path, 'w') as f:
        f.write("# Environment variables for HRMS AI Agents app\n")
        f.write("LANGCHAIN_API_KEY=\n")
        # The user mentioned they will handle the Gemini key, so keep placeholder or let them manage it.
        f.write("GEMINI_API_KEY=YOUR_GEMINI_API_KEY_HERE\n")
        f.write("CHROMA_DB_PATH=./langchain_server/chroma_db_data\n")
        # f.write("VECTOR_DB_COLLECTION_PREFIX=hrms_conv_\n") # Removed as per new requirement
        f.write("ERPNext_API_URL=http://your_erpnext_instance_url:8000\n")
        f.write("ERPNext_API_KEY=YOUR_ERPNext_API_KEY\n")
        f.write("ERPNext_API_SECRET=YOUR_ERPNext_API_SECRET\n")
        f.write("GOOGLE_SEARCH_API_KEY=YOUR_GOOGLE_SEARCH_API_KEY\n")
        f.write("GOOGLE_CSE_ID=YOUR_GOOGLE_CSE_ID\n")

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
# VECTOR_DB_COLLECTION_PREFIX = os.getenv("VECTOR_DB_COLLECTION_PREFIX", "hrms_conv_") # Removed

# Warnings for missing critical API keys
if not GOOGLE_API_KEY or GOOGLE_API_KEY == "YOUR_GEMINI_API_KEY_HERE":
    print("CRITICAL WARNING: GEMINI_API_KEY not found or is a placeholder. LLM functionality will be severely limited.")
# Add other ERPNext/Google Search key checks if necessary, they are used within tools now.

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

# --- Chat History Management ---
# This store will hold ChatMessageHistory objects for each session
chat_history_store = {}

def ensure_chroma_collection_exists(session_id: str):
    """Ensures that a ChromaDB collection for the given session_id exists."""
    if not chroma_client or not embedding_func:
        print(f"ChromaDB client or embedding function not available. Cannot ensure collection for session {session_id}.")
        return
    try:
        collection_name = get_chroma_collection_name(session_id)
        chroma_client.get_or_create_collection(
            name=collection_name,
            embedding_function=embedding_func
        )
        # print(f"Ensured ChromaDB collection '{collection_name}' exists for session {session_id}.") # Optional: for verbose logging
    except Exception as e:
        print(f"Error ensuring ChromaDB collection for session {session_id}: {e}")

def get_session_history(session_id: str) -> ChatMessageHistory:
    """Retrieves or creates chat history for a session, loading from ChromaDB if available."""
    ensure_chroma_collection_exists(session_id) # Ensure collection exists before loading history
    if session_id not in chat_history_store:
        history_from_db = load_history_from_chromadb(session_id)
        chat_history_store[session_id] = history_from_db if history_from_db else ChatMessageHistory()
    return chat_history_store[session_id]

# --- Agent Executor with History (Using Routing Agent as the entry point) ---
# The routing_agent_executor is already an AgentExecutor. We need to wrap it with history.
agent_with_history = None
if routing_agent_executor: # Check if the routing agent was initialized successfully
    try:
        agent_with_history = RunnableWithMessageHistory(
            routing_agent_executor, # The routing agent is the primary interface
            get_session_history,
            input_messages_key="input",
            history_messages_key="history",
            # agent_scratchpad is handled within the create_tool_calling_agent used by routing_agent
        )
        print("Main agent (Routing Agent with history) wrapper initialized.")
    except Exception as e:
        print(f"Error initializing main agent with history: {e}")
else:
    print("Routing agent executor not available. Main agent with history cannot be initialized.")


# --- ChromaDB Helper Functions ---
def get_chroma_collection_name(session_id: str) -> str:
    # Use only session_id (with hyphens replaced) as collection name, no prefix.
    return session_id.replace('-', '_')

def save_message_to_chromadb(session_id: str, sender: str, message: str, msg_type: str = "chat"):
    if not chroma_client or not embedding_func:
        print("ChromaDB client or embedding function not available. Skipping save.")
        return
    try:
        collection_name = get_chroma_collection_name(session_id)
        collection = chroma_client.get_or_create_collection(
            name=collection_name,
            embedding_function=embedding_func
        )
        message_id = f"{session_id}_{uuid.uuid4()}"
        collection.add(
            documents=[message],
            metadatas=[{"sender": sender, "type": msg_type, "timestamp": str(uuid.uuid4())}], # Add timestamp for potential sorting
            ids=[message_id]
        )
        print(f"Stored '{sender}' message in ChromaDB collection '{collection_name}'.")
    except Exception as e:
        print(f"Error storing message in ChromaDB collection '{collection_name}': {e}")

def load_history_from_chromadb(session_id: str) -> ChatMessageHistory | None:
    if not chroma_client:
        print("ChromaDB client not available. Cannot load history.")
        return None
    try:
        collection_name = get_chroma_collection_name(session_id)
        # Check if collection exists before trying to get it
        # This check might vary depending on chromadb version; older versions might raise an error.
        # A robust way is to list collections and check. For simplicity, we'll try-except.
        try:
            collection = chroma_client.get_collection(name=collection_name, embedding_function=embedding_func)
        except Exception: # Catch specific exception if known, e.g. CollectionNotFoundError
            print(f"ChromaDB collection '{collection_name}' not found for session {session_id}.")
            return None


        results = collection.get(include=["metadatas", "documents"])
        if not results or not results.get("ids"):
            return None

        # Sort messages by timestamp if available, otherwise by ID (less reliable)
        # Ensure metadata and documents are not None before zipping
        ids = results.get("ids", [])
        docs = results.get("documents", [])
        metas = results.get("metadatas", [])

        if not (len(ids) == len(docs) == len(metas)):
            print(f"Warning: Mismatch in lengths of ids, documents, metadatas for session {session_id}. History might be incomplete.")
            # Potentially try to recover or return None / partial history
            return ChatMessageHistory() # Return empty history to avoid crashing

        combined = []
        for i in range(len(ids)):
            # Ensure each element exists before accessing
            doc_id = ids[i] if ids and i < len(ids) else None
            doc_content = docs[i] if docs and i < len(docs) else None
            meta_content = metas[i] if metas and i < len(metas) else {} # Default to empty dict for meta
            if doc_id and doc_content: # Only add if essential parts are present
                 combined.append((doc_id, doc_content, meta_content))


        # Sort by timestamp if present in metadata, otherwise fallback to ID (less reliable)
        try:
            combined.sort(key=lambda x: x[2].get("timestamp", x[0]))
        except Exception as sort_e:
            print(f"Could not sort history by timestamp for session {session_id}, falling back to ID sort: {sort_e}")
            combined.sort(key=lambda x: x[0])


        history = ChatMessageHistory()
        for _, doc, meta in combined:
            sender = meta.get("sender")
            if sender == "user":
                history.add_user_message(doc)
            elif sender == "ai":
                history.add_ai_message(doc)
            # Could add handling for 'agent_tool_log' if needed in history object

        print(f"Loaded {len(history.messages)} messages from ChromaDB for session {session_id}")
        return history
    except Exception as e:
        print(f"Could not load history from ChromaDB collection '{get_chroma_collection_name(session_id)}': {e}")
        return None

# --- FastAPI Setup ---
app = FastAPI(
    title="HRMS AI Agents - Langchain Server (Refactored)",
    version="0.4.0",
    description="Provides LLM chat, planning, and RAG capabilities using modular tools and agents."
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
class TaskStep(BaseModel):
    step_number: int
    type: str  # Expected: "tool", "agent", "clarification"
    name: str | None = None  # Tool name or agent name
    args: dict | None = None  # Arguments for tool
    input: str | Dict[str, Any] | None = None  # Input for agent (can be string or structured dict)
    task: str | None = None # Task name for agent (Option 2)
    # Args for agent (Option 2) are already covered by the general 'args' field
    message: str | None = None # General message for agent (Option 3)
    question: str | None = None # Question for clarification
    raw_json_step: str | None = None # Stores the original JSON string for the step
    status: str = "pending" # e.g., "pending", "running", "completed", "failed", "clarification_needed"
    result: Any | None = None # To store the outcome of the step
    error: str | None = None # To store error message if step failed

class LangchainResponse(BaseModel):
    session_id: str
    vector_db_ref: str | None = None
    response_type: str # "reply", "plan", "error"
    reply: str | None = None
    plan: list[TaskStep] | None = None
    error_message: str | None = None

class ChatMessageInput(BaseModel):
    message: str
    session_id: str | None = None
    previous_context: Optional[str] = None # Added previous_context

class ToolInput(BaseModel):
    tool_name: str
    arguments: dict # Arguments for the tool
    session_id: str | None = None # Optional, for tools that might interact with session history (though less common for direct tool calls)

class AgentInput(BaseModel):
    agent_name: str # "routing" or "data_retrieval"
    input_message: str
    session_id: str | None = None
    mode: str | None = "plan"  # Default to "plan" for DataRetrievalAgent
    chain_of_action_input: List[Dict[str, Any]] | None = None # For QA mode with execution
    execute_plan_flag: bool | None = False # For QA mode with execution
    previous_context: Optional[str] = None # Added previous_context

class ExecuteChainOfActionInput(BaseModel):
    chain_of_action: List[TaskStep]
    current_step: int # 1-based index of the step to execute in the chain_of_action
    session_id: str | None = None
    previous_context: Optional[str] = None # Add previous_context parameter
    mode: str | None = "plan" # Add mode parameter, default to "plan"
    # The client is responsible for updating the 'result' of a previous 'clarification' step
    # in the chain_of_action list before sending it for the next step's execution.

# --- API Endpoints ---
@app.post("/chat", response_model=LangchainResponse, dependencies=[Depends(verify_api_key)])
async def handle_chat(payload: ChatMessageInput):
    if not llm or not agent_with_history: # agent_with_history uses routing_agent_executor
        detail_msg = "LLM Service or Main Agent (Routing Agent with History) not available."
        if not llm: detail_msg = "LLM Service not available (check GEMINI_API_KEY)."
        elif not agent_with_history: detail_msg = "Main Agent (Routing with History) not initialized."
        return LangchainResponse(
            session_id=payload.session_id or "unknown_session",
            response_type="error",
            error_message=detail_msg
        )

    session_id = payload.session_id or str(uuid.uuid4())
    ensure_chroma_collection_exists(session_id) # Ensure collection exists
    user_message = payload.message
    vector_db_ref = get_chroma_collection_name(session_id)

    print(f"Received chat message for session {session_id}: {user_message}")
    save_message_to_chromadb(session_id, "user", user_message, msg_type="chat_request")

    agent_input = {"input": user_message}
    config = {"configurable": {"session_id": session_id}}

    try:
        # The routing_agent_executor (wrapped in agent_with_history) will handle planning and tool use.
        # Its direct output is considered the AI's response or a structured plan.
        agent_response_dict = await agent_with_history.ainvoke(agent_input, config=config)
        
        # The 'output' from the AgentExecutor is the final textual response from the LLM after agent execution.
        ai_final_response = agent_response_dict.get("output", "Agent did not produce a final output.")

        # The routing agent's prompt asks it to format plans. We check if the response looks like a plan.
        # This is a simplified check; more robust plan detection might be needed.
        parsed_plan: list[TaskStep] | None = None
        response_type = "reply" # Default

        # Heuristic to check if the response is a plan (e.g., starts with "1.")
        # A more robust method would be for the routing agent to use a specific tool or format for plans.
        if ai_final_response.strip().startswith("1."): # Basic check
            try:
                steps_raw = ai_final_response.split('\n')
                current_plan = []
                step_num = 1
                for line in steps_raw:
                    line_stripped = line.strip()
                    if line_stripped and (line_stripped[0].isdigit() and (line_stripped[1] == '.' or line_stripped[1] == ')')):
                        action_detail = line_stripped.split(maxsplit=1)[1] if len(line_stripped.split(maxsplit=1)) > 1 else line_stripped
                        # Action guess is harder now as the routing agent itself describes the action
                        current_plan.append(TaskStep(step_number=step_num, action="planned_step", details=action_detail))
                        step_num +=1
                if current_plan:
                    parsed_plan = current_plan
                    response_type = "plan"
            except Exception as e:
                print(f"Could not parse plan from agent output: {e}")
                # Fallback to reply if parsing fails

        save_message_to_chromadb(session_id, "ai", ai_final_response, msg_type=response_type)
        
        return LangchainResponse(
            reply=ai_final_response, # Return the full agent output
            plan=parsed_plan,
            session_id=session_id,
            vector_db_ref=vector_db_ref,
            response_type=response_type
        )

    except Exception as e:
        # Capture detailed traceback
        tb_str = traceback.format_exc()
        error_detail = f"Error invoking main agent for session {session_id}: {type(e).__name__} - {e}\nTraceback:\n{tb_str}"
        print(error_detail)
        status_code = 500
        if isinstance(e, HTTPException):
            error_detail = e.detail if hasattr(e, 'detail') else error_detail # Keep original detail for HTTPExceptions
            status_code = e.status_code
        
        save_message_to_chromadb(session_id, "ai_error", error_detail, msg_type="error")
        return LangchainResponse(
            session_id=session_id,
            vector_db_ref=vector_db_ref,
            response_type="error",
            error_message=error_detail
        )

# The /plan_task endpoint might become redundant if the /chat endpoint,
# via the routing_agent, can produce plans.
# For now, let's keep it but make it also use the routing_agent with a specific prompt for planning.
@app.post("/plan_task", response_model=LangchainResponse, dependencies=[Depends(verify_api_key)])
async def plan_task_endpoint(payload: ChatMessageInput):
    """
    Explicitly asks the Routing Agent to generate a plan for the given message.
    """
    if not llm or not agent_with_history: # agent_with_history uses routing_agent_executor
        detail_msg = "LLM Service or Main Agent not available for planning."
        # ... (add specific checks)
        return LangchainResponse(session_id=payload.session_id or "unknown_session", response_type="error", error_message=detail_msg)

    session_id = payload.session_id or str(uuid.uuid4())
    ensure_chroma_collection_exists(session_id) # Ensure collection exists
    user_message = payload.message
    vector_db_ref = get_chroma_collection_name(session_id)

    print(f"Received explicit planning request for session {session_id}: {user_message}")
    save_message_to_chromadb(session_id, "user", user_message, msg_type="explicit_plan_request")

    # Instruct the routing agent to focus on planning
    planning_focused_input = (
        f"Please create a detailed, step-by-step plan to address the following user request. "
        f"Do not execute the steps yet. Focus on outlining the actions, tools to be used, and necessary inputs. "
        f"User Request: '{user_message}'"
    )
    
    agent_input = {"input": planning_focused_input}
    config = {"configurable": {"session_id": session_id}}

    try:
        agent_response_dict = await agent_with_history.ainvoke(agent_input, config=config)
        ai_plan_description = agent_response_dict.get("output", "Agent did not produce a plan description.")

        parsed_plan: list[TaskStep] | None = None
        try:
            steps_raw = ai_plan_description.split('\n')
            current_plan = []
            step_num = 1
            for line in steps_raw:
                line_stripped = line.strip()
                if line_stripped and (line_stripped[0].isdigit() and (line_stripped[1] == '.' or line_stripped[1] == ')')):
                    action_detail = line_stripped.split(maxsplit=1)[1] if len(line_stripped.split(maxsplit=1)) > 1 else line_stripped
                    current_plan.append(TaskStep(step_number=step_num, action="planned_step", details=action_detail))
                    step_num +=1
            if current_plan:
                parsed_plan = current_plan
        except Exception as e:
            print(f"Could not parse plan from explicit planning output: {e}")
            # ai_plan_description will be returned as 'reply'

        save_message_to_chromadb(session_id, "ai", ai_plan_description, msg_type="plan_generated")

        return LangchainResponse(
            reply=ai_plan_description, # The textual description of the plan
            plan=parsed_plan,          # The parsed plan structure
            session_id=session_id,
            vector_db_ref=vector_db_ref,
            response_type="plan" if parsed_plan else "reply" # Mark as plan if parsing succeeded
        )
    except Exception as e:
        # Capture detailed traceback
        tb_str = traceback.format_exc()
        error_detail = f"Error invoking agent for explicit planning (session {session_id}): {type(e).__name__} - {e}\nTraceback:\n{tb_str}"
        print(error_detail)
        status_code = 500
        if isinstance(e, HTTPException):
            error_detail = e.detail if hasattr(e, 'detail') else error_detail # Keep original detail for HTTPExceptions
            status_code = e.status_code
        save_message_to_chromadb(session_id, "ai_error", error_detail, msg_type="error")
        return LangchainResponse(session_id=session_id, vector_db_ref=vector_db_ref, response_type="error", error_message=error_detail)
      
      
@app.post("/generate_chain_of_action_plan", response_model=LangchainResponse, dependencies=[Depends(verify_api_key)])
async def generate_chain_of_action_plan_endpoint(payload: ChatMessageInput):
    """
    Uses the Routing Agent in "plan" mode to generate a structured plan (Chain of Action).
    """
    session_id = payload.session_id or str(uuid.uuid4())
    ensure_chroma_collection_exists(session_id) # Ensure collection exists
    user_message = payload.message
    vector_db_ref = get_chroma_collection_name(session_id)

    print(f"Received request to generate Chain of Action plan via RoutingAgent for session {session_id}: {user_message}")
    save_message_to_chromadb(session_id, "user", user_message, msg_type="generate_coa_plan_request")

    try:
        session_history_messages = get_session_history(session_id).messages
        
        handler_response = await invoke_routing_agent_mode_handler(
            user_input=user_message,
            session_id=session_id,
            mode="plan", # Explicitly set to plan mode
            history_messages=session_history_messages,
            previous_context=payload.previous_context # Pass previous_context
            # chain_of_action_input and execute_plan_flag are not relevant for plan mode
        )

        if "error" in handler_response:
            # Let the main try-except below handle logging and returning the error
            raise ValueError(f"RoutingAgent (plan mode) reported an error: {handler_response['error']}")

        ai_final_response = ""
        parsed_plan_for_response = None
        response_type = "error" # Default if something unexpected happens

        if handler_response.get("plan"):
            response_type = "plan"
            plan_steps_dict_list = handler_response["plan"]
            parsed_plan_for_response = []
            for i, step_data in enumerate(plan_steps_dict_list):
                try:
                    task_step_args = {
                        "step_number": i + 1,
                        "type": step_data.get("type", "unknown"),
                        "name": step_data.get("name"),
                        "args": step_data.get("args"),
                        "input": step_data.get("input"),
                        "task": step_data.get("task"),
                        "message": step_data.get("message"),
                        "question": step_data.get("question"),
                        "raw_json_step": json.dumps(step_data)
                    }
                    parsed_plan_for_response.append(TaskStep(**task_step_args))
                except Exception as p_err:
                    print(f"Error converting step to TaskStep model in /generate_coa: {p_err}. Step: {step_data}")
                    parsed_plan_for_response.append(TaskStep(step_number=i+1, type="error_parsing_step", raw_json_step=json.dumps(step_data), question=f"Error parsing step: {p_err}"))
            
            ai_final_response = handler_response.get("raw_output", json.dumps({"plan": handler_response["plan"]}))
            save_message_to_chromadb(session_id, "ai", ai_final_response, msg_type=f"coa_{response_type}")
        
        elif handler_response.get("raw_output"): # If plan mode returned non-JSON (e.g. direct clarification)
            response_type = "reply" # Or handle as an error if strict JSON plan is expected
            ai_final_response = handler_response["raw_output"]
            save_message_to_chromadb(session_id, "ai", ai_final_response, msg_type="coa_clarification_reply")
        else:
            ai_final_response = "RoutingAgent (plan mode) returned an unexpected structure."
            # This case should ideally be caught by an error in the handler itself.

        return LangchainResponse(
            reply=ai_final_response, # Contains the raw JSON plan or clarification
            plan=parsed_plan_for_response,
            session_id=session_id,
            vector_db_ref=vector_db_ref,
            response_type=response_type,
            error_message=handler_response.get("error") # Pass along any error from the handler
        )

    except Exception as e:
        import traceback # Ensure traceback is imported in this scope
        tb_str = traceback.format_exc()
        error_detail = f"Error in /generate_chain_of_action_plan (session {session_id}): {type(e).__name__} - {e}\nTraceback:\n{tb_str}"
        print(error_detail)
        save_message_to_chromadb(session_id, "ai_error", error_detail, msg_type="error_coa_plan")
        return LangchainResponse(session_id=session_id, vector_db_ref=vector_db_ref, response_type="error", error_message=error_detail)

async def _invoke_tool(tool_name: str, arguments: dict, session_id: Optional[str] = None, chroma_client_instance: Optional[chromadb.ClientAPI] = None, embedding_func_instance: Optional[embedding_functions.EmbeddingFunction] = None) -> Any:
    """
    Core logic to invoke a specified tool with given arguments.
    """
    tool_to_invoke = available_tools_map.get(tool_name)
    if not tool_to_invoke:
        # This function will be called internally, so we can raise an error to be caught by the caller
        raise ValueError(f"Tool '{tool_name}' not found.")

    print(f"Invoking tool: {tool_name} with args: {arguments}")

    # Prepare additional arguments for the tool, including client and ef if it's a vector_db_tool
    actual_tool_args = arguments.copy()
    if tool_name in ["query_vector_db_tool", "add_text_to_vector_db_tool"]:
        if not chroma_client_instance or not embedding_func_instance:
            raise ValueError("Chroma client/EF not available for VDB tool.")
        actual_tool_args["client"] = chroma_client_instance
        actual_tool_args["ef"] = embedding_func_instance

    tool_result = None
    # Check if the tool supports asynchronous invocation (has an arun method or is an async func)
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
      raise ValueError(f"Tool '{{tool_name}}' is not a recognized callable or Langchain tool type.")
        
    # If session_id is provided, one might log this tool invocation
    if session_id:
        log_message = f"Tool invoked: {tool_name}, Args: {json.dumps(arguments)}, Result: {str(tool_result)[:200]}..."
        save_message_to_chromadb(session_id, "system_tool_invocation", log_message, msg_type="tool_log")

    return tool_result

@app.post("/invoke_tool", dependencies=[Depends(verify_api_key)])
async def invoke_tool_endpoint(payload: ToolInput):
    """
    Directly invokes a specified tool with given arguments.
    """
    try:
        if payload.session_id:
            ensure_chroma_collection_exists(payload.session_id) # Ensure collection exists if session_id is provided
        tool_result = await _invoke_tool(
            tool_name=payload.tool_name,
            arguments=payload.arguments,
            session_id=payload.session_id,
            chroma_client_instance=chroma_client,
            embedding_func_instance=embedding_func
        )
        return {"tool_name": payload.tool_name, "arguments": payload.arguments, "result": tool_result}
    except ValueError as ve: # Catch errors from _invoke_tool like tool not found
        raise HTTPException(status_code=404, detail=str(ve))
    except Exception as e:
        # Capture detailed traceback
        import traceback # Ensure traceback is imported
        tb_str = traceback.format_exc()
        error_detail = f"Error invoking tool {payload.tool_name} via endpoint: {type(e).__name__} - {e}\nTraceback:\n{tb_str}"
        print(error_detail)
        # If session_id is provided, log the error
        if payload.session_id:
             save_message_to_chromadb(payload.session_id, "system_tool_endpoint_error", error_detail, msg_type="tool_error_log")
        raise HTTPException(status_code=500, detail=error_detail)

# --- Agent Handler Map ---
agent_handlers = {
    "routing_agent": invoke_routing_agent_mode_handler,
    "data_retrieval_agent": invoke_data_retrieval_agent_mode_handler,
    "hr_information_management_agent": invoke_hr_information_management_agent_mode_handler, # Added HR Info Agent
    # Add other agents here as they are created and refactored
}

async def _invoke_agent_handler(
    agent_name: str,
    input_message: str,
    session_id: str,
    mode: str,
    chain_of_action_input: Optional[List[Dict[str, Any]]] = None,
    execute_plan_flag: bool = False,
    previous_context: Optional[str] = None, # Added previous_context
    # Add chroma_client and embedding_function to be passed down
    chroma_client_instance: Optional[chromadb.ClientAPI] = None,
    embedding_func_instance: Optional[embedding_functions.EmbeddingFunction] = None
) -> Dict[str, Any]:
    """
    Core logic to invoke a specified agent mode handler.
    """
    agent_name_lower = agent_name.lower()
    agent_name_for_log = agent_name.capitalize()

    print(f"Invoking {agent_name_for_log} (session {session_id}), mode '{mode}'. Input: {input_message[:100]}...")
    log_entry_for_request = (
        f"Invoking {agent_name_for_log} (mode: {mode}): {input_message}. "
        f"Execute plan: {execute_plan_flag}. "
        f"Plan input: {'Yes' if chain_of_action_input else 'No'}"
    )
    save_message_to_chromadb(session_id, f"system_agent_invoke_{agent_name_lower}", log_entry_for_request, msg_type="agent_invoke_log")

    handler_func = agent_handlers.get(agent_name_lower)
    if not handler_func:
        raise ValueError(f"Agent '{agent_name}' not found. Available handlers: {list(agent_handlers.keys())}.")

    session_history_messages = get_session_history(session_id).messages
    
    kwargs_for_handler = {
        "user_input": input_message,
        "session_id": session_id,
        "mode": mode,
        "chain_of_action_input": chain_of_action_input,
        "execute_plan_flag": execute_plan_flag,
        "history_messages": session_history_messages,
        "previous_context": previous_context # Pass previous_context to handler
    }

    # Conditionally add chroma_client and embedding_function for data_retrieval_agent
    if agent_name_lower == "data_retrieval_agent":
        kwargs_for_handler["chroma_client"] = chroma_client_instance
        kwargs_for_handler["embedding_function"] = embedding_func_instance
        
    handler_response = await handler_func(**kwargs_for_handler)

    if "error" in handler_response:
        raise ValueError(f"Agent handler for '{agent_name_lower}' (mode: {mode}) reported an error: {handler_response['error']}")

    return handler_response


@app.post("/invoke_agent", response_model=LangchainResponse, dependencies=[Depends(verify_api_key)])
async def invoke_agent_endpoint(payload: AgentInput):
    """
    Directly invokes a specified agent's mode handler with a given input message, mode,
    and optional session_id for history and plan execution details.
    """
    session_id = payload.session_id or str(uuid.uuid4())
    ensure_chroma_collection_exists(session_id) # Ensure collection exists
    vector_db_ref = get_chroma_collection_name(session_id)
    agent_name_for_log = payload.agent_name.capitalize()
    mode_to_run = payload.mode or "plan"

    try:
        handler_response = await _invoke_agent_handler(
            agent_name=payload.agent_name,
            input_message=payload.input_message,
            session_id=session_id,
            mode=mode_to_run,
            chain_of_action_input=payload.chain_of_action_input,
            execute_plan_flag=payload.execute_plan_flag or False,
            previous_context=payload.previous_context, # Pass previous_context
            chroma_client_instance=chroma_client, # Pass global instance
            embedding_func_instance=embedding_func  # Pass global instance
        )

        ai_final_response = ""
        parsed_plan_for_response = None
        response_type = "reply" # Default

        if handler_response.get("plan"): # Plan mode output
            response_type = "plan"
            plan_steps_dict_list = handler_response["plan"]
            parsed_plan_for_response = []
            for i, step_data in enumerate(plan_steps_dict_list):
                try:
                    task_step_args = {
                        "step_number": i + 1,
                        "type": step_data.get("type", "unknown"),
                        "name": step_data.get("name"),
                        "args": step_data.get("args"),
                        "input": step_data.get("input"),
                        "task": step_data.get("task"),
                        "message": step_data.get("message"),
                        "question": step_data.get("question"),
                        "raw_json_step": json.dumps(step_data)
                    }
                    parsed_plan_for_response.append(TaskStep(**task_step_args))
                except Exception as p_err:
                    print(f"Error converting step to TaskStep model in /invoke_agent endpoint: {p_err}. Step: {step_data}")
                    parsed_plan_for_response.append(TaskStep(step_number=i+1, type="error_parsing_step", raw_json_step=json.dumps(step_data), question=f"Error parsing step: {p_err}"))
            
            ai_final_response = handler_response.get("raw_output", json.dumps({"plan": handler_response["plan"]}))
        
        elif handler_response.get("answer"): # QA mode output
            response_type = "reply"
            ai_final_response = handler_response["answer"]
        
        else:
            ai_final_response = f"{agent_name_for_log} (mode: {mode_to_run}) returned an unexpected response structure via endpoint: {json.dumps(handler_response, default=str)}"
            response_type = "error" # Or "reply" if you want to pass the raw structure back

        save_message_to_chromadb(session_id, f"ai_agent_response_{payload.agent_name.lower()}", ai_final_response, msg_type=response_type)
        return LangchainResponse(
            reply=ai_final_response,
            plan=parsed_plan_for_response,
            session_id=session_id,
            vector_db_ref=vector_db_ref,
            response_type=response_type
        )

    except ValueError as ve: # Catch errors from _invoke_agent_handler
        error_msg = str(ve)
        save_message_to_chromadb(session_id, f"ai_agent_error_{payload.agent_name.lower()}", error_msg, msg_type="error")
        raise HTTPException(status_code=400, detail=error_msg) # 400 for bad agent request, or 500 if internal agent error
    except Exception as e:
        import traceback
        tb_str = traceback.format_exc()
        error_detail = f"Error in /invoke_agent endpoint for {agent_name_for_log} (mode: {mode_to_run}, session {session_id}): {type(e).__name__} - {e}\nTraceback:\n{tb_str}"
        print(error_detail)
        save_message_to_chromadb(session_id, f"ai_agent_endpoint_error_{payload.agent_name.lower()}", error_detail, msg_type="error")
        raise HTTPException(status_code=500, detail=error_detail)

@app.get("/health")
async def health_check():
    llm_status = "initialized" if llm else "not_initialized"
    chroma_status = "connected" if chroma_client else "disconnected"
    routing_agent_status = "initialized" if routing_agent_executor else "not_initialized"
    data_agent_status = "initialized" if data_retrieval_agent_executor else "not_initialized"
    main_agent_history_status = "initialized" if agent_with_history else "not_initialized"
    return {
        "status": "ok",
        "llm_status": llm_status,
        "chroma_client_status": chroma_status,
        "routing_agent_status": routing_agent_status,
        "data_retrieval_agent_status": data_agent_status,
        "main_agent_with_history_status": main_agent_history_status
    }

@app.post("/execute_chain_of_action", response_model=LangchainResponse, dependencies=[Depends(verify_api_key)])
async def execute_chain_of_action_endpoint(payload: ExecuteChainOfActionInput):
    """
    Executes a specific step in a given chain of action.
    The chain_of_action is passed in the request and the updated chain is returned.
    """
    print(f"Received payload for /execute_chain_of_action: {payload.model_dump_json(indent=2)}")
    session_id = payload.session_id or str(uuid.uuid4())
    previous_context = payload.previous_context # Extract previous_context from payload
    execution_mode = payload.mode # Extract the mode from the payload
    ensure_chroma_collection_exists(session_id) # Ensure collection exists before executing chain
    vector_db_ref = get_chroma_collection_name(session_id)
    chain = payload.chain_of_action
    current_step_one_based = payload.current_step

    if not (1 <= current_step_one_based <= len(chain)):
        error_msg = f"Invalid current_step value {current_step_one_based}. Must be between 1 and {len(chain)}."
        save_message_to_chromadb(session_id, "ai_coa_error", error_msg, msg_type="error")
        # Return the original chain in case of this type of error
        return LangchainResponse(session_id=session_id, vector_db_ref=vector_db_ref, response_type="error", error_message=error_msg, plan=payload.chain_of_action)

    step_index = current_step_one_based - 1
    # Make a deep copy of the step to avoid modifying the input payload directly until success
    # However, we want to update the chain list that is part of the payload and return it.
    step_to_execute = chain[step_index]
    # Clear any pre-existing error from the input payload for this step,
    # as this is a new execution attempt.
    step_to_execute.error = None
    # Also clear any pre-existing result, as this new execution will generate its own result.
    step_to_execute.result = None

    log_step_execution_attempt = f"Attempting to execute CoA step {current_step_one_based}: Type='{step_to_execute.type}', Name='{step_to_execute.name}' (Pre-existing error/result cleared)"
    save_message_to_chromadb(session_id, "system_coa_step_exec", log_step_execution_attempt, msg_type="coa_step_log")

    executed_step_reply_content: Any = None # Content for the 'reply' field of LangchainResponse
    response_type_for_return = "error" # Default

    try:
        step_to_execute.status = "running"
        # Update the chain immediately to reflect "running" status if needed,
        # but typically we update after execution or failure.
        # chain[step_index] = step_to_execute # Reflect status change if desired before execution

        if step_to_execute.type == "clarification":
            # --- Handle Clarification Step ---
            # This step type is handled by the client (api.py) providing the user response.
            # The server's role here is to confirm the step is marked as completed
            # and potentially log the user's response if it wasn't already.
            # The client is expected to send the updated chain with status="completed"
            # and the user's answer in the 'result' field for this step.

        	if step_to_execute.status == "completed" and step_to_execute.result is not None and isinstance(step_to_execute.result, str):
        		# This indicates api.py processed a user_response and expects this step to be treated as completed.
        		# The step_to_execute.result contains the actual user's answer.
        		print(f"Clarification step {current_step_one_based} received as 'completed' from client with user response: {step_to_execute.result}")
        		# Ensure status remains "completed" as per client's intent.
        		step_to_execute.status = "completed"
        		executed_step_reply_content = {
        		    "original_question": step_to_execute.question, # Question might be None if already cleared by api.py's model prep
        		    "user_answer": str(step_to_execute.result),
        		    "status": "completed"
        		}
        		response_type_for_return = "step_completed"
        		step_to_execute.question = None # Ensure question is cleared as it's answered.
        		save_message_to_chromadb(session_id, "ai_coa_clarification_resolved", f"Step {current_step_one_based} clarification resolved with response: {step_to_execute.result}", msg_type="coa_step_log")
        	else:
        		# This path is taken if:
        		# 1. It's the first time this clarification step is encountered (status typically "pending", result is None or original question).
        		# 2. Or, if api.py sent status="completed" but result was None or not a string (which shouldn't happen with current api.py logic).
        		# 3. Or, if the user_response string sent by api.py was empty after stripping (now handled by api.py setting status to completed only for non-empty).
        		print(f"Clarification step {current_step_one_based} requires clarification. Incoming status: '{step_to_execute.status}', result: '{step_to_execute.result}'")
        		step_to_execute.status = "clarification_needed"
        		if not step_to_execute.question:
        			step_to_execute.question = "Missing question for clarification step."
        		# Result should reflect that clarification is pending. Overwrite if it was user's empty response.
        		step_to_execute.result = f"Clarification still pending for: {step_to_execute.question}"
        		executed_step_reply_content = {
        		    "question": step_to_execute.question,
        		    "status": step_to_execute.status,
        		    "current_result": step_to_execute.result, # This now contains the "Clarification still pending..." message
        		    "detail": "Awaiting user input."
        		}
        		response_type_for_return = "clarification_needed"
        		save_message_to_chromadb(session_id, "ai_coa_clarification_pending", f"Step {current_step_one_based} still requires clarification: {step_to_execute.question}.", msg_type="coa_step_log")

        elif step_to_execute.type == "tool":
            if not step_to_execute.name:
                raise ValueError("Tool name is missing for 'tool' type step.")
            tool_args = step_to_execute.args if step_to_execute.args is not None else {}

            tool_result = await _invoke_tool(
                tool_name=step_to_execute.name,
                arguments=tool_args,
                session_id=session_id,
                chroma_client_instance=chroma_client,
                embedding_func_instance=embedding_func
            )
            step_to_execute.result = tool_result
            step_to_execute.status = "completed"
            executed_step_reply_content = tool_result
            response_type_for_return = "step_completed"
            save_message_to_chromadb(session_id, "ai_coa_tool_result", f"Step {current_step_one_based} (Tool: {step_to_execute.name}) result: {str(tool_result)[:500]}", msg_type="coa_step_log")

        elif step_to_execute.type == "agent":
            if not step_to_execute.name:
                raise ValueError("Agent name is missing for 'agent' type step.")

            agent_input_payload = step_to_execute.input
            if not isinstance(agent_input_payload, dict):
                raise ValueError("Agent input must be a dictionary for 'agent' type step. Example: {'mode': 'plan', 'input_message': 'do X'}")

            input_msg = agent_input_payload.get("input_message")
            mode = agent_input_payload.get("mode", "plan")
            coa_input_for_sub_agent = agent_input_payload.get("chain_of_action_input")
            exec_plan_flag_for_sub_agent = agent_input_payload.get("execute_plan_flag", False)

            if input_msg is None:
                raise ValueError("Agent 'input_message' is missing in step's input dictionary.")

            agent_handler_output = await _invoke_agent_handler(
                agent_name=step_to_execute.name,
                input_message=input_msg,
                session_id=session_id,
                mode=mode,
                chain_of_action_input=coa_input_for_sub_agent,
                execute_plan_flag=exec_plan_flag_for_sub_agent,
                previous_context=previous_context, # Pass previous_context to agent handler
                chroma_client_instance=chroma_client, # Pass global instance
                embedding_func_instance=embedding_func  # Pass global instance
            )
            step_to_execute.result = agent_handler_output
            step_to_execute.status = "completed"
            executed_step_reply_content = agent_handler_output
            response_type_for_return = "step_completed"
            save_message_to_chromadb(session_id, "ai_coa_agent_result", f"Step {current_step_one_based} (Agent: {step_to_execute.name}, Mode: {mode}) result: {json.dumps(agent_handler_output, default=str)[:500]}", msg_type="coa_step_log")

        else:
            step_to_execute.error = f"Unsupported step type: {step_to_execute.type}"
            step_to_execute.status = "failed"
            raise ValueError(step_to_execute.error)

        chain[step_index] = step_to_execute # Update the step in the chain

        return LangchainResponse(
            session_id=session_id,
            vector_db_ref=vector_db_ref,
            response_type=response_type_for_return,
            reply=json.dumps(executed_step_reply_content, default=str) if executed_step_reply_content is not None else "Step processed.",
            plan=chain, # Return the updated chain
            error_message=None
        )

    except Exception as e:
        import traceback
        tb_str = traceback.format_exc()
        error_detail = f"Error executing CoA step {current_step_one_based} (Type: {step_to_execute.type}, Name: {step_to_execute.name}) for session {session_id}: {type(e).__name__} - {e}\nTraceback:\n{tb_str}"
        print(error_detail)

        step_to_execute.status = "failed"
        step_to_execute.error = str(e) # Ensure error is recorded in the step
        step_to_execute.result = None # Clear any partial result on failure
        chain[step_index] = step_to_execute # Update the step in the chain with error info

        save_message_to_chromadb(session_id, "ai_coa_step_error", error_detail, msg_type="error_coa_step")
        return LangchainResponse(
            session_id=session_id,
            vector_db_ref=vector_db_ref,
            response_type="step_failed",
            reply=f"Failed to execute step {current_step_one_based}: {str(e)}", # Simple error for reply
            plan=chain, # Return the updated chain with error info
            error_message=error_detail # More detailed error for logging/debugging
        )

if __name__ == "__main__":
    import uvicorn
    import asyncio # Required for running async tools if invoked directly in __main__ for testing
    import traceback # Import traceback module

    print(f"Starting Langchain Server (Refactored with Direct Invocation Endpoints)...")
    print(f"API Key Auth: {'Enabled' if LANGCHAIN_API_KEY else 'Disabled (Warning!)'}")
    print(f"Chroma DB Path: {CHROMA_DB_PATH}")
    if not GOOGLE_API_KEY or GOOGLE_API_KEY == "YOUR_GEMINI_API_KEY_HERE":
        print("CRITICAL ERROR: GEMINI_API_KEY not found or is placeholder. LLM will not function.")
    uvicorn.run(app, host="0.0.0.0", port=8500, log_level="info")