from GameLogic.Pieces.piece import Piece
from GameLogic.constant import REPR_PAWN

class Pawn(Piece):

    def __init__(self, is_white, square):
        super().__init__(is_white, square)
        self.move_count = 0

    def __str__(self):
        return REPR_PAWN

    def get_valid_moves(self, board):
        valid_moves = []

        dy = 1 if self.is_white else -1

        push = (self.square[0], self.square[1] + dy)

        if self.move_count == 0:
            push2 = (self.square[0], self.square[1] + 2 * dy)
            if board.is_valid_square(push2) and board.get_piece(push2) is None:
                valid_moves.append(push2)

        if board.is_valid_square(push):
            valid_moves.append(push)

        
        for capture in [1, -1]:
            capture_square = (self.square[0] + capture, self.square[1] + dy)

            if board.is_valid_square(capture_square):
                target_piece = board.get_piece(capture_square)
                if target_piece is not None and target_piece.is_white != self.is_white:
                    valid_moves.append(capture_square)

        return valid_moves