import os
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.security import APIKeyHeader
from pydantic import BaseModel
from dotenv import load_dotenv
import json # Needed for details that are dicts
# Import tool-specific libraries here
# from bs4 import BeautifulSoup
# from playwright.sync_api import sync_playwright # Or async_playwright

# Load environment variables from .env file
load_dotenv(dotenv_path="../.env") # Look for .env in the app root

# --- Configuration ---
API_KEY = os.getenv("TOOL_SERVER_API_KEY", "default_tool_secret_key") # Replace with a secure key

# --- FastAPI Setup ---
app = FastAPI(title="HRMS AI Agents - Tool Server", version="0.1.0")
api_key_header = APIKeyHeader(name="Authorization", auto_error=False)

# --- Security Dependency ---
async def verify_api_key(authorization: str = Depends(api_key_header)):
    """Dependency to verify the API key."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid or missing Authorization header")
    token = authorization.split("Bearer ")[1]
    if token != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")
    return token

# --- Pydantic Models ---
class ToolExecutionInput(BaseModel):
    tool_name: str
    parameters: dict | None = None # Parameters required by the specific tool

class ToolExecutionOutput(BaseModel):
    status: str # "success" or "error"
    result: dict | str | None = None # Result data or error message
    tool_name: str
    executed_at: str # Timestamp

# --- Tool Execution Logic (Placeholder) ---
def execute_specific_tool(tool_name: str, parameters: dict | None = None):
    """
    Placeholder function to simulate tool execution.
    Replace with actual tool implementations based on tool_name.
    """
    print(f"Attempting to execute tool: {tool_name} with params: {parameters}")
    try:
        # --- Add actual tool logic here based on tool_name ---
        if tool_name == "scrape_website":
            url = parameters.get("url")
            if not url:
                return {"status": "error", "result": "Missing 'url' parameter for scrape_website tool."}
            print(f"Simulating scraping website: {url}")
            # Example scraping logic (requires beautifulsoup4 and playwright)
            # try:
            #     with sync_playwright() as p:
            #         browser = p.chromium.launch()
            #         page = browser.new_page()
            #         page.goto(url)
            #         content = page.content()
            #         browser.close()
            #     soup = BeautifulSoup(content, 'html.parser')
            #     # Extract relevant data using soup
            #     extracted_data = {"title": soup.title.string if soup.title else "No title"}
            #     return {"status": "success", "result": extracted_data}
            # except Exception as e:
            #     return {"status": "error", "result": f"Scraping failed: {e}"}
            return {"status": "success", "result": f"Simulated scraping of {url}"}

        elif tool_name == "query_doctype":
             doctype = parameters.get("doctype")
             filters = parameters.get("filters")
             if not doctype:
                 return {"status": "error", "result": "Missing 'doctype' parameter for query_doctype tool."}
             print(f"Simulating querying Frappe Doctype: {doctype} with filters: {filters}")
             # This would typically call the Frappe REST API
             # Example: Call Frappe API to get documents
             # frappe_api_url = os.getenv("FRAPPE_API_URL") # Get from .env or settings
             # frappe_api_key = os.getenv("FRAPPE_API_KEY") # Get from .env or settings
             # response = requests.get(f"{frappe_api_url}/resource/{doctype}", params={"filters": json.dumps(filters)}, headers={"Authorization": f"token {frappe_api_key}"})
             # response.raise_for_status()
             # return {"status": "success", "result": response.json().get("data")}
             return {"status": "success", "result": f"Simulated query for {doctype} with filters {filters}"}

        elif tool_name == "update_employee":
             employee_id = parameters.get("employee_id")
             data = parameters.get("data")
             if not employee_id or not data:
                 return {"status": "error", "result": "Missing 'employee_id' or 'data' for update_employee tool."}
             print(f"Simulating updating Employee {employee_id} with data: {data}")
             # This would typically call the Frappe REST API to update a document
             # frappe_api_url = os.getenv("FRAPPE_API_URL")
             # frappe_api_key = os.getenv("FRAPPE_API_KEY")
             # response = requests.put(f"{frappe_api_url}/resource/Employee/{employee_id}", json=data, headers={"Authorization": f"token {frappe_api_key}"})
             # response.raise_for_status()
             # return {"status": "success", "result": response.json().get("data")}
             return {"status": "success", "result": f"Simulated update for Employee {employee_id} with data {data}"}

        # Add more tool implementations here based on FRs and Use Cases
        # e.g., "post_to_linkedin", "send_email", "create_job_applicant"

        else:
            return {"status": "error", "result": f"Tool '{tool_name}' not found."}
    except Exception as e:
        print(f"Error executing tool {tool_name}: {e}")
        return {"status": "error", "result": f"Error executing tool '{tool_name}': {e}"}


# --- API Endpoints ---

@app.post("/execute_tool", response_model=ToolExecutionOutput, dependencies=[Depends(verify_api_key)])
async def execute_tool(payload: ToolExecutionInput):
    """
    Receives a request to execute a specific tool.
    (Supports FR-06 execution part)
    """
    tool_name = payload.tool_name
    parameters = payload.parameters

    execution_result = execute_specific_tool(tool_name, parameters)

    # Use Frappe's datetime utility if available, otherwise use standard library
    try:
        import frappe.utils
        executed_at = frappe.utils.now_datetime()
    except ImportError:
        import datetime
        executed_at = datetime.datetime.now().isoformat()


    return ToolExecutionOutput(
        status=execution_result["status"],
        result=execution_result["result"],
        tool_name=tool_name,
        executed_at=executed_at
    )

@app.get("/health")
async def health_check():
    """Simple health check endpoint."""
    return {"status": "ok"}

# --- Main Execution ---
if __name__ == "__main__":
    import uvicorn
    print(f"Starting Tool Server. API Key: {API_KEY[:4]}...{API_KEY[-4:] if len(API_KEY) > 8 else ''}")
    uvicorn.run(app, host="0.0.0.0", port=8002, log_level="info") # Default port 8002