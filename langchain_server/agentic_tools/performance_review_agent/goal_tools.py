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
class CreateGoalsInput(BaseModel):
    goals_data: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains data for a new Goal record (e.g., [{'goal_name': 'Increase Sales by 10%', 'employee': 'EMP-001', 'start_date': '2024-01-01', 'end_date': '2024-12-31', 'appraisal_cycle': 'FY2024', 'kra': 'Sales Performance'}]). Each dictionary must include values for all mandatory fields of the Goal DocType in ERPNext.")

class UpdateGoalsInput(BaseModel):
    updates: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains the 'goal_name' (or Name) and 'data' (dictionary of fields/values to update) for a goal (e.g., [{'goal_name': 'Increase Sales by 10%', 'data': {'progress': 50}}]).")

class GetGoalInput(BaseModel):
    goal_name: str = Field(description="The Name of the goal to retrieve details for.")

class ListGoalsInput(BaseModel):
    filters: Optional[List[List[Any]]] = Field(None, description="Optional: List of filters to apply (e.g., [['employee', '=', 'EMP-001'], ['status', '=', 'In Progress']]).")
    fields: Optional[List[str]] = Field(None, description="Optional: List of fields to retrieve (e.g., ['name', 'goal_name', 'progress']).")
    limit_start: Optional[int] = Field(0, description="Optional: Start index for pagination.")
    limit_page_length: Optional[int] = Field(20, description="Optional: Number of records per page.")

class DeleteGoalInput(BaseModel):
    goal_name: str = Field(description="The Name of the goal to delete. Use with caution.")

@tool(args_schema=CreateGoalsInput)
async def create_goal_records(goals_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Creates multiple new Goal records in ERPNext. This tool is used to set new performance goals for employees.
    It can optionally check and create related DocTypes like Employee, Appraisal Cycle, KRA if they don't exist.

    Input:
        goals_data (List[Dict[str, Any]]): A list of dictionaries, where each dictionary contains the data for a new goal record.
                                            Keys should be field names of the Goal DocType (e.g., 'goal_name', 'employee', 'start_date', 'end_date', 'appraisal_cycle', 'kra').
                                            Each dictionary must include values for all mandatory fields.
    """
    results = []
    for goal_data in goals_data:
        try:
            # Optional: Check and create Employee if provided
            if 'employee' in goal_data and goal_data['employee']:
                emp_id = goal_data['employee']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Employee", "document_name": emp_id})
                except Exception:
                    print(f"Employee '{emp_id}' not found. Skipping creation of employee from goal tool.")

            # Optional: Check and create Appraisal Cycle if provided
            if 'appraisal_cycle' in goal_data and goal_data['appraisal_cycle']:
                cycle_name = goal_data['appraisal_cycle']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Appraisal Cycle", "document_name": cycle_name})
                except Exception:
                    print(f"Appraisal Cycle '{cycle_name}' not found. Skipping creation of appraisal cycle from goal tool.")

            # Optional: Check and create KRA if provided
            if 'kra' in goal_data and goal_data['kra']:
                kra_name = goal_data['kra']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "KRA", "document_name": kra_name})
                except Exception:
                    print(f"KRA '{kra_name}' not found. Skipping creation of KRA from goal tool.")

            create_result = await erpnext_create_document.ainvoke({"doctype_name": "Goal", "data": goal_data})
            results.append({"goal_data": goal_data, "result": create_result})
        except Exception as e:
            results.append({"goal_data": goal_data, "error": str(e)})
            print(f"Error creating goal record {goal_data.get('goal_name', 'N/A')}: {e}")
    return results

@tool(args_schema=UpdateGoalsInput)
async def update_goal_records(updates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Updates specific fields of multiple existing Goal records in ERPNext using their Names.
    This tool is used to modify details for several goals at once, e.g., updating progress or status.

    Input:
        updates (List[Dict[str, Any]]): A list of dictionaries, where each dictionary contains the 'goal_name'
                                        and 'data' (dictionary of fields/values to update) for a goal.
                                        Keys in the 'data' dictionary should be ERPNext Goal DocType field names.
    """
    results = []
    for update_item in updates:
        goal_name = update_item.get('goal_name')
        data = update_item.get('data')
        if not goal_name or not data:
            results.append({"update_item": update_item, "error": "Missing goal_name or data in update item."})
            continue

        try:
            update_result = await erpnext_update_document.ainvoke({"doctype_name": "Goal", "document_name": goal_name, "data": data})
            results.append({"goal_name": goal_name, "data": data, "result": update_result})
        except Exception as e:
            results.append({"goal_name": goal_name, "data": data, "error": str(e)})
            print(f"Error updating goal record {goal_name}: {e}")
    return results

@tool(args_schema=GetGoalInput)
def get_goal_details(goal_name: str) -> Dict[str, Any]:
    """
    Retrieves all details for a specific Goal record from ERPNext using its Name.
    This tool is used to fetch a complete performance goal document.

    Input:
        goal_name (str): The unique identifier (Name) of the goal whose details are to be retrieved from ERPNext.
    """
    return erpnext_get_document.invoke({"doctype_name": "Goal", "document_name": goal_name})

@tool(args_schema=ListGoalsInput)
def list_goals(filters: Optional[List[List[Any]]] = None, fields: Optional[List[str]] = ["*"], limit_start: Optional[int] = 0, limit_page_length: Optional[int] = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of Goal records from ERPNext. This tool supports filtering the list based on various criteria
    (e.g., employee, status, appraisal cycle), selecting specific fields to retrieve for each goal, and paginating the results.
    It's useful for generating lists of goals based on certain conditions.

    Input:
        filters (Optional[List[List[Any]]]): A list of filter conditions to apply. Each filter is a list containing three elements:
                                            ["field_name", "operator", "value"]. Example: [["employee", "=", "EMP-001"], ["status", "=", "In Progress"]].
        fields (Optional[List[str]]): A list of specific field names (as strings) to retrieve for each goal record.
                                      If not provided, all fields will be returned. Example: ["name", "goal_name", "progress"].
        limit_start (Optional[int]): The starting index (0-based) for pagination. Defaults to 0.
        limit_page_length (Optional[int]): The maximum number of goal records to return in a single request. Defaults to 50.
    """
    args = {"doctype_name": "Goal"}
    if filters is not None: args["filters"] = filters
    if fields is not None: args["fields"] = fields
    if limit_start is not None: args["limit_start"] = limit_start
    if limit_page_length is not None: args["limit_page_length"] = limit_page_length
    return erpnext_list_documents.invoke(args)

@tool(args_schema=DeleteGoalInput)
def delete_goal_record(goal_name: str) -> Dict[str, Any]:
    """
    Deletes a specific Goal record from ERPNext using its Name. This action is typically irreversible and should be used with caution.

    Input:
        goal_name (str): The unique identifier (Name) of the goal record to be deleted from ERPNext.
    """
    return erpnext_delete_document.invoke({"doctype_name": "Goal", "document_name": goal_name})