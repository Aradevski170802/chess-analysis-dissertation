import aiohttp
import secrets
from datetime import datetime, timedelta
from typing import Optional, Dict

class AuthService:
    """Handle Chess.com authentication"""
    
    CHESS_COM_API = "https://api.chess.com/pub"
    SESSIONS = {}
    SESSION_EXPIRES_IN = 86400 * 7  # 7 days
    
    @classmethod
    async def verify_chess_com_user(cls, username: str) -> Optional[Dict]:
        """Verify Chess.com username exists"""
        url = f"{cls.CHESS_COM_API}/player/{username}"
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                    if resp.status == 200:
                        user_data = await resp.json()
                        return {
                            "username": user_data.get("username"),
                            "title": user_data.get("title"),
                            "followers": user_data.get("followers"),
                            "country": user_data.get("country"),
                            "avatar": user_data.get("avatar"),
                            "status": user_data.get("status"),
                            "verified_at": datetime.utcnow().isoformat()
                        }
                    return None
        except Exception as e:
            print(f"Error verifying user: {e}")
            return None
    
    @classmethod
    def create_session(cls, username: str, user_data: Dict) -> str:
        """Create session token"""
        session_token = secrets.token_urlsafe(32)
        expires_at = datetime.utcnow() + timedelta(seconds=cls.SESSION_EXPIRES_IN)
        
        cls.SESSIONS[session_token] = {
            "username": username,
            "user_data": user_data,
            "created_at": datetime.utcnow(),
            "expires_at": expires_at
        }
        
        return session_token
    
    @classmethod
    def verify_session(cls, session_token: str) -> Optional[Dict]:
        """Verify session is valid"""
        if session_token not in cls.SESSIONS:
            return None
        
        session = cls.SESSIONS[session_token]
        
        if datetime.utcnow() > session["expires_at"]:
            del cls.SESSIONS[session_token]
            return None
        
        return session
    
    @classmethod
    def logout(cls, session_token: str) -> bool:
        """Logout user"""
        if session_token in cls.SESSIONS:
            del cls.SESSIONS[session_token]
            return True
        return False
