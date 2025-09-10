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
class CreateDesignationsInput(BaseModel):
    designations_data: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains data for a new designation record (e.g., [{'designation_name': 'Software Engineer', 'description': 'Develops and maintains software.'}, {'designation_name': 'Project Manager'}]). Each dictionary must include values for all mandatory fields of the Designation DocType in ERPNext.")

class UpdateDesignationsInput(BaseModel):
    updates: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains the 'designation_name' and 'data' (dictionary of fields/values to update) for a designation (e.g., [{'designation_name': 'Software Engineer', 'data': {'description': 'Senior Software Engineer'}}]).")

class GetDesignationInput(BaseModel):
    designation_name: str = Field(description="The Name of the designation to retrieve details for.")

class ListDesignationsInput(BaseModel):
    filters: Optional[List[List[Any]]] = Field(None, description="Optional: List of filters to apply.")
    fields: Optional[List[str]] = Field(None, description="Optional: List of fields to retrieve (e.g., ['name', 'description']).")
    limit_start: Optional[int] = Field(0, description="Optional: Start index for pagination.")
    limit_page_length: Optional[int] = Field(20, description="Optional: Number of records per page.")

class DeleteDesignationInput(BaseModel):
    designation_name: str = Field(description="The Name of the designation to delete. Use with caution.")

@tool(args_schema=CreateDesignationsInput)
async def create_designation_records(designations_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Creates multiple new Designation records in ERPNext. This tool is used to define new job titles or roles within the organization.

    Input:
        designations_data (List[Dict[str, Any]]): A list of dictionaries, where each dictionary contains the data for a new designation record. The keys should be the field names of the Designation DocType in ERPNext (e.g., 'designation_name', 'description'). Each dictionary must include values for all mandatory fields of the Designation DocType. This parameter is required.
    """
    results = []
    for designation_data in designations_data:
        try:
            create_result = await erpnext_create_document.ainvoke({"doctype_name": "Designation", "data": designation_data})
            results.append({"designation_data": designation_data, "result": create_result})
        except Exception as e:
            results.append({"designation_data": designation_data, "error": str(e)})
            print(f"Error creating designation record {designation_data.get('designation_name', 'N/A')}: {e}")
    return results

@tool(args_schema=UpdateDesignationsInput)
async def update_designation_records(updates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Updates specific fields of multiple existing Designation records in ERPNext using their Names. This tool is used to modify details for several designations at once.

    Input:
        updates (List[Dict[str, Any]]): A list of dictionaries, where each dictionary contains the 'designation_name' and 'data' (dictionary of fields/values to update) for a designation. Keys in the 'data' dictionary should be ERPNext Designation DocType field names (e.g., 'description'). This parameter is required.
    """
    results = []
    for update_item in updates:
        designation_name = update_item.get('designation_name')
        data = update_item.get('data')
        if not designation_name or not data:
            results.append({"update_item": update_item, "error": "Missing designation_name or data in update item."})
            continue

        try:
            update_result = await erpnext_update_document.ainvoke({"doctype_name": "Designation", "document_name": designation_name, "data": data})
            results.append({"designation_name": designation_name, "data": data, "result": update_result})
        except Exception as e:
            results.append({"designation_name": designation_name, "data": data, "error": str(e)})
            print(f"Error updating designation record {designation_name}: {e}")
    return results

@tool(args_schema=GetDesignationInput)
def get_designation_details(designation_name: str) -> Dict[str, Any]:
    """
    Retrieves all details for a specific Designation record from ERPNext using its Name. This tool is used to fetch a designation's complete information.

    Input:
        designation_name (str): The unique identifier (Name) of the designation whose details are to be retrieved from ERPNext. This parameter is required.
    """
    # This tool wraps the generic erpnext_get_document tool
    return erpnext_get_document.invoke({"doctype_name": "Designation", "document_name": designation_name})

@tool(args_schema=ListDesignationsInput)
def list_designations(filters: Optional[List[List[Any]]] = None, fields: Optional[List[str]] = ["*"], limit_start: Optional[int] = 0, limit_page_length: Optional[int] = 200) -> List[Dict[str, Any]]:
    """
    Retrieves a list of Designation records from ERPNext. This tool supports filtering the list based on various criteria, selecting specific fields to retrieve for each designation, and paginating the results. It's useful for generating lists of available job titles.

    Input:
        filters (Optional[List[List[Any]]]): A list of filter conditions to apply. Each filter is a list containing three elements: ["field_name", "operator", "value"]. Example: [["description", "like", "%Senior%"]]. This parameter is optional.
        fields (Optional[List[str]]): A list of specific field names (as strings) to retrieve for each designation record. If not provided, a default set of fields will be returned. Example: ["name", "description"]. This parameter is optional.
        limit_start (Optional[int]): The starting index (0-based) for pagination. Use this to retrieve results in batches. Defaults to 0. This parameter is optional.
        limit_page_length (Optional[int]): The maximum number of designation records to return in a single request. Use this for pagination. Defaults to 20. This parameter is optional.
    """
    # This tool wraps the generic erpnext_list_documents tool
    args = {"doctype_name": "Designation"}
    if filters is not None: args["filters"] = filters
    if fields is not None: args["fields"] = fields
    if limit_start is not None: args["limit_start"] = limit_start
    if limit_page_length is not None: args["limit_page_length"] = limit_page_length
    return erpnext_list_documents.invoke(args)

@tool(args_schema=DeleteDesignationInput)
def delete_designation_record(designation_name: str) -> Dict[str, Any]:
    """
    Deletes a specific Designation record from ERPNext using its Name. This action is typically irreversible and should be used with caution.

    Input:
        designation_name (str): The unique identifier (Name) of the designation record to be deleted from ERPNext. This parameter is required.
    """
    # This tool wraps the generic erpnext_delete_document tool
    return erpnext_delete_document.invoke({"doctype_name": "Designation", "document_name": designation_name})

# Note: Additional specialized tools for designations could be added here,
# e.g., 'list_employees_with_designation' which would wrap list_employees with a filter.