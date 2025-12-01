"""Chess.com API Service - Fetch games and player data"""

import aiohttp
import asyncio
from typing import List, Dict, Optional
import chess.pgn
from io import StringIO


class ChessComService:
    """Service to fetch data from Chess.com API"""
    
    BASE_URL = "https://api.chess.com/pub"
    
    def __init__(self):
        self.session = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, *args):
        await self.session.close()
    
    # =====================================================
    # GET PLAYER INFO
    # =====================================================
    async def get_player_info(self, username: str) -> Optional[Dict]:
        """Get player profile information"""
        url = f"{self.BASE_URL}/player/{username}"
        print(f"Fetching: {url}")
        
        try:
            async with self.session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status == 200:
                    return await resp.json()
                else:
                    print(f"Error {resp.status}: {resp.reason}")
                    return None
        except Exception as e:
            print(f"Error fetching player info: {e}")
            return None
    
    # =====================================================
    # GET PLAYER STATS (RATINGS)
    # =====================================================
    async def get_player_stats(self, username: str) -> Optional[Dict]:
        """Get player ratings for all time controls"""
        url = f"{self.BASE_URL}/player/{username}/stats"
        print(f"Fetching: {url}")
        
        try:
            async with self.session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status == 200:
                    return await resp.json()
                else:
                    print(f"Error {resp.status}")
                    return None
        except Exception as e:
            print(f"Error fetching stats: {e}")
            return None
    
    # =====================================================
    # GET ALL ARCHIVE MONTHS
    # =====================================================
    async def get_game_archives(self, username: str) -> List[str]:
        """Get list of all months with games"""
        url = f"{self.BASE_URL}/player/{username}/games/archives"
        print(f"Fetching: {url}")
        
        try:
            async with self.session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return data.get('archives', [])
                else:
                    print(f"Error {resp.status}")
                    return []
        except Exception as e:
            print(f"Error fetching archives: {e}")
            return []
    
    # =====================================================
    # GET GAMES FROM SPECIFIC MONTH (JSON FORMAT)
    # =====================================================
    async def get_games_by_month(
        self, 
        username: str, 
        year: int, 
        month: int
    ) -> List[Dict]:
        """Get all games from a specific month (JSON format)"""
        url = f"{self.BASE_URL}/player/{username}/games/{year}/{month:02d}"
        print(f"Fetching: {url}")
        
        try:
            async with self.session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return data.get('games', [])
                else:
                    print(f"Error {resp.status}")
                    return []
        except Exception as e:
            print(f"Error fetching games by month: {e}")
            return []
    
    # =====================================================
    # GET GAMES AS PGN (PORTABLE GAME NOTATION)
    # =====================================================
    async def get_games_pgn_by_month(
        self, 
        username: str, 
        year: int, 
        month: int
    ) -> str:
        """Get all games from a specific month in PGN format"""
        url = f"{self.BASE_URL}/player/{username}/games/{year}/{month:02d}/pgn"
        print(f"Fetching: {url}")
        
        try:
            async with self.session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status == 200:
                    return await resp.text()
                else:
                    print(f"Error {resp.status}")
                    return ""
        except Exception as e:
            print(f"Error fetching PGN: {e}")
            return ""
    
    # =====================================================
    # FETCH ALL GAMES FOR A USER (SMART FUNCTION)
    # =====================================================
    async def fetch_all_user_games(
        self, 
        username: str,
        max_months: Optional[int] = None
    ) -> List[Dict]:
        """
        Fetch ALL games for a user from ALL months
        
        Args:
            username: Chess.com username
            max_months: Limit to recent N months (default: all)
        
        Returns: List of all games with PGN
        """
        #
