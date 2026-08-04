from datetime import datetime, timedelta
import uuid

ACTIVE_SESSIONS: dict[str, dict] = {}

def create_session(user_id: str, permissions: dict, ttl_hours: int = 24) -> str:
    token = str(uuid.uuid4())
    expiry = datetime.now() + timedelta(hours=ttl_hours)
    
    ACTIVE_SESSIONS[token] = {
        "user_id": user_id,
        "permissions": permissions,
        "expires_at": expiry
    }
    return token

def revoke_sessions(user_id: str):
    tokens_to_remove = [token for token, session in ACTIVE_SESSIONS.items() if session["user_id"] == user_id]

    for token in tokens_to_remove:
        ACTIVE_SESSIONS.pop(token, None)
        
def get_session(token: str) -> dict | None:
    session = ACTIVE_SESSIONS.get(token)
    if not session:
        return None
    
    # Check expiration
    if datetime.now() > session["expires_at"]:
        ACTIVE_SESSIONS.pop(token, None)
        return None
        
    return session