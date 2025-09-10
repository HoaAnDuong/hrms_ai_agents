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
class CreateEmployeesInput(BaseModel):
    employees_data: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains data for a new employee record (e.g., [{'full_name': 'John Doe', 'employee_id': 'EMP-001', 'department': 'Sales'}, {'full_name': 'Jane Smith', 'employee_id': 'EMP-002', 'designation': 'Manager'}]). Each dictionary must include values for all mandatory fields of the Employee DocType in ERPNext. Optional fields like 'department' and 'designation' can be included.")

class UpdateEmployeesInput(BaseModel):
    updates: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains the 'employee_id' (or Name) and 'data' (dictionary of fields/values to update) for an employee (e.g., [{'employee_id': 'EMP-001', 'data': {'department': 'Marketing'}}, {'employee_id': 'EMP-002', 'data': {'status': 'Inactive'}}]). Optional fields like 'department' and 'designation' can be included in the 'data' dictionary.")

class GetEmployeeInput(BaseModel):
    employee_id: str = Field(description="The Employee ID or Name of the employee to retrieve details for.")

class ListEmployeesInput(BaseModel):
    filters: Optional[List[List[Any]]] = Field(None, description="Optional: List of filters to apply (e.g., [['department', '=', 'Sales']]).")
    fields: Optional[List[str]] = Field(None, description="Optional: List of fields to retrieve (e.g., ['employee_id', 'full_name', 'department']).")
    limit_start: Optional[int] = Field(0, description="Optional: Start index for pagination.")
    limit_page_length: Optional[int] = Field(20, description="Optional: Number of records per page.")

class DeleteEmployeeInput(BaseModel):
    employee_id: str = Field(description="The Employee ID or Name of the employee to delete.")

