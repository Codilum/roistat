import hashlib
import hmac
import json
import time
import httpx
from datetime import datetime
from amocrm.v2 import tokens
from config import settings

def send_message_to_amo(sender_id, sender_name, message_text, conversation_id, msg_id=None):
    """
    Relays a message from Telegram to AmoCRM Chat API.
    """
    channel_secret = settings.amoChatSecret
    scope_id = settings.amoChatScopeID
    
    if not scope_id:
        print("Error: amoChatScopeID is not set in config.")
        return False

    url = f"https://amojo.amocrm.ru/v2/origin/custom/{scope_id}"
    
    timestamp = int(time.time())
    if not msg_id:
        msg_id = f"tg_{timestamp}_{sender_id}_{hash(message_text) % 10000}"

    body = {
        "event_type": "new_message",
        "payload": {
            "timestamp": timestamp,
            "msec_timestamp": int(time.time() * 1000),
            "msgid": msg_id,
            "conversation_id": str(conversation_id),
            "sender": {
                "id": str(sender_id),
                "name": sender_name,
                "profile": {
                    "phone": str(sender_id) # Using ID as phone placeholder if needed
                }
            },
            "message": {
                "type": "text",
                "text": message_text
            },
            "silent": False
        }
    }
    
    json_body = json.dumps(body)
    content_md5 = hashlib.md5(json_body.encode()).hexdigest()
    date = datetime.utcnow().strftime('%a, %d %b %Y %H:%M:%S +0000')
    content_type = "application/json"
    method = "POST"
    uri = f"/v2/origin/custom/{scope_id}"
    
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
    
    try:
        with httpx.Client() as client:
            response = client.post(url, headers=headers, content=json_body)
            if response.status_code in [200, 201]:
                print(f"Message relayed to AmoCRM: {response.status_code}")
                return True
            else:
                print(f"Error relaying message: {response.status_code} {response.text}")
                return False
    except Exception as e:
        print(f"Exception during relay: {e}")
        return False

def link_chat_to_entity(entity_id, entity_type, conversation_id):
    """
    Links an existing chat (conversation_id) to an AmoCRM entity.
    Uses API v4 POST /api/v4/chats/{chat_id}/links
    """
    scope_id = settings.amoChatScopeID
    if not scope_id:
        print("Error: amoChatScopeID is not set in config.")
        return False

    try:
        access_token = tokens.default_token_manager.get_access_token()
    except Exception as e:
        print(f"Error getting access token for linking: {e}")
        return False

    url = f"https://{settings.amoSubdomain}.amocrm.ru/api/v4/chats/{conversation_id}/links"

    body = [
        {
            "to_entity_id": int(entity_id),
            "to_entity_type": entity_type,
            "scope_id": scope_id
        }
    ]

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    print(f"Linking chat to {entity_type} {entity_id}: {url}")
    try:
        with httpx.Client(follow_redirects=True) as client:
            response = client.post(url, headers=headers, json=body)
            if response.status_code in [200, 201, 204]:
                print(f"Chat {conversation_id} linked to {entity_type} {entity_id}")
                return True
            else:
                print(f"Error linking chat: {response.status_code} {response.text}")
                print(f"Request body: {json.dumps(body)}")
                return False
    except Exception as e:
        print(f"Exception during chat linking: {e}")
        return False
