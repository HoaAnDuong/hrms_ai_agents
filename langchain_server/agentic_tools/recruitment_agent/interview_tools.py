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

# --- Pydantic Models for Interview Type Tools ---
class CreateInterviewTypesInput(BaseModel):
    interview_types_data: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains data for a new Interview Type record (e.g., [{'name': 'Technical Interview', 'description': 'Interview focusing on technical skills'}]). Each dictionary must include values for all mandatory fields of the Interview Type DocType in ERPNext.")

class UpdateInterviewTypesInput(BaseModel):
    updates: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains the 'name' and 'data' (dictionary of fields/values to update) for an Interview Type (e.g., [{'name': 'Technical Interview', 'data': {'description': 'Updated description'}}]).")

class GetInterviewTypeInput(BaseModel):
    interview_type_name: str = Field(description="The Name of the Interview Type to retrieve details for.")

class ListInterviewTypesInput(BaseModel):
    filters: Optional[List[List[Any]]] = Field(None, description="Optional: List of filters to apply (e.g., [['name', '=', 'HR Interview']]).")
    fields: Optional[List[str]] = Field(None, description="Optional: List of fields to retrieve (e.g., ['name', 'description']).")
    limit_start: Optional[int] = Field(0, description="Optional: Start index for pagination.")
    limit_page_length: Optional[int] = Field(20, description="Optional: Number of records per page.")

class DeleteInterviewTypeInput(BaseModel):
    interview_type_name: str = Field(description="The Name of the Interview Type to delete. Use with caution.")

# --- Interview Type Tools ---

