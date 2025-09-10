from langchain_core.tools import tool
import os
import csv

try:
    import fitz  # PyMuPDF
except ImportError:
    fitz = None # type: ignore

try:
    from docx import Document # Still useful for some direct text extraction if mammoth fails or for other purposes
except ImportError:
    Document = None # type: ignore

try:
    import mammoth
except ImportError:
    mammoth = None # type: ignore

try:
    from markdownify import markdownify as md
except ImportError:
    md = None # type: ignore
import asyncio
import base64
import json
import re
import tempfile
import io # Added for StringIO
from typing import Dict, Any, Optional, List

from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field # Required for ProcessHRFileForERPNextToolInput

# Import ERPNext tools - Assuming these remain in tools.erpnext_tools
from tools.erpnext_tools import (
    erpnext_get_document,
    erpnext_list_documents,
    erpnext_create_document,
    erpnext_update_document,
    erpnext_get_doctype_structure,
    erpnext_get_file_content_from_url # Added for fetching file from URL
)

# Global configuration for record processing
MAX_RECORDS_TO_PROCESS = 100

# Initialize LLM for CV Extraction
# This LLM is specifically for the process_hr_file_for_erpnext tool.
GOOGLE_API_KEY = os.getenv("GEMINI_API_KEY") # os is already imported at the top
llm_for_cv_extraction = None
if GOOGLE_API_KEY:
    llm_for_cv_extraction = ChatGoogleGenerativeAI(
        model="gemini-1.5-flash", # Consider "gemini-pro" for more complex CVs if flash is insufficient
        google_api_key=GOOGLE_API_KEY,
        convert_system_message_to_human=True,
        temperature=0.1 # Lower temperature for more deterministic and structured output
    )
else:
    print("WARNING: GEMINI_API_KEY not found. CV extraction LLM (llm_for_cv_extraction) in file_processing_tools.py will not function.")

CV_EXTRACTION_PROMPT_TEMPLATE_FOR_TOOL = """
You are an expert HR data extraction assistant. Your task is to carefully read the provided document content (likely from a CV or resume) and extract relevant information for the fields of the ERPNext DocType: '{doctype_name}'.

**Instructions:**
1.  Analyze the document content thoroughly. The content might be in Markdown or plain text format.
2.  For each field listed in the "Fields to Extract" section, try to find the corresponding information in the document.
3.  The output MUST be a single, valid JSON object. Do NOT include any other text, explanations, or markdown formatting around the JSON block.
4.  If information for a field is found, include it in the JSON output. Use the exact 'fieldname' (from the "Fields to Extract" description) as the key in your JSON.
5.  If information for a particular field is NOT found in the document, OMIT that field entirely from the JSON output. Do not include fields with null, empty string, or "N/A" values unless the information explicitly suggests such a value.
6.  For fields that imply a list of items (e.g., skills, languages, education, work experience), the value in the JSON should be a list of strings or structured objects if the field type supports it and the information is clearly present. Prioritize extracting key details accurately.
7.  Pay close attention to data types if mentioned in the field description (e.g., date, number) and try to format the extracted value accordingly if possible, but prioritize accurate text extraction.
8.  For date fields (like date_of_birth, date_of_joining), try to extract the date in a clear format (e.g., YYYY-MM-DD) if possible.
9.  For fields like 'full_name', try to combine 'first_name', 'middle_name', and 'last_name' if they are separate fields in the DocType and can be inferred from the document.

**User Instructions (Consider these carefully during extraction):**
{user_instructions}

**Fields to Extract (from DocType '{doctype_name}'):**
{fields_description}
This section will provide a list of fields. Each field entry might look like:
'- fieldname_1: Label for Field 1 (Type: DataType)'
'- fieldname_2: Label for Field 2 (Type: DataType, Options: Option1, Option2)'
You must use 'fieldname_1', 'fieldname_2', etc., as the keys in your JSON output. Pay attention to 'Options' for Select type fields.

**Document Content:**
```text
{cv_text}
```

**Output (JSON only):**
Example of the expected JSON structure:
```json
{{
  "first_name": "John",
  "last_name": "Doe",
  "employee_name": "John Doe",
  "email_id": "john.doe@example.com",
  "cell_number": "+1-555-123-4567",
  "date_of_birth": "1990-05-15",
  "gender": "Male",
  "skills": ["Python", "Data Analysis", "Machine Learning"],
  "education": [
    "Bachelor of Science in Computer Science, University of Example, 2012-2016"
  ],
  "external_work_history": [
    "Software Developer, Tech Solutions Inc., 2016-2019"
  ]
}}
```
Ensure your entire output is ONLY this JSON object.
"""

CSV_COLUMN_MAPPING_PROMPT_TEMPLATE_FOR_TOOL = """
You are an intelligent data mapping assistant. Your task is to create a mapping between columns from a CSV/XLSX file and the fields of an ERPNext DocType.
You also need to suggest a unique identifier pair if the operation involves updates and identifiers are not pre-specified.

**Goal:** Generate a JSON object containing:
1.  `column_mapping`: A dictionary where keys are CSV/XLSX column headers and values are corresponding ERPNext DocType fieldnames.
2.  `suggested_unique_identifier_field_file` (Optional): The CSV/XLSX header you suggest as the unique identifier from the file.
3.  `suggested_unique_identifier_field_erpnext` (Optional): The ERPNext field (which MUST be marked as unique in the DocType description) that `suggested_unique_identifier_field_file` maps to.

**Inputs:**
1.  **ERPNext DocType Name:** '{doctype_name}'
2.  **ERPNext DocType Fields Description:**
    {doctype_fields_description}
    (This lists available fieldnames in the ERPNext DocType, their labels, types, and importantly, if they are unique. Example: '- full_name: Full Name (Type: Data)', '- employee_id: Employee ID (Type: Data, Unique: 1)')
3.  **File Column Headers:**
    {csv_headers}
    (This is a list of column headers found in the input file.)
4.  **File Sample Data (Header + up to 10 data rows):**
    ```text
    {csv_sample_data}
    ```
    (Sample data from the file, formatted as text.)
5.  **(Optional) User-specified field preferences (e.g., from a previous run or specific pre-defined mappings):**
    {user_field_preferences}
    (This might be a JSON string of a dictionary like {{'File Header': 'erpnext_field'}} or natural language about specific mappings the user wants.)
6.  **Infer Unique Identifiers Flag:** {infer_unique_identifiers} (boolean: true if you should suggest unique identifiers, false otherwise)
7.  **(Optional) General User Instructions (Consider these for mapping and unique ID suggestion):**
    {user_instructions}

**Instructions for `column_mapping`:**
1.  Analyze file headers, sample data, ERPNext field descriptions, and any `user_field_preferences` or `user_instructions`.
2.  For each file header, find the most appropriate ERPNext fieldname. Consider field labels, types, and sample data content.
3.  Keys in `column_mapping` MUST be exact file headers. Values MUST be exact ERPNext fieldnames.
4.  If a file header cannot be mapped to a relevant ERPNext field, OMIT that header from the `column_mapping`. Do NOT map to `null`.
5.  Honor `user_field_preferences` and `user_instructions` as much as possible.
6.  Pay attention to ERPNext field types (e.g., Date, Int, Float, Select) and try to map file columns with compatible data.
7.  For Select type fields in ERPNext, check if the sample data values from the file column match any of the allowed options listed in the DocType description. If a clear match isn't possible, consider omitting the mapping or noting the discrepancy in the user instructions if resuming.

**Instructions for `suggested_unique_identifier_field_file` and `suggested_unique_identifier_field_erpnext` (ONLY if `infer_unique_identifiers` is true):**
1.  Examine the ERPNext DocType Fields Description for fields marked as `Unique: 1`. These are the only valid candidates for `suggested_unique_identifier_field_erpnext`.
2.  Analyze the file headers, sample data, and any `user_instructions` to find a file column that likely represents a unique identifier and can be mapped to one of these unique ERPNext fields. Look for columns like "Employee ID", "Code", "Email", or similar identifiers.
3.  If you find a strong candidate pair:
    *   Set `suggested_unique_identifier_field_file` to the **exact file header** (it MUST be one of the headers listed in the `File Column Headers` input).
    *   Set `suggested_unique_identifier_field_erpnext` to the corresponding **unique ERPNext fieldname**.
    *   **Crucially**: Ensure your `column_mapping` output also includes this mapping. For example, if you suggest `suggested_unique_identifier_field_file` as "CSV_ID_Col" and `suggested_unique_identifier_field_erpnext` as "erp_id_field", then your `column_mapping` MUST include `"CSV_ID_Col": "erp_id_field"`.
4.  If no suitable unique identifier pair is obvious, or if you cannot confidently ensure the mapping consistency described above, omit `suggested_unique_identifier_field_file` and `suggested_unique_identifier_field_erpnext` from your JSON output.
5.  The `suggested_unique_identifier_field_erpnext` MUST be a field that is actually unique in the ERPNext DocType (marked as `Unique: 1`).

**Output MUST be a single, valid JSON object.**

**Example Output JSON (if `infer_unique_identifiers` is true and a pair is found):**
```json
{{
  "column_mapping": {{
    "Employee Name": "full_name",
    "Employee ID": "employee_id",
    "Department": "department",
    "Start Date": "date_of_joining",
    "Email": "email_id"
  }},
  "suggested_unique_identifier_field_file": "Employee ID",
  "suggested_unique_identifier_field_erpnext": "employee_id"
}}
```

**Example Output JSON (if `infer_unique_identifiers` is false or no pair is found):**
```json
{{
  "column_mapping": {{
    "Employee Name": "full_name",
    "Department": "department"
  }}
}}
```
Ensure your entire output is ONLY this JSON object. Do not include any other text, explanations, or markdown formatting around the JSON block.
"""

