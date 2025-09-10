import os
import json
import requests
from fastapi import HTTPException # Assuming this server runs with FastAPI
from langchain_core.tools import tool
from dotenv import load_dotenv

# Load from the .env file located two levels up (in the app root)
# This assumes erpnext_tools.py is in langchain_server/tools/
dotenv_path = os.path.join(os.path.dirname(__file__), '..', '..', '.env')
load_dotenv(dotenv_path=dotenv_path)

# ERPNext Configuration - these should be loaded from .env
ERPNext_API_URL = os.getenv("ERPNext_API_URL")
ERPNext_API_KEY = os.getenv("ERPNext_API_KEY")
ERPNext_API_SECRET = os.getenv("ERPNext_API_SECRET")

def make_erpnext_request(method: str, endpoint: str, data: dict = None, params: dict = None) -> dict:
    """Helper function to make authenticated requests to ERPNext API."""
    if not ERPNext_API_URL or not ERPNext_API_KEY or not ERPNext_API_SECRET or \
       ERPNext_API_KEY == "YOUR_ERPNext_API_KEY" or ERPNext_API_SECRET == "YOUR_ERPNext_API_SECRET": # Check for placeholder values
        raise HTTPException(status_code=500, detail="ERPNext API credentials not configured or are placeholders.")

    headers = {
        "Authorization": f"token {ERPNext_API_KEY}:{ERPNext_API_SECRET}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
    if not endpoint.startswith('/api'):
        if endpoint.startswith('/'):
            url = f"{ERPNext_API_URL}/api{endpoint}"
        else:
            url = f"{ERPNext_API_URL}/api/{endpoint}"
    else:
        url = f"{ERPNext_API_URL}{endpoint}"

    try:
        print(f"Making ERPNext request: {method.upper()} {url}")
        if data:
            print(f"Request data: {json.dumps(data)[:200]}...")
        if params:
            print(f"Request params: {params}")

        if method.upper() == "GET":
            response = requests.get(url, headers=headers, params=params, timeout=30)
        elif method.upper() == "POST":
            response = requests.post(url, headers=headers, json=data, params=params, timeout=30)
        elif method.upper() == "PUT":
            response = requests.put(url, headers=headers, json=data, params=params, timeout=30)
        elif method.upper() == "DELETE":
            response = requests.delete(url, headers=headers, params=params, timeout=30)
        else:
            raise HTTPException(status_code=500, detail=f"Unsupported HTTP method: {method}")

        response.raise_for_status()
        
        if response.status_code == 204:
            return {"status": "success", "message": "Operation successful, no content returned."}
        if not response.content:
             return {"status": "success", "message": "Operation successful, no JSON content returned."}

        return response.json()
    except requests.exceptions.HTTPError as e:
        try:
            # Attempt to parse the JSON error response from ERPNext
            erp_error_dict = e.response.json()
            # Add status_code to the dictionary for context, if not present
            if 'status_code' not in erp_error_dict:
                erp_error_dict['status_code'] = e.response.status_code
            print(f"HTTPError from ERPNext (status {e.response.status_code}). Returning full error JSON: {json.dumps(erp_error_dict)[:500]}...")
            return erp_error_dict # Return the full error dictionary
        except ValueError:
            # If the error response wasn't JSON
            error_detail_str = f"HTTPError calling ERPNext: {e.response.status_code} - Raw Response: {e.response.text[:500]}"
            print(error_detail_str)
            # Return a consistent error dictionary format for non-JSON HTTP errors
            # Using "_frappe_exc_type" to clearly distinguish this constructed error type.
            return {"error_message": error_detail_str, "status_code": e.response.status_code, "_frappe_exc_type": "NonJSONHTTPError"}
    except requests.exceptions.RequestException as e:
        print(f"RequestException calling ERPNext: {e}")
        raise HTTPException(status_code=503, detail=f"ERPNext API connection error: {e}")
    except Exception as e:
        print(f"Unexpected error in make_erpnext_request: {e}")
        raise HTTPException(status_code=500, detail=f"Unexpected error during ERPNext API call: {str(e)}")

def download_erpnext_file_content(file_relative_url: str) -> bytes:
    """
    Downloads the raw content of a file from ERPNext given its relative URL.
    Input: file_relative_url (string) - The relative URL of the file (e.g., "/private/files/myfile.csv").
    Returns: bytes - The raw content of the file.
    Raises: HTTPException if download fails or credentials are not configured.
    """
    if not ERPNext_API_URL or not ERPNext_API_KEY or not ERPNext_API_SECRET or \
       ERPNext_API_KEY == "YOUR_ERPNext_API_KEY" or ERPNext_API_SECRET == "YOUR_ERPNext_API_SECRET":
        raise HTTPException(status_code=500, detail="ERPNext API credentials not configured or are placeholders for file download.")

    if not file_relative_url.startswith("/"):
        file_relative_url = "/" + file_relative_url

    full_url = f"{ERPNext_API_URL}{file_relative_url}"

    # For file downloads, authentication might be handled differently (e.g., cookies if it's a direct browser download context)
    # or via Authorization header if the endpoint supports it for direct file access.
    # Assuming the standard API token can be used for file access if the endpoint is protected.
    # If files are public, no auth might be needed, but private files will.
    headers = {
        "Authorization": f"token {ERPNext_API_KEY}:{ERPNext_API_SECRET}"
    }

    try:
        print(f"Attempting to download file from ERPNext: {full_url}")
        response = requests.get(full_url, headers=headers, timeout=60) # Increased timeout for potentially large files
        response.raise_for_status() # Will raise an HTTPError for bad responses (4xx or 5xx)
        print(f"Successfully downloaded file '{file_relative_url}', size: {len(response.content)} bytes.")
        return response.content
    except requests.exceptions.HTTPError as e:
        error_detail = f"HTTPError downloading file from ERPNext ({full_url}): {e.response.status_code} - {e.response.text[:200]}"
        print(error_detail)
        raise HTTPException(status_code=e.response.status_code, detail=error_detail)
    except requests.exceptions.RequestException as e:
        error_detail = f"RequestException downloading file from ERPNext ({full_url}): {str(e)}"
        print(error_detail)
        raise HTTPException(status_code=503, detail=error_detail)
    except Exception as e:
        error_detail = f"Unexpected error downloading file ({full_url}): {str(e)}"
        print(error_detail)
        raise HTTPException(status_code=500, detail=error_detail)


@tool
def erpnext_get_doctype_structure(doctype_name: str) -> dict:
    """
    Retrieves the structure and metadata of a DocType from ERPNext.
    Input: doctype_name (string): The name of the DocType.
    """
    try:
        response = make_erpnext_request("GET", f"/api/method/frappe.desk.form.load.getdoctype", params={"doctype": doctype_name})
        if response and isinstance(response.get("docs"), list) and len(response["docs"]) > 0:
            doc_meta = response["docs"][0]
            return {
                "name": doc_meta.get("name"),
                "fields": [{"fieldname": f.get("fieldname"), "label": f.get("label"), "fieldtype": f.get("fieldtype"), "options": f.get("options"), "reqd": f.get("reqd")} for f in doc_meta.get("fields", [])],
                "permissions": doc_meta.get("permissions")
            }
        return response
    except HTTPException as e:
        return {"error": str(e.detail), "status_code": e.status_code}
    except Exception as e:
        return {"error": f"Unexpected error fetching DocType structure for {doctype_name}: {str(e)}"}

@tool
def erpnext_get_document(doctype_name: str, document_name: str, fields: list[str] = None) -> dict:
    """
    Retrieves a specific document from a DocType in ERPNext.
    Input:
        doctype_name (string): The DocType name.
        document_name (string): The document identifier.
        fields (list[string], optional): List of fields to retrieve.
    """
    try:
        endpoint = f"/api/resource/{doctype_name}/{document_name}"
        params = {}
        if fields:
            params["fields"] = json.dumps(fields)

        response = make_erpnext_request("GET", endpoint, params=params)
        return response.get("data", response)
    except HTTPException as e:
        return {"error": str(e.detail), "status_code": e.status_code}
    except Exception as e:
        return {"error": f"Unexpected error fetching document {doctype_name}/{document_name}: {str(e)}"}

@tool
def erpnext_create_document(doctype_name: str, data: dict) -> dict:
    """
    Creates a new document in a DocType in ERPNext.
    Input:
        doctype_name (string): The DocType name.
        data (dict): Dictionary of field names and values for the new document.
    """
    try:
        response = make_erpnext_request("POST", f"/api/resource/{doctype_name}", data=data)
        return response.get("data", response)
    except HTTPException as e:
        return {"error": str(e.detail), "status_code": e.status_code}
    except Exception as e:
        return {"error": f"Unexpected error creating document in {doctype_name}: {str(e)}"}

@tool
def erpnext_update_document(doctype_name: str, document_name: str, data: dict) -> dict:
    """
    Updates an existing document in a DocType in ERPNext.
    Input:
        doctype_name (string): The DocType name.
        document_name (string): The document identifier.
        data (dict): Dictionary of field names and new values to update.
    """
    try:
        response = make_erpnext_request("PUT", f"/api/resource/{doctype_name}/{document_name}", data=data)
        return response.get("data", response)
    except HTTPException as e:
        return {"error": str(e.detail), "status_code": e.status_code}
    except Exception as e:
        return {"error": f"Unexpected error updating document {doctype_name}/{document_name}: {str(e)}"}

@tool
def erpnext_delete_document(doctype_name: str, document_name: str) -> dict:
    """
    Deletes a specific document from a DocType in ERPNext.
    Input:
        doctype_name (string): The DocType name.
        document_name (string): The document identifier.
    """
    try:
        response = make_erpnext_request("DELETE", f"/api/resource/{doctype_name}/{document_name}")
        return response
    except HTTPException as e:
        return {"error": str(e.detail), "status_code": e.status_code}
    except Exception as e:
        return {"error": f"Unexpected error deleting document {doctype_name}/{document_name}: {str(e)}"}

@tool
def erpnext_execute_method(method_path: str, arguments: dict = None) -> dict:
    """
    Executes a whitelisted server-side method in ERPNext.
    Input:
        method_path (string): The dotted path to the method.
        arguments (dict, optional): Arguments for the method.
    """
    try:
        response = make_erpnext_request("POST", f"/api/method/{method_path}", data=arguments or {})
        return response.get("message", response)
    except HTTPException as e:
        return {"error": str(e.detail), "status_code": e.status_code}
    except Exception as e:
        return {"error": f"Unexpected error executing method {method_path}: {str(e)}"}

@tool
def erpnext_list_documents(
    doctype_name: str,
    filters: list[list[str]] = None,
    fields: list[str] = None,
    order_by: str = None,
    limit_start: int = 0,
    limit_page_length: int = 20
) -> dict:
    """
    Retrieves a list of documents from a DocType in ERPNext with filtering, sorting, and pagination.
    Input:
        doctype_name (string): The DocType name.
        filters (list[list[str]], optional): List of filter conditions.
        fields (list[str], optional): List of fields to retrieve.
        order_by (str, optional): Field to sort by.
        limit_start (int, optional): Starting index for pagination.
        limit_page_length (int, optional): Number of documents per page.
    """
    try:
        params = {
            "limit_start": limit_start,
            "limit_page_length": limit_page_length
        }
        if fields:
            params["fields"] = json.dumps(fields)
        if filters:
            params["filters"] = json.dumps(filters)
        if order_by:
            params["order_by"] = order_by

        response = make_erpnext_request("GET", f"/api/resource/{doctype_name}", params=params)
        return response.get("data", response) # The list is usually in the "data" key
    except HTTPException as e:
        return {"error": str(e.detail), "status_code": e.status_code}
    except Exception as e:
        return {"error": f"Unexpected error listing documents for {doctype_name}: {str(e)}"}

@tool
def erpnext_get_report(report_name: str, filters: dict = None) -> dict:
    """
    Retrieves data from a specific report in ERPNext.
    Input:
        report_name (string): The name of the Report.
        filters (dict, optional): Filters for the report.
    """
    try:
        params = {"report_name": report_name}
        if filters:
            params["filters"] = json.dumps(filters)

        # Using the standard method for running reports.
        # Note: Some reports might have dedicated API endpoints or require specific method paths.
        # This uses the generic `run` method for query reports.
        response = make_erpnext_request("POST", "/api/method/frappe.desk.query_report.run", data=params)
        
        # The actual report data is often in response.message.result or response.message
        # and might include 'columns' and 'result' (list of lists or list of dicts)
        if response and response.get("message"):
            return response["message"]
        return response
    except HTTPException as e:
        return {"error": str(e.detail), "status_code": e.status_code}
    except Exception as e:
        return {"error": f"Unexpected error fetching report {report_name}: {str(e)}"}

@tool
def erpnext_get_file_content_from_url(file_relative_url: str) -> dict:
    """
    Downloads file content from a relative URL in ERPNext.
    Input: file_relative_url (string): The relative URL path to the file.
    """
    try:
        file_bytes = download_erpnext_file_content(file_relative_url)
        import base64
        encoded_content = base64.b64encode(file_bytes).decode('utf-8')
        return {
            "file_name": os.path.basename(file_relative_url),
            "content_base64": encoded_content,
            "message": f"Successfully retrieved content for {file_relative_url}"
        }
    except HTTPException as e:
        return {"error": str(e.detail), "status_code": e.status_code, "file_relative_url": file_relative_url}
    except Exception as e:
        return {"error": f"Unexpected error fetching file content from URL {file_relative_url}: {str(e)}", "file_relative_url": file_relative_url}

# List of ERPNext tools to be imported by the main agent setup
erpnext_tools_list = [
    erpnext_get_doctype_structure,
    erpnext_get_document,
    erpnext_list_documents,
    erpnext_create_document,
    erpnext_update_document,
    erpnext_delete_document,
    erpnext_execute_method,
    erpnext_get_report,
    erpnext_get_file_content_from_url, # Added new tool for fetching file content
]