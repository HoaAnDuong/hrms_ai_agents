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
class CreateDepartmentsInput(BaseModel):
    departments_data: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains data for a new department record (e.g., [{'department_name': 'Marketing', 'head_of_department': 'EMP-005'}, {'department_name': 'Finance'}]). Each dictionary must include values for all mandatory fields of the Department DocType in ERPNext.")

class UpdateDepartmentsInput(BaseModel):
    updates: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains the 'department_name' and 'data' (dictionary of fields/values to update) for a department (e.g., [{'department_name': 'Marketing', 'data': {'head_of_department': 'EMP-010'}}]).")

class GetDepartmentInput(BaseModel):
    department_name: str = Field(description="The Name of the department to retrieve details for.")

class ListDepartmentsInput(BaseModel):
    filters: Optional[List[List[Any]]] = Field(None, description="Optional: List of filters to apply (e.g., [['head_of_department', '!=', '']]).")
    fields: Optional[List[str]] = Field(None, description="Optional: List of fields to retrieve (e.g., ['name', 'head_of_department']).")
    limit_start: Optional[int] = Field(0, description="Optional: Start index for pagination.")
    limit_page_length: Optional[int] = Field(20, description="Optional: Number of records per page.")

class DeleteDepartmentInput(BaseModel):
    department_name: str = Field(description="The Name of the department to delete. Use with caution.")

@tool(args_schema=CreateDepartmentsInput)
async def create_department_records(departments_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Creates multiple new Department records in ERPNext. This tool is used to add new organizational departments to the system.

    Input:
        departments_data (List[Dict[str, Any]]): A list of dictionaries, where each dictionary contains the data for a new department record. The keys should be the field names of the Department DocType in ERPNext (e.g., 'department_name', 'parent_department', 'head_of_department'). Each dictionary must include values for all mandatory fields of the Department DocType. This parameter is required.
    """
    results = []
    for department_data in departments_data:
        try:
            create_result = await erpnext_create_document.ainvoke({"doctype_name": "Department", "data": department_data})
            results.append({"department_data": department_data, "result": create_result})
        except Exception as e:
            results.append({"department_data": department_data, "error": str(e)})
            print(f"Error creating department record {department_data.get('department_name', 'N/A')}: {e}")
    return results

@tool(args_schema=UpdateDepartmentsInput)
async def update_department_records(updates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Updates specific fields of multiple existing Department records in ERPNext using their Names. This tool is used to modify details for several departments at once.

    Input:
        updates (List[Dict[str, Any]]): A list of dictionaries, where each dictionary contains the 'department_name' and 'data' (dictionary of fields/values to update) for a department. Keys in the 'data' dictionary should be ERPNext Department DocType field names (e.g., 'head_of_department', 'description'). This parameter is required.
    """
    results = []
    for update_item in updates:
        department_name = update_item.get('department_name')
        data = update_item.get('data')
        if not department_name or not data:
            results.append({"update_item": update_item, "error": "Missing department_name or data in update item."})
            continue

        try:
            update_result = await erpnext_update_document.ainvoke({"doctype_name": "Department", "document_name": department_name, "data": data})
            results.append({"department_name": department_name, "data": data, "result": update_result})
        except Exception as e:
            results.append({"department_name": department_name, "data": data, "error": str(e)})
            print(f"Error updating department record {department_name}: {e}")
    return results

@tool(args_schema=GetDepartmentInput)
def get_department_details(department_name: str) -> Dict[str, Any]:
    """
    Retrieves all details for a specific Department record from ERPNext using its Name. This tool is used to fetch a department's complete information.

    Input:
        department_name (str): The unique identifier (Name) of the department whose details are to be retrieved from ERPNext. This parameter is required.
    """
    # This tool wraps the generic erpnext_get_document tool
    return erpnext_get_document.invoke({"doctype_name": "Department", "document_name": department_name})

@tool(args_schema=ListDepartmentsInput)
def list_departments(filters: Optional[List[List[Any]]] = None, fields: Optional[List[str]] = ["*"], limit_start: Optional[int] = 0, limit_page_length: Optional[int] = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of Department records from ERPNext. This tool supports filtering the list based on various criteria (e.g., parent department, head of department), selecting specific fields to retrieve for each department, and paginating the results. It's useful for generating lists of departments based on certain conditions.

    Input:
        filters (Optional[List[List[Any]]]): A list of filter conditions to apply. Each filter is a list containing three elements: ["field_name", "operator", "value"]. Example: [["parent_department", "=", "Management"], ["head_of_department", "!=", ""]]. This parameter is optional.
        fields (Optional[List[str]]): A list of specific field names (as strings) to retrieve for each department record. If not provided, a default set of fields will be returned. Example: ["name", "head_of_department", "employee_count"]. This parameter is optional.
        limit_start (Optional[int]): The starting index (0-based) for pagination. Use this to retrieve results in batches. Defaults to 0. This parameter is optional.
        limit_page_length (Optional[int]): The maximum number of department records to return in a single request. Use this for pagination. Defaults to 20. This parameter is optional.
    """
    # This tool wraps the generic erpnext_list_documents tool
    args = {"doctype_name": "Department"}
    if filters is not None: args["filters"] = filters
    if fields is not None: args["fields"] = fields
    if limit_start is not None: args["limit_start"] = limit_start
    if limit_page_length is not None: args["limit_page_length"] = limit_page_length
    return erpnext_list_documents.invoke(args)

@tool(args_schema=DeleteDepartmentInput)
def delete_department_record(department_name: str) -> Dict[str, Any]:
    """
    Deletes a specific Department record from ERPNext using its Name. This action is typically irreversible and should be used with caution.

    Input:
        department_name (str): The unique identifier (Name) of the department record to be deleted from ERPNext. This parameter is required.
    """
    # This tool wraps the generic erpnext_delete_document tool
    return erpnext_delete_document.invoke({"doctype_name": "Department", "document_name": department_name})

# Note: Additional specialized tools for departments could be added here,
# e.g., 'list_employees_in_department' which would wrap list_employees with a filter.