# --- Prompt Template for Step 1 PDF/DOCX Field Relevance Identification ---
STEP1_PDF_DOCX_FIELD_RELEVANCE_PROMPT_TEMPLATE = """
You are an HR data specialist. Your task is to analyze the provided document content (likely from a CV or resume)
and a list of all available fields from an ERPNext DocType ('{doctype_name}').
Based on the document content, identify which of the ERPNext fields are most relevant and seem likely to contain extractable information from THIS SPECIFIC document.
Your output will be used to guide a subsequent, more detailed data extraction process.

**ERPNext DocType Name:** '{doctype_name}'

**Available ERPNext Fields (Format: '- fieldname: Label (Type: fieldtype)'):**
{all_erp_fields_description}

**Sample Document Content (first ~3000 characters):**
```text
{document_sample_text}
```

**User Instructions (Consider these for relevance assessment):**
{user_instructions}

**Your Goal:**
Produce a concise description of ONLY the ERPNext fields that appear relevant after reviewing the document content and any user instructions.
This description should be in the same format as the "Available ERPNext Fields" provided to you (i.e., a list of strings, each starting with '- fieldname: ...').
Only include fields that you assess as relevant to the provided document.
If many fields seem relevant, list them. If the document is sparse or very specific, your list might be shorter.

**Output (Relevant Fields Description for subsequent extraction - list format as described):**
"""

# --- Pydantic Model for the new simplified tool's input ---
class SimplifiedProcessHRFileToolInput(BaseModel):
    doctype_name: str = Field(description="The target ERPNext DocType (e.g., 'Employee', 'Job Applicant').")
    operation_type: str = Field(default="create_or_update", description="Operation: 'create', 'update', or 'create_or_update'.")
    file_path: str = Field(description="Path or identifier for the file to be processed (e.g., CV or CSV). If file_relative_url is provided, this path might be used for file type detection or as a name, but not for reading content.")
    file_relative_url: Optional[str] = Field(None, description="Optional: The relative URL to fetch the file from ERPNext. If provided, file_path is not read for content.")
    user_instructions: Optional[str] = Field(None, description="Optional: Natural language instructions from the user to guide the process, especially for field mapping or specific handling requests.")
    previous_run_context: Optional[str] = Field(None, description="Optional JSON string detailing results or errors from a previous execution attempt. This can be used by the LLM to learn or resume. E.g., output of a previous step, or error messages with suggestions.")

# Original Pydantic Model (kept for reference during transition or if detailed control is ever needed back)
class ProcessHRFileForERPNextToolInput(BaseModel):
    file_path: Optional[str] = Field(None, description="Path to the file to be processed (e.g., CV or CSV). Relevant for steps 1, 2. Either file_path or (file_content_b64 and file_name) must be provided if not using extracted_data_file_path for step 3.")
    file_content_b64: Optional[str] = Field(None, description="Base64 encoded content of an uploaded file. Relevant for steps 1, 2.")
    file_name: Optional[str] = Field(None, description="Original name of the uploaded file (e.g., 'resume.pdf', 'employees.csv'). Required if file_content_b64 is used. Relevant for steps 1, 2.")
    doctype_name: str = Field(description="The target ERPNext DocType (e.g., 'Employee', 'Job Applicant'). Relevant for all steps.")
    operation_type: str = Field(default="create_or_update", description="Operation: 'create', 'update', or 'create_or_update'. Relevant for step 3.")
    unique_identifier_field_erpnext: Optional[str] = Field(None, description="ERPNext field name for unique identification (e.g., 'employee_id', 'name', 'user_id'). Required for 'update' or 'create_or_update' in step 3.")
    unique_identifier_field_file: Optional[str] = Field(None, description="File's column/field name corresponding to unique_identifier_field_erpnext. Required for 'update' or 'create_or_update' in step 3.")
    user_field_preferences: Optional[Dict[str, str]] = Field(None, description="Optional: A pre-defined dictionary mapping CSV headers to ERPNext fieldnames (e.g., {'CSV Header': 'erpnext_field'}). Relevant for step 1 (CSV processing).")
    user_mapping_instructions: Optional[str] = Field(None, description="Optional: Natural language instructions for CSV field mapping if user_field_preferences (dictionary) is not provided (e.g., 'Map Emp ID to employee_id'). Relevant for step 1 (CSV processing).")
    step: int = Field(default=-1, description="Step to execute: 1 (define structure and mapping), 2 (extract data and store to temp file), 3 (synchronize temp file data to ERPNext), -1 (all steps sequentially).")
    structure_definition_json: Optional[str] = Field(None, description="JSON string of the data structure and mapping. Output of step 1, input for step 2 if step 1 is skipped.")
    extracted_data_file_path: Optional[str] = Field(None, description="Path to the temporary file containing extracted data. Output of step 2, input for step 3 if step 2 is skipped.")


