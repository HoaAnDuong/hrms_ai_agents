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

# Global configuration for record processing
MAX_RECORDS_TO_PROCESS = 200

# Global configuration for file reading
MAX_LINES_TO_READ = 200

# Import ERPNext tools
from tools.erpnext_tools import (
    erpnext_get_document,
    erpnext_list_documents,
    erpnext_create_document,
    erpnext_update_document,
    erpnext_get_doctype_structure,
    erpnext_get_file_content_from_url # Added for fetching file from URL
)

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


@tool
def read_pdf_tool(file_path: Optional[str] = None, file_relative_url: Optional[str] = None) -> dict:
    """
    Extracts text from a PDF file (local path or ERPNext URL) and converts it to Markdown.
    Input:
        file_relative_url (string, optional): Relative URL in ERPNext.
    Output: Markdown text or error.
    """
    if fitz is None:
        return {"error": "PyMuPDF (fitz) library is not installed. Please install it with 'pip install PyMuPDF'."}
    if md is None:
        return {"error": "markdownify library is not installed. Please install it with 'pip install markdownify'."}

    # Ensure exactly one source is provided
    if not file_path and not file_relative_url:
        return {"error": "Either file_path or file_relative_url must be provided."}
    if file_path and file_relative_url:
        return {"error": "Only one of file_path or file_relative_url can be provided."}

    actual_file_to_process = None
    temp_file_path_for_cleanup = None

    try:
        if file_relative_url:
            print(f"Attempting to fetch PDF from URL: {file_relative_url}")
            file_content_response = erpnext_get_file_content_from_url.invoke({"file_relative_url": file_relative_url})
            if file_content_response.get("error"):
                return {"error": f"Failed to fetch file from URL '{file_relative_url}': {file_content_response['error']}"}
            
            file_content_b64 = file_content_response.get("content_base64")
            if not file_content_b64:
                # Include the full response for better debugging if content_base64 is missing
                return {"error": f"No file content (content_base64) returned from URL '{file_relative_url}'. Full response: {file_content_response}"}

            decoded_content = base64.b64decode(file_content_b64)
            
            # Create a temporary file to store the decoded content
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                tmp_file.write(decoded_content)
                actual_file_to_process = tmp_file.name
                temp_file_path_for_cleanup = tmp_file.name
            print(f"PDF content from URL saved to temporary file: {actual_file_to_process}")
        else:
            if not os.path.exists(file_path):
                return {"error": f"File not found: {file_path}"}
            actual_file_to_process = file_path
            print(f"Processing local PDF file: {actual_file_to_process}")

        if not actual_file_to_process:
             return {"error": "No file source (URL or path) to process."}

        doc = fitz.open(actual_file_to_process)
        html_content = ""
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            html_content += page.get_text("html")
        doc.close()

        if not html_content:
            return {"markdown_text": "", "message": "No text content extracted from PDF to convert to Markdown."}

        markdown_text = md(html_content, heading_style="ATX", strip=['img'])
        
        # Further truncate markdown text if it exceeds the line limit after conversion
        markdown_lines = markdown_text.splitlines()
        if len(markdown_lines) > MAX_LINES_TO_READ:
             markdown_text = "\n".join(markdown_lines[:MAX_LINES_TO_READ]) + "\n... (truncated due to line limit)"
             print(f"Truncated PDF markdown text to {MAX_LINES_TO_READ} lines.")

        return {"markdown_text": markdown_text}
    except Exception as e:
        error_source = file_relative_url if file_relative_url else file_path
        return {"error": f"Error reading PDF from '{error_source}' with PyMuPDF: {str(e)}"}
    finally:
        if temp_file_path_for_cleanup and os.path.exists(temp_file_path_for_cleanup):
            try:
                os.remove(temp_file_path_for_cleanup)
                print(f"Cleaned up temporary PDF file: {temp_file_path_for_cleanup}")
            except Exception as e_clean:
                print(f"Error cleaning up temporary PDF file '{temp_file_path_for_cleanup}': {str(e_clean)}")

