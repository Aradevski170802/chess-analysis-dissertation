from fastapi import APIRouter, HTTPException
from ...services.chess_com_service import ChessComService  # CHANGED: THREE dots (...)
from ...services.auth_service import AuthService  # CHANGED: THREE dots (...)
import asyncio

router = APIRouter()

@router.get("/my-games")
async def get_user_games(session_token: str, limit: int = 10):
    """Get last N games for logged-in user"""
    
    session = AuthService.verify_session(session_token)
    if not session:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    username = session["username"]
    
    try:
        async with ChessComService() as service:
            archives = await service.get_game_archives(username)
            
            if not archives:
                return {
                    "username": username,
                    "games": [],
                    "total": 0
                }
            
            archives = archives[-3:]
            all_games = []
            
            for archive_url in archives:
                if len(all_games) >= limit:
                    break
                
                parts = archive_url.split('/')
                year = int(parts[-2])
                month = int(parts[-1])
                
                games = await service.get_games_by_month(username, year, month)
                all_games.extend(games)
                
                await asyncio.sleep(1)
            
            all_games.sort(key=lambda g: g.get('end_time', 0), reverse=True)
            
            return {
                "username": username,
                "games": all_games[:limit],
                "total": len(all_games[:limit])
            }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/my-stats")
async def get_user_stats(session_token: str):
    """Get user's current ratings"""
    
    session = AuthService.verify_session(session_token)
    if not session:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    username = session["username"]
    
    try:
        async with ChessComService() as service:
            stats = await service.get_player_stats(username)
            
            if not stats:
                return {"username": username, "stats": {}}
            
            ratings = {}
            for key, value in stats.items():
                if 'chess_' in key and isinstance(value, dict):
                    time_control = key.replace('chess_', '')
                    if 'last' in value and 'rating' in value['last']:
                        ratings[time_control] = {
                            'rating': value['last']['rating'],
                            'record': value.get('record', {})
                        }
            
            return {
                "username": username,
                "ratings": ratings
            }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
