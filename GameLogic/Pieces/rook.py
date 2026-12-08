from GameLogic.Pieces.piece import Piece
from GameLogic.constant import REPR_ROOK

class Rook(Piece):
    DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    # For castling, we need to know if the rook has moved
    def __init__(self, is_white: bool, square: tuple[int, int]):
        super().__init__(is_white, square)
        self.move_count = 0

    def __str__(self):
        return REPR_ROOK

    def get_valid_moves(self, board):
        return self._get_sliding_moves(board, self.DIRECTIONS)
