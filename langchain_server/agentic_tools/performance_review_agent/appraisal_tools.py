from langchain_core.tools import tool
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional

# Import generic ERPNext tools
from tools.erpnext_tools import (
    erpnext_create_document,
    erpnext_update_document,
    erpnext_get_document,
    erpnext_list_documents,
    erpnext_delete_document
)

# Define Pydantic models for tool inputs
class CreateAppraisalsInput(BaseModel):
    appraisals_data: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains data for a new Appraisal record (e.g., [{'employee': 'EMP-001', 'appraisal_cycle': 'FY2024-Q1', 'appraisal_template': 'Software Engineer Appraisal'}]). Each dictionary must include values for all mandatory fields of the Appraisal DocType in ERPNext.")

class UpdateAppraisalsInput(BaseModel):
    updates: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains the 'appraisal_name' (or Name) and 'data' (dictionary of fields/values to update) for an appraisal (e.g., [{'appraisal_name': 'APR-001', 'data': {'final_score': 4.5}}]).")

class GetAppraisalInput(BaseModel):
    appraisal_name: str = Field(description="The Name of the appraisal to retrieve details for.")

class ListAppraisalsInput(BaseModel):
    filters: Optional[List[List[Any]]] = Field(None, description="Optional: List of filters to apply (e.g., [['employee', '=', 'EMP-001'], ['appraisal_cycle', '=', 'FY2024-Q1']]).")
    fields: Optional[List[str]] = Field(None, description="Optional: List of fields to retrieve (e.g., ['name', 'employee', 'final_score']).")
    limit_start: Optional[int] = Field(0, description="Optional: Start index for pagination.")
    limit_page_length: Optional[int] = Field(20, description="Optional: Number of records per page.")

class DeleteAppraisalInput(BaseModel):
    appraisal_name: str = Field(description="The Name of the appraisal to delete. Use with caution.")