async def _step1_define_data_structure(
    doctype_name: str,
    actual_file_path_to_process: Optional[str], # This is essentially the 'file_path' input
    file_relative_url: Optional[str], # Added
    file_ext: Optional[str],
    user_field_preferences: Optional[Dict[str, str]],
    user_mapping_instructions: Optional[str],
    llm_for_cv_extraction: Optional[ChatGoogleGenerativeAI],
    operation_type: str, # Added to inform unique ID inference
    unique_fields_user_provided: bool # Added to know if user already specified them
) -> Dict[str, Any]:
    """
    Step 1: Fetches DocType structure and defines field mappings for CSV or CVs.
    For CSVs, if operation_type suggests an update and unique IDs are not user-provided,
    it attempts to suggest them using the LLM.
    Returns a dictionary containing 'erp_fields_info', 'column_mapping' (for CSV),
    'fields_prompt_desc' (for PDF/DOCX), 'csv_headers' (for CSV),
    'suggested_unique_identifier_field_file', 'suggested_unique_identifier_field_erpnext',
    or an error.
    """
    errors = []
    # Get DocType structure
    doctype_meta_result = await asyncio.to_thread(
        erpnext_get_doctype_structure.invoke, {"doctype_name": doctype_name}
    )
    if doctype_meta_result.get("error"):
        return {"error": f"Failed to get doctype structure for '{doctype_name}': {doctype_meta_result['error']}"}

    erp_fields_info = {f_info['fieldname']: f_info for f_info in doctype_meta_result.get("fields", []) if f_info.get("fieldname")}
    if not erp_fields_info:
        return {"error": f"No fields found for doctype '{doctype_name}'."}

    column_mapping = None
    fields_prompt_desc = None # This will be populated for PDF/DOCX by LLM, or remain None for CSV
    csv_headers = None
    csv_sample_data_str = "" # For storing header + first 10 rows for CSV
    suggested_unique_identifier_field_file = None
    suggested_unique_identifier_field_erpnext = None

    if file_ext == ".csv":
        csv_input_source_for_headers = None
        try:
            if file_relative_url:
                print(f"Step 1: Reading CSV headers/sample from URL: {file_relative_url}")
                file_content_response = erpnext_get_file_content_from_url.invoke({"file_url": file_relative_url})
                if file_content_response.get("error"):
                    return {"error": f"Step 1: Failed to fetch CSV from URL '{file_relative_url}': {file_content_response['error']}"}
                file_content_b64 = file_content_response.get("file_content_b64")
                if not file_content_b64:
                    return {"error": f"Step 1: No CSV content (file_content_b64) from URL '{file_relative_url}'"}

                decoded_content_bytes = base64.b64decode(file_content_b64)
                try:
                    decoded_content_str = decoded_content_bytes.decode('utf-8')
                except UnicodeDecodeError:
                    decoded_content_str = decoded_content_bytes.decode('latin-1') # Fallback
                csv_input_source_for_headers = io.StringIO(decoded_content_str)
            elif actual_file_path_to_process and os.path.exists(actual_file_path_to_process):
                print(f"Step 1: Reading CSV headers/sample from local path: {actual_file_path_to_process}")
                # The 'open' call will be handled by the 'with' block below
            else:
                return {"error": "Step 1: CSV file source (URL or valid local path) is required for structure definition."}

            if csv_input_source_for_headers: # Reading from StringIO (URL)
                reader_step1 = csv.reader(csv_input_source_for_headers)
                csv_headers = next(reader_step1)
                if not csv_headers: raise ValueError("CSV file (from URL) is empty or has no header row.")
                sample_rows_for_prompt = [csv_headers]
                for i, row in enumerate(reader_step1):
                    if i < 10: sample_rows_for_prompt.append(row)
                    else: break
                csv_sample_data_str = "\n".join([",".join(row) for row in sample_rows_for_prompt])
                csv_input_source_for_headers.close()
            elif actual_file_path_to_process: # Reading from local file path
                with open(actual_file_path_to_process, 'r', newline='', encoding='utf-8') as csvfile_local_step1:
                    reader_step1 = csv.reader(csvfile_local_step1)
                    csv_headers = next(reader_step1)
                    if not csv_headers: raise ValueError("CSV file (local) is empty or has no header row.")
                    sample_rows_for_prompt = [csv_headers]
                    for i, row in enumerate(reader_step1):
                        if i < 10: sample_rows_for_prompt.append(row)
                        else: break
                    csv_sample_data_str = "\n".join([",".join(row) for row in sample_rows_for_prompt])
        except Exception as e_csv_read:
            return {"error": f"Step 1: Error reading CSV headers or sample data: {str(e_csv_read)}"}

        if user_field_preferences:
            print(f"Using pre-defined CSV mapping from user_field_preferences: {user_field_preferences}")
            column_mapping = user_field_preferences

        if not column_mapping: # If not fully provided by user_field_preferences, or if it's empty
            if not llm_for_cv_extraction:
                errors.append({"error_code": "LLM_FOR_MAPPING_NOT_READY_STEP1", "message": "LLM for CSV mapping is not initialized."})
            else:
                # Include 'unique' property in description for LLM
                csv_mapping_doctype_fields_desc = "\n".join([
                    f"- {name}: {details.get('label', name)} (Type: {details.get('fieldtype')}{', Unique: 1' if details.get('unique') else ''})"
                    for name, details in erp_fields_info.items() if not details.get('no_copy')
                ])

                prompt_input_for_user_preferences = "No specific user preferences or instructions provided. Attempt to map based on similarity."
                if user_field_preferences:
                    prompt_input_for_user_preferences = f"User has provided some initial field preferences: {json.dumps(user_field_preferences)}. Please consider these and complete the mapping. Also, if inferring unique IDs, ensure they are consistent with these preferences if possible."
                # Note: user_mapping_instructions (derived from previous_run_context or direct user_instructions) is now a separate placeholder in the prompt.

                effective_user_instructions_for_prompt = user_mapping_instructions if user_mapping_instructions else "No specific user instructions provided for this run."

                should_infer_unique_ids = file_ext == ".csv" and operation_type in ["update", "create_or_update"] and not unique_fields_user_provided

                mapping_prompt_obj = ChatPromptTemplate.from_template(CSV_COLUMN_MAPPING_PROMPT_TEMPLATE_FOR_TOOL)
                mapping_formatted_msgs = mapping_prompt_obj.format_messages(
                    doctype_name=doctype_name,
                    doctype_fields_description=csv_mapping_doctype_fields_desc,
                    csv_headers=str(csv_headers),
                    csv_sample_data=csv_sample_data_str,
                    user_field_preferences=prompt_input_for_user_preferences, # This is for pre-defined mappings
                    infer_unique_identifiers=should_infer_unique_ids,
                    user_instructions=effective_user_instructions_for_prompt # This is for general NL instructions
                )
                try:
                    mapping_llm_resp = await llm_for_cv_extraction.ainvoke(mapping_formatted_msgs)
                    mapping_json_str_output = mapping_llm_resp.content if hasattr(mapping_llm_resp, 'content') else str(mapping_llm_resp)
                    match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", mapping_json_str_output, re.DOTALL | re.IGNORECASE)

                    json_to_parse = ""
                    if match: json_to_parse = match.group(1)
                    else:
                        cleaned_out = mapping_json_str_output.strip()
                        if cleaned_out.startswith('{') and cleaned_out.endswith('}'): json_to_parse = cleaned_out
                        else: raise json.JSONDecodeError("LLM did not return a JSON object or markdown JSON block for CSV mapping.", cleaned_out, 0)

                    llm_output_data = json.loads(json_to_parse)
                    print(llm_output_data)
                    column_mapping = llm_output_data.get("column_mapping") # Main mapping

                    if should_infer_unique_ids:
                        temp_sugg_file_id = llm_output_data.get("suggested_unique_identifier_field_file")
                        temp_sugg_erp_id = llm_output_data.get("suggested_unique_identifier_field_erpnext")

                        valid_suggestion = False
                        if temp_sugg_file_id and temp_sugg_erp_id:
                            # Check 2: Is the suggested file ID (CSV header) a valid header?
                            if temp_sugg_file_id not in csv_headers:
                                errors.append({
                                    "error_code": "LLM_SUGGESTED_INVALID_CSV_HEADER_STEP1",
                                    "message": f"LLM suggested '{temp_sugg_file_id}' as unique CSV header, but it's not in the provided CSV headers."
                                })
                                print(f"Validation Error: LLM suggested CSV Header '{temp_sugg_file_id}' is not a valid header.")
                            # Check 3: Is the suggested mapping consistent in the column_mapping output?
                            elif not column_mapping or column_mapping.get(temp_sugg_file_id) != temp_sugg_erp_id:
                                errors.append({
                                    "error_code": "LLM_SUGGESTED_ID_MAPPING_INCONSISTENT_STEP1",
                                    "message": f"LLM suggested file ID '{temp_sugg_file_id}' and ERPNext ID '{temp_sugg_erp_id}', but this mapping is missing or inconsistent in the 'column_mapping' output. Mapping found: {column_mapping.get(temp_sugg_file_id) if column_mapping else 'None'}"
                                })
                                print(f"Validation Error: LLM suggested unique ID mapping is inconsistent with column_mapping. CSV: '{temp_sugg_file_id}', ERP: '{temp_sugg_erp_id}', Mapped to: {column_mapping.get(temp_sugg_file_id) if column_mapping else 'N/A'}")
                            else:
                                valid_suggestion = True

                            if valid_suggestion:
                                suggested_unique_identifier_field_file = temp_sugg_file_id
                                suggested_unique_identifier_field_erpnext = temp_sugg_erp_id
                                print(f"LLM suggested and validated unique ID file field: '{suggested_unique_identifier_field_file}' -> ERPNext field: '{suggested_unique_identifier_field_erpnext}'")
                            else:
                                # Ensure these are None if validation failed, so subsequent steps know inference failed.
                                suggested_unique_identifier_field_file = None
                                suggested_unique_identifier_field_erpnext = None
                                print("LLM suggested unique identifiers, but they failed validation. Inference of unique IDs is considered failed.")
                        else:
                            print("LLM did not suggest a complete pair of unique identifiers (file and ERPNext field).")
                            suggested_unique_identifier_field_file = None # Ensure reset
                            suggested_unique_identifier_field_erpnext = None # Ensure reset

                    print(f"LLM generated CSV column_mapping: {column_mapping}")

                except json.JSONDecodeError as e_json_map:
                    errors.append({"error_code": "LLM_CSV_MAPPING_JSON_DECODE_ERROR_STEP1", "message": f"LLM CSV mapping JSON parse error: {str(e_json_map)}. Raw: {mapping_json_str_output[:300]}"})
                except Exception as e_llm_map:
                    errors.append({"error_code": "LLM_CSV_MAPPING_GENERAL_ERROR_STEP1", "message": f"LLM CSV mapping generation failed: {str(e_llm_map)}"})

        if not column_mapping and not errors: # If mapping is still empty after all attempts
            errors.append({"error_code": "CSV_MAPPING_FAILED_OR_SKIPPED_STEP1", "message": "Could not determine CSV column mapping."})

    elif file_ext in [".pdf", ".docx"]:
        # If file_relative_url is provided, actual_file_path_to_process might not exist locally,
        # but read_pdf_tool/read_docx_tool will handle fetching from URL.
        # The file_path is still useful for these tools if URL is not given.
        if not file_relative_url and (not actual_file_path_to_process or not os.path.exists(actual_file_path_to_process)):
            return {"error": f"Step 1: {file_ext.upper()} file path is required and must exist if file_relative_url is not provided."}

        if not llm_for_cv_extraction:
            errors.append({"error_code": "LLM_FOR_FIELD_RELEVANCE_NOT_READY_STEP1", "message": "LLM for PDF/DOCX field relevance is not initialized."})
        else:
            # 1. Read file content (sample)
            raw_text_sample = ""
            try:
                # Assuming read_pdf_tool and read_docx_tool are available (either locally or via other means)
                # For this moved file, we need to ensure these tools are imported or accessible.
                # For now, assuming they are imported or will be made available.
                # If they remain in file_processing_tools.py, they would need to be imported here.
                # Let's add imports for them at the top of this new file.
                # (Added imports for read_pdf_tool and read_docx_tool at the top)
                if file_ext == ".pdf":
                    pdf_read_res = await asyncio.to_thread(
                        read_pdf_tool.invoke,
                        {"file_path": actual_file_path_to_process, "file_relative_url": file_relative_url}
                    )
                    if pdf_read_res.get("error"): raise ValueError(f"PDF read error: {pdf_read_res['error']}")
                    raw_text_sample = pdf_read_res.get("markdown_text", "")[:3000] # Sample
                elif file_ext == ".docx":
                    docx_read_res = await asyncio.to_thread(
                        read_docx_tool.invoke,
                        {"file_path": actual_file_path_to_process, "file_relative_url": file_relative_url}
                    )
                    if docx_read_res.get("error"): raise ValueError(f"DOCX read error: {docx_read_res['error']}")
                    raw_text_sample = docx_read_res.get("markdown_text", "")[:3000] # Sample
            except Exception as e_read_sample:
                errors.append({"error_code": "FILE_SAMPLE_READ_ERROR_STEP1", "message": str(e_read_sample)})

            if raw_text_sample and not errors:
                # 2. Prepare ERP fields description for the relevance prompt
                all_erp_fields_description_for_relevance = "\n".join([f"- {name}: {details.get('label', name)} (Type: {details.get('fieldtype')})" for name, details in erp_fields_info.items() if not details.get('no_copy')])

                # 3. Invoke LLM for field relevance
                effective_user_instructions_for_relevance = user_mapping_instructions if user_mapping_instructions else "No specific user instructions provided."
                relevance_prompt_obj = ChatPromptTemplate.from_template(STEP1_PDF_DOCX_FIELD_RELEVANCE_PROMPT_TEMPLATE)
                relevance_formatted_msgs = relevance_prompt_obj.format_messages(
                    doctype_name=doctype_name,
                    all_erp_fields_description=all_erp_fields_description_for_relevance,
                    document_sample_text=raw_text_sample,
                    user_instructions=effective_user_instructions_for_relevance
                )
                try:
                    relevance_llm_resp = await llm_for_cv_extraction.ainvoke(relevance_formatted_msgs)
                    # The output is expected to be a string, formatted as a list of fields.
                    # This string itself will be fields_prompt_desc.
                    fields_prompt_desc = relevance_llm_resp.content if hasattr(relevance_llm_resp, 'content') else str(relevance_llm_resp)
                    if not fields_prompt_desc.strip(): # If LLM returns empty or whitespace
                        errors.append({"error_code": "LLM_FIELD_RELEVANCE_EMPTY_OUTPUT_STEP1", "message": "LLM returned empty description for relevant fields."})
                        fields_prompt_desc = None # Fallback to generic if LLM fails to provide specifics
                    else:
                        print(f"LLM generated relevant fields description for PDF/DOCX: \n{fields_prompt_desc}")
                except Exception as e_llm_relevance:
                    errors.append({"error_code": "LLM_FIELD_RELEVANCE_ERROR_STEP1", "message": f"LLM field relevance generation failed: {str(e_llm_relevance)}"})

            if not fields_prompt_desc and not errors: # Fallback if LLM relevance step failed or no text
                print("Step 1 for PDF/DOCX: LLM relevance check failed or no content, falling back to generic fields description.")
                fields_prompt_desc = "\n".join([f"- {name}: {details.get('label', name)} (Type: {details.get('fieldtype')})" for name, details in erp_fields_info.items() if not details.get('no_copy')])

    if errors:
        # If there were errors, but we still have a fallback fields_prompt_desc (generic one for PDF/DOCX),
        # we might still want to return it so step 2 can at least try.
        # However, the current logic is to return the error object.
        # Let's ensure `fields_prompt_desc` is part of the error return if it was a fallback.
        error_payload = {"error": "Errors in Step 1: Define Data Structure", "details": errors}
        if fields_prompt_desc and file_ext in [".pdf", ".docx"]: # If fallback was set despite errors
             error_payload["fallback_fields_prompt_desc"] = fields_prompt_desc
        return error_payload

    return {
        "status": "success",
        "erp_fields_info": erp_fields_info,
        "column_mapping": column_mapping,
        "fields_prompt_desc": fields_prompt_desc,
        "csv_headers": csv_headers,
        "suggested_unique_identifier_field_file": suggested_unique_identifier_field_file,
        "suggested_unique_identifier_field_erpnext": suggested_unique_identifier_field_erpnext
    }

