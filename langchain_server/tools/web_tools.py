import os
import json
import requests
from bs4 import BeautifulSoup
from markdownify import markdownify as md
from googleapiclient.discovery import build as google_build
import asyncio # Import asyncio for async operations
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError, Browser, Playwright # Import necessary Playwright types
from langchain_core.tools import tool
from dotenv import load_dotenv
import re # For sanitizing filenames
from urllib.parse import urlparse

# Load from the .env file located two levels up (in the app root)
# This assumes web_tools.py is in langchain_server/tools/
dotenv_path = os.path.join(os.path.dirname(__file__), '..', '..', '.env')
load_dotenv(dotenv_path=dotenv_path)

# Google Custom Search Configuration
GOOGLE_SEARCH_API_KEY = os.getenv("GOOGLE_SEARCH_API_KEY")
GOOGLE_CSE_ID = os.getenv("GOOGLE_CSE_ID")

MAX_CACHE_FILES = 200 # Maximum number of scraped pages to cache per session

# --- Playwright Global Instance ---
playwright_instance: Playwright | None = None
browser_instance: Browser | None = None

async def initialize_playwright():
    """Initializes the Playwright browser instance."""
    global playwright_instance, browser_instance
    if browser_instance is None:
        print("Initializing Playwright browser...")
        try:
            playwright_instance = await async_playwright().start()
            browser_instance = await playwright_instance.chromium.launch()
            print("Playwright browser initialized successfully.")
        except Exception as e:
            print(f"Error initializing Playwright browser: {e}")
            playwright_instance = None
            browser_instance = None

async def close_playwright():
    """Closes the Playwright browser instance."""
    global playwright_instance, browser_instance
    if browser_instance:
        print("Closing Playwright browser...")
        await browser_instance.close()
        browser_instance = None
        print("Playwright browser closed.")
    if playwright_instance:
        await playwright_instance.stop()
        playwright_instance = None
        print("Playwright instance stopped.")


# --- Google Custom Search Tool ---
@tool
def google_custom_search(query: str, num_results: int = 5) -> dict:
    """
    Performs a Google Custom Search and returns top URLs.
    Input:
        query (string): The search query.
        num_results (int): Number of results (default 5, max 10).
    Output: List of URLs or error.
    """
    if not GOOGLE_SEARCH_API_KEY or GOOGLE_SEARCH_API_KEY == "YOUR_GOOGLE_SEARCH_API_KEY" or \
       not GOOGLE_CSE_ID or GOOGLE_CSE_ID == "YOUR_GOOGLE_CSE_ID":
        return {"error": "Google Custom Search API key or CSE ID not configured or are placeholders."}
    try:
        service = google_build("customsearch", "v1", developerKey=GOOGLE_SEARCH_API_KEY)
        result = service.cse().list(q=query, cx=GOOGLE_CSE_ID, num=min(num_results, 10)).execute()
        urls = [item['link'] for item in result.get('items', [])]
        return {"urls": urls}
    except Exception as e:
        print(f"Error during Google Custom Search: {e}")
        return {"error": f"Google Custom Search failed: {str(e)}"}

# --- Playwright Scraping Helper ---
async def _scrape_with_playwright(url: str) -> str:
    """Helper for Playwright scraping using the global browser instance."""
    if browser_instance is None:
        return "Error: Playwright browser not initialized."

    try:
        # Use the existing browser instance to create a new page
        page = await browser_instance.new_page()
        await page.goto(url, timeout=20000) # Increased timeout
        html_content = await page.content()
        await page.close() # Close the page, but keep the browser open
        return html_content
    except PlaywrightTimeoutError:
        return f"Playwright timed out trying to load URL: {url}. The page might be too slow or require complex interactions not handled."
    except Exception as e:
        return f"Error scraping with Playwright for URL {url}: {str(e)}"

# --- Helper function to create a sanitized filename from a URL ---
def _url_to_filename(url: str) -> str:
    parsed_url = urlparse(url)
    domain = parsed_url.netloc.replace("www.", "")
    path = parsed_url.path
    if path.endswith('/'):
        path = path[:-1] # Remove trailing slash
    if not path or path == "/":
        path_part = "index"
    else:
        path_part = path.replace('/', '_').strip('_')
    
    filename_base = f"{domain}_{path_part}"
    # Sanitize: remove invalid chars, limit length
    filename_base = re.sub(r'[^\w\-_\.]', '_', filename_base)
    return filename_base[:100] + ".md" # Limit length and add .md extension

def _manage_cache_limit(cache_dir: str, max_files: int):
    """
    Manages the number of files in a cache directory.
    If the number of files exceeds max_files, it deletes the oldest ones
    until the count is max_files - 1, making space for one new file.
    """
    if not os.path.isdir(cache_dir):
        return

    try:
        # List all files in the directory
        files_in_dir = [os.path.join(cache_dir, f) for f in os.listdir(cache_dir) if os.path.isfile(os.path.join(cache_dir, f))]
        
        if len(files_in_dir) >= max_files:
            # Sort files by modification time (oldest first)
            files_in_dir.sort(key=lambda x: os.path.getmtime(x))
            
            # Calculate how many files to delete
            # We want to make space for one new file, so reduce to max_files - 1
            num_to_delete = len(files_in_dir) - max_files + 1
            
            for i in range(num_to_delete):
                if i < len(files_in_dir): # Ensure we don't go out of bounds if list changes unexpectedly
                    try:
                        os.remove(files_in_dir[i])
                        print(f"Cache limit: Removed oldest file {files_in_dir[i]} from {cache_dir}")
                    except OSError as e:
                        print(f"Cache limit: Error removing file {files_in_dir[i]}: {e}")
    except Exception as e:
        print(f"Error managing cache limit for directory {cache_dir}: {e}")

