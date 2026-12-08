from GameLogic.Pieces.piece import Piece
from GameLogic.constant import REPR_QUEEN

class Queen(Piece):
    DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1)]

    def __str__(self):
        return REPR_QUEEN

    def get_valid_moves(self, board):
        return self._get_sliding_moves(board, self.DIRECTIONS)