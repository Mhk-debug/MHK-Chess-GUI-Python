from GameLogic.constant import (
    REPR_KNIGHT, 
    REPR_QUEEN, 
    REPR_PAWN,
    REPR_KING,
    REPR_ROOK,
    REPR_TO_PIECE_CODE,
    CODE_TO_SYMBOL
)

from GameLogic.piece_factory import PIECE_MAPPING

from GameLogic.Pieces.piece import Piece
from GameLogic.move import Move

class ChessBoard:

    def __init__(self):
        self.board_state = [[None for _ in range(8)] for _ in range(8)]
        self.king_position: dict[bool, tuple[int, int] | None] = {
            True: None,
            False: None
        }

    def __repr__(self):
        repr_string = []
        for rank in range(7, -1, -1):
            for file in range(0, 8):
                piece = self.get_piece((file, rank))
                if piece is None:
                    repr_string.append("_ ")
                else:
                    piece_code = REPR_TO_PIECE_CODE.get(str(piece), "u")
                    piece_code = piece_code.upper() if piece.is_white else piece_code
                    repr_string.append(f"{CODE_TO_SYMBOL.get(piece_code, "?")} ")
            repr_string.append("\n")
        return "".join(repr_string)

    # handle setting pieces only
    def load_FEN_pieces(self, fen: str) -> None:
        self.board_state = [[None for _ in range(8)] for _ in range(8)]
        self.king_position = {}

        board_part = fen.split()[0]
        rank_strings = board_part.split("/")

        if len(rank_strings) > 8:
            raise ValueError("Invalid number of ranks in fen piece placement string")

        # FEN starts at rank 8 (index 7) and goes down to rank 1 (index 0)
        for idx, rank_str in enumerate(rank_strings):
            rank = 7 - idx
            file = 0

            if len(rank_str) > 8:
                raise ValueError("Invalid number of files in fen piece placement string")

            for char in rank_str:
                if char.isdigit():
                    file += int(char)
                else:
                    piece = self._create_piece_from_char(char)
                    square = (file, rank)
                    piece.square = square
                    if str(piece) == REPR_PAWN:
                        if char.isupper() and rank != 1:
                            piece.move_count = 1
                        elif char.islower() and rank != 6:
                            piece.move_count = 1
                    self.board_state[file][rank] = piece

                    if str(piece) == "King":
                        self.king_position[char.isupper()] = square

                    file += 1

    def is_valid_square(self, square: tuple[int, int]) -> bool:
        file, rank = square
        return 0 <= file <= 7 and 0 <= rank <= 7

    def get_piece(self, square: tuple[int, int]) -> Piece | None:
        if not self.is_valid_square(square):
            raise IndexError("Square out of bounds")
        file, rank = square
        return self.board_state[file][rank]

    def get_all_pieces(self) -> list[Piece]:
        pieces = []
        for file in self.board_state:
            for piece in file:
                if piece is not None:
                    pieces.append(piece)
        return pieces

    def get_name_from_square(self, square: tuple[int, int]) -> str:
        if not self.is_valid_square(square):
            raise IndexError("Square out of bounds")
        file, rank = square
        return f"{chr(file + ord('a'))}{rank + 1}"

    def get_square_from_name(self, name: str) -> tuple[int, int]:
        if len(name) != 2:
            raise ValueError("Invalid square name")

        file = ord(name[0]) - ord('a')
        rank = int(name[1]) - 1

        if not self.is_valid_square((file, rank)):
            raise IndexError("Square out of bounds")

        return (file, rank)

    def is_square_attacked(self, square: tuple[int, int], by_white: bool):

        def piece_occupied(occupant, piece):
            return occupant and str(occupant) == piece and occupant.is_white == by_white

        if not self.is_valid_square(square):
            raise ValueError("Square position is out of bounds")

        sy, sx = square[1], square[0]

        # Knight
        for d_long in [-2, 2]:
            for d_short in [-1, 1]:
                knight_check_squares = (
                    (sx + d_long, sy + d_short),
                    (sx + d_short, sy + d_long),
                )
                for k_square in knight_check_squares:
                    if not self.is_valid_square(k_square):
                        continue
                    occupant = self.get_piece(k_square)
                    if piece_occupied(occupant, REPR_KNIGHT):
                        return True

        # Sliding Piece
        sliding_directions = {
            "Rook": [(-1, 0), (1, 0), (0, -1), (0, 1)],
            "Bishop": [(-1, -1), (1, 1), (-1, 1), (1, -1)],
        }

        for piece_type, directions in sliding_directions.items():
            if self._raycheck_sliding(square, directions, [piece_type, REPR_QUEEN], by_white):
                return True

        # Pawn 
        pawn_attack_rank = sy + (1 if by_white else -1)
        for df in (-1, 1):
            pawn_sq = (sx + df, pawn_attack_rank)
            if self.is_valid_square(pawn_sq):
                occupant = self.get_piece(pawn_sq)
                # don't return straight away
                if piece_occupied(occupant, REPR_PAWN):
                    return True

        # 4. enemy king (adjacent squares)
        enemy_king = self.get_piece(self.king_position[by_white])
        if enemy_king:
            if square in enemy_king.get_valid_moves(self):
                return True

        return False

    def apply_move(self, move: Move, promotion_piece: str | None = None) -> None:
        fx, fy = move.from_square
        tx, ty = move.to_square

        if move.is_promotion and promotion_piece:
            code_with_color_info = promotion_piece.upper() if move.is_white else promotion_piece.lower()
            promoted_piece = self._create_piece_from_char(code_with_color_info)
            self.board_state[fx][fy] = promoted_piece
        self._move_piece((fx, fy), (tx, ty))

        if move.is_castling:
            rook_from, rook_to = self._get_castling_rook_squares(move.is_white, tx)
            castled_rook = self.get_piece(rook_from)
            if castled_rook:
                castled_rook.move_count += 1
            self._move_piece(rook_from, rook_to)

        if move.captured_piece and move.is_en_passant:
            cx, cy = move.captured_piece.square
            self.board_state[cx][cy] = None

        if str(move.piece) in [REPR_PAWN, REPR_KING, REPR_ROOK]:
            move.piece.move_count += 1

        if str(move.piece) == REPR_KING:
            self.king_position[move.is_white] = (tx, ty)

    def undo_move(self, move: Move) -> None:
        fx, fy = move.from_square
        tx, ty = move.to_square

        if move.is_promotion:
            self.board_state[tx][ty] = move.piece
        self._move_piece((tx, ty), (fx, fy))

        if move.is_castling:
            rook_from, rook_to = self._get_castling_rook_squares(move.is_white, tx)
            castled_rook = self.get_piece(rook_to)
            if castled_rook:
                castled_rook.move_count -= 1
            self._move_piece(rook_to, rook_from)

        if move.captured_piece:
            cx, cy = move.captured_piece.square
            self.board_state[cx][cy] = move.captured_piece

        if str(move.piece) in [REPR_PAWN, REPR_KING, REPR_ROOK]:
            move.piece.move_count -= 1

        if str(move.piece) == REPR_KING:
            self.king_position[move.is_white] = (fx, fy)

    # this returns the rook's from and to squares for castling
    def _get_castling_rook_squares(self, is_white, tx: int):
        fy = 0 if is_white else 7

        if tx == 6:
            return (7, fy), (5, fy)

        if tx == 2:
            return (0, fy), (3, fy)

        raise ValueError("Invalid castling move")

    # ignore color
    def _move_piece(self, from_square, to_square):
        if not self.is_valid_square(from_square) or not self.is_valid_square(to_square):
            raise ValueError("Move squares are out of bounds")
        piece = self.get_piece(from_square)
        if piece is not None: 
            piece.square = to_square
        self.board_state[to_square[0]][to_square[1]] = piece
        self.board_state[from_square[0]][from_square[1]] = None

    def _reset_square(self, square):
        if not self.is_valid_square(square):
            raise ValueError("This square is out of bounds and cannot be reset")
        self.board_state[square[0]][square[1]] = None

    def _set_piece(self, piece: Piece):
        if not self.is_valid_square(piece.square):
            raise ValueError("Piece is out of bounds")
        self.board_state[piece.square[0]][piece.square[1]] = piece
    
    def _create_piece_from_char(self, char: str) -> Piece:
        is_white = char.isupper()
        piece_type = char.lower()

        if piece_type in PIECE_MAPPING:
            return PIECE_MAPPING[piece_type](is_white, [0, 0])  # Placeholder square; will be set later
        else:
            raise ValueError(f"Invalid piece character: {char}")

    def _raycheck_sliding(self, square, directions, pieces: list[str], is_white):
        for dx, dy in directions:
            for i in range(1, 8):
                new_square = (square[0] + i * dx, square[1] + i * dy)
                if not self.is_valid_square(new_square):
                    break

                occupant = self.get_piece(new_square)

                if occupant is None:
                    continue
                
                if occupant.is_white == is_white and str(occupant) in pieces:
                        return True
                
                break

        return False