# --- Scrape Website Tool ---
@tool
async def scrape_website_to_markdown(url: str, use_playwright: bool = True, session_id: str = None) -> str:
    """
    Fetches content from a URL and converts it to Markdown. Supports Playwright for dynamic content and caching.
    Input:
        url (string): The URL to scrape.
        use_playwright (bool, optional): Use Playwright (default False).
        session_id (string, optional): Session ID for caching.
    Output: Markdown content or error.
    """
    cache_path = None
    cache_file_path = None

    # --- Cache Path Logic ---
    # New path: <app_root>/langchain_server/scraped_pages/
    # This tool is in <app_root>/langchain_server/tools/
    langchain_server_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    cache_path = os.path.join(langchain_server_dir, "scraped_pages")
    filename = _url_to_filename(url)
    cache_file_path = os.path.join(cache_path, filename)

    # --- Read from Cache ---
    # We still check session_id to decide *if* we should use cache,
    # even though the path is now shared.
    if session_id:
        try:
            if os.path.exists(cache_file_path):
                print(f"Reading scraped content from cache: {cache_file_path}")
                with open(cache_file_path, 'r', encoding='utf-8') as f:
                    return f.read()
        except Exception as e_cache_read:
            print(f"Error reading from cache for URL {url}: {e_cache_read}")
            # Proceed to scrape if cache read fails

    # --- Scraping Logic ---
    html_content = ""
    scraped_successfully = False
    try:
        print(f"Scraping URL: {url} (Playwright: {use_playwright}, Session: {session_id})")
        if use_playwright:
            await initialize_playwright() # Ensure Playwright is initialized
            html_content = await _scrape_with_playwright(url)
            if html_content.startswith("Error scraping with Playwright") or html_content.startswith("Playwright timed out"):
                 return html_content # Return error directly
        else:
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
            response = requests.get(url, timeout=15, headers=headers)
            response.raise_for_status()
            html_content = response.text

        if not html_content:
            return "Error: No HTML content fetched."

        soup = BeautifulSoup(html_content, 'html.parser')
        main_content_tags = ['article', 'main', ('div', {'role': 'main'}), ('div', {'class': lambda x: x and 'content' in x.lower()}), ('div', {'id': lambda x: x and 'content' in x.lower()})]
        main_content_element = None
        for tag_info in main_content_tags:
            if isinstance(tag_info, tuple):
                main_content_element = soup.find(tag_info[0], tag_info[1])
            else:
                main_content_element = soup.find(tag_info)
            if main_content_element:
                break
        
        target_element_for_md = main_content_element if main_content_element else soup.body
        if not target_element_for_md: # Should not happen if soup.body exists
             return "Error: Could not find body or main content element to convert to Markdown."

        # Convert to Markdown
        markdown_text = md(str(target_element_for_md), heading_style="ATX")

        # Remove Markdown image links (e.g., ![](...), ![alt text](...))
        # This regex matches the pattern ![optional alt text](image source) potentially followed by whitespace
        markdown_text_no_images = re.sub(r'!\[.*?\]\(.*?\)\s*', '', markdown_text)

        limited_markdown_text = markdown_text_no_images[:15000] # Limit content length
        scraped_successfully = True

        # --- Write to Cache ---
        # We still check session_id to decide *if* we should write to cache.
        if session_id and cache_file_path and scraped_successfully:
            try:
                # Manage cache limit for the shared directory
                _manage_cache_limit(cache_path, MAX_CACHE_FILES)

                os.makedirs(cache_path, exist_ok=True)
                with open(cache_file_path, 'w', encoding='utf-8') as f:
                    f.write(limited_markdown_text)
                print(f"Saved scraped content to cache: {cache_file_path}")
            except Exception as e_cache_write:
                print(f"Error writing to cache for URL {url}: {e_cache_write}")
        
        return limited_markdown_text
        
    except requests.exceptions.Timeout:
        return f"Error: Request timed out for URL {url} using requests."
    except requests.exceptions.HTTPError as e:
        return f"Error: HTTP {e.response.status_code} for URL {url} using requests."
    except requests.exceptions.RequestException as e:
        return f"Error fetching URL {url} with requests: {e}"
    except Exception as e:
        import traceback
        print(f"Generic error processing URL {url}: {str(e)}\n{traceback.format_exc()}")
        return f"Error processing URL {url}: {str(e)}"

# List of web tools to be imported by the main agent setup
web_tools_list = [
    google_custom_search,
    scrape_website_to_markdown,
]

# Note: Playwright initialization and closing will be managed by the FastAPI application's
# startup and shutdown events in main.py to ensure it runs within the correct event loop.
# The initialize_playwright and close_playwright functions are kept here to be called by main.py.