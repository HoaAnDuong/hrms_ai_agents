import os
import json
from requests_oauthlib import OAuth1Session
from dotenv import load_dotenv, set_key

# Load environment variables from the app root's .env file
dotenv_path = os.path.join(os.path.dirname(__file__), '..', '..', '.env')
load_dotenv(dotenv_path=dotenv_path)

# Get Consumer Key and Consumer Secret from .env
CONSUMER_KEY = os.getenv("X_CONSUMER_KEY")
CONSUMER_SECRET = os.getenv("X_CONSUMER_SECRET")

if not CONSUMER_KEY or not CONSUMER_SECRET:
    print("Error: X_CONSUMER_KEY or X_CONSUMER_SECRET not found in .env file.")
    print("Please ensure they are set in your .env file before running this script.")
    exit()

# Step 1: Get a request token
request_token_url = "https://api.twitter.com/oauth/request_token?oauth_callback=oob&x_auth_access_type=write"
oauth = OAuth1Session(CONSUMER_KEY, client_secret=CONSUMER_SECRET)

print("Attempting to get X (Twitter) request token...")
try:
    fetch_response = oauth.fetch_request_token(request_token_url)
except ValueError as e:
    print(f"Error getting request token: {e}")
    print("Please check your X_CONSUMER_KEY and X_CONSUMER_SECRET in the .env file.")
    exit()

resource_owner_key = fetch_response.get("oauth_token")
resource_owner_secret = fetch_response.get("oauth_token_secret")

print(f"Got OAuth token: {resource_owner_key}")

# Step 2: Get authorization URL and instruct user
base_authorization_url = "https://api.twitter.com/oauth/authorize"
authorization_url = oauth.authorization_url(base_authorization_url)

print("\n--- X (Twitter) Authorization Required ---")
print(f"1. Please go to this URL in your web browser and authorize the app:")
print(f"   {authorization_url}")
print(f"2. After authorizing, you will receive a PIN (Personal Identification Number).")
print(f"3. Paste that PIN here and press Enter:")
print("------------------------------------------\n")

verifier = input("Paste the PIN here: ")

# Step 3: Get the access token
access_token_url = "https://api.twitter.com/oauth/access_token"
oauth = OAuth1Session(
    CONSUMER_KEY,
    client_secret=CONSUMER_SECRET,
    resource_owner_key=resource_owner_key,
    resource_owner_secret=resource_owner_secret,
    verifier=verifier,
)

print("\nAttempting to get X (Twitter) access token...")
try:
    oauth_tokens = oauth.fetch_access_token(access_token_url)
    access_token = oauth_tokens["oauth_token"]
    access_token_secret = oauth_tokens["oauth_token_secret"]

    print("\n--- Successfully Obtained X (Twitter) Access Tokens ---")
    print(f"X_ACCESS_TOKEN: {access_token}")
    print(f"X_ACCESS_TOKEN_SECRET: {access_token_secret}")
    print("-----------------------------------------------------\n")

    print("Updating .env file with new X_ACCESS_TOKEN and X_ACCESS_TOKEN_SECRET...")
    try:
        set_key(dotenv_path, "X_ACCESS_TOKEN", access_token, quote_mode="never")
        set_key(dotenv_path, "X_ACCESS_TOKEN_SECRET", access_token_secret, quote_mode="never")
        print("Successfully updated .env file.")
        print("You can now restart your simplified_main.py server to use the new tokens.")
    except Exception as e:
        print(f"Error saving tokens to .env: {e}")
        print("Please manually add the above X_ACCESS_TOKEN and X_ACCESS_TOKEN_SECRET to your .env file.")

except ValueError as e:
    print(f"Error getting access token: {e}")
    print("Please ensure you entered the correct PIN.")
except Exception as e:
    print(f"An unexpected error occurred: {e}")