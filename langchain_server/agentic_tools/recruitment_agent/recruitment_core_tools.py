from langchain_core.tools import tool
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional

# Import generic ERPNext tools
from tools.erpnext_tools import (
    erpnext_create_document,
    erpnext_update_document,
    erpnext_get_document,
    erpnext_list_documents,
    erpnext_delete_document,
    erpnext_execute_method
)

# --- Pydantic Models for Staffing Plan Tools ---
class CreateStaffingPlansInput(BaseModel):
    staffing_plans_data: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains data for a new Staffing Plan record (e.g., [{'name': 'Q3 2024 Sales Staffing', 'from_date': '2024-07-01', 'to_date': '2024-09-30', 'department': 'Sales', 'staffing_plan_details': [{'designation': 'Sales Executive', 'vacancies': 5, 'estimated_cost_per_position': 50000}]}]). Each dictionary must include values for all mandatory fields of the Staffing Plan DocType in ERPNext.")

class UpdateStaffingPlansInput(BaseModel):
    updates: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains the 'name' and 'data' (dictionary of fields/values to update) for a Staffing Plan (e.g., [{'name': 'Q3 2024 Sales Staffing', 'data': {'status': 'Approved'}}]).")

class GetStaffingPlanInput(BaseModel):
    staffing_plan_name: str = Field(description="The Name of the Staffing Plan to retrieve details for.")

class ListStaffingPlansInput(BaseModel):
    filters: Optional[List[List[Any]]] = Field(None, description="Optional: List of filters to apply (e.g., [['department', '=', 'Sales']]).")
    fields: Optional[List[str]] = Field(None, description="Optional: List of fields to retrieve (e.g., ['name', 'from_date', 'to_date']).")
    limit_start: Optional[int] = Field(0, description="Optional: Start index for pagination.")
    limit_page_length: Optional[int] = Field(20, description="Optional: Number of records per page.")

class DeleteStaffingPlanInput(BaseModel):
    staffing_plan_name: str = Field(description="The Name of the Staffing Plan to delete. Use with caution.")

# --- Staffing Plan Tools ---

