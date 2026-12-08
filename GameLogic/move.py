from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from GameLogic.Pieces.piece import Piece
    from GameLogic.board import ChessBoard

class Move:

    def __init__(
            self, 
            is_white, 
            from_square: tuple[int, int], 
            to_square: tuple[int, int], 
            piece: Piece, 
            captured_piece: Piece | None = None,
        ):
        self.is_white = is_white
        self.from_square = from_square
        self.to_square = to_square
        self.piece = piece
        self.captured_piece = captured_piece
        self.is_castling = False
        self.is_promotion = False
        self.is_en_passant = False
            


        