@tool(args_schema=CreateAppraisalsInput)
async def create_appraisal_records(appraisals_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Creates multiple new Appraisal records in ERPNext. This tool is used to initiate performance review documents for employees.
    It can optionally check and create related DocTypes like Employee, Appraisal Cycle, Appraisal Template if they don't exist.

    Input:
        appraisals_data (List[Dict[str, Any]]): A list of dictionaries, where each dictionary contains the data for a new appraisal record.
                                                Keys should be field names of the Appraisal DocType (e.g., 'employee', 'appraisal_cycle', 'appraisal_template').
                                                Each dictionary must include values for all mandatory fields.
    """
    results = []
    for appraisal_data in appraisals_data:
        try:
            # Optional: Check and create Employee if provided
            if 'employee' in appraisal_data and appraisal_data['employee']:
                emp_id = appraisal_data['employee']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Employee", "document_name": emp_id})
                except Exception:
                    print(f"Employee '{emp_id}' not found. Skipping creation of employee from appraisal tool.")
                    # Optionally, you could call create_employee_records here if desired,
                    # but for now, we assume employees should exist or be handled by HR Info Agent.
                    # For this tool, we'll just log and continue if employee not found.

            # Optional: Check and create Appraisal Cycle if provided
            if 'appraisal_cycle' in appraisal_data and appraisal_data['appraisal_cycle']:
                cycle_name = appraisal_data['appraisal_cycle']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Appraisal Cycle", "document_name": cycle_name})
                except Exception:
                    print(f"Appraisal Cycle '{cycle_name}' not found. Skipping creation of appraisal cycle from appraisal tool.")

            # Optional: Check and create Appraisal Template if provided
            if 'appraisal_template' in appraisal_data and appraisal_data['appraisal_template']:
                template_name = appraisal_data['appraisal_template']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Appraisal Template", "document_name": template_name})
                except Exception:
                    print(f"Appraisal Template '{template_name}' not found. Skipping creation of appraisal template from appraisal tool.")

            create_result = await erpnext_create_document.ainvoke({"doctype_name": "Appraisal", "data": appraisal_data})
            results.append({"appraisal_data": appraisal_data, "result": create_result})
        except Exception as e:
            results.append({"appraisal_data": appraisal_data, "error": str(e)})
            print(f"Error creating appraisal record {appraisal_data.get('employee', 'N/A')}: {e}")
    return results

@tool(args_schema=UpdateAppraisalsInput)
async def update_appraisal_records(updates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Updates specific fields of multiple existing Appraisal records in ERPNext using their Names.
    This tool is used to modify details for several appraisals at once, e.g., updating final scores or remarks.

    Input:
        updates (List[Dict[str, Any]]): A list of dictionaries, where each dictionary contains the 'appraisal_name'
                                        and 'data' (dictionary of fields/values to update) for an appraisal.
                                        Keys in the 'data' dictionary should be ERPNext Appraisal DocType field names.
    """
    results = []
    for update_item in updates:
        appraisal_name = update_item.get('appraisal_name')
        data = update_item.get('data')
        if not appraisal_name or not data:
            results.append({"update_item": update_item, "error": "Missing appraisal_name or data in update item."})
            continue

        try:
            update_result = await erpnext_update_document.ainvoke({"doctype_name": "Appraisal", "document_name": appraisal_name, "data": data})
            results.append({"appraisal_name": appraisal_name, "data": data, "result": update_result})
        except Exception as e:
            results.append({"appraisal_name": appraisal_name, "data": data, "error": str(e)})
            print(f"Error updating appraisal record {appraisal_name}: {e}")
    return results

@tool(args_schema=GetAppraisalInput)
def get_appraisal_details(appraisal_name: str) -> Dict[str, Any]:
    """
    Retrieves all details for a specific Appraisal record from ERPNext using its Name.
    This tool is used to fetch a complete performance appraisal document.

    Input:
        appraisal_name (str): The unique identifier (Name) of the appraisal whose details are to be retrieved from ERPNext.
    """
    return erpnext_get_document.invoke({"doctype_name": "Appraisal", "document_name": appraisal_name})

@tool(args_schema=ListAppraisalsInput)
def list_appraisals(filters: Optional[List[List[Any]]] = None, fields: Optional[List[str]] = ["*"], limit_start: Optional[int] = 0, limit_page_length: Optional[int] = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of Appraisal records from ERPNext. This tool supports filtering the list based on various criteria
    (e.g., employee, appraisal cycle), selecting specific fields to retrieve for each appraisal, and paginating the results.
    It's useful for generating lists of appraisals based on certain conditions.

    Input:
        filters (Optional[List[List[Any]]]): A list of filter conditions to apply. Each filter is a list containing three elements:
                                            ["field_name", "operator", "value"]. Example: [["employee", "=", "EMP-001"], ["docstatus", "=", 1]].
        fields (Optional[List[str]]): A list of specific field names (as strings) to retrieve for each appraisal record.
                                      If not provided, all fields will be returned. Example: ["name", "employee", "final_score"].
        limit_start (Optional[int]): The starting index (0-based) for pagination. Defaults to 0.
        limit_page_length (Optional[int]): The maximum number of appraisal records to return in a single request. Defaults to 50.
    """
    args = {"doctype_name": "Appraisal"}
    if filters is not None: args["filters"] = filters
    if fields is not None: args["fields"] = fields
    if limit_start is not None: args["limit_start"] = limit_start
    if limit_page_length is not None: args["limit_page_length"] = limit_page_length
    return erpnext_list_documents.invoke(args)

@tool(args_schema=DeleteAppraisalInput)
def delete_appraisal_record(appraisal_name: str) -> Dict[str, Any]:
    """
    Deletes a specific Appraisal record from ERPNext using its Name. This action is typically irreversible and should be used with caution.

    Input:
        appraisal_name (str): The unique identifier (Name) of the appraisal record to be deleted from ERPNext.
    """
    return erpnext_delete_document.invoke({"doctype_name": "Appraisal", "document_name": appraisal_name})