from GameLogic.Pieces.piece import Piece
from GameLogic.constant import REPR_KING

class King(Piece):

    # For castling, we need to know if the king has moved
    def __init__(self, is_white: bool, square: tuple[int, int]):
        super().__init__(is_white, square)
        self.move_count = 0

    def __str__(self):
        return REPR_KING

    def get_valid_moves(self, board):
        valid_moves = []

        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                if dx == 0 and dy == 0:
                    continue
                new_square = (self.square[0] + dx, self.square[1] + dy)
                if board.is_valid_square(new_square):
                    occupant = board.get_piece(new_square)
                    if occupant is None or occupant.is_white != self.is_white:
                        valid_moves.append(new_square)
        
        return valid_moves

    