async def _step2_extract_and_store_data(
    actual_file_path_to_process: str, # This is the 'file_path' input
    file_relative_url: Optional[str], # Added
    file_ext: str,
    structure_definition: Dict[str, Any], # Output from step 1
    llm_for_cv_extraction: Optional[ChatGoogleGenerativeAI],
    doctype_name: str, # For CV extraction prompt
    temp_dir_for_output: str, # Directory to store the intermediate JSON
    user_instructions_for_cv: Optional[str] = None # Added for CV extraction
) -> Dict[str, Any]:
    """
    Step 2: Reads the input file, extracts data based on structure_definition,
    and stores it in a temporary JSON file.
    Returns a dictionary with 'extracted_data_file_path', 'record_count', or an error.
    """
    errors = []
    records_from_file = []

    erp_fields_info = structure_definition.get("erp_fields_info")
    column_mapping = structure_definition.get("column_mapping")
    fields_prompt_desc = structure_definition.get("fields_prompt_desc")
    csv_headers = structure_definition.get("csv_headers")

    if not erp_fields_info:
        return {"error": "Missing erp_fields_info in structure_definition for Step 2."}

    if file_ext == ".csv":
        if not column_mapping or not csv_headers:
            return {"error": "Missing column_mapping or csv_headers for CSV processing in Step 2."}
        csv_input_source_for_data = None
        try:
            if file_relative_url:
                print(f"Step 2: Reading CSV data from URL: {file_relative_url}")
                # Re-fetch content for Step 2, as StringIO might have been consumed or closed in Step 1
                file_content_response = erpnext_get_file_content_from_url.invoke({"file_url": file_relative_url})
                if file_content_response.get("error"):
                    raise ValueError(f"Step 2: Failed to fetch CSV from URL '{file_relative_url}': {file_content_response['error']}")
                file_content_b64 = file_content_response.get("file_content_b64")
                if not file_content_b64:
                    raise ValueError(f"Step 2: No CSV content (file_content_b64) from URL '{file_relative_url}'")

                decoded_content_bytes = base64.b64decode(file_content_b64)
                try: decoded_content_str = decoded_content_bytes.decode('utf-8')
                except UnicodeDecodeError: decoded_content_str = decoded_content_bytes.decode('latin-1')
                csv_input_source_for_data = io.StringIO(decoded_content_str)
            elif actual_file_path_to_process and os.path.exists(actual_file_path_to_process):
                print(f"Step 2: Reading CSV data from local path: {actual_file_path_to_process}")
                # 'open' will be handled by 'with' block below
            else:
                raise ValueError("Step 2: CSV file source (URL or valid local path) is required.")

            if csv_input_source_for_data: # Reading from StringIO (URL)
                reader_step2 = csv.reader(csv_input_source_for_data)
                next(reader_step2) # Skip header
            elif actual_file_path_to_process: # Reading from local file
                # This requires opening the file again for step 2 if it's local
                # To avoid this, we'd need to pass the file object or content from step 1
                # For now, re-opening is simpler given the current structure.
                csv_file_local_step2 = open(actual_file_path_to_process, 'r', newline='', encoding='utf-8')
                reader_step2 = csv.reader(csv_file_local_step2)
                next(reader_step2) # Skip header
            else: # Should not be reached
                raise ValueError("Step 2: CSV reader could not be initialized.")

            for i, row_list in enumerate(reader_step2):
                if i >= MAX_RECORDS_TO_PROCESS:
                    print(f"Reached MAX_RECORDS_TO_PROCESS ({MAX_RECORDS_TO_PROCESS}). Stopping CSV record extraction.")
                    break
                if len(row_list) != len(csv_headers):
                    errors.append({"error_code": "CSV_ROW_LENGTH_MISMATCH_STEP2", "message": f"Row length {len(row_list)} != header length {len(csv_headers)}. Row: {row_list}"})
                    continue

                record_data = {}
                for idx, csv_header_val in enumerate(csv_headers):
                    erpnext_field = column_mapping.get(csv_header_val)
                    if erpnext_field and idx < len(row_list):
                        record_data[erpnext_field] = row_list[idx]
                if record_data:
                    records_from_file.append(record_data)

            # Close resources if opened
            if csv_input_source_for_data: csv_input_source_for_data.close()
            if 'csv_file_local_step2' in locals() and csv_file_local_step2 and not csv_file_local_step2.closed:
                csv_file_local_step2.close()

        except Exception as e_csv_read:
             errors.append({"error_code": "CSV_READ_PROCESSING_ERROR_STEP2", "message": f"Error reading or processing CSV: {str(e_csv_read)}"})

    elif file_ext in [".pdf", ".docx"]:
        if not fields_prompt_desc:
             return {"error": "Missing fields_prompt_desc for CV processing in Step 2."}
        if not llm_for_cv_extraction:
            errors.append({"error_code": "LLM_FOR_CV_NOT_READY_STEP2", "message": "LLM for CV extraction is not initialized."})
        else:
            raw_text = ""
            # Assuming read_pdf_tool and read_docx_tool are imported
            if file_ext == ".pdf":
                pdf_content_res = await asyncio.to_thread(
                    read_pdf_tool.invoke,
                    {"file_path": actual_file_path_to_process, "file_relative_url": file_relative_url}
                )
                if pdf_content_res.get("error"): errors.append({"error_code": "PDF_READ_FAILED_STEP2", "message": pdf_content_res['error']})
                else: raw_text = pdf_content_res.get("markdown_text", "")
            elif file_ext == ".docx":
                docx_content_res = await asyncio.to_thread(
                    read_docx_tool.invoke,
                    {"file_path": actual_file_path_to_process, "file_relative_url": file_relative_url}
                )
                if docx_content_res.get("error"): errors.append({"error_code": "DOCX_READ_FAILED_STEP2", "message": docx_content_res['error']})
                else: raw_text = docx_content_res.get("markdown_text", "")

            if raw_text and not errors:
                effective_user_instructions = user_instructions_for_cv if user_instructions_for_cv else "No specific user instructions provided."
                prompt_obj = ChatPromptTemplate.from_template(CV_EXTRACTION_PROMPT_TEMPLATE_FOR_TOOL)
                # Ensure fields_prompt_desc is correctly passed from structure_definition
                formatted_msgs = prompt_obj.format_messages(
                    doctype_name=doctype_name,
                    fields_description=fields_prompt_desc,
                    cv_text=raw_text[:16000],
                    user_instructions=effective_user_instructions
                )
                try:
                    llm_resp = await llm_for_cv_extraction.ainvoke(formatted_msgs)
                    json_str_output = llm_resp.content if hasattr(llm_resp, 'content') else str(llm_resp)

                    match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", json_str_output, re.DOTALL | re.IGNORECASE)
                    if match: json_to_parse = match.group(1)
                    else:
                        cleaned_out = json_str_output.strip()
                        if cleaned_out.startswith('{') and cleaned_out.endswith('}'): json_to_parse = cleaned_out
                        else: raise json.JSONDecodeError("Not a JSON object or markdown JSON block.", cleaned_out, 0)

                    extracted_data_dict = json.loads(json_to_parse)
                    records_from_file.append(extracted_data_dict)
                except json.JSONDecodeError as e_json_llm:
                    errors.append({"error_code": "LLM_JSON_DECODE_ERROR_STEP2", "message": f"LLM JSON parse error: {str(e_json_llm)}. Output: {json_str_output[:300]}"})
                except Exception as e_llm_gen:
                    errors.append({"error_code": "LLM_EXTRACTION_GENERAL_ERROR_STEP2", "message": f"LLM extraction failed: {str(e_llm_gen)}"})
    else:
        errors.append({"error_code": "UNSUPPORTED_FILE_EXTENSION_STEP2", "message": f"Unsupported file type: {file_ext}"})

    if not records_from_file and not errors:
         errors.append({"error_code": "NO_DATA_RECORDS_FROM_FILE_STEP2", "message": "No data records were extracted or found in the file."})

    if errors:
        return {"error": "Errors in Step 2: Extract and Store Data", "details": errors}

    # Save records_from_file to a temporary JSON file
    intermediate_data_file_path = None
    try:
        # Use the provided temp_dir_for_output or create one if it doesn't exist
        if not os.path.exists(temp_dir_for_output):
            os.makedirs(temp_dir_for_output, exist_ok=True)

        temp_json_fd, intermediate_data_file_path = tempfile.mkstemp(suffix=".json", prefix=f"{doctype_name}_extracted_data_", dir=temp_dir_for_output)
        with os.fdopen(temp_json_fd, 'w', encoding='utf-8') as f_json:
            json.dump(records_from_file, f_json, indent=2)
        print(f"Step 2: Extracted data stored temporarily at {intermediate_data_file_path}")
    except Exception as e_temp_json:
        return {"error": f"Failed to write intermediate data to JSON file: {str(e_temp_json)}"}

    return {
        "status": "success",
        "extracted_data_file_path": intermediate_data_file_path,
        "record_count": len(records_from_file)
    }

