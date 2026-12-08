from __future__ import annotations
from typing import TYPE_CHECKING
from abc import ABC, abstractmethod

if TYPE_CHECKING:
    from GameLogic.board import ChessBoard

class Piece(ABC):

    def __init__(self, is_white: bool, square: tuple[int, int]):
        self.square = square # e.g [0, 0] for (file, rank)
        self.is_white = is_white 

    def _raycheck_sliding_pieces(self, board: ChessBoard, directions, pieces: list[str]):
        for dx, dy in directions:
            for i in range(1, 8):
                new_square = (self.square[0] + i * dx, self.square[1] + i * dy)
                if not board.is_valid_square(new_square):
                    break

                occupant = board.get_piece(new_square)

                if occupant is None:
                    continue
                
                if occupant.is_white != self.is_white and str(occupant) in pieces:
                        return True
                
                break

        return False

    def _get_sliding_moves(self, board: ChessBoard, directions):
        valid_moves = []
        for dx, dy in directions:
            for i in range(1, 8):
                new_square = (self.square[0] + i * dx, self.square[1] + i * dy)
                if not board.is_valid_square(new_square):
                    break

                occupant = board.get_piece(new_square)
                if occupant is None:
                    valid_moves.append(new_square)
                # blocked by enemy piece
                elif occupant.is_white != self.is_white:
                    valid_moves.append(new_square)
                    break
                # blocked by friendly piece
                else:
                    break

        return valid_moves

    @abstractmethod
    def __str__(self):
        pass
    
    @abstractmethod
    def get_valid_moves(self, board):
        pass