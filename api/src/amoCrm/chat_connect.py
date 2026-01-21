import hashlib
import hmac
import json
import time
import httpx
from datetime import datetime
from config import settings
from src.amoCrm.run import init_amocrm
from amocrm.v2 import tokens

def get_account_id():
    """Gets the account UUID from AmoCRM API v4."""
    init_amocrm()
    try:
        # Get access token from manager
        print("Fetching access token...")
        access_token = tokens.default_token_manager.get_access_token()
        print("Access token obtained.")
    except Exception as e:
        print(f"Error getting access token: {e}")
        return None

    url = f"https://{settings.amoSubdomain}.amocrm.ru/api/v4/account?with=amojo_id"
    print(f"Requesting account info from {url}...")
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    with httpx.Client() as client:
        response = client.get(url, headers=headers)
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Data: {json.dumps(data, indent=2)}")
            return data.get("amojo_id") or data.get("uuid")
        else:
            print(f"Error getting account info: {response.status_code} {response.text}")
            return None

def connect_chat_channel(account_uuid):
    """Connects the custom chat channel to the AmoCRM account."""
    channel_id = settings.amoChatID
    channel_secret = settings.amoChatSecret
    
    url = f"https://amojo.amocrm.ru/v2/origin/custom/{channel_id}/connect"
    
    body = {
        "account_id": account_uuid,
        "title": "Telegram Bot Chat",
        "hook_api_version": "v2"
    }
    
    json_body = json.dumps(body)
    content_md5 = hashlib.md5(json_body.encode()).hexdigest()
    date = datetime.utcnow().strftime('%a, %d %b %Y %H:%M:%S +0000')
    content_type = "application/json"
    method = "POST"
    uri = f"/v2/origin/custom/{channel_id}/connect"
    
    # Signature: {method}\n{md5}\n{content_type}\n{date}\n{uri}
    # However, let's double check the signature format for AmoCRM Chats.
    # PHP createsignature typically does this.
    
    string_to_sign = f"{method}\n{content_md5}\n{content_type}\n{date}\n{uri}"
    signature = hmac.new(
        channel_secret.encode(),
        string_to_sign.encode(),
        hashlib.sha1
    ).hexdigest()
    
    headers = {
        "Date": date,
        "Content-Type": content_type,
        "Content-MD5": content_md5,
        "X-Signature": signature,
        "User-Agent": "amoCRM-Chats-Python/1.0"
    }
    
    print(f"Connecting to {url}...")
    with httpx.Client() as client:
        response = client.post(url, headers=headers, content=json_body)
        if response.status_code in [200, 201]:
            data = response.json()
            print("Successfully connected!")
            print(json.dumps(data, indent=2))
            return data.get("scope_id")
        else:
            print(f"Error connecting channel: {response.status_code} {response.text}")
            return None

if __name__ == "__main__":
    uuid = get_account_id()
    if uuid:
        print(f"Account UUID: {uuid}")
        scope_id = connect_chat_channel(uuid)
        if scope_id:
            print(f"\nIMPORTANT: Your scope_id is: {scope_id}")
            print("Please update amoChatScopeID in api/config.py with this value.")
    else:
        print("Failed to get account UUID.")