async def _step3_synchronize_with_erpnext(
    extracted_data_file_path: str,
    doctype_name: str,
    operation_type: str,
    unique_identifier_field_erpnext: Optional[str],
    unique_identifier_field_file: Optional[str], # This is an ERPNext fieldname after mapping
    erp_fields_info: Dict[str, Any] # From step 1
) -> Dict[str, Any]:
    """
    Step 3: Reads records from the temporary JSON file and syncs them with ERPNext.
    Returns a standard summary dictionary.
    """
    processed_records_summary = []
    errors_summary = []

    if not os.path.exists(extracted_data_file_path):
        return {"status": "failed", "error_count": 1, "errors": [{"error_code": "EXTRACTED_DATA_FILE_NOT_FOUND_STEP3", "message": f"Extracted data file not found: {extracted_data_file_path}"}]}

    records_to_process = []
    try:
        with open(extracted_data_file_path, 'r', encoding='utf-8') as f_json_read:
            records_to_process = json.load(f_json_read)
    except Exception as e_read_json:
        return {"status": "failed", "error_count": 1, "errors": [{"error_code": "READ_EXTRACTED_DATA_FAILED_STEP3", "message": f"Failed to read extracted data file: {str(e_read_json)}"}]}

    if not erp_fields_info:
         return {"status": "failed", "error_count": 1, "errors": [{"error_code": "ERP_FIELDS_INFO_MISSING_STEP3", "message": "ERPNext fields information is missing for synchronization."}]}


    for i, record_data in enumerate(records_to_process):
        log_id = f"Record {i+1}"
        # unique_identifier_field_file now refers to the key in record_data (which is an ERPNext fieldname)
        if unique_identifier_field_file and unique_identifier_field_file in record_data:
            log_id = f"{unique_identifier_field_file}='{record_data[unique_identifier_field_file]}'"

        data_for_erp = {k: v for k, v in record_data.items() if k in erp_fields_info}
        if not data_for_erp:
            errors_summary.append({"record_identifier": log_id, "error_code": "NO_MAPPABLE_FIELDS_STEP3", "message": "No data fields matched ERPNext DocType fields."})
            continue

        existing_erp_doc_name = None
        existence_check_err_msg = None

        if operation_type in ["update", "create_or_update"]:
            # unique_identifier_field_file is the key in record_data to get the value
            # unique_identifier_field_erpnext is the ERPNext field to filter by
            if not unique_identifier_field_erpnext:
                errors_summary.append({"record_identifier": log_id, "error_code": "MISSING_ERPNext_UNIQUE_ID_FIELD_CONFIG_STEP3", "message": "ERPNext unique identifier field (unique_identifier_field_erpnext) is not configured for update/create_or_update operation."})
                continue
            # unique_identifier_field_file here is the *mapped ERPNext field name* that should contain the ID value from the file.
            if unique_identifier_field_file not in record_data:
                errors_summary.append({
                    "record_identifier": log_id,
                    "error_code": "MISSING_FILE_UNIQUE_ID_VALUE_IN_RECORD_STEP3",
                    "message": f"The unique identifier field '{unique_identifier_field_file}' (mapped from file) is missing in the current record's data. Cannot perform update/create_or_update.",
                    "expected_erpnext_id_field_in_record": unique_identifier_field_file
                })
                continue

            id_val = record_data.get(unique_identifier_field_file)
            if id_val is None or str(id_val).strip() == "":
                errors_summary.append({
                    "record_identifier": log_id,
                    "error_code": "EMPTY_FILE_UNIQUE_ID_VALUE_IN_RECORD_STEP3",
                    "message": f"The value for the unique identifier field '{unique_identifier_field_file}' (mapped from file) is empty or missing in the current record. Cannot perform update/create_or_update.",
                    "expected_erpnext_id_field_in_record": unique_identifier_field_file,
                    "found_value": id_val
                })
                continue
            try:
                if unique_identifier_field_erpnext == "name": # The value in record_data is the name
                    get_doc_res = await asyncio.to_thread(erpnext_get_document.invoke, {"doctype_name": doctype_name, "document_name": str(id_val)})
                    if get_doc_res and not get_doc_res.get("error"): existing_erp_doc_name = str(id_val)
                    elif get_doc_res.get("status_code") == 404: pass
                    elif get_doc_res.get("error"): existence_check_err_msg = f"API error (get_document): {get_doc_res['error']}"
                else: # The value in record_data needs to be looked up against unique_identifier_field_erpnext
                    list_doc_res = await asyncio.to_thread(erpnext_list_documents.invoke, {"doctype_name": doctype_name, "filters": [[unique_identifier_field_erpnext, "=", id_val]], "fields": ["name"], "limit_page_length": 1})
                    if isinstance(list_doc_res, list) and list_doc_res: existing_erp_doc_name = list_doc_res[0].get("name")
                    elif isinstance(list_doc_res, dict) and list_doc_res.get("error"): existence_check_err_msg = f"API error (list_documents): {list_doc_res['error']}"
            except Exception as e_exist:
                existence_check_err_msg = f"Exception during existence check: {str(e_exist)}"

            if existence_check_err_msg:
                errors_summary.append({"record_identifier": log_id, "error_code": "ERP_EXISTENCE_CHECK_FAILED_STEP3", "message": existence_check_err_msg})
                continue

        current_op_type = ""
        erp_api_result = None
        try:
            if existing_erp_doc_name and operation_type in ["update", "create_or_update"]:
                current_op_type = "update"
                erp_api_result = await asyncio.to_thread(erpnext_update_document.invoke, {"doctype_name": doctype_name, "document_name": existing_erp_doc_name, "data": data_for_erp})
            elif not existing_erp_doc_name and operation_type in ["create", "create_or_update"]:
                current_op_type = "create"
                erp_api_result = await asyncio.to_thread(erpnext_create_document.invoke, {"doctype_name": doctype_name, "data": data_for_erp})
            elif existing_erp_doc_name and operation_type == "create":
                errors_summary.append({"record_identifier": log_id, "error_code": "CREATE_WHEN_EXISTS_STEP3", "doc_name": existing_erp_doc_name, "message": "Document exists; 'create' operation skipped."})
                continue
            elif not existing_erp_doc_name and operation_type == "update":
                errors_summary.append({"record_identifier": log_id, "error_code": "UPDATE_WHEN_NOT_EXISTS_STEP3", "message": "Document does not exist; 'update' operation skipped."})
                continue

            # Check for various error indicators from the (now richer) erp_api_result
            is_error = False
            error_detail_message = "Unknown API error"
            if erp_api_result:
                if erp_api_result.get("exception"): # Frappe/ERPNext specific exception
                    is_error = True
                    error_detail_message = f"Exception: {erp_api_result.get('exception')}"
                    if erp_api_result.get('_server_messages'):
                        try:
                            server_msgs = json.loads(erp_api_result['_server_messages'])
                            if isinstance(server_msgs, list) and server_msgs:
                                error_detail_message += f" - Server Messages: {'; '.join([msg.get('message', str(msg)) for msg in server_msgs])}"
                        except: pass # Ignore if _server_messages parsing fails
                elif erp_api_result.get("error_message"): # Our standardized non-JSON HTTP error or other constructed errors
                    is_error = True
                    error_detail_message = erp_api_result["error_message"]
                elif erp_api_result.get("error"): # Fallback for other simple error structures
                    is_error = True
                    error_detail_message = str(erp_api_result["error"])
                # Consider status_code as well if present and indicates an error (e.g. >= 400)
                # For now, the presence of specific error keys is the primary check.

            if is_error:
                errors_summary.append({
                    "record_identifier": log_id,
                    "operation": current_op_type,
                    "error_code": "ERP_API_OPERATION_ERROR_STEP3",
                    "message": error_detail_message,
                    "raw_erp_response": {k:v for k,v in erp_api_result.items() if k not in ['data', 'docs']} # Log more details, excluding bulky data
                })
            elif erp_api_result: # If not an error and result exists, it's a success
                processed_records_summary.append({
                    "record_identifier": log_id, "operation": current_op_type,
                    "doc_name": erp_api_result.get("name", existing_erp_doc_name), "status": "success",
                    "erpnext_response_summary": {k:v for k,v in erp_api_result.items() if k != 'data' or not isinstance(v, dict)}
                })
        except Exception as e_erp_final_op:
            errors_summary.append({"record_identifier": log_id, "operation": current_op_type, "error_code": "ERP_API_EXCEPTION_STEP3", "message": str(e_erp_final_op)})

    final_status = "completed_with_errors" if errors_summary and processed_records_summary else ("failed" if errors_summary and not processed_records_summary else ("success" if processed_records_summary else "no_records_to_process"))
    return {"status": final_status, "processed_count": len(processed_records_summary), "error_count": len(errors_summary), "processed_records_summary": processed_records_summary, "errors": errors_summary}


