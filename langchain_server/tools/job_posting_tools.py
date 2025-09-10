import os
import json
import requests # For potential API calls
from langchain_core.tools import tool
from dotenv import load_dotenv
from typing import Optional, List, Dict, Any
import asyncio # For potential async operations (e.g., Playwright)
import tweepy # Import tweepy

# Load environment variables from the app root's .env file
dotenv_path = os.path.join(os.path.dirname(__file__), '..', '..', '.env')
load_dotenv(dotenv_path=dotenv_path)

# Placeholder for API configurations (should be loaded from .env)
FACEBOOK_API_KEY = os.getenv("FACEBOOK_API_KEY", "YOUR_FACEBOOK_API_KEY")
FACEBOOK_PAGE_ID = os.getenv("FACEBOOK_PAGE_ID", "YOUR_FACEBOOK_PAGE_ID")
FACEBOOK_ACCESS_TOKEN = os.getenv("FACEBOOK_ACCESS_TOKEN", "YOUR_FACEBOOK_ACCESS_TOKEN")
# X (formerly Twitter) API Credentials (OAuth 1.0a)
X_CLIENT_ID = os.getenv("X_CLIENT_ID", "YOUR_X_CLIENT_ID")
X_CLIENT_SECRET = os.getenv("X_CLIENT_SECRET", "YOUR_X_CLIENT_SECRET")
X_BEARER_TOKEN = os.getenv("X_BEARER_TOKEN")
X_ACCESS_TOKEN = os.getenv("X_ACCESS_TOKEN")
X_ACCESS_TOKEN_SECRET = os.getenv("X_ACCESS_TOKEN_SECRET")
LINKEDIN_API_KEY = os.getenv("LINKEDIN_API_KEY", "YOUR_LINKEDIN_API_KEY")
ERPNext_API_URL = os.getenv("ERPNext_API_URL") # Assuming ERPNext URL is needed here too

# Helper function for making ERPNext requests (can reuse from erpnext_tools if available)
# For now, include a simplified version or assume import
from .erpnext_tools import erpnext_list_documents, erpnext_create_document, erpnext_update_document


@tool
def post_job_to_facebook(job_title: str, job_description: str, application_link: Optional[str] = None, job_opening_name: Optional[str] = None) -> Dict[str, Any]:
    """
    Posts a job opening to Facebook using its API.
    Requires job_title and job_description. Optionally accepts an application_link and job_opening_name.
    If job_opening_name is provided, it will attempt to link the post ID to a Job Opening Post in ERPNext.
    Returns a dictionary with status and message.
    """
    if FACEBOOK_PAGE_ID == "YOUR_FACEBOOK_PAGE_ID" or FACEBOOK_ACCESS_TOKEN == "YOUR_FACEBOOK_ACCESS_TOKEN":
        return {"status": "error", "message": "Facebook Page ID or Access Token not configured."}

    print(f"Attempting to post '{job_title}' to Facebook...")

    # Construct the message for the Facebook post
    message_content = f"{job_title}\n\n{job_description}"
    if application_link:
        message_content += f"\n\nApply here: {application_link}"

    # Facebook Graph API endpoint for posting to a Page feed
    # Using v18.0 as per documentation example, but it's good practice to check the latest stable version
    graph_api_version = "v18.0"
    url = f"https://graph.facebook.com/{graph_api_version}/{FACEBOOK_PAGE_ID}/feed"

    payload = {
        "message": message_content,
        "access_token": FACEBOOK_ACCESS_TOKEN
    }

    try:
        response = requests.post(url, data=payload)
        response.raise_for_status()  # Raise an exception for HTTP errors (4xx or 5xx)
        response_data = response.json()

        if "id" in response_data:
            post_id = response_data["id"]
            result_message = f"Job '{job_title}' posted to Facebook successfully. Post ID: {post_id}"
            
            if job_opening_name:
                erpnext_update_result = handle_job_opening_post_update(job_opening_name, post_id, "facebook")
                result_message += f" ERPNext Update: {erpnext_update_result.get('message', 'Failed to update ERPNext.')}"
            
            return {"status": "success", "message": result_message}
        else:
            return {"status": "error", "message": f"Failed to post to Facebook: {response_data.get('error', {}).get('message', 'Unknown error')}"}

    except requests.exceptions.RequestException as e:
        return {"status": "error", "message": f"Failed to post to Facebook due to network or API error: {e}"}
    except json.JSONDecodeError:
        return {"status": "error", "message": "Failed to parse JSON response from Facebook API."}