@tool(args_schema=CreateEmployeesInput)
async def create_employee_records(employees_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Creates multiple new Employee records in ERPNext. This tool is used to onboard multiple new employees by creating their profiles in the system.
    Optionally checks if provided Department and Designation exist and creates them if they don't.

    Input:
        employees_data (List[Dict[str, Any]]): A list of dictionaries, where each dictionary contains the data for a new employee record. The keys should be the field names of the Employee DocType in ERPNext (e.g., 'full_name', 'employee_id', 'date_of_joining', 'department', 'designation', 'personal_email', 'cell_number'). Each dictionary must include values for all mandatory fields of the Employee DocType. Optional fields like 'department' and 'designation' can be included. This parameter is required.
    """
    results = []
    for employee_data in employees_data:
        try:
            # Check and create Department if provided
            if 'department' in employee_data and employee_data['department']:
                dept_name = employee_data['department']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Department", "document_name": dept_name})
                    print(f"Department '{dept_name}' already exists.")
                except Exception:
                    print(f"Department '{dept_name}' not found. Creating...")
                    create_dept_result = await erpnext_create_document.ainvoke({"doctype_name": "Department", "data": {"department_name": dept_name}})
                    if 'error' in create_dept_result:
                        raise Exception(f"Failed to create Department '{dept_name}': {create_dept_result['error']}")
                    print(f"Department '{dept_name}' created successfully.")

            # Check and create Designation if provided
            if 'designation' in employee_data and employee_data['designation']:
                desg_name = employee_data['designation']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Designation", "document_name": desg_name})
                    print(f"Designation '{desg_name}' already exists.")
                except Exception:
                    print(f"Designation '{desg_name}' not found. Creating...")
                    create_desg_result = await erpnext_create_document.ainvoke({"doctype_name": "Designation", "data": {"designation_name": desg_name}})
                    if 'error' in create_desg_result:
                        raise Exception(f"Failed to create Designation '{desg_name}': {create_desg_result['error']}")
                    print(f"Designation '{desg_name}' created successfully.")

            # Create Employee record
            create_result = await erpnext_create_document.ainvoke({"doctype_name": "Employee", "data": employee_data})
            results.append({"employee_data": employee_data, "result": create_result})
        except Exception as e:
            results.append({"employee_data": employee_data, "error": str(e)})
            print(f"Error creating employee record {employee_data.get('employee_id', employee_data.get('full_name', 'N/A'))}: {e}")

    return results

@tool(args_schema=UpdateEmployeesInput)
async def update_employee_records(updates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Updates specific fields of multiple existing Employee records in ERPNext. This tool is used to modify details for several employees at once.
    Optionally checks if provided Department and Designation exist and creates them if they don't.

    Input:
        updates (List[Dict[str, Any]]): A list of dictionaries, where each dictionary contains the 'employee_id' (or Name) and 'data' (dictionary of fields/values to update) for an employee. Keys in the 'data' dictionary should be ERPNext Employee DocType field names (e.g., 'department', 'status', 'cell_number'). This parameter is required.
    """
    results = []
    for update_item in updates:
        employee_id = update_item.get('employee_id')
        data = update_item.get('data')
        if not employee_id or not data:
            results.append({"update_item": update_item, "error": "Missing employee_id or data in update item."})
            continue

        try:
            # Check and create Department if provided in update data
            if 'department' in data and data['department']:
                dept_name = data['department']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Department", "document_name": dept_name})
                    print(f"Department '{dept_name}' already exists.")
                except Exception:
                    print(f"Department '{dept_name}' not found. Creating...")
                    create_dept_result = await erpnext_create_document.ainvoke({"doctype_name": "Department", "data": {"department_name": dept_name}})
                    if 'error' in create_dept_result:
                        raise Exception(f"Failed to create Department '{dept_name}': {create_dept_result['error']}")
                    print(f"Department '{dept_name}' created successfully.")

            # Check and create Designation if provided in update data
            if 'designation' in data and data['designation']:
                desg_name = data['designation']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Designation", "document_name": desg_name})
                    print(f"Designation '{desg_name}' already exists.")
                except Exception:
                    print(f"Designation '{desg_name}' not found. Creating...")
                    create_desg_result = await erpnext_create_document.ainvoke({"doctype_name": "Designation", "data": {"designation_name": desg_name}})
                    if 'error' in create_desg_result:
                        raise Exception(f"Failed to create Designation '{desg_name}': {create_desg_result['error']}")
                    print(f"Designation '{desg_name}' created successfully.")

            # Update Employee record
            update_result = await erpnext_update_document.ainvoke({"doctype_name": "Employee", "document_name": employee_id, "data": data})
            results.append({"employee_id": employee_id, "data": data, "result": update_result})
        except Exception as e:
            results.append({"employee_id": employee_id, "data": data, "error": str(e)})
            print(f"Error updating employee record {employee_id}: {e}")

    return results

@tool(args_schema=GetEmployeeInput)
def get_employee_details(employee_id: str) -> Dict[str, Any]:
    """
    Retrieves all details for a specific Employee record from ERPNext using their Employee ID or Name. This tool is used to fetch an employee's complete profile information.

    Input:
        employee_id (str): The unique identifier (Employee ID or Name) of the employee whose details are to be retrieved from ERPNext. This parameter is required.
    """
    # This tool wraps the generic erpnext_get_document tool
    return erpnext_get_document.invoke({"doctype_name": "Employee", "document_name": employee_id})

@tool(args_schema=ListEmployeesInput)
def list_employees(filters: Optional[List[List[Any]]] = None, fields: Optional[List[str]] = ["name","employee_name","designation","department","branch","status"], limit_start: Optional[int] = 0, limit_page_length: Optional[int] = 200) -> List[Dict[str, Any]]:
    """
    Retrieves a list of Employee records from ERPNext. This tool supports filtering the list based on various criteria (e.g., department, status), selecting specific fields to retrieve for each employee, and paginating the results. It's useful for generating lists of employees based on certain conditions.

    Input:
        filters (Optional[List[List[Any]]]): A list of filter conditions to apply. Each filter is a list containing three elements: ["field_name", "operator", "value"]. Example: [["department", "=", "Sales"], ["status", "!=", "Inactive"]]. This parameter is optional.
        fields (Optional[List[str]]): A list of specific field names (as strings) to retrieve for each employee record. If not provided, a default set of fields will be returned. Example: ["employee_id", "full_name", "department", "status"]. This parameter is optional.
        limit_start (Optional[int]): The starting index (0-based) for pagination. Use this to retrieve results in batches. Defaults to 0. This parameter is optional.
        limit_page_length (Optional[int]): The maximum number of employee records to return in a single request. Use this for pagination. Defaults to 20. This parameter is optional.
    """
    # This tool wraps the generic erpnext_list_documents tool
    args = {"doctype_name": "Employee"}
    if filters is not None: args["filters"] = filters
    if fields is not None: args["fields"] = fields
    if limit_start is not None: args["limit_start"] = limit_start
    if limit_page_length is not None: args["limit_page_length"] = limit_page_length
    return erpnext_list_documents.invoke(args)

@tool(args_schema=DeleteEmployeeInput)
def delete_employee_record(employee_id: str) -> Dict[str, Any]:
    """
    Deletes a specific Employee record from ERPNext using their Employee ID or Name. This action is typically irreversible and should be used with caution.

    Input:
        employee_id (str): The unique identifier (Employee ID or Name) of the employee record to be deleted from ERPNext. This parameter is required.
    """
    # This tool wraps the generic erpnext_delete_document tool
    return erpnext_delete_document.invoke({"doctype_name": "Employee", "document_name": employee_id})

# Note: More complex tools like 'assign_employee_to_department' or 'process_employee_file'
# could be added here, potentially wrapping multiple ERPNext API calls or leveraging
# other specialized tools like process_hr_file_for_erpnext.