@tool
def read_docx_tool(file_path: Optional[str] = None, file_relative_url: Optional[str] = None) -> dict:
    """
    Extracts text from a DOCX file (local path or ERPNext URL) and converts it to Markdown.
    Input:
        file_relative_url (string, optional): Relative URL in ERPNext.
    Output: Markdown text or error.
    """
    if mammoth is None:
        return {"error": "mammoth library is not installed. Please install it with 'pip install mammoth'."}
    if md is None:
        return {"error": "markdownify library is not installed. Please install it with 'pip install markdownify'."}

    # Ensure exactly one source is provided
    if not file_path and not file_relative_url:
        return {"error": "Either file_path or file_relative_url must be provided."}
    if file_path and file_relative_url:
        return {"error": "Only one of file_path or file_relative_url can be provided."}

    actual_file_to_process = None
    temp_file_path_for_cleanup = None
    file_content_stream = None

    try:
        if file_relative_url:
            print(f"Attempting to fetch DOCX from URL: {file_relative_url}")
            file_content_response = erpnext_get_file_content_from_url.invoke({"file_relative_url": file_relative_url})
            if file_content_response.get("error"):
                return {"error": f"Failed to fetch file from URL '{file_relative_url}': {file_content_response['error']}"}
            
            file_content_b64 = file_content_response.get("content_base64")
            if not file_content_b64:
                 # Include the full response for better debugging if content_base64 is missing
                return {"error": f"No file content (content_base64) returned from URL '{file_relative_url}'. Full response: {file_content_response}"}

            decoded_content = base64.b64decode(file_content_b64)
            
            # Create a temporary file to store the decoded content
            with tempfile.NamedTemporaryFile(delete=False, suffix=".docx") as tmp_file:
                tmp_file.write(decoded_content)
                actual_file_to_process = tmp_file.name # Path to the temp file
                temp_file_path_for_cleanup = tmp_file.name
            print(f"DOCX content from URL saved to temporary file: {actual_file_to_process}")
            # mammoth.convert_to_html can take a file path or a file-like object.
            # For simplicity with NamedTemporaryFile, we'll use the path.
            file_content_stream = open(actual_file_to_process, "rb")

        else:
            if not os.path.exists(file_path):
                return {"error": f"File not found: {file_path}"}
            actual_file_to_process = file_path # Path to the local file
            print(f"Processing local DOCX file: {actual_file_to_process}")
            file_content_stream = open(actual_file_to_process, "rb")

        if not file_content_stream:
            return {"error": "No file source (URL or path) to process."}

        result = mammoth.convert_to_html(file_content_stream)
        html_content = result.value
        
        if not html_content:
            return {"markdown_text": "", "message": "No HTML content converted from DOCX by mammoth."}

        markdown_text = md(html_content, heading_style="ATX", bullets="*", strip=['img'])
        
        # Truncate markdown text if it exceeds the line limit after conversion
        markdown_lines = markdown_text.splitlines()
        if len(markdown_lines) > MAX_LINES_TO_READ:
             markdown_text = "\n".join(markdown_lines[:MAX_LINES_TO_READ]) + "\n... (truncated due to line limit)"
             print(f"Truncated DOCX markdown text to {MAX_LINES_TO_READ} lines.")

        return {"markdown_text": markdown_text}
    except Exception as e:
        error_source = file_relative_url if file_relative_url else file_path
        return {"error": f"Error reading DOCX from '{error_source}' with mammoth: {str(e)}"}
    finally:
        if file_content_stream and not file_content_stream.closed:
            file_content_stream.close()
        if temp_file_path_for_cleanup and os.path.exists(temp_file_path_for_cleanup):
            try:
                os.remove(temp_file_path_for_cleanup)
                print(f"Cleaned up temporary DOCX file: {temp_file_path_for_cleanup}")
            except Exception as e_clean:
                print(f"Error cleaning up temporary DOCX file '{temp_file_path_for_cleanup}': {str(e_clean)}")