@tool
def post_job_to_x(job_title: str, job_description: str, application_link: Optional[str] = None, job_opening_name: Optional[str] = None) -> Dict[str, Any]:
    """
    Posts a job opening to X (formerly Twitter) using its API with pre-obtained access tokens.
    Requires job_title and job_description. Optionally accepts an application_link and job_opening_name.
    If job_opening_name is provided, it will attempt to link the post ID to a Job Opening Post in ERPNext.
    Returns a dictionary with status and message.
    """
    if not X_CLIENT_ID or not X_CLIENT_SECRET or not X_ACCESS_TOKEN or not X_ACCESS_TOKEN_SECRET:
        return {"status": "error", "message": "X (Twitter) API credentials (Client ID/Secret or Access Token/Secret) not fully configured."}

    print(f"Attempting to post '{job_title}' to X using Tweepy...")

    try:
        # Authenticate with OAuth 1.0a User Context
        client = tweepy.Client(
            consumer_key=X_CLIENT_ID,
            consumer_secret=X_CLIENT_SECRET,
            access_token=X_ACCESS_TOKEN,
            access_token_secret=X_ACCESS_TOKEN_SECRET
        )

        tweet_content = f"{job_title}: {job_description}"
        if application_link:
            tweet_content += f"\nApply: {application_link}"

        response = client.create_tweet(text=tweet_content)

        if response.data and "id" in response.data:
            tweet_id = response.data["id"]
            result_message = f"Job '{job_title}' posted to X successfully. Tweet ID: {tweet_id}"

            if job_opening_name:
                erpnext_update_result = handle_job_opening_post_update(job_opening_name, tweet_id, "x")
                result_message += f" ERPNext Update: {erpnext_update_result.get('message', 'Failed to update ERPNext.')}"

            return {"status": "success", "message": result_message}
        else:
            error_message = response.errors[0].get('detail', 'Unknown error') if response.errors else 'Unknown error'
            return {"status": "error", "message": f"Failed to post to X: {error_message}"}

    except tweepy.TweepyException as e:
        return {"status": "error", "message": f"Failed to post to X due to Tweepy error: {e}"}
    except Exception as e:
        return {"status": "error", "message": f"Failed to post to X due to unexpected error: {e}"}

@tool
async def post_job_to_linkedin(job_title: str, job_description: str, application_link: Optional[str] = None) -> Dict[str, Any]:
    """
    Posts a job opening to LinkedIn, potentially using Playwright for web interaction.
    Requires job_title and job_description. Optionally accepts an application_link.
    Returns a dictionary with status and message.
    """
    if LINKEDIN_API_KEY == "YOUR_LINKEDIN_API_KEY":
         # If using API, check API key. If using Playwright, maybe check credentials/config.
         print("WARNING: LinkedIn API key or configuration not set. Using simulated action.")

    print(f"Attempting to post '{job_title}' to LinkedIn...")
    # Placeholder for LinkedIn API or Playwright logic
    # Example using Playwright (requires async context):
    # await initialize_playwright() # Assuming Playwright is managed externally or initialized here
    # page = await browser_instance.new_page()
    # try:
    #     await page.goto("https://linkedin.com/feed")
    #     # ... Playwright steps to create and post job ...
    #     await page.close()
    #     return {{"status": "success", "message": f"Job '{job_title}' posted to LinkedIn successfully (simulated via Playwright)."}}
    # except Exception as e:
    #     return {{"status": "error", "message": f"Failed to post to LinkedIn: {e}"}}

    # Simulate success for now
    await asyncio.sleep(1) # Simulate async work
    return {{"status": "success", "message": f"Job '{job_title}' posted to LinkedIn successfully (simulated)."}}


@tool
def generate_job_description_content(job_title: str, basic_requirements: str) -> Dict[str, Any]:
    """
    Generates detailed job description content based on job title and basic requirements using an LLM.
    Input:
        job_title (string): The title of the job.
        basic_requirements (string): Key requirements for the job.
    Returns: A dictionary with the generated 'content' or an 'error'.
    """
    print(f"Generating job description for '{job_title}' with requirements: {basic_requirements}")
    # This tool would internally use an LLM call (e.g., via the agent's LLM or a separate call).
    # Simulate LLM generation
    generated_content = f"**Vị trí:** {job_title}\n\n**Mô tả công việc:**\n- Phát triển và duy trì các ứng dụng phần mềm.\n- Tham gia vào quy trình thiết kế và đánh giá mã.\n- Hợp tác với các nhóm khác để triển khai tính năng mới.\n\n**Yêu cầu:**\n- {basic_requirements}\n- Có kinh nghiệm làm việc với [công nghệ liên quan].\n- Khả năng giải quyết vấn đề tốt.\n\n**Quyền lợi:**\n- Mức lương cạnh tranh.\n- Môi trường làm việc chuyên nghiệp, năng động.\n- Cơ hội học hỏi và phát triển sự nghiệp."
    return {{"content": generated_content}}

