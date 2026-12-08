from GameLogic.Pieces.piece import Piece
from GameLogic.constant import REPR_KNIGHT

class Knight(Piece):

    def __str__(self):
        return REPR_KNIGHT

    def get_valid_moves(self, board):
        valid_moves = []

        for d_long in [-2, 2]:
            for d_short in [-1, 1]:
                candidates = (
                    (self.square[0] + d_long, self.square[1] + d_short),
                    (self.square[0] + d_short, self.square[1] + d_long),
                )
                for move in candidates:
                    if board.is_valid_square(move):
                        occupant = board.get_piece(move)
                        if occupant is None or occupant.is_white != self.is_white:
                            valid_moves.append(move)

        return valid_moves