@tool(args_schema=SimplifiedProcessHRFileToolInput)
async def process_hr_file_for_erpnext(
    doctype_name: str,
    operation_type: str,
    file_path: str, # Acts as identifier, and path if no URL
    file_relative_url: Optional[str] = None, # Added
    user_instructions: Optional[str] = None,
    previous_run_context: Optional[str] = None
) -> Dict[str, Any]:
    """
    A comprehensive tool designed to process HR-related files (CSV, PDF, DOCX) and synchronize the extracted or mapped data with ERPNext.
    This tool orchestrates a multi-step process:
    1. Defines the data structure and mapping (for CSV) or identifies relevant fields (for PDF/DOCX).
    2. Extracts data from the file based on the defined structure/fields.
    3. Synchronizes the extracted data with the specified ERPNext DocType (create, update, or create_or_update).

    It can resume from a previous state or learn from past errors by accepting `previous_run_context`.

    Input:
        doctype_name (string): The target ERPNext DocType where the data should be synchronized (e.g., 'Employee', 'Job Applicant'). This parameter is required.
        operation_type (string): Specifies how the data should be synchronized with ERPNext. Must be one of:
            - 'create': Create new documents for each record in the file.
            - 'update': Update existing documents based on a unique identifier.
            - 'create_or_update': Attempt to update if a document with the unique identifier exists, otherwise create a new one.
            This parameter is required.
        file_path (string): The local file system path to the file. This is used as a file identifier and is read if `file_relative_url` is not provided. This parameter is required.
        file_relative_url (Optional[str]): The relative URL path to the file within the ERPNext file storage (e.g., "/files/employee_list.csv"). If provided, the tool will attempt to fetch the file content from this URL instead of reading from `file_path`. This parameter is optional.
        user_instructions (Optional[str]): Natural language instructions from the user to guide the processing, especially for field mapping in CSVs or specific data extraction needs from PDFs/DOCXs. This parameter is optional.
        previous_run_context (Optional[str]): A JSON string containing information about a previous execution attempt of this tool. This can include results, errors, or intermediate data paths (like the path to an extracted data file) to allow the tool to resume or learn. This parameter is optional.

    Output:
        A dictionary summarizing the outcome, including:
        - "status" (string): "success", "failed", "completed_with_errors", or "no_records_to_process".
        - "processed_count" (int, optional): The number of records successfully processed in ERPNext.
        - "error_count" (int, optional): The number of records that resulted in errors during processing.
        - "processed_records_summary" (list, optional): A list of dictionaries summarizing the result for each successfully processed record.
        - "errors" (list, optional): A list of dictionaries detailing errors encountered during processing.
        - "step1_error" (dict, optional): Details if an error occurred specifically during the structure definition step.
        - "step2_error" (dict, optional): Details if Step 2 failed.
        - "step1_prerequisite_error" (dict, optional): Details if Step 1 failed when run as a prerequisite for a later step.
        - "temp_directory_used_for_output" (string, optional): The path to the temporary directory used for intermediate files (like extracted data JSON). This is returned if the tool stops after Step 2.
    """

    errors_summary_main = []
    actual_file_path_to_process = file_path # Simplified: direct file_path input

    main_temp_dir = tempfile.mkdtemp(prefix="hr_tool_main_")

    # --- Initialize variables from previous_run_context ---
    derived_step = -1 # Default to all steps
    derived_structure_definition_json: Optional[str] = None
    derived_extracted_data_file_path: Optional[str] = None
    derived_user_mapping_instructions: Optional[str] = None
    # For unique ID fields, these will be determined by LLM in step 1 if not in context
    # The original unique_identifier_field_erpnext & unique_identifier_field_file are no longer direct inputs.

    if previous_run_context:
        try:
            context_data = json.loads(previous_run_context)
            if isinstance(context_data, dict):
                # Check for Step 1 output (structure definition)
                # This could be nested under a "result" key if it's a full step 1 output
                step1_res = context_data.get("result") if context_data.get("step") == 1 else context_data
                if isinstance(step1_res, dict) and "erp_fields_info" in step1_res: # Key indicator of step 1 output
                    derived_structure_definition_json = json.dumps(step1_res)
                    derived_step = 2 # Resume from step 2
                    print("Parsed structure_definition from previous_run_context.")

                # Check for Step 2 output (extracted data path)
                # This could be nested under a "result" key if it's a full step 2 output
                step2_res = context_data.get("result") if context_data.get("step") == 2 else context_data
                if isinstance(step2_res, dict) and "extracted_data_file_path" in step2_res:
                    path_val = step2_res["extracted_data_file_path"]
                    if path_val and os.path.exists(path_val): # Ensure file still exists
                         derived_extracted_data_file_path = path_val
                         # If we have step 2 output, we likely also have step 1 output within it or passed separately
                         if not derived_structure_definition_json and isinstance(step2_res.get("step1_output_if_included"), dict):
                             derived_structure_definition_json = json.dumps(step2_res["step1_output_if_included"])
                         derived_step = 3 # Resume from step 3
                         print(f"Parsed extracted_data_file_path '{derived_extracted_data_file_path}' from previous_run_context.")
                    else:
                        print(f"Warning: extracted_data_file_path '{path_val}' from context not found. Will run from earlier step.")
                        derived_extracted_data_file_path = None # Reset if not found

                # Check for learning/feedback for mapping
                if "error_details" in context_data and "suggested_fix_for_mapping" in context_data:
                    derived_user_mapping_instructions = f"Previous attempt had errors: {context_data['error_details']}. Suggestion: {context_data['suggested_fix_for_mapping']}"
                    print("Parsed mapping instructions from previous_run_context errors.")
                elif "user_mapping_feedback" in context_data: # More generic feedback
                    derived_user_mapping_instructions = str(context_data["user_mapping_feedback"])
                    print("Parsed user_mapping_feedback from previous_run_context.")

                # If user_instructions are provided directly and no specific instructions from context, use them.
                if user_instructions and not derived_user_mapping_instructions:
                    derived_user_mapping_instructions = user_instructions
                    print(f"Using direct user_instructions: {user_instructions}")
                elif user_instructions and derived_user_mapping_instructions:
                    # Potentially combine or prioritize. For now, context instructions take precedence if they exist.
                    print(f"Note: Both previous_run_context instructions and direct user_instructions provided. Context instructions will be used: {derived_user_mapping_instructions}")


        except json.JSONDecodeError:
            errors_summary_main.append({"error_code": "INVALID_PREVIOUS_RUN_CONTEXT_JSON", "message": "previous_run_context was not valid JSON."})
            # Proceed with default step (-1) if context is invalid

    # --- File validation ---
    # file_path is always required (as per Pydantic model) to determine file_ext at least.
    # If file_relative_url is given, file_path doesn't need to exist locally for content reading.
    if not actual_file_path_to_process: # This is the 'file_path' input
        errors_summary_main.append({"error_code": "NO_FILE_IDENTIFIER_PROVIDED", "message": "file_path (as an identifier) is a required input."})
    elif not file_relative_url and not os.path.exists(actual_file_path_to_process):
        # Only check existence if URL is not provided
        errors_summary_main.append({"error_code": "LOCAL_FILE_NOT_FOUND", "message": f"Local file not found at path: {actual_file_path_to_process} (and no file_relative_url provided)."})

    if errors_summary_main: # If basic input validation fails
        try: os.rmdir(main_temp_dir)
        except OSError: pass
        return {"status": "failed", "errors": errors_summary_main}

    file_ext = os.path.splitext(actual_file_path_to_process)[1].lower()

    current_structure_definition = None
    # Use derived_step from context, or default to -1
    effective_step = derived_step

    # --- Step 1: Define Data Structure ---
    if effective_step == 1 or effective_step == -1:
        if derived_structure_definition_json:
            try:
                current_structure_definition = json.loads(derived_structure_definition_json)
                print("Using structure_definition from previous_run_context for Step 1.")
            except json.JSONDecodeError as e_json:
                # If context JSON is bad, fall through to re-calculate Step 1
                print(f"Warning: Could not parse derived_structure_definition_json from context: {e_json}. Recalculating Step 1.")
                current_structure_definition = None # Ensure it's reset

        if not current_structure_definition: # If not loaded from context or context was bad
            step1_result = await _step1_define_data_structure(
                doctype_name=doctype_name,
                actual_file_path_to_process=actual_file_path_to_process, # Pass the original file_path
                file_relative_url=file_relative_url, # Pass the URL
                file_ext=file_ext,
                user_field_preferences=None, # Simplified: not a direct input
                user_mapping_instructions=derived_user_mapping_instructions, # From context
                llm_for_cv_extraction=llm_for_cv_extraction,
                operation_type=operation_type,
                unique_fields_user_provided=False # Simplified: unique fields are not direct inputs
            )
            if step1_result.get("error"):
                if os.path.exists(main_temp_dir) and not os.listdir(main_temp_dir): # Check if empty before removing
                    try: os.rmdir(main_temp_dir)
                    except OSError: pass
                return {"status": "failed", "step1_error": step1_result}
            current_structure_definition = step1_result

        if effective_step == 1: # If only step 1 was requested (implicitly by context or if it was the only derivable step)
            if os.path.exists(main_temp_dir) and not os.listdir(main_temp_dir):
                try: os.rmdir(main_temp_dir)
                except OSError: pass
            if isinstance(current_structure_definition, dict) and current_structure_definition.get("status") == "success":
                 return {"status": "success", "step": 1, "result": current_structure_definition}
            else:
                 return {"status": "failed", "step": 1, "error_details": current_structure_definition}

    # --- Step 2: Extract and Store Data ---
    # Use derived_extracted_data_file_path from context if available for step 2
    intermediate_extracted_data_file_path = derived_extracted_data_file_path

    if effective_step == 2 or effective_step == -1:
        if not current_structure_definition: # Should have been populated by Step 1 or context
            if derived_structure_definition_json: # Try loading again if it wasn't set for step 1 run
                 try: current_structure_definition = json.loads(derived_structure_definition_json)
                 except Exception: pass # Fall through if error
            if not current_structure_definition: # If still not available
                # This implies step 1 was skipped due to context, but its output is needed.
                # Or step 1 failed to be loaded from context. Re-run step 1.
                print("Re-running Step 1 as prerequisite for Step 2 because structure definition is missing.")
                step1_prereq_result = await _step1_define_data_structure(
                    doctype_name=doctype_name,
                    actual_file_path_to_process=actual_file_path_to_process,
                    file_relative_url=file_relative_url,
                    file_ext=file_ext,
                    user_field_preferences=None,
                    user_mapping_instructions=derived_user_mapping_instructions,
                    llm_for_cv_extraction=llm_for_cv_extraction,
                    operation_type=operation_type,
                    unique_fields_user_provided=False
                )
                if step1_prereq_result.get("error"):
                    if os.path.exists(main_temp_dir) and not os.listdir(main_temp_dir):
                        try: os.rmdir(main_temp_dir)
                        except OSError: pass
                    return {"status": "failed", "step": 2, "step1_prerequisite_error": step1_prereq_result}
                current_structure_definition = step1_prereq_result

        if not intermediate_extracted_data_file_path: # If not loaded from context for step 2
            step2_result = await _step2_extract_and_store_data(
                actual_file_path_to_process=actual_file_path_to_process, # Pass original file_path
                file_relative_url=file_relative_url, # Pass the URL
                file_ext=file_ext,
                structure_definition=current_structure_definition,
                llm_for_cv_extraction=llm_for_cv_extraction,
                doctype_name=doctype_name,
                temp_dir_for_output=main_temp_dir,
                user_instructions_for_cv=derived_user_mapping_instructions # Pass consolidated instructions
            )
            if step2_result.get("error"):
                failed_path = step2_result.get("extracted_data_file_path")
                if failed_path and os.path.exists(failed_path): os.remove(failed_path)
                if os.path.exists(main_temp_dir) and not os.listdir(main_temp_dir):
                    try: os.rmdir(main_temp_dir)
                    except OSError: pass
                return {"status": "failed", "step": 2, "error_details": step2_result}
            intermediate_extracted_data_file_path = step2_result.get("extracted_data_file_path")
        else: # intermediate_extracted_data_file_path was provided by context
            print(f"Skipping Step 2 data extraction, using provided path: {intermediate_extracted_data_file_path}")


        if effective_step == 2:
            return_payload_step2 = {"status": "success", "step": 2, "result": {
                "extracted_data_file_path": intermediate_extracted_data_file_path,
                # record_count might not be available if we skipped actual step 2 execution
                "record_count": "N/A if loaded from context"
            }}
            if intermediate_extracted_data_file_path: # Add temp_directory if a file path exists
                 return_payload_step2["temp_directory_used_for_output"] = os.path.dirname(intermediate_extracted_data_file_path) # main_temp_dir
            return return_payload_step2

    # --- Step 3: Synchronize with ERPNext ---
    final_sync_result = None
    if effective_step == 3 or effective_step == -1:
        if not intermediate_extracted_data_file_path:
            return {"status": "failed", "error": "Extracted data file path not available for Step 3. Run Step 2 first or provide context."}

        if not current_structure_definition: # Should have been populated by Step 1 or context
            if derived_structure_definition_json:
                 try: current_structure_definition = json.loads(derived_structure_definition_json)
                 except Exception: pass
            if not current_structure_definition:
                print("Re-running Step 1 as prerequisite for Step 3 because structure definition is missing.")
                step1_prereq_result = await _step1_define_data_structure(
                    doctype_name=doctype_name,
                    actual_file_path_to_process=actual_file_path_to_process,
                    file_relative_url=file_relative_url,
                    file_ext=file_ext,
                    user_field_preferences=None,
                    user_mapping_instructions=derived_user_mapping_instructions,
                    llm_for_cv_extraction=llm_for_cv_extraction,
                    operation_type=operation_type,
                    unique_fields_user_provided=False
                )
                if step1_prereq_result.get("error"):
                    return {"status": "failed", "step1_prerequisite_error_for_step3": step1_prereq_result}
                current_structure_definition = step1_prereq_result

        if not current_structure_definition or not current_structure_definition.get("erp_fields_info"):
            return {"status": "failed", "error": "ERP fields information missing in structure definition for Step 3."}

        # Resolve unique identifiers for Step 3 using suggestions from Step 1 output
        # These are no longer direct inputs to the main tool
        resolved_unique_identifier_field_erpnext = current_structure_definition.get("suggested_unique_identifier_field_erpnext")

        resolved_unique_identifier_field_file_mapped = None
        suggested_file_id_field = current_structure_definition.get("suggested_unique_identifier_field_file")

        if suggested_file_id_field:
            if file_ext == ".csv" and current_structure_definition.get("column_mapping") and suggested_file_id_field in current_structure_definition["column_mapping"]:
                resolved_unique_identifier_field_file_mapped = current_structure_definition["column_mapping"][suggested_file_id_field]
            elif file_ext != ".csv": # For PDF/DOCX, the suggestion is likely already an ERPNext field name
                 resolved_unique_identifier_field_file_mapped = suggested_file_id_field

        if operation_type in ["update", "create_or_update"] and (not resolved_unique_identifier_field_erpnext or not resolved_unique_identifier_field_file_mapped) :
             errors_summary_main.append({
                 "error_code": "UNIQUE_ID_INFERENCE_FAILED_FOR_STEP3",
                 "message": f"LLM failed to infer unique identifiers needed for '{operation_type}' operation. " \
                            f"ERPNext ID field suggested: '{resolved_unique_identifier_field_erpnext}', " \
                            f"File ID field (mapped) suggested: '{resolved_unique_identifier_field_file_mapped}'. Both are required."
             })
             # Do not return yet, let cleanup happen, then it will be part of final_sync_result or errors

        final_sync_result = await _step3_synchronize_with_erpnext(
            extracted_data_file_path=intermediate_extracted_data_file_path,
            doctype_name=doctype_name,
            operation_type=operation_type,
            unique_identifier_field_erpnext=resolved_unique_identifier_field_erpnext,
            unique_identifier_field_file=resolved_unique_identifier_field_file_mapped,
            erp_fields_info=current_structure_definition["erp_fields_info"]
        )

    # --- Cleanup ---
    if intermediate_extracted_data_file_path and os.path.exists(intermediate_extracted_data_file_path) and effective_step != 2 :
        # Don't delete if step 2 was the final step and path was returned for user
        try:
            os.remove(intermediate_extracted_data_file_path)
            print(f"Cleaned up intermediate data file: {intermediate_extracted_data_file_path}")
        except Exception as e_clean_inter:
            print(f"Error cleaning intermediate data file: {e_clean_inter}")

    try:
        if os.path.exists(main_temp_dir) and not os.listdir(main_temp_dir):
            os.rmdir(main_temp_dir)
            print(f"Cleaned up main temp directory: {main_temp_dir}")
    except Exception as e_clean_dir:
        print(f"Error cleaning main temp directory (or it's not empty): {e_clean_dir}")

    if errors_summary_main and final_sync_result: # Add init errors to sync result if it exists
        if "initialization_errors" not in final_sync_result: final_sync_result["initialization_errors"] = []
        final_sync_result["initialization_errors"].extend(errors_summary_main)
    elif errors_summary_main and not final_sync_result: # If errors happened before sync result was formed
        return {"status": "failed", "errors": errors_summary_main}


    if effective_step == 3:
        return final_sync_result if final_sync_result else {"status": "failed", "error": "Step 3 implied by context but no sync result."}
    if effective_step == -1:
        return final_sync_result if final_sync_result else {"status": "failed", "error": "Full pipeline run but no sync result."}

    # Fallback if effective_step was 1 or 2 but not handled above (should be)
    # Or if errors_summary_main was populated and final_sync_result is None
    if errors_summary_main:
        return {"status": "failed", "errors": errors_summary_main}

    return {"status": "failed", "error": f"Unhandled execution path for effective_step '{effective_step}'."}

# Note: read_pdf_tool, read_docx_tool, read_csv_tool are assumed to be imported or available.
# If they remain in file_processing_tools.py, they need to be imported here.
# Added imports for read_pdf_tool, read_docx_tool, read_csv_tool at the top.