@tool(args_schema=CreateInterviewTypesInput)
async def create_interview_type_records(interview_types_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Creates multiple new Interview Type records in ERPNext.
    This tool is used to define different categories of interviews (e.g., Technical, HR, Managerial).
    """
    results = []
    for data in interview_types_data:
        try:
            create_result = await erpnext_create_document.ainvoke({"doctype_name": "Interview Type", "data": data})
            results.append({"interview_type_data": data, "result": create_result})
        except Exception as e:
            results.append({"interview_type_data": data, "error": str(e)})
            print(f"Error creating Interview Type record {data.get('name', 'N/A')}: {e}")
    return results

@tool(args_schema=UpdateInterviewTypesInput)
async def update_interview_type_records(updates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Updates specific fields of multiple existing Interview Type records in ERPNext.
    The `updates` parameter should be a list of dictionaries, where each dictionary contains the 'name' and 'data' (dictionary of fields/values to update) for an Interview Type (e.g., [{'name': 'Technical Interview', 'data': {'description': 'Updated description'}}]).
    This tool is used to modify details for several interview types at once.
    """
    results = []
    for update_item in updates:
        name = update_item.get('name')
        data = update_item.get('data')
        if not name or not data:
            results.append({"update_item": update_item, "error": "Missing name or data in update item."})
            continue
        try:
            update_result = await erpnext_update_document.ainvoke({"doctype_name": "Interview Type", "document_name": name, "data": data})
            results.append({"interview_type_name": name, "data": data, "result": update_result})
        except Exception as e:
            results.append({"interview_type_name": name, "data": data, "error": str(e)})
            print(f"Error updating Interview Type record {name}: {e}")
    return results

@tool(args_schema=GetInterviewTypeInput)
async def get_interview_type_details(interview_type_name: str) -> Dict[str, Any]:
    """
    Retrieves all details for a specific Interview Type record from ERPNext using its Name.
    """
    return await erpnext_get_document.ainvoke({"doctype_name": "Interview Type", "document_name": interview_type_name})

@tool(args_schema=ListInterviewTypesInput)
async def list_interview_types(filters: Optional[List[List[Any]]] = None, fields: Optional[List[str]] = ["*"], limit_start: Optional[int] = 0, limit_page_length: Optional[int] = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of Interview Type records from ERPNext.
    This tool supports filtering the list based on various criteria and paginating the results.
    """
    args = {"doctype_name": "Interview Type"}
    if filters is not None: args["filters"] = filters
    if fields is not None: args["fields"] = fields
    if limit_start is not None: args["limit_start"] = limit_start
    if limit_page_length is not None: args["limit_page_length"] = limit_page_length
    return await erpnext_list_documents.ainvoke(args)

@tool(args_schema=DeleteInterviewTypeInput)
async def delete_interview_type_record(interview_type_name: str) -> Dict[str, Any]:
    """
    Deletes a specific Interview Type record from ERPNext using its Name. Use with caution.
    """
    return await erpnext_delete_document.ainvoke({"doctype_name": "Interview Type", "document_name": interview_type_name})

# --- Pydantic Models for Interview Round Tools ---
class CreateInterviewRoundsInput(BaseModel):
    interview_rounds_data: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains data for a new Interview Round record (e.g., [{'round_name': 'First Technical', 'interview_type': 'Technical Interview', 'expected_average_rating': 3.5, 'designation': 'Software Engineer'}]). Each dictionary must include values for all mandatory fields of the Interview Round DocType in ERPNext.")

class UpdateInterviewRoundsInput(BaseModel):
    updates: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains the 'name' and 'data' (dictionary of fields/values to update) for an Interview Round (e.g., [{'name': 'First Technical', 'data': {'expected_average_rating': 4.0}}]).")

class GetInterviewRoundInput(BaseModel):
    interview_round_name: str = Field(description="The Name of the Interview Round to retrieve details for.")

class ListInterviewRoundsInput(BaseModel):
    filters: Optional[List[List[Any]]] = Field(None, description="Optional: List of filters to apply (e.g., [['interview_type', '=', 'Technical']]).")
    fields: Optional[List[str]] = Field(None, description="Optional: List of fields to retrieve (e.g., ['name', 'round_name', 'interview_type']).")
    limit_start: Optional[int] = Field(0, description="Optional: Start index for pagination.")
    limit_page_length: Optional[int] = Field(20, description="Optional: Number of records per page.")

class DeleteInterviewRoundInput(BaseModel):
    interview_round_name: str = Field(description="The Name of the Interview Round to delete. Use with caution.")

# --- Interview Round Tools ---

@tool(args_schema=CreateInterviewRoundsInput)
async def create_interview_round_records(interview_rounds_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Creates multiple new Interview Round records in ERPNext.
    This tool is used to define the stages of the interview process (e.g., First Technical, HR Round).
    It can optionally check and create related DocTypes like Interview Type and Designation if they don't exist.
    """
    results = []
    for data in interview_rounds_data:
        try:
            # Optional: Check and create Interview Type if provided
            if 'interview_type' in data and data['interview_type']:
                int_type_name = data['interview_type']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Interview Type", "document_name": int_type_name})
                except Exception:
                    print(f"Interview Type '{int_type_name}' not found. Creating...")
                    create_int_type_result = await erpnext_create_document.ainvoke({"doctype_name": "Interview Type", "data": {"name": int_type_name}})
                    if 'error' in create_int_type_result:
                        raise Exception(f"Failed to create Interview Type '{int_type_name}': {create_int_type_result['error']}")
                    print(f"Interview Type '{int_type_name}' created successfully.")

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

            create_result = await erpnext_create_document.ainvoke({"doctype_name": "Interview Round", "data": data})
            results.append({"interview_round_data": data, "result": create_result})
        except Exception as e:
            results.append({"interview_round_data": data, "error": str(e)})
            print(f"Error creating Interview Round record {data.get('round_name', 'N/A')}: {e}")
    return results

@tool(args_schema=UpdateInterviewRoundsInput)
async def update_interview_round_records(updates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Updates specific fields of multiple existing Interview Round records in ERPNext.
    The `updates` parameter should be a list of dictionaries, where each dictionary contains the 'name' and 'data' (dictionary of fields/values to update) for an Interview Round (e.g., [{'name': 'First Technical', 'data': {'expected_average_rating': 4.0}}]).
    """
    results = []
    for update_item in updates:
        name = update_item.get('name')
        data = update_item.get('data')
        if not name or not data:
            results.append({"update_item": update_item, "error": "Missing name or data in update item."})
            continue
        try:
            # Optional: Check and create Interview Type if provided in update data
            if 'interview_type' in data and data['interview_type']:
                int_type_name = data['interview_type']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Interview Type", "document_name": int_type_name})
                except Exception:
                    print(f"Interview Type '{int_type_name}' not found. Creating...")
                    create_int_type_result = await erpnext_create_document.ainvoke({"doctype_name": "Interview Type", "data": {"name": int_type_name}})
                    if 'error' in create_int_type_result:
                        raise Exception(f"Failed to create Interview Type '{int_type_name}': {create_int_type_result['error']}")
                    print(f"Interview Type '{int_type_name}' created successfully.")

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

            update_result = await erpnext_update_document.ainvoke({"doctype_name": "Interview Round", "document_name": name, "data": data})
            results.append({"interview_round_name": name, "data": data, "result": update_result})
        except Exception as e:
            results.append({"interview_round_name": name, "data": data, "error": str(e)})
            print(f"Error updating Interview Round record {name}: {e}")
    return results

@tool(args_schema=GetInterviewRoundInput)
async def get_interview_round_details(interview_round_name: str) -> Dict[str, Any]:
    """
    Retrieves all details for a specific Interview Round record from ERPNext using its Name.
    """
    return await erpnext_get_document.ainvoke({"doctype_name": "Interview Round", "document_name": interview_round_name})

@tool(args_schema=ListInterviewRoundsInput)
async def list_interview_rounds(filters: Optional[List[List[Any]]] = None, fields: Optional[List[str]] = ["*"], limit_start: Optional[int] = 0, limit_page_length: Optional[int] = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of Interview Round records from ERPNext.
    This tool supports filtering the list based on various criteria and paginating the results.
    """
    args = {"doctype_name": "Interview Round"}
    if filters is not None: args["filters"] = filters
    if fields is not None: args["fields"] = fields
    if limit_start is not None: args["limit_start"] = limit_start
    if limit_page_length is not None: args["limit_page_length"] = limit_page_length
    return await erpnext_list_documents.ainvoke(args)

@tool(args_schema=DeleteInterviewRoundInput)
async def delete_interview_round_record(interview_round_name: str) -> Dict[str, Any]:
    """
    Deletes a specific Interview Round record from ERPNext using its Name. Use with caution.
    """
    return await erpnext_delete_document.ainvoke({"doctype_name": "Interview Round", "document_name": interview_round_name})

# --- Pydantic Models for Interview Tools ---
class CreateInterviewsInput(BaseModel):
    interviews_data: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains data for a new Interview record (e.g., [{'interview_round': 'First Technical', 'job_applicant': 'APPLICANT-001', 'scheduled_on': '2024-06-01', 'from_time': '10:00:00', 'to_time': '11:00:00'}]). Each dictionary must include values for all mandatory fields of the Interview DocType in ERPNext.")

class UpdateInterviewsInput(BaseModel):
    updates: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains the 'name' and 'data' (dictionary of fields/values to update) for an Interview (e.g., [{'name': 'INT-001', 'data': {'status': 'Completed'}}]).")

class GetInterviewInput(BaseModel):
    interview_name: str = Field(description="The Name of the Interview to retrieve details for.")

class ListInterviewsInput(BaseModel):
    filters: Optional[List[List[Any]]] = Field(None, description="Optional: List of filters to apply (e.g., [['job_applicant', '=', 'APPLICANT-001']]).")
    fields: Optional[List[str]] = Field(None, description="Optional: List of fields to retrieve (e.g., ['name', 'job_applicant', 'scheduled_on']).")
    limit_start: Optional[int] = Field(0, description="Optional: Start index for pagination.")
    limit_page_length: Optional[int] = Field(20, description="Optional: Number of records per page.")

class DeleteInterviewInput(BaseModel):
    interview_name: str = Field(description="The Name of the Interview to delete. Use with caution.")

# --- Interview Tools ---

@tool(args_schema=CreateInterviewsInput)
async def create_interview_records(interviews_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Creates multiple new Interview records in ERPNext.
    This tool is used to schedule interviews for job applicants.
    It can optionally check and create related DocTypes like Interview Round and Job Applicant if they don't exist.
    """
    results = []
    for data in interviews_data:
        try:
            # Optional: Check and create Interview Round if provided
            if 'interview_round' in data and data['interview_round']:
                int_round_name = data['interview_round']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Interview Round", "document_name": int_round_name})
                except Exception:
                    print(f"Interview Round '{int_round_name}' not found. Skipping creation of Interview Round from interview tool.")
                    # For this tool, we'll just log and continue if Interview Round not found.

            # Optional: Check and create Job Applicant if provided
            if 'job_applicant' in data and data['job_applicant']:
                job_applicant_name = data['job_applicant']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Job Applicant", "document_name": job_applicant_name})
                except Exception:
                    print(f"Job Applicant '{job_applicant_name}' not found. Skipping creation of Job Applicant from interview tool.")
                    # For this tool, we'll just log and continue if Job Applicant not found.

            create_result = await erpnext_create_document.ainvoke({"doctype_name": "Interview", "data": data})
            results.append({"interview_data": data, "result": create_result})
        except Exception as e:
            results.append({"interview_data": data, "error": str(e)})
            print(f"Error creating Interview record {data.get('name', 'N/A')}: {e}")
    return results

@tool(args_schema=UpdateInterviewsInput)
async def update_interview_records(updates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Updates specific fields of multiple existing Interview records in ERPNext.
    The `updates` parameter should be a list of dictionaries, where each dictionary contains the 'name' and 'data' (dictionary of fields/values to update) for an Interview (e.g., [{'name': 'INT-001', 'data': {'status': 'Completed'}}]).
    """
    results = []
    for update_item in updates:
        name = update_item.get('name')
        data = update_item.get('data')
        if not name or not data:
            results.append({"update_item": update_item, "error": "Missing name or data in update item."})
            continue
        try:
            # Optional: Check and create Interview Round if provided in update data
            if 'interview_round' in data and data['interview_round']:
                int_round_name = data['interview_round']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Interview Round", "document_name": int_round_name})
                except Exception:
                    print(f"Interview Round '{int_round_name}' not found. Skipping creation of Interview Round from update.")

            # Optional: Check and create Job Applicant if provided in update data
            if 'job_applicant' in data and data['job_applicant']:
                job_applicant_name = data['job_applicant']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Job Applicant", "document_name": job_applicant_name})
                except Exception:
                    print(f"Job Applicant '{job_applicant_name}' not found. Skipping creation of Job Applicant from update.")

            update_result = await erpnext_update_document.ainvoke({"doctype_name": "Interview", "document_name": name, "data": data})
            results.append({"interview_name": name, "data": data, "result": update_result})
        except Exception as e:
            results.append({"interview_name": name, "data": data, "error": str(e)})
            print(f"Error updating Interview record {name}: {e}")
    return results

@tool(args_schema=GetInterviewInput)
async def get_interview_details(interview_name: str) -> Dict[str, Any]:
    """
    Retrieves all details for a specific Interview record from ERPNext using its Name.
    """
    return await erpnext_get_document.ainvoke({"doctype_name": "Interview", "document_name": interview_name})

@tool(args_schema=ListInterviewsInput)
async def list_interviews(filters: Optional[List[List[Any]]] = None, fields: Optional[List[str]] = ["*"], limit_start: Optional[int] = 0, limit_page_length: Optional[int] = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of Interview records from ERPNext.
    This tool supports filtering the list based on various criteria and paginating the results.
    """
    args = {"doctype_name": "Interview"}
    if filters is not None: args["filters"] = filters
    if fields is not None: args["fields"] = fields
    if limit_start is not None: args["limit_start"] = limit_start
    if limit_page_length is not None: args["limit_page_length"] = limit_page_length
    return await erpnext_list_documents.ainvoke(args)

@tool(args_schema=DeleteInterviewInput)
async def delete_interview_record(interview_name: str) -> Dict[str, Any]:
    """
    Deletes a specific Interview record from ERPNext using its Name. Use with caution.
    """
    return await erpnext_delete_document.ainvoke({"doctype_name": "Interview", "document_name": interview_name})

# --- Pydantic Models for Interview Feedback Tools ---
class CreateInterviewFeedbacksInput(BaseModel):
    feedback_data: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains data for a new Interview Feedback record (e.g., [{'interview': 'INT-001', 'interviewer': 'EMP-005', 'result': 'Accepted', 'feedback': 'Strong candidate', 'skill_assessment': [{'skill': 'Python', 'rating': 5}]}]). Each dictionary must include values for all mandatory fields of the Interview Feedback DocType in ERPNext.")

class UpdateInterviewFeedbacksInput(BaseModel):
    updates: List[Dict[str, Any]] = Field(description="List of dictionaries, where each dictionary contains the 'name' and 'data' (dictionary of fields/values to update) for an Interview Feedback (e.g., [{'name': 'FB-001', 'data': {'result': 'Rejected'}}]).")

class GetInterviewFeedbackInput(BaseModel):
    feedback_name: str = Field(description="The Name of the Interview Feedback to retrieve details for.")

class ListInterviewFeedbacksInput(BaseModel):
    filters: Optional[List[List[Any]]] = Field(None, description="Optional: List of filters to apply (e.g., [['interview', '=', 'INT-001']]).")
    fields: Optional[List[str]] = Field(None, description="Optional: List of fields to retrieve (e.g., ['name', 'interview', 'result']).")
    limit_start: Optional[int] = Field(0, description="Optional: Start index for pagination.")
    limit_page_length: Optional[int] = Field(20, description="Optional: Number of records per page.")

class DeleteInterviewFeedbackInput(BaseModel):
    feedback_name: str = Field(description="The Name of the Interview Feedback to delete. Use with caution.")

# --- Interview Feedback Tools ---

@tool(args_schema=CreateInterviewFeedbacksInput)
async def create_interview_feedback_records(feedback_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Creates multiple new Interview Feedback records in ERPNext.
    This tool is used to record feedback from interviewers after an interview.
    It can optionally check and create related DocTypes like Interview if they don't exist.
    """
    results = []
    for data in feedback_data:
        try:
            # Optional: Check and create Interview if provided
            if 'interview' in data and data['interview']:
                interview_name = data['interview']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Interview", "document_name": interview_name})
                except Exception:
                    print(f"Interview '{interview_name}' not found. Skipping creation of Interview from feedback tool.")

            create_result = await erpnext_create_document.ainvoke({"doctype_name": "Interview Feedback", "data": data})
            results.append({"feedback_data": data, "result": create_result})
        except Exception as e:
            results.append({"feedback_data": data, "error": str(e)})
            print(f"Error creating Interview Feedback record {data.get('name', 'N/A')}: {e}")
    return results

@tool(args_schema=UpdateInterviewFeedbacksInput)
async def update_interview_feedback_records(updates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Updates specific fields of multiple existing Interview Feedback records in ERPNext.
    The `updates` parameter should be a list of dictionaries, where each dictionary contains the 'name' and 'data' (dictionary of fields/values to update) for an Interview Feedback (e.g., [{'name': 'FB-001', 'data': {'result': 'Rejected'}}]).
    """
    results = []
    for update_item in updates:
        name = update_item.get('name')
        data = update_item.get('data')
        if not name or not data:
            results.append({"update_item": update_item, "error": "Missing name or data in update item."})
            continue
        try:
            # Optional: Check and create Interview if provided in update data
            if 'interview' in data and data['interview']:
                interview_name = data['interview']
                try:
                    await erpnext_get_document.ainvoke({"doctype_name": "Interview", "document_name": interview_name})
                except Exception:
                    print(f"Interview '{interview_name}' not found. Skipping creation of Interview from update.")

            update_result = await erpnext_update_document.ainvoke({"doctype_name": "Interview Feedback", "document_name": name, "data": data})
            results.append({"feedback_name": name, "data": data, "result": update_result})
        except Exception as e:
            results.append({"feedback_name": name, "data": data, "error": str(e)})
            print(f"Error updating Interview Feedback record {name}: {e}")
    return results

@tool(args_schema=GetInterviewFeedbackInput)
async def get_interview_feedback_details(feedback_name: str) -> Dict[str, Any]:
    """
    Retrieves all details for a specific Interview Feedback record from ERPNext using its Name.
    """
    return await erpnext_get_document.ainvoke({"doctype_name": "Interview Feedback", "document_name": feedback_name})

@tool(args_schema=ListInterviewFeedbacksInput)
async def list_interview_feedback(filters: Optional[List[List[Any]]] = None, fields: Optional[List[str]] = ["*"], limit_start: Optional[int] = 0, limit_page_length: Optional[int] = 50) -> List[Dict[str, Any]]:
    """
    Retrieves a list of Interview Feedback records from ERPNext.
    This tool supports filtering the list based on various criteria and paginating the results.
    """
    args = {"doctype_name": "Interview Feedback"}
    if filters is not None: args["filters"] = filters
    if fields is not None: args["fields"] = fields
    if limit_start is not None: args["limit_start"] = limit_start
    if limit_page_length is not None: args["limit_page_length"] = limit_page_length
    return await erpnext_list_documents.ainvoke(args)

@tool(args_schema=DeleteInterviewFeedbackInput)
async def delete_interview_feedback_record(feedback_name: str) -> Dict[str, Any]:
    """
    Deletes a specific Interview Feedback record from ERPNext using its Name. Use with caution.
    """
    return await erpnext_delete_document.ainvoke({"doctype_name": "Interview Feedback", "document_name": feedback_name})