@tool
def create_erpnext_job_application_form(job_opening_name: str, fields: List[Dict[str, str]]) -> Dict[str, Any]:
    """
    Creates or configures a Job Application form within ERPNext for a specific Job Opening.
    Requires the name of the Job Opening and a list of fields (e.g., {{"fieldname": "full_name", "label": "Full Name", "fieldtype": "Data"}}).
    Returns a dictionary with the public form 'url' or an 'error'.
    """
    print(f"Creating ERPNext job application form for Job Opening: {job_opening_name}")
    print(f"Fields: {fields}")
    # Placeholder for ERPNext API call to create/configure form
    # Example: make_erpnext_request_simplified("POST", "method/your_app.your_module.create_job_application_form", data={...})
    # Simulate form creation and return a placeholder URL
    form_url = f"http://your_erpnext_instance/job_application_form?job_opening={job_opening_name.replace(' ', '-')}"
    return {{"url": form_url, "message": f"ERPNext job application form created/configured for '{job_opening_name}'."}}

@tool
def save_job_opening_to_erpnext(job_opening_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Saves or updates Job Opening information in ERPNext.
    Requires a dictionary containing Job Opening data.
    Returns a dictionary with the name of the created/updated document or an 'error'.
    """
    print(f"Saving Job Opening data to ERPNext: {job_opening_data}")
    # Placeholder for ERPNext API call to create/update Job Opening document
    # Example: make_erpnext_request_simplified("POST", "resource/Job Opening", data=job_opening_data)
    # Simulate saving to ERPNext
    job_opening_name = job_opening_data.get("job_title", "New Job Opening") # Use title as name placeholder
    return {{"name": job_opening_name, "message": f"Job Opening '{job_opening_name}' saved to ERPNext."}}

# List of all job posting tools
job_posting_tools_list = [
    post_job_to_facebook,
    post_job_to_x,
    post_job_to_linkedin,
    generate_job_description_content,
    create_erpnext_job_application_form,
    save_job_opening_to_erpnext,
]

def handle_job_opening_post_update(job_opening_name: str, post_id: str, platform: str) -> Dict[str, Any]:
    """
    Creates or updates a Job Opening Post in ERPNext with the given post ID.
    """
    doctype_job_opening = "Job Opening"
    doctype_job_opening_post = "Job Opening Post"
    field_to_update = f"{platform}_post_id" # e.g., "facebook_post_id" or "x_post_id"

    # 1. Find the actual ERPNext 'name' (ID) of the Job Opening document
    # This is crucial because 'Job Opening Post' links to 'Job Opening' by its 'name' (ID).
    erpnext_job_opening_response = erpnext_list_documents(
        doctype=doctype_job_opening,
        filters=[["job_title", "=", job_opening_name]] # Assuming job_title is used for search
    )

    job_opening_doc_name = None
    if erpnext_job_opening_response and erpnext_job_opening_response.get("data"):
        if isinstance(erpnext_job_opening_response["data"], list) and len(erpnext_job_opening_response["data"]) > 0:
            job_opening_doc_name = erpnext_job_opening_response["data"][0].get("name")

    if not job_opening_doc_name:
        return {"status": "error", "message": f"Job Opening '{job_opening_name}' not found in ERPNext. Cannot link post."}

    # 2. Search for an existing Job Opening Post linked to this Job Opening
    existing_post_docs_response = erpnext_list_documents(
        doctype=doctype_job_opening_post,
        filters=[["job_opening", "=", job_opening_doc_name]]
    )

    if existing_post_docs_response and existing_post_docs_response.get("data") and len(existing_post_docs_response["data"]) > 0:
        # Job Opening Post exists, update it
        post_doc_name = existing_post_docs_response["data"][0].get("name")
        update_data = {field_to_update: post_id}
        update_response = erpnext_update_document(
            doctype=doctype_job_opening_post,
            document_name=post_doc_name,
            data=update_data
        )
        if update_response and not update_response.get("error"):
            return {"status": "success", "message": f"Updated existing Job Opening Post '{post_doc_name}' with {platform} ID: {post_id}"}
        else:
            return {"status": "error", "message": f"Failed to update Job Opening Post: {update_response.get('error', 'Unknown ERPNext error')}"}
    else:
        # Job Opening Post does not exist, create a new one
        new_post_data = {
            "doctype": doctype_job_opening_post,
            "job_opening": job_opening_doc_name, # Link to the Job Opening
            field_to_update: post_id,
            "title": f"Post for {job_opening_name} on {platform}" # A title for the Job Opening Post
        }
        create_response = erpnext_create_document(
            doctype=doctype_job_opening_post,
            data=new_post_data
        )
        if create_response and not create_response.get("error"):
            return {"status": "success", "message": f"Created new Job Opening Post for '{job_opening_name}' with {platform} ID: {post_id}"}
        else:
            return {"status": "error", "message": f"Failed to create Job Opening Post: {create_response.get('error', 'Unknown ERPNext error')}"}