@tool
def read_csv_tool(file_path: Optional[str] = None, delimiter: str = ',', has_header: bool = True, file_relative_url: Optional[str] = None, return_plain_text: bool = True) -> dict:
    """
    Reads content from a CSV file (local path or ERPNext URL).
    Can return raw text or parsed data (list of dicts/lists).
    Input:
        delimiter (string, optional): CSV delimiter (default ',').
        has_header (bool, optional): True if CSV has header (default True).
        file_relative_url (string, optional): Relative URL in ERPNext.
        return_plain_text (bool, optional): True for raw text, False for parsed data (default True).
    Output: Raw text or parsed data, or error.
    """
    # Ensure exactly one source is provided
    if not file_path and not file_relative_url:
        return {"error": "Either file_path or file_relative_url must be provided."}
    if file_path and file_relative_url:
        return {"error": "Only one of file_path or file_relative_url can be provided."}

    file_content_str = None
    error_message = None

    try:
        if file_relative_url:
            print(f"Attempting to fetch CSV from URL: {file_relative_url}")
            file_content_response = erpnext_get_file_content_from_url.invoke({"file_relative_url": file_relative_url})
            if file_content_response.get("error"):
                error_message = f"Failed to fetch file from URL '{file_relative_url}': {file_content_response['error']}"
                print(error_message)
                return {"error": error_message}

            file_content_b64 = file_content_response.get("content_base64")
            if not file_content_b64:
                 error_message = f"No file content (content_base64) returned from URL '{file_relative_url}'. Full response: {file_content_response}"
                 print(error_message)
                 return {"error": error_message}

            decoded_content_bytes = base64.b64decode(file_content_b64)
            # Attempt to decode as UTF-8, but be flexible for other common encodings if needed.
            try:
                file_content_str = decoded_content_bytes.decode('utf-8')
            except UnicodeDecodeError:
                try:
                    file_content_str = decoded_content_bytes.decode('latin-1') # Common fallback
                    print("Warning: CSV content from URL decoded as latin-1 after UTF-8 failed.")
                except UnicodeDecodeError as ude:
                    error_message = f"Failed to decode CSV content from URL '{file_relative_url}' as UTF-8 or latin-1: {str(ude)}"
                    print(error_message)
                    return {"error": error_message}

            print(f"CSV content from URL '{file_relative_url}' loaded into memory.")

        elif file_path:
            if not os.path.exists(file_path):
                error_message = f"File not found: {file_path}"
                print(error_message)
                return {"error": error_message}

            print(f"Processing local CSV file: {file_path}")
            with open(file_path, 'r', newline='', encoding='utf-8') as csvfile_local:
                 file_content_str = csvfile_local.read()

        else:
            error_message = "Either file_path or file_relative_url must be provided."
            print(error_message)
            return {"error": error_message}

        if not file_content_str:
            return {"plain_text_content": "", "data": [], "message": "No content read from file."}

        # Apply line limit regardless of return_plain_text
        lines = file_content_str.splitlines()
        truncated_lines = lines[:MAX_LINES_TO_READ]
        truncated_content_str = "\n".join(truncated_lines)

        if return_plain_text:
            print(f"Returning plain text content (first {MAX_LINES_TO_READ} lines).")
            return {"plain_text_content": truncated_content_str}
        else:
            print(f"Parsing CSV data (first {MAX_LINES_TO_READ} lines).")
            data = []
            # Use StringIO to read the truncated content as a file
            csv_input_stream = io.StringIO(truncated_content_str)

            if has_header:
                reader = csv.DictReader(csv_input_stream, delimiter=delimiter)
                # DictReader automatically handles headers based on the first row
                data = list(reader) # Convert iterator to list
            else:
                reader = csv.reader(csv_input_stream, delimiter=delimiter)
                data = list(reader) # Convert iterator to list

            csv_input_stream.close()

            return {"data": data}

    except Exception as e:
        error_source = file_relative_url if file_relative_url else file_path
        error_message = f"Error reading or processing CSV from '{error_source}': {str(e)}"
        print(error_message)
        import traceback
        print(traceback.format_exc())
        return {"error": error_message}

file_processing_tools_list = [
    read_pdf_tool,
    read_docx_tool,
    read_csv_tool,
]