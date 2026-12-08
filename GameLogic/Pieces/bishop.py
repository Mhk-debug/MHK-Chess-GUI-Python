from GameLogic.Pieces.piece import Piece
from GameLogic.constant import REPR_BISHOP

class Bishop(Piece):
    DIRECTIONS = [(-1, -1), (1, 1), (-1, 1), (1, -1)]

    def __str__(self):
        return REPR_BISHOP

    def get_valid_moves(self, board):
        return self._get_sliding_moves(board, self.DIRECTIONS)

