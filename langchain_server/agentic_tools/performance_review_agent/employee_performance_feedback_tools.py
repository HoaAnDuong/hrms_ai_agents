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
class CreateEmployeePerformanceFeedbackInput(BaseModel):
    feedback_data: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains data for a new Employee Performance Feedback record (e.g., [{'employee': 'EMP-001', 'reviewer': 'HR-001', 'appraisal': 'APR-001', 'feedback_criteria': [{'criteria': 'Communication', 'rating': 4}], 'feedback': 'Good communication skills.'}]). Each dictionary must include values for all mandatory fields of the Employee Performance Feedback DocType in ERPNext.")

class UpdateEmployeePerformanceFeedbackInput(BaseModel):
    updates: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains the 'feedback_name' (or Name) and 'data' (dictionary of fields/values to update) for a feedback record (e.g., [{'feedback_name': 'EPF-001', 'data': {'feedback': 'Improved communication skills.'}}]).")

class GetEmployeePerformanceFeedbackInput(BaseModel):
    feedback_name: str = Field(description="The Name of the employee performance feedback to retrieve details for.")

class ListEmployeePerformanceFeedbackInput(BaseModel):
    filters: Optional[List[List[Any]]] = Field(None, description="Optional: List of filters to apply (e.g., [['employee', '=', 'EMP-001'], ['reviewer', '=', 'HR-001']]).")
    fields: Optional[List[str]] = Field(None, description="Optional: List of fields to retrieve (e.g., ['name', 'employee', 'feedback']).")
    limit_start: Optional[int] = Field(0, description="Optional: Start index for pagination.")
    limit_page_length: Optional[int] = Field(20, description="Optional: Number of records per page.")

class DeleteEmployeePerformanceFeedbackInput(BaseModel):
    feedback_name: str = Field(description="The Name of the employee performance feedback to delete. Use with caution.")

@tool(args_schema=CreateEmployeePerformanceFeedbackInput)
async def create_employee_performance_feedback_records(feedback_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Creates multiple new Employee Performance Feedback records in ERPNext. This tool is used to capture 360-degree feedback on employee performance.
    It can optionally check and create related DocTypes like Employee, Appraisal if they don't exist.

    Input:
        feedback_data (List[Dict[str, Any]]): A list of dictionaries, where each dictionary contains the data for a new feedback record.
                                                Keys should be field names of the Employee Performance Feedback DocType (e.g., 'employee', 'reviewer', 'appraisal', 'feedback_criteria', 'feedback').
                                                Each dictionary must include values for all mandatory fields.
    """
    results = []
    for feedback_item in feedback_data:
        try:
            # Optional: Check and create Employee if provided
            if 'employee' in feedback_item and feedback_item['employee']:
                emp_id = feedback_item['employee']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Employee", "document_name": emp_id})
                except Exception:
                    print(f"Employee '{emp_id}' not found. Skipping creation of employee from feedback tool.")

            # Optional: Check and create Appraisal if provided
            if 'appraisal' in feedback_item and feedback_item['appraisal']:
                appraisal_name = feedback_item['appraisal']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Appraisal", "document_name": appraisal_name})
                except Exception:
                    print(f"Appraisal '{appraisal_name}' not found. Skipping creation of appraisal from feedback tool.")

            create_result = await erpnext_create_document.ainvoke({"doctype_name": "Employee Performance Feedback", "data": feedback_item})
            results.append({"feedback_data": feedback_item, "result": create_result})
        except Exception as e:
            results.append({"feedback_data": feedback_item, "error": str(e)})
            print(f"Error creating employee performance feedback record for {feedback_item.get('employee', 'N/A')}: {e}")
    return results

@tool(args_schema=UpdateEmployeePerformanceFeedbackInput)
async def update_employee_performance_feedback_records(updates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Updates specific fields of multiple existing Employee Performance Feedback records in ERPNext using their Names.
    This tool is used to modify details for several feedback records at once, e.g., updating feedback text or ratings.

    Input:
        updates (List[Dict[str, Any]]): A list of dictionaries, where each dictionary contains the 'feedback_name'
                                        and 'data' (dictionary of fields/values to update) for a feedback record.
                                        Keys in the 'data' dictionary should be ERPNext Employee Performance Feedback DocType field names.
    """
    results = []
    for update_item in updates:
        feedback_name = update_item.get('feedback_name')
        data = update_item.get('data')
        if not feedback_name or not data:
            results.append({"update_item": update_item, "error": "Missing feedback_name or data in update item."})
            continue

        try:
            update_result = await erpnext_update_document.ainvoke({"doctype_name": "Employee Performance Feedback", "document_name": feedback_name, "data": data})
            results.append({"feedback_name": feedback_name, "data": data, "result": update_result})
        except Exception as e:
            results.append({"feedback_name": feedback_name, "data": data, "error": str(e)})
            print(f"Error updating employee performance feedback record {feedback_name}: {e}")
    return results

@tool(args_schema=GetEmployeePerformanceFeedbackInput)
def get_employee_performance_feedback_details(feedback_name: str) -> Dict[str, Any]:
    """
    Retrieves all details for a specific Employee Performance Feedback record from ERPNext using its Name.
    This tool is used to fetch a complete feedback document.

    Input:
        feedback_name (str): The unique identifier (Name) of the feedback record whose details are to be retrieved from ERPNext.
    """
    return erpnext_get_document.invoke({"doctype_name": "Employee Performance Feedback", "document_name": feedback_name})

@tool(args_schema=ListEmployeePerformanceFeedbackInput)
def list_employee_performance_feedback(filters: Optional[List[List[Any]]] = None, fields: Optional[List[str]] = ["*"], limit_start: Optional[int] = 0, limit_page_length: Optional[int] = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of Employee Performance Feedback records from ERPNext. This tool supports filtering the list based on various criteria
    (e.g., employee, reviewer, appraisal), selecting specific fields to retrieve for each feedback record, and paginating the results.
    It's useful for generating lists of feedback based on certain conditions.

    Input:
        filters (Optional[List[List[Any]]]): A list of filter conditions to apply. Each filter is a list containing three elements:
                                            ["field_name", "operator", "value"]. Example: [["employee", "=", "EMP-001"], ["reviewer", "=", "HR-001"]].
        fields (Optional[List[str]]): A list of specific field names (as strings) to retrieve for each feedback record.
                                      If not provided, all fields will be returned. Example: ["name", "employee", "feedback"].
        limit_start (Optional[int]): The starting index (0-based) for pagination. Defaults to 0.
        limit_page_length (Optional[int]): The maximum number of feedback records to return in a single request. Defaults to 50.
    """
    args = {"doctype_name": "Employee Performance Feedback"}
    if filters is not None: args["filters"] = filters
    if fields is not None: args["fields"] = fields
    if limit_start is not None: args["limit_start"] = limit_start
    if limit_page_length is not None: args["limit_page_length"] = limit_page_length
    return erpnext_list_documents.invoke(args)

@tool(args_schema=DeleteEmployeePerformanceFeedbackInput)
def delete_employee_performance_feedback_record(feedback_name: str) -> Dict[str, Any]:
    """
    Deletes a specific Employee Performance Feedback record from ERPNext using its Name. This action is typically irreversible and should be used with caution.

    Input:
        feedback_name (str): The unique identifier (Name) of the feedback record to be deleted from ERPNext.
    """
    return erpnext_delete_document.invoke({"doctype_name": "Employee Performance Feedback", "document_name": feedback_name})