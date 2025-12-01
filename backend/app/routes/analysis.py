"""Game analysis routes"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from ...services.auth_service import AuthService
from ...services.stockfish_service import StockfishService
import traceback

router = APIRouter()

# Request models
class AnalyzeGameRequest(BaseModel):
    session_token: str
    pgn: str

class EvaluatePositionRequest(BaseModel):
    session_token: str
    fen: str

class BestMovesRequest(BaseModel):
    session_token: str
    fen: str
    num_moves: int = 5

# Initialize Stockfish (do this once at startup)
stockfish = None

def get_stockfish():
    global stockfish
    if stockfish is None:
        try:
            print("Initializing Stockfish...")
            stockfish = StockfishService()
            print("✓ Stockfish ready!")
        except Exception as e:
            print(f"✗ Stockfish initialization failed: {e}")
            traceback.print_exc()
            raise HTTPException(status_code=500, detail=f"Stockfish initialization failed: {str(e)}")
    return stockfish

@router.post("/analyze-game")
async def analyze_game(request: AnalyzeGameRequest):
    """Analyze a complete game"""
    
    print(f"\n📊 Analyzing game...")
    
    # Verify session
    session = AuthService.verify_session(request.session_token)
    if not session:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    try:
        sf = get_stockfish()
        evaluations = sf.analyze_game_moves(request.pgn)
        
        print(f"✓ Analysis returned {len(evaluations)} evaluations")
        
        return {
            "status": "success",
            "total_moves": len(evaluations),
            "moves": evaluations
        }
    except Exception as e:
        print(f"✗ Error analyzing game: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@router.post("/evaluate-position")
async def evaluate_position(request: EvaluatePositionRequest):
    """Evaluate a single position"""
    
    # Verify session
    session = AuthService.verify_session(request.session_token)
    if not session:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    try:
        sf = get_stockfish()
        evaluation = sf.evaluate_position(request.fen)
        
        return {
            "status": "success",
            "evaluation": evaluation
        }
    except Exception as e:
        print(f"✗ Error evaluating position: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Evaluation failed: {str(e)}")

@router.post("/best-moves")
async def get_best_moves(request: BestMovesRequest):
    """Get best moves for a position"""
    
    # Verify session
    session = AuthService.verify_session(request.session_token)
    if not session:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    try:
        sf = get_stockfish()
        moves = sf.get_best_moves(request.fen, request.num_moves)
        
        return {
            "status": "success",
            "best_moves": moves
        }
    except Exception as e:
        print(f"✗ Error getting best moves: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to get best moves: {str(e)}")
