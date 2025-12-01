"""Stockfish Analysis Service"""

from stockfish import Stockfish
import os
from chess.pgn import read_game
from io import StringIO
import chess

class StockfishService:
    """Service to analyze chess positions with Stockfish"""
    
    def __init__(self):
        possible_paths = [
            r"D:\MSc Dissertation\stockfish\stockfish-windows-x86-64-avx2.exe",
            r"D:\MSc Dissertation\stockfish\stockfish.exe",
            r"D:\stockfish\stockfish-windows-x86-64-avx2.exe",
            r"D:\stockfish\stockfish.exe",
        ]
        
        stockfish_path = None
        for path in possible_paths:
            if os.path.exists(path):
                stockfish_path = path
                print(f"✓ Found Stockfish at: {stockfish_path}")
                break
        
        if not stockfish_path:
            raise FileNotFoundError("Stockfish not found")
        
        try:
            self.engine = Stockfish(
                path=stockfish_path,
                depth=15,
                parameters={
                    "Threads": 4,
                    "Hash": 128,
                    "MultiPV": 3  # Get top 3 moves
                }
            )
            print("✓ Stockfish initialized")
        except Exception as e:
            raise
    
    def get_move_quality(self, eval_before: int, eval_after: int, is_white_turn: bool) -> str:
        """Determine move quality based on evaluation change"""
        if is_white_turn:
            cp_lost = eval_after - eval_before
        else:
            cp_lost = eval_before - eval_after
        
        if cp_lost >= 200:
            return "blunder"
        elif cp_lost >= 100:
            return "mistake"
        elif cp_lost >= 30:
            return "inaccuracy"
        elif cp_lost <= -50:
            return "excellent"
        else:
            return "good"
    
    def get_top_moves(self, fen: str) -> list:
        """Get top 3 moves with evaluations"""
        try:
            self.engine.set_fen_position(fen)
            board = chess.Board(fen)
            
            top_moves = []
            
            # Get all legal moves
            legal_moves = list(board.legal_moves)
            
            for move in legal_moves:
                # Get SAN BEFORE pushing
                move_san = board.san(move)
                
                # Push and evaluate
                board.push(move)
                self.engine.set_fen_position(board.fen())
                eval_data = self.engine.get_evaluation()
                
                top_moves.append({
                    'move': move.uci(),
                    'san': move_san,
                    'eval': eval_data['value'] if eval_data['type'] == 'cp' else 0,
                    'is_mate': eval_data['type'] == 'mate'
                })
                
                # Pop the move
                board.pop()
            
            # Sort by evaluation (best for current side)
            # If white to move, higher eval is better
            # If black to move, lower eval is better
            if board.turn:  # White's turn
                top_moves.sort(key=lambda x: x['eval'], reverse=True)
            else:  # Black's turn
                top_moves.sort(key=lambda x: x['eval'])
            
            return top_moves[:3]  # Top 3 moves
        except Exception as e:
            print(f"Error getting top moves: {e}")
            import traceback
            traceback.print_exc()
            return []

    def analyze_game_moves(self, pgn: str) -> list:
        """Analyze all moves in a game with detailed info"""
        try:
            pgn_io = StringIO(pgn)
            game = read_game(pgn_io)
            
            if not game:
                return []
            
            evaluations = []
            board = chess.Board()
            move_number = 0
            
            moves_list = list(game.mainline_moves())
            max_moves = min(40, len(moves_list))
            print(f"Analyzing first {max_moves} moves...")
            
            for move in moves_list[:max_moves]:
                move_san = board.san(move)
                is_white_turn = board.turn
                
                # Get top moves BEFORE the move
                top_moves_before = self.get_top_moves(board.fen())
                
                eval_before = self.evaluate_position(board.fen())
                eval_before_cp = eval_before["centipawns"] or 0
                
                board.push(move)
                move_number += 1
                
                eval_after = self.evaluate_position(board.fen())
                eval_after_cp = eval_after["centipawns"] or 0
                
                move_quality = self.get_move_quality(eval_before_cp, eval_after_cp, is_white_turn)
                
                # Check if move was best
                best_move = top_moves_before[0]['move'] if top_moves_before else None
                was_best = move.uci() == best_move
                
                evaluations.append({
                    "move_number": move_number,
                    "move": move.uci(),
                    "move_san": move_san,
                    "fen": board.fen(),
                    "evaluation": eval_after["evaluation"],
                    "centipawns": eval_after_cp,
                    "centipawns_before": eval_before_cp,
                    "centipawns_change": eval_after_cp - eval_before_cp if is_white_turn else eval_before_cp - eval_after_cp,
                    "quality": move_quality,
                    "is_white": not is_white_turn,
                    "top_moves": top_moves_before,  # Best alternatives
                    "was_best": was_best
                })
                
                if move_number % 5 == 0:
                    print(f"  Analyzed {move_number}/{max_moves} moves...")
            
            print(f"✓ Analysis complete! {len(evaluations)} positions")
            return evaluations
            
        except Exception as e:
            print(f"Error analyzing game: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def evaluate_position(self, fen: str) -> dict:
        """Evaluate a position"""
        try:
            self.engine.set_fen_position(fen)
            evaluation = self.engine.get_evaluation()
            
            return {
                "fen": fen,
                "evaluation": evaluation,
                "centipawns": evaluation["value"] if evaluation["type"] == "cp" else None
            }
        except Exception as e:
            print(f"Error evaluating position: {e}")
            return {
                "fen": fen,
                "evaluation": {"type": "cp", "value": 0},
                "centipawns": 0
            }
    
    def close(self):
        """Close the Stockfish engine"""
        try:
            self.engine.close()
        except:
            pass
