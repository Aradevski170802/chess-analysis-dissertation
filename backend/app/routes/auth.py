from fastapi import APIRouter, HTTPException
from ...services.auth_service import AuthService  # CHANGED: THREE dots (...)

router = APIRouter()

@router.post("/login")
async def login(username: str):
    """Login with Chess.com username"""
    if not username or len(username) < 1:
        raise HTTPException(status_code=400, detail="Username required")
    
    user_data = await AuthService.verify_chess_com_user(username)
    
    if not user_data:
        raise HTTPException(status_code=401, detail=f"Chess.com user '{username}' not found")
    
    session_token = AuthService.create_session(username, user_data)
    
    return {
        "status": "success",
        "session_token": session_token,
        "username": username,
        "user_data": user_data
    }

@router.post("/logout")
async def logout(session_token: str):
    """Logout"""
    if AuthService.logout(session_token):
        return {"status": "success", "message": "Logged out"}
    else:
        raise HTTPException(status_code=400, detail="Invalid session token")

@router.get("/verify")
async def verify_session(session_token: str):
    """Verify session is valid"""
    session = AuthService.verify_session(session_token)
    
    if not session:
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    
    return {
        "status": "valid",
        "username": session["username"],
        "user_data": session["user_data"],
        "expires_at": session["expires_at"].isoformat()
    }

@router.get("/me")
async def get_current_user(session_token: str):
    """Get current logged-in user"""
    session = AuthService.verify_session(session_token)
    
    if not session:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    return {
        "username": session["username"],
        "user_data": session["user_data"]
    }