@tool(args_schema=CreateStaffingPlansInput)
async def create_staffing_plan_records(staffing_plans_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Creates multiple new Staffing Plan records in ERPNext.
    This tool is used to plan manpower requirements for the company over a period.
    It can optionally check and create related DocTypes like Department and Designation if they don't exist.
    """
    results = []
    for data in staffing_plans_data:
        try:
            # Optional: Check and create Department if provided
            if 'department' in data and data['department']:
                dept_name = data['department']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Department", "document_name": dept_name})
                except Exception:
                    print(f"Department '{dept_name}' not found. Creating...")
                    create_dept_result = await erpnext_create_document.ainvoke({"doctype_name": "Department", "data": {"department_name": dept_name}})
                    if 'error' in create_dept_result:
                        raise Exception(f"Failed to create Department '{dept_name}': {create_dept_result['error']}")
                    print(f"Department '{dept_name}' created successfully.")

            # Optional: Check and create Designations in staffing_plan_details if provided
            if 'staffing_plan_details' in data and isinstance(data['staffing_plan_details'], list):
                for detail in data['staffing_plan_details']:
                    if 'designation' in detail and detail['designation']:
                        desg_name = detail['designation']
                        try:
                            await erpnext_get_document.ainvoke({"doctype_name": "Designation", "document_name": desg_name})
                        except Exception:
                            print(f"Designation '{desg_name}' not found. Creating...")
                            create_desg_result = await erpnext_create_document.ainvoke({"doctype_name": "Designation", "data": {"designation_name": desg_name}})
                            if 'error' in create_desg_result:
                                raise Exception(f"Failed to create Designation '{desg_name}': {create_desg_result['error']}")
                            print(f"Designation '{desg_name}' created successfully.")

            create_result = await erpnext_create_document.ainvoke({"doctype_name": "Staffing Plan", "data": data})
            results.append({"staffing_plan_data": data, "result": create_result})
        except Exception as e:
            results.append({"staffing_plan_data": data, "error": str(e)})
            print(f"Error creating Staffing Plan record {data.get('name', 'N/A')}: {e}")
    return results

@tool(args_schema=UpdateStaffingPlansInput)
async def update_staffing_plan_records(updates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Updates specific fields of multiple existing Staffing Plan records in ERPNext.
    The `updates` parameter should be a list of dictionaries, where each dictionary contains the 'name' and 'data' (dictionary of fields/values to update) for a Staffing Plan (e.g., [{'name': 'Q3 2024 Sales Staffing', 'data': {'status': 'Approved'}}]).
    """
    results = []
    for update_item in updates:
        name = update_item.get('name')
        data = update_item.get('data')
        if not name or not data:
            results.append({"update_item": update_item, "error": "Missing name or data in update item."})
            continue
        try:
            # Optional: Check and create Department if provided in update data
            if 'department' in data and data['department']:
                dept_name = data['department']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Department", "document_name": dept_name})
                except Exception:
                    print(f"Department '{dept_name}' not found. Creating...")
                    create_dept_result = await erpnext_create_document.ainvoke({"doctype_name": "Department", "data": {"department_name": dept_name}})
                    if 'error' in create_dept_result:
                        raise Exception(f"Failed to create Department '{dept_name}': {create_dept_result['error']}")
                    print(f"Department '{dept_name}' created successfully.")

            # Optional: Check and create Designations in staffing_plan_details if provided in update data
            if 'staffing_plan_details' in data and isinstance(data['staffing_plan_details'], list):
                for detail in data['staffing_plan_details']:
                    if 'designation' in detail and detail['designation']:
                        desg_name = detail['designation']
                        try:
                            await erpnext_get_document.ainvoke({"doctype_name": "Designation", "document_name": desg_name})
                        except Exception:
                            print(f"Designation '{desg_name}' not found. Creating...")
                            create_desg_result = await erpnext_create_document.ainvoke({"doctype_name": "Designation", "data": {"designation_name": desg_name}})
                            if 'error' in create_desg_result:
                                raise Exception(f"Failed to create Designation '{desg_name}': {create_desg_result['error']}")
                            print(f"Designation '{desg_name}' created successfully.")

            update_result = await erpnext_update_document.ainvoke({"doctype_name": "Staffing Plan", "document_name": name, "data": data})
            results.append({"staffing_plan_name": name, "data": data, "result": update_result})
        except Exception as e:
            results.append({"staffing_plan_name": name, "data": data, "error": str(e)})
            print(f"Error updating Staffing Plan record {name}: {e}")
    return results

@tool(args_schema=GetStaffingPlanInput)
async def get_staffing_plan_details(staffing_plan_name: str) -> Dict[str, Any]:
    """
    Retrieves all details for a specific Staffing Plan record from ERPNext using its Name.
    """
    return await erpnext_get_document.ainvoke({"doctype_name": "Staffing Plan", "document_name": staffing_plan_name})

@tool(args_schema=ListStaffingPlansInput)
async def list_staffing_plans(filters: Optional[List[List[Any]]] = None, fields: Optional[List[str]] = ["*"], limit_start: Optional[int] = 0, limit_page_length: Optional[int] = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of Staffing Plan records from ERPNext.
    This tool supports filtering the list based on various criteria and paginating the results.
    """
    args = {"doctype_name": "Staffing Plan"}
    if filters is not None: args["filters"] = filters
    if fields is not None: args["fields"] = fields
    if limit_start is not None: args["limit_start"] = limit_start
    if limit_page_length is not None: args["limit_page_length"] = limit_page_length
    return await erpnext_list_documents.ainvoke(args)

@tool(args_schema=DeleteStaffingPlanInput)
async def delete_staffing_plan_record(staffing_plan_name: str) -> Dict[str, Any]:
    """
    Deletes a specific Staffing Plan record from ERPNext using its Name. Use with caution.
    """
    return await erpnext_delete_document.ainvoke({"doctype_name": "Staffing Plan", "document_name": staffing_plan_name})

# --- Pydantic Models for Job Requisition Tools ---
class CreateJobRequisitionsInput(BaseModel):
    job_requisitions_data: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains data for a new Job Requisition record (e.g., [{'designation': 'Software Engineer', 'no_of_positions': 2, 'expected_compensation': 80000, 'company': 'Your Company', 'department': 'IT', 'requested_by': 'HR-EMP-001'}]). Each dictionary must include values for all mandatory fields of the Job Requisition DocType in ERPNext.")

class UpdateJobRequisitionsInput(BaseModel):
    updates: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains the 'name' and 'data' (dictionary of fields/values to update) for a Job Requisition (e.g., [{'name': 'JR-001', 'data': {'status': 'Open & Approved'}}]).")

class GetJobRequisitionInput(BaseModel):
    job_requisition_name: str = Field(description="The Name of the Job Requisition to retrieve details for.")

class ListJobRequisitionsInput(BaseModel):
    filters: Optional[List[List[Any]]] = Field(None, description="Optional: List of filters to apply (e.g., [['status', '=', 'Pending']]).")
    fields: Optional[List[str]] = Field(None, description="Optional: List of fields to retrieve (e.g., ['name', 'designation', 'status']).")
    limit_start: Optional[int] = Field(0, description="Optional: Start index for pagination.")
    limit_page_length: Optional[int] = Field(20, description="Optional: Number of records per page.")

class DeleteJobRequisitionInput(BaseModel):
    job_requisition_name: str = Field(description="The Name of the Job Requisition to delete. Use with caution.")

# --- Job Requisition Tools ---

@tool(args_schema=CreateJobRequisitionsInput)
async def create_job_requisition_records(job_requisitions_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Creates multiple new Job Requisition records in ERPNext.
    This tool is used to request new hires internally.
    It can optionally check and create related DocTypes like Designation, Department, and Employee if they don't exist.
    """
    results = []
    for data in job_requisitions_data:
        try:
            # Optional: Check and create Designation if provided
            if 'designation' in data and data['designation']:
                desg_name = data['designation']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Designation", "document_name": desg_name})
                except Exception:
                    print(f"Designation '{desg_name}' not found. Creating...")
                    create_desg_result = await erpnext_create_document.ainvoke({"doctype_name": "Designation", "data": {"designation_name": desg_name}})
                    if 'error' in create_desg_result:
                        raise Exception(f"Failed to create Designation '{desg_name}': {create_desg_result['error']}")
                    print(f"Designation '{desg_name}' created successfully.")

            # Optional: Check and create Department if provided
            if 'department' in data and data['department']:
                dept_name = data['department']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Department", "document_name": dept_name})
                except Exception:
                    print(f"Department '{dept_name}' not found. Creating...")
                    create_dept_result = await erpnext_create_document.ainvoke({"doctype_name": "Department", "data": {"department_name": dept_name}})
                    if 'error' in create_dept_result:
                        raise Exception(f"Failed to create Department '{dept_name}': {create_dept_result['error']}")
                    print(f"Department '{dept_name}' created successfully.")

            # Optional: Check if Requested By Employee exists
            if 'requested_by' in data and data['requested_by']:
                req_by_emp_id = data['requested_by']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Employee", "document_name": req_by_emp_id})
                except Exception:
                    print(f"Employee '{req_by_emp_id}' (Requested By) not found. Skipping creation of employee from job requisition tool.")

            create_result = await erpnext_create_document.ainvoke({"doctype_name": "Job Requisition", "data": data})
            results.append({"job_requisition_data": data, "result": create_result})
        except Exception as e:
            results.append({"job_requisition_data": data, "error": str(e)})
            print(f"Error creating Job Requisition record {data.get('name', 'N/A')}: {e}")
    return results

@tool(args_schema=UpdateJobRequisitionsInput)
async def update_job_requisition_records(updates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Updates specific fields of multiple existing Job Requisition records in ERPNext.
    The `updates` parameter should be a list of dictionaries, where each dictionary contains the 'name' and 'data' (dictionary of fields/values to update) for a Job Requisition (e.g., [{'name': 'JR-001', 'data': {'status': 'Open & Approved'}}]).
    """
    results = []
    for update_item in updates:
        name = update_item.get('name')
        data = update_item.get('data')
        if not name or not data:
            results.append({"update_item": update_item, "error": "Missing name or data in update item."})
            continue
        try:
            # Optional: Check and create Designation if provided in update data
            if 'designation' in data and data['designation']:
                desg_name = data['designation']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Designation", "document_name": desg_name})
                except Exception:
                    print(f"Designation '{desg_name}' not found. Creating...")
                    create_desg_result = await erpnext_create_document.ainvoke({"doctype_name": "Designation", "data": {"designation_name": desg_name}})
                    if 'error' in create_desg_result:
                        raise Exception(f"Failed to create Designation '{desg_name}': {create_desg_result['error']}")
                    print(f"Designation '{desg_name}' created successfully.")

            # Optional: Check and create Department if provided in update data
            if 'department' in data and data['department']:
                dept_name = data['department']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Department", "document_name": dept_name})
                except Exception:
                    print(f"Department '{dept_name}' not found. Creating...")
                    create_dept_result = await erpnext_create_document.ainvoke({"doctype_name": "Department", "data": {"department_name": dept_name}})
                    if 'error' in create_dept_result:
                        raise Exception(f"Failed to create Department '{dept_name}': {create_dept_result['error']}")
                    print(f"Department '{dept_name}' created successfully.")

            # Optional: Check if Requested By Employee exists in update data
            if 'requested_by' in data and data['requested_by']:
                req_by_emp_id = data['requested_by']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Employee", "document_name": req_by_emp_id})
                except Exception:
                    print(f"Employee '{req_by_emp_id}' (Requested By) not found. Skipping creation of employee from job requisition update.")

            update_result = await erpnext_update_document.ainvoke({"doctype_name": "Job Requisition", "document_name": name, "data": data})
            results.append({"job_requisition_name": name, "data": data, "result": update_result})
        except Exception as e:
            results.append({"job_requisition_name": name, "data": data, "error": str(e)})
            print(f"Error updating Job Requisition record {name}: {e}")
    return results

@tool(args_schema=GetJobRequisitionInput)
async def get_job_requisition_details(job_requisition_name: str) -> Dict[str, Any]:
    """
    Retrieves all details for a specific Job Requisition record from ERPNext using its Name.
    """
    return await erpnext_get_document.ainvoke({"doctype_name": "Job Requisition", "document_name": job_requisition_name})

@tool(args_schema=ListJobRequisitionsInput)
async def list_job_requisitions(filters: Optional[List[List[Any]]] = None, fields: Optional[List[str]] = ["*"], limit_start: Optional[int] = 0, limit_page_length: Optional[int] = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of Job Requisition records from ERPNext.
    This tool supports filtering the list based on various criteria and paginating the results.
    """
    args = {"doctype_name": "Job Requisition"}
    if filters is not None: args["filters"] = filters
    if fields is not None: args["fields"] = fields
    if limit_start is not None: args["limit_start"] = limit_start
    if limit_page_length is not None: args["limit_page_length"] = limit_page_length
    return await erpnext_list_documents.ainvoke(args)

@tool(args_schema=DeleteJobRequisitionInput)
async def delete_job_requisition_record(job_requisition_name: str) -> Dict[str, Any]:
    """
    Deletes a specific Job Requisition record from ERPNext using its Name. Use with caution.
    """
    return await erpnext_delete_document.ainvoke({"doctype_name": "Job Requisition", "document_name": job_requisition_name})

# --- Pydantic Models for Job Opening Tools ---
class CreateJobOpeningsInput(BaseModel):
    job_openings_data: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains data for a new Job Opening record (e.g., [{'job_title': 'Senior Software Engineer', 'designation': 'Software Engineer', 'department': 'IT', 'publish_on_website': 1}]). Each dictionary must include values for all mandatory fields of the Job Opening DocType in ERPNext.")

class UpdateJobOpeningsInput(BaseModel):
    updates: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains the 'name' and 'data' (dictionary of fields/values to update) for a Job Opening (e.g., [{'name': 'JO-001', 'data': {'status': 'Closed'}}]).")

class GetJobOpeningInput(BaseModel):
    job_opening_name: str = Field(description="The Name of the Job Opening to retrieve details for.")

class ListJobOpeningsInput(BaseModel):
    filters: Optional[List[List[Any]]] = Field(None, description="Optional: List of filters to apply (e.g., [['status', '=', 'Open']]).")
    fields: Optional[List[str]] = Field(None, description="Optional: List of fields to retrieve (e.g., ['name', 'job_title', 'status']).")
    limit_start: Optional[int] = Field(0, description="Optional: Start index for pagination.")
    limit_page_length: Optional[int] = Field(20, description="Optional: Number of records per page.")

class DeleteJobOpeningInput(BaseModel):
    job_opening_name: str = Field(description="The Name of the Job Opening to delete. Use with caution.")

# --- Job Opening Tools ---

@tool(args_schema=CreateJobOpeningsInput)
async def create_job_opening_records(job_openings_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Creates multiple new Job Opening records in ERPNext.
    This tool is used to create job vacancies that can be published.
    It can optionally check and create related DocTypes like Designation and Department if they don't exist.
    """
    results = []
    for data in job_openings_data:
        try:
            # Optional: Check and create Designation if provided
            if 'designation' in data and data['designation']:
                desg_name = data['designation']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Designation", "document_name": desg_name})
                except Exception:
                    print(f"Designation '{desg_name}' not found. Creating...")
                    create_desg_result = await erpnext_create_document.ainvoke({"doctype_name": "Designation", "data": {"designation_name": desg_name}})
                    if 'error' in create_desg_result:
                        raise Exception(f"Failed to create Designation '{desg_name}': {create_desg_result['error']}")
                    print(f"Designation '{desg_name}' created successfully.")

            # Optional: Check and create Department if provided
            if 'department' in data and data['department']:
                dept_name = data['department']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Department", "document_name": dept_name})
                except Exception:
                    print(f"Department '{dept_name}' not found. Creating...")
                    create_dept_result = await erpnext_create_document.ainvoke({"doctype_name": "Department", "data": {"department_name": dept_name}})
                    if 'error' in create_dept_result:
                        raise Exception(f"Failed to create Department '{dept_name}': {create_dept_result['error']}")
                    print(f"Department '{dept_name}' created successfully.")

            create_result = await erpnext_create_document.ainvoke({"doctype_name": "Job Opening", "data": data})
            results.append({"job_opening_data": data, "result": create_result})
        except Exception as e:
            results.append({"job_opening_data": data, "error": str(e)})
            print(f"Error creating Job Opening record {data.get('job_title', 'N/A')}: {e}")
    return results

@tool(args_schema=UpdateJobOpeningsInput)
async def update_job_opening_records(updates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Updates specific fields of multiple existing Job Opening records in ERPNext.
    The `updates` parameter should be a list of dictionaries, where each dictionary contains the 'name' and 'data' (dictionary of fields/values to update) for a Job Opening (e.g., [{'name': 'JO-001', 'data': {'status': 'Closed'}}]).
    """
    results = []
    for update_item in updates:
        name = update_item.get('name')
        data = update_item.get('data')
        if not name or not data:
            results.append({"update_item": update_item, "error": "Missing name or data in update item."})
            continue
        try:
            # Optional: Check and create Designation if provided in update data
            if 'designation' in data and data['designation']:
                desg_name = data['designation']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Designation", "document_name": desg_name})
                except Exception:
                    print(f"Designation '{desg_name}' not found. Creating...")
                    create_desg_result = await erpnext_create_document.ainvoke({"doctype_name": "Designation", "data": {"designation_name": desg_name}})
                    if 'error' in create_desg_result:
                        raise Exception(f"Failed to create Designation '{desg_name}': {create_desg_result['error']}")
                    print(f"Designation '{desg_name}' created successfully.")

            # Optional: Check and create Department if provided in update data
            if 'department' in data and data['department']:
                dept_name = data['department']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Department", "document_name": dept_name})
                except Exception:
                    print(f"Department '{dept_name}' not found. Creating...")
                    create_dept_result = await erpnext_create_document.ainvoke({"doctype_name": "Department", "data": {"department_name": dept_name}})
                    if 'error' in create_dept_result:
                        raise Exception(f"Failed to create Department '{dept_name}': {create_dept_result['error']}")
                    print(f"Department '{dept_name}' created successfully.")

            update_result = await erpnext_update_document.ainvoke({"doctype_name": "Job Opening", "document_name": name, "data": data})
            results.append({"job_opening_name": name, "data": data, "result": update_result})
        except Exception as e:
            results.append({"job_opening_name": name, "data": data, "error": str(e)})
            print(f"Error updating Job Opening record {name}: {e}")
    return results

@tool(args_schema=GetJobOpeningInput)
async def get_job_opening_details(job_opening_name: str) -> Dict[str, Any]:
    """
    Retrieves all details for a specific Job Opening record from ERPNext using its Name.
    """
    return await erpnext_get_document.ainvoke({"doctype_name": "Job Opening", "document_name": job_opening_name})

@tool(args_schema=ListJobOpeningsInput)
async def list_job_openings(filters: Optional[List[List[Any]]] = None, fields: Optional[List[str]] = ["*"], limit_start: Optional[int] = 0, limit_page_length: Optional[int] = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of Job Opening records from ERPNext.
    This tool supports filtering the list based on various criteria and paginating the results.
    """
    args = {"doctype_name": "Job Opening"}
    if filters is not None: args["filters"] = filters
    if fields is not None: args["fields"] = fields
    if limit_start is not None: args["limit_start"] = limit_start
    if limit_page_length is not None: args["limit_page_length"] = limit_page_length
    return await erpnext_list_documents.ainvoke(args)

@tool(args_schema=DeleteJobOpeningInput)
async def delete_job_opening_record(job_opening_name: str) -> Dict[str, Any]:
    """
    Deletes a specific Job Opening record from ERPNext using its Name. Use with caution.
    """
    return await erpnext_delete_document.ainvoke({"doctype_name": "Job Opening", "document_name": job_opening_name})

# --- Pydantic Models for Job Applicant Tools ---
class CreateJobApplicantsInput(BaseModel):
    job_applicants_data: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains data for a new Job Applicant record (e.g., [{'applicant_name': 'Alice Smith', 'email_address': 'alice@example.com', 'job_opening': 'JO-001', 'source': 'Website Listing'}]). Each dictionary must include values for all mandatory fields of the Job Applicant DocType in ERPNext.")

class UpdateJobApplicantsInput(BaseModel):
    updates: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains the 'name' and 'data' (dictionary of fields/values to update) for a Job Applicant (e.g., [{'name': 'APPLICANT-001', 'data': {'status': 'Interview Scheduled'}}]).")

class GetJobApplicantInput(BaseModel):
    job_applicant_name: str = Field(description="The Name of the Job Applicant to retrieve details for.")

class ListJobApplicantsInput(BaseModel):
    filters: Optional[List[List[Any]]] = Field(None, description="Optional: List of filters to apply (e.g., [['job_opening', '=', 'JO-001']]).")
    fields: Optional[List[str]] = Field(None, description="Optional: List of fields to retrieve (e.g., ['name', 'applicant_name', 'status']).")
    limit_start: Optional[int] = Field(0, description="Optional: Start index for pagination.")
    limit_page_length: Optional[int] = Field(20, description="Optional: Number of records per page.")

class DeleteJobApplicantInput(BaseModel):
    job_applicant_name: str = Field(description="The Name of the Job Applicant to delete. Use with caution.")

# --- Job Applicant Tools ---

@tool(args_schema=CreateJobApplicantsInput)
async def create_job_applicant_records(job_applicants_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Creates multiple new Job Applicant records in ERPNext.
    This tool is used to record details of individuals applying for job openings.
    It can optionally check and create related DocTypes like Job Opening if they don't exist.
    """
    results = []
    for data in job_applicants_data:
        try:
            # Optional: Check and create Job Opening if provided
            if 'job_opening' in data and data['job_opening']:
                job_opening_name = data['job_opening']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Job Opening", "document_name": job_opening_name})
                except Exception:
                    print(f"Job Opening '{job_opening_name}' not found. Skipping creation of Job Opening from job applicant tool.")

            create_result = await erpnext_create_document.ainvoke({"doctype_name": "Job Applicant", "data": data})
            results.append({"job_applicant_data": data, "result": create_result})
        except Exception as e:
            results.append({"job_applicant_data": data, "error": str(e)})
            print(f"Error creating Job Applicant record {data.get('applicant_name', 'N/A')}: {e}")
    return results

@tool(args_schema=UpdateJobApplicantsInput)
async def update_job_applicant_records(updates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Updates specific fields of multiple existing Job Applicant records in ERPNext.
    The `updates` parameter should be a list of dictionaries, where each dictionary contains the 'name' and 'data' (dictionary of fields/values to update) for a Job Applicant (e.g., [{'name': 'APPLICANT-001', 'data': {'status': 'Interview Scheduled'}}]).
    """
    results = []
    for update_item in updates:
        name = update_item.get('name')
        data = update_item.get('data')
        if not name or not data:
            results.append({"update_item": update_item, "error": "Missing name or data in update item."})
            continue
        try:
            # Optional: Check and create Job Opening if provided in update data
            if 'job_opening' in data and data['job_opening']:
                job_opening_name = data['job_opening']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Job Opening", "document_name": job_opening_name})
                except Exception:
                    print(f"Job Opening '{job_opening_name}' not found. Skipping creation of Job Opening from job applicant update.")

            update_result = await erpnext_update_document.ainvoke({"doctype_name": "Job Applicant", "document_name": name, "data": data})
            results.append({"job_applicant_name": name, "data": data, "result": update_result})
        except Exception as e:
            results.append({"job_applicant_name": name, "data": data, "error": str(e)})
            print(f"Error updating Job Applicant record {name}: {e}")
    return results

@tool(args_schema=GetJobApplicantInput)
async def get_job_applicant_details(job_applicant_name: str) -> Dict[str, Any]:
    """
    Retrieves all details for a specific Job Applicant record from ERPNext using its Name.
    """
    return await erpnext_get_document.ainvoke({"doctype_name": "Job Applicant", "document_name": job_applicant_name})

@tool(args_schema=ListJobApplicantsInput)
async def list_job_applicants(filters: Optional[List[List[Any]]] = None, fields: Optional[List[str]] = ["*"], limit_start: Optional[int] = 0, limit_page_length: Optional[int] = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of Job Applicant records from ERPNext.
    This tool supports filtering the list based on various criteria and paginating the results.
    """
    args = {"doctype_name": "Job Applicant"}
    if filters is not None: args["filters"] = filters
    if fields is not None: args["fields"] = fields
    if limit_start is not None: args["limit_start"] = limit_start
    if limit_page_length is not None: args["limit_page_length"] = limit_page_length
    return await erpnext_list_documents.ainvoke(args)

@tool(args_schema=DeleteJobApplicantInput)
async def delete_job_applicant_record(job_applicant_name: str) -> Dict[str, Any]:
    """
    Deletes a specific Job Applicant record from ERPNext using its Name. Use with caution.
    """
    return await erpnext_delete_document.ainvoke({"doctype_name": "Job Applicant", "document_name": job_applicant_name})

# --- Pydantic Models for Job Offer Tools ---
class CreateJobOffersInput(BaseModel):
    job_offers_data: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains data for a new Job Offer record (e.g., [{'job_applicant': 'APPLICANT-001', 'offer_date': '2024-06-15', 'designation': 'Software Engineer', 'status': 'Awaiting Response'}]). Each dictionary must include values for all mandatory fields of the Job Offer DocType in ERPNext.")

class UpdateJobOffersInput(BaseModel):
    updates: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains the 'name' and 'data' (dictionary of fields/values to update) for a Job Offer (e.g., [{'name': 'JO-OFFER-001', 'data': {'status': 'Accepted'}}]).")

class GetJobOfferInput(BaseModel):
    job_offer_name: str = Field(description="The Name of the Job Offer to retrieve details for.")

class ListJobOffersInput(BaseModel):
    filters: Optional[List[List[Any]]] = Field(None, description="Optional: List of filters to apply (e.g., [['status', '=', 'Awaiting Response']]).")
    fields: Optional[List[str]] = Field(None, description="Optional: List of fields to retrieve (e.g., ['name', 'job_applicant', 'status']).")
    limit_start: Optional[int] = Field(0, description="Optional: Start index for pagination.")
    limit_page_length: Optional[int] = Field(20, description="Optional: Number of records per page.")

class DeleteJobOfferInput(BaseModel):
    job_offer_name: str = Field(description="The Name of the Job Offer to delete. Use with caution.")

# --- Job Offer Tools ---

@tool(args_schema=CreateJobOffersInput)
async def create_job_offer_records(job_offers_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Creates multiple new Job Offer records in ERPNext.
    This tool is used to extend job offers to selected candidates.
    It can optionally check and create related DocTypes like Job Applicant and Designation if they don't exist.
    """
    results = []
    for data in job_offers_data:
        try:
            # Optional: Check and create Job Applicant if provided
            if 'job_applicant' in data and data['job_applicant']:
                job_applicant_name = data['job_applicant']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Job Applicant", "document_name": job_applicant_name})
                except Exception:
                    print(f"Job Applicant '{job_applicant_name}' not found. Skipping creation of Job Applicant from job offer tool.")

            # Optional: Check and create Designation if provided
            if 'designation' in data and data['designation']:
                desg_name = data['designation']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Designation", "document_name": desg_name})
                except Exception:
                    print(f"Designation '{desg_name}' not found. Creating...")
                    create_desg_result = await erpnext_create_document.ainvoke({"doctype_name": "Designation", "data": {"designation_name": desg_name}})
                    if 'error' in create_desg_result:
                        raise Exception(f"Failed to create Designation '{desg_name}': {create_desg_result['error']}")
                    print(f"Designation '{desg_name}' created successfully.")

            create_result = await erpnext_create_document.ainvoke({"doctype_name": "Job Offer", "data": data})
            results.append({"job_offer_data": data, "result": create_result})
        except Exception as e:
            results.append({"job_offer_data": data, "error": str(e)})
            print(f"Error creating Job Offer record {data.get('name', 'N/A')}: {e}")
    return results

@tool(args_schema=UpdateJobOffersInput)
async def update_job_offer_records(updates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Updates specific fields of multiple existing Job Offer records in ERPNext.
    The `updates` parameter should be a list of dictionaries, where each dictionary contains the 'name' and 'data' (dictionary of fields/values to update) for a Job Offer (e.g., [{'name': 'JO-OFFER-001', 'data': {'status': 'Accepted'}}]).
    """
    results = []
    for update_item in updates:
        name = update_item.get('name')
        data = update_item.get('data')
        if not name or not data:
            results.append({"update_item": update_item, "error": "Missing name or data in update item."})
            continue
        try:
            # Optional: Check and create Job Applicant if provided in update data
            if 'job_applicant' in data and data['job_applicant']:
                job_applicant_name = data['job_applicant']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Job Applicant", "document_name": job_applicant_name})
                except Exception:
                    print(f"Job Applicant '{job_applicant_name}' not found. Skipping creation of Job Applicant from job offer update.")

            # Optional: Check and create Designation if provided in update data
            if 'designation' in data and data['designation']:
                desg_name = data['designation']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Designation", "document_name": desg_name})
                except Exception:
                    print(f"Designation '{desg_name}' not found. Creating...")
                    create_desg_result = await erpnext_create_document.ainvoke({"doctype_name": "Designation", "data": {"designation_name": desg_name}})
                    if 'error' in create_desg_result:
                        raise Exception(f"Failed to create Designation '{desg_name}': {create_desg_result['error']}")
                    print(f"Designation '{desg_name}' created successfully.")

            update_result = await erpnext_update_document.ainvoke({"doctype_name": "Job Offer", "document_name": name, "data": data})
            results.append({"job_offer_name": name, "data": data, "result": update_result})
        except Exception as e:
            results.append({"job_offer_name": name, "data": data, "error": str(e)})
            print(f"Error updating Job Offer record {name}: {e}")
    return results

@tool(args_schema=GetJobOfferInput)
async def get_job_offer_details(job_offer_name: str) -> Dict[str, Any]:
    """
    Retrieves all details for a specific Job Offer record from ERPNext using its Name.
    """
    return await erpnext_get_document.ainvoke({"doctype_name": "Job Offer", "document_name": job_offer_name})

@tool(args_schema=ListJobOffersInput)
async def list_job_offers(filters: Optional[List[List[Any]]] = None, fields: Optional[List[str]] = ["*"], limit_start: Optional[int] = 0, limit_page_length: Optional[int] = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of Job Offer records from ERPNext.
    This tool supports filtering the list based on various criteria and paginating the results.
    """
    args = {"doctype_name": "Job Offer"}
    if filters is not None: args["filters"] = filters
    if fields is not None: args["fields"] = fields
    if limit_start is not None: args["limit_start"] = limit_start
    if limit_page_length is not None: args["limit_page_length"] = limit_page_length
    return await erpnext_list_documents.ainvoke(args)

@tool(args_schema=DeleteJobOfferInput)
async def delete_job_offer_record(job_offer_name: str) -> Dict[str, Any]:
    """
    Deletes a specific Job Offer record from ERPNext using its Name. Use with caution.
    """
    return await erpnext_delete_document.ainvoke({"doctype_name": "Job Offer", "document_name": job_offer_name})

# --- Pydantic Models for Appointment Letter Tools ---
class CreateAppointmentLettersInput(BaseModel):
    appointment_letters_data: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains data for a new Appointment Letter record (e.g., [{'job_applicant': 'APPLICANT-001', 'appointment_date': '2024-07-01', 'introduction': 'Dear Applicant, ...'}]). Each dictionary must include values for all mandatory fields of the Appointment Letter DocType in ERPNext.")

class UpdateAppointmentLettersInput(BaseModel):
    updates: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains the 'name' and 'data' (dictionary of fields/values to update) for an Appointment Letter (e.g., [{'name': 'AL-001', 'data': {'status': 'Sent'}}]).")

class GetAppointmentLetterInput(BaseModel):
    appointment_letter_name: str = Field(description="The Name of the Appointment Letter to retrieve details for.")

class ListAppointmentLettersInput(BaseModel):
    filters: Optional[List[List[Any]]] = Field(None, description="Optional: List of filters to apply (e.g., [['job_applicant', '=', 'APPLICANT-001']]).")
    fields: Optional[List[str]] = Field(None, description="Optional: List of fields to retrieve (e.g., ['name', 'job_applicant', 'appointment_date']).")
    limit_start: Optional[int] = Field(0, description="Optional: Start index for pagination.")
    limit_page_length: Optional[int] = Field(20, description="Optional: Number of records per page.")

class DeleteAppointmentLetterInput(BaseModel):
    appointment_letter_name: str = Field(description="The Name of the Appointment Letter to delete. Use with caution.")

# --- Appointment Letter Tools ---

@tool(args_schema=CreateAppointmentLettersInput)
async def create_appointment_letter_records(appointment_letters_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Creates multiple new Appointment Letter records in ERPNext.
    This tool is used to generate official appointment letters for accepted candidates.
    It can optionally check and create related DocTypes like Job Applicant if they don't exist.
    """
    results = []
    for data in appointment_letters_data:
        try:
            # Optional: Check and create Job Applicant if provided
            if 'job_applicant' in data and data['job_applicant']:
                job_applicant_name = data['job_applicant']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Job Applicant", "document_name": job_applicant_name})
                except Exception:
                    print(f"Job Applicant '{job_applicant_name}' not found. Skipping creation of Job Applicant from appointment letter tool.")

            create_result = await erpnext_create_document.ainvoke({"doctype_name": "Appointment Letter", "data": data})
            results.append({"appointment_letter_data": data, "result": create_result})
        except Exception as e:
            results.append({"appointment_letter_data": data, "error": str(e)})
            print(f"Error creating Appointment Letter record {data.get('name', 'N/A')}: {e}")
    return results

@tool(args_schema=UpdateAppointmentLettersInput)
async def update_appointment_letter_records(updates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Updates specific fields of multiple existing Appointment Letter records in ERPNext.
    The `updates` parameter should be a list of dictionaries, where each dictionary contains the 'name' and 'data' (dictionary of fields/values to update) for an Appointment Letter (e.g., [{'name': 'AL-001', 'data': {'status': 'Sent'}}]).
    """
    results = []
    for update_item in updates:
        name = update_item.get('name')
        data = update_item.get('data')
        if not name or not data:
            results.append({"update_item": update_item, "error": "Missing name or data in update item."})
            continue
        try:
            # Optional: Check and create Job Applicant if provided in update data
            if 'job_applicant' in data and data['job_applicant']:
                job_applicant_name = data['job_applicant']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Job Applicant", "document_name": job_applicant_name})
                except Exception:
                    print(f"Job Applicant '{job_applicant_name}' not found. Skipping creation of Job Applicant from appointment letter update.")

            update_result = await erpnext_update_document.ainvoke({"doctype_name": "Appointment Letter", "document_name": name, "data": data})
            results.append({"appointment_letter_name": name, "data": data, "result": update_result})
        except Exception as e:
            results.append({"appointment_letter_name": name, "data": data, "error": str(e)})
            print(f"Error updating Appointment Letter record {name}: {e}")
    return results

@tool(args_schema=GetAppointmentLetterInput)
async def get_appointment_letter_details(appointment_letter_name: str) -> Dict[str, Any]:
    """
    Retrieves all details for a specific Appointment Letter record from ERPNext using its Name.
    """
    return await erpnext_get_document.ainvoke({"doctype_name": "Appointment Letter", "document_name": appointment_letter_name})

@tool(args_schema=ListAppointmentLettersInput)
async def list_appointment_letters(filters: Optional[List[List[Any]]] = None, fields: Optional[List[str]] = ["*"], limit_start: Optional[int] = 0, limit_page_length: Optional[int] = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of Appointment Letter records from ERPNext.
    This tool supports filtering the list based on various criteria and paginating the results.
    """
    args = {"doctype_name": "Appointment Letter"}
    if filters is not None: args["filters"] = filters
    if fields is not None: args["fields"] = fields
    if limit_start is not None: args["limit_start"] = limit_start
    if limit_page_length is not None: args["limit_page_length"] = limit_page_length
    return await erpnext_list_documents.ainvoke(args)

@tool(args_schema=DeleteAppointmentLetterInput)
async def delete_appointment_letter_record(appointment_letter_name: str) -> Dict[str, Any]:
    """
    Deletes a specific Appointment Letter record from ERPNext using its Name. Use with caution.
    """
    return await erpnext_delete_document.ainvoke({"doctype_name": "Appointment Letter", "document_name": appointment_letter_name})

# --- Pydantic Models for Employee Referral Tools ---
class CreateEmployeeReferralsInput(BaseModel):
    employee_referrals_data: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains data for a new Employee Referral record (e.g., [{'referred_by': 'EMP-001', 'referred_candidate_name': 'Bob Johnson', 'referred_candidate_email': 'bob@example.com', 'job_opening': 'JO-001'}]). Each dictionary must include values for all mandatory fields of the Employee Referral DocType in ERPNext.")

class UpdateEmployeeReferralsInput(BaseModel):
    updates: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains the 'name' and 'data' (dictionary of fields/values to update) for an Employee Referral (e.g., [{'name': 'ER-001', 'data': {'status': 'Interview Scheduled'}}]).")

class GetEmployeeReferralInput(BaseModel):
    employee_referral_name: str = Field(description="The Name of the Employee Referral to retrieve details for.")

class ListEmployeeReferralsInput(BaseModel):
    filters: Optional[List[List[Any]]] = Field(None, description="Optional: List of filters to apply (e.g., [['referred_by', '=', 'EMP-001']]).")
    fields: Optional[List[str]] = Field(None, description="Optional: List of fields to retrieve (e.g., ['name', 'referred_by', 'referred_candidate_name']).")
    limit_start: Optional[int] = Field(0, description="Optional: Start index for pagination.")
    limit_page_length: Optional[int] = Field(20, description="Optional: Number of records per page.")

class DeleteEmployeeReferralInput(BaseModel):
    employee_referral_name: str = Field(description="The Name of the Employee Referral to delete. Use with caution.")

# --- Employee Referral Tools ---

@tool(args_schema=CreateEmployeeReferralsInput)
async def create_employee_referral_records(employee_referrals_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Creates multiple new Employee Referral records in ERPNext.
    This tool is used to track candidates referred by existing employees.
    It can optionally check and create related DocTypes like Employee and Job Opening if they don't exist.
    """
    results = []
    for data in employee_referrals_data:
        try:
            # Optional: Check if Referred By Employee exists
            if 'referred_by' in data and data['referred_by']:
                referred_by_emp_id = data['referred_by']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Employee", "document_name": referred_by_emp_id})
                except Exception:
                    print(f"Employee '{referred_by_emp_id}' (Referred By) not found. Skipping creation of employee from employee referral tool.")

            # Optional: Check and create Job Opening if provided
            if 'job_opening' in data and data['job_opening']:
                job_opening_name = data['job_opening']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Job Opening", "document_name": job_opening_name})
                except Exception:
                    print(f"Job Opening '{job_opening_name}' not found. Skipping creation of Job Opening from employee referral tool.")

            create_result = await erpnext_create_document.ainvoke({"doctype_name": "Employee Referral", "data": data})
            results.append({"employee_referral_data": data, "result": create_result})
        except Exception as e:
            results.append({"employee_referral_data": data, "error": str(e)})
            print(f"Error creating Employee Referral record {data.get('name', 'N/A')}: {e}")
    return results

@tool(args_schema=UpdateEmployeeReferralsInput)
async def update_employee_referral_records(updates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Updates specific fields of multiple existing Employee Referral records in ERPNext.
    The `updates` parameter should be a list of dictionaries, where each dictionary contains the 'name' and 'data' (dictionary of fields/values to update) for an Employee Referral (e.g., [{'name': 'ER-001', 'data': {'status': 'Interview Scheduled'}}]).
    """
    results = []
    for update_item in updates:
        name = update_item.get('name')
        data = update_item.get('data')
        if not name or not data:
            results.append({"update_item": update_item, "error": "Missing name or data in update item."})
            continue
        try:
            # Optional: Check if Referred By Employee exists in update data
            if 'referred_by' in data and data['referred_by']:
                referred_by_emp_id = data['referred_by']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Employee", "document_name": referred_by_emp_id})
                except Exception:
                    print(f"Employee '{referred_by_emp_id}' (Referred By) not found. Skipping creation of employee from employee referral update.")

            # Optional: Check and create Job Opening if provided in update data
            if 'job_opening' in data and data['job_opening']:
                job_opening_name = data['job_opening']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Job Opening", "document_name": job_opening_name})
                except Exception:
                    print(f"Job Opening '{job_opening_name}' not found. Skipping creation of Job Opening from employee referral update.")

            update_result = await erpnext_update_document.ainvoke({"doctype_name": "Employee Referral", "document_name": name, "data": data})
            results.append({"employee_referral_name": name, "data": data, "result": update_result})
        except Exception as e:
            results.append({"employee_referral_name": name, "data": data, "error": str(e)})
            print(f"Error updating Employee Referral record {name}: {e}")
    return results

@tool(args_schema=GetEmployeeReferralInput)
async def get_employee_referral_details(employee_referral_name: str) -> Dict[str, Any]:
    """
    Retrieves all details for a specific Employee Referral record from ERPNext using its Name.
    """
    return await erpnext_get_document.ainvoke({"doctype_name": "Employee Referral", "document_name": employee_referral_name})

@tool(args_schema=ListEmployeeReferralsInput)
async def list_employee_referrals(filters: Optional[List[List[Any]]] = None, fields: Optional[List[str]] = ["*"], limit_start: Optional[int] = 0, limit_page_length: Optional[int] = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of Employee Referral records from ERPNext.
    This tool supports filtering the list based on various criteria and paginating the results.
    """
    args = {"doctype_name": "Employee Referral"}
    if filters is not None: args["filters"] = filters
    if fields is not None: args["fields"] = fields
    if limit_start is not None: args["limit_start"] = limit_start
    if limit_page_length is not None: args["limit_page_length"] = limit_page_length
    return await erpnext_list_documents.ainvoke(args)

@tool(args_schema=DeleteEmployeeReferralInput)
async def delete_employee_referral_record(employee_referral_name: str) -> Dict[str, Any]:
    """
    Deletes a specific Employee Referral record from ERPNext using its Name. Use with caution.
    """
    return await erpnext_delete_document.ainvoke({"doctype_name": "Employee Referral", "document_name": employee_referral_name})