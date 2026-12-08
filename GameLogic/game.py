from GameLogic.Pieces.piece import Piece
from GameLogic.board import ChessBoard
from GameLogic.constant import (
    CODE_BISHOP, 
    CODE_KNIGHT, 
    CODE_QUEEN, 
    CODE_ROOK,
    DRAW_BY_50_MOVES_RULE,
    FIVEFOLD_REPETITION,
    IN_PROGRESS, 
    BLACK_WIN,
    INSUFFICIENT_MATERIAL,
    STARTING_FEN,
    THREEFOLD_REPETITION,
    WHITE_WIN,
    STALEMATE,
    DRAW_BY_75_MOVES_RULE,
    REPR_KING, 
    REPR_PAWN, 
    REPR_ROOK,
    REPR_QUEEN
)
from GameLogic.move import Move

class Game:
    def __init__(self):
        self.board = ChessBoard()
        self.move_history = []
        self.to_move = True  # True for white's turn, False for black's turn
        self.half_move_counter = 0
        self.game_state = IN_PROGRESS
        self.position_count = {}

        self.load_FEN()
        self.position_count[self.get_position_key()] = 1

    def load_FEN(self, fen: str = STARTING_FEN):
        parts = fen.split(" ")
        piece_placement = parts[0]
        self.board.load_FEN_pieces(piece_placement)

        active_color = parts[1]
        if parts[1] not in ("w", "b"):
            raise ValueError("Invalid active color")
        self.to_move = True if active_color.lower() == "w" else False

        if len(parts) != 6:
            raise ValueError("FEN must contain exactly 6 fields")

        castling_rights = parts[2]
        if len(castling_rights) > 4:
            raise ValueError("More than 4 castling rights cannot exist")

        for king_square in self.board.king_position.values():
            king = self.board.get_piece(king_square)
            if king:
                king.move_count = 1

        if castling_rights != "-":
            for right in castling_rights:
                if right.lower() not in ["k", "q"]:
                    raise ValueError("Invalid castling right : Must be one of KQkq")
                for_white = right.isupper()
                king_rank = 0 if for_white else 7
                king = self.board.get_piece((4, king_rank))
                if not king or str(king) != REPR_KING:
                    raise ValueError(f"A king must exist on e{king_rank+1} to add castling rights")
                king.move_count = 0
                if right.lower() == "k":
                    rook_file = 7
                else:
                    rook_file = 0
                rook = self.board.get_piece((king_rank, rook_file))
                if not rook or str(rook) != REPR_ROOK:
                    raise ValueError("A rook must exists on the specified side for castling rights")


        en_passant_target = parts[3]
        if en_passant_target != "-":
            ex, ey = self.board.get_square_from_name(en_passant_target)
            if not self.board.is_valid_square((ex, ey)):
                return False
            occupant = self.board.get_piece((ex, ey))
            if occupant is not None:
                return False
            en_passant_rank = 5 if self.to_move else 2
            if ey != en_passant_rank:
                return False
            pawn_direction = 1 if self.to_move else -1
            pawn = self.board.get_piece((ex, ey+pawn_direction))
            if not pawn or str(pawn) != REPR_PAWN:
                raise ValueError("For the specified en-passant square, a pawn must follow after it")
            if pawn.is_white == self.to_move:
                raise ValueError("En-passant pawn must belong to the opponent")
            from_occupant = self.board.get_piece((ex, ey-pawn_direction))
            if from_occupant is not None:
                raise ValueError("En-passant pawn must have double hopped from empty square")
            last_move = Move(pawn.is_white, (ex, ey-pawn_direction), (ex, ey+pawn_direction), pawn)
            self.move_history.append(last_move)

        halfmoves = parts[4]
        if not 0 <= int(halfmoves) < 100:
            raise ValueError("half move number must be between 0 inclusive and 100 exclusive")

        # Not handling full moves.

    def get_position_key(self):
        white_piece_placement = set()
        black_piece_placement = set()
        castling_rights = set()
        en_passant_square = "-"

        if self.move_history:
            last_move = self.move_history[-1]
            fx, fy = last_move.from_square
            tx, ty = last_move.to_square
            double_pawn_push = (
                str(last_move.piece)==REPR_PAWN 
                and abs(fy-ty)==2
            )
            if double_pawn_push:
                pawn_direction = 1 if self.to_move else -1
                en_passant_square = self.board.get_name_from_square((tx, fy+pawn_direction))

        for is_white, king_square in self.board.king_position.items():
            king = self.board.get_piece(king_square)
            if king and king.move_count == 0:
                king_rank = 0 if is_white else 7
                kingside_rook = self.board.get_piece((7, king_rank))
                if (
                    kingside_rook 
                    and str(kingside_rook) == REPR_ROOK 
                    and kingside_rook.move_count == 0
                    and kingside_rook.is_white == is_white
                ):
                    king_right = "K" if is_white else "k"
                    castling_rights.add(king_right)
                queenside_rook = self.board.get_piece((0, king_rank))
                if (
                    queenside_rook 
                    and str(queenside_rook) == REPR_ROOK 
                    and queenside_rook.move_count == 0
                    and queenside_rook.is_white == is_white
                ):
                    queen_right = "Q" if is_white else "q"
                    castling_rights.add(queen_right)

        for piece in self.board.get_all_pieces():
            if piece.is_white:
                white_piece_placement.add(self.board.get_name_from_square(piece.square))
            else:
                black_piece_placement.add(self.board.get_name_from_square(piece.square))

        return (
            self.to_move,
            frozenset(white_piece_placement),
            frozenset(black_piece_placement),
            frozenset(castling_rights),
            en_passant_square
        )

    def is_insufficient_material(self) -> bool:
        white_pieces: list[str] = []
        black_pieces: list[str] = []

        for piece in self.board.get_all_pieces():
            rep = str(piece)
            if piece.is_white:
                white_pieces.append(rep)
            else:
                black_pieces.append(rep)

        def can_king_get_mated(opponent_pieces: list[str]) -> bool:
            # If the opponent has 2+ pieces or any non-minor piece, mate is possible
            if len(opponent_pieces) >= 2:
                return False
            return not any(p in opponent_pieces for p in (REPR_PAWN, REPR_ROOK, REPR_QUEEN))

        if white_pieces == [REPR_KING]:
            return can_king_get_mated(black_pieces)
        if black_pieces == [REPR_KING]:
            return can_king_get_mated(white_pieces)
        return False

    def is_checkmate(self):
        king_pos = self.board.king_position[self.to_move]
        is_in_check = self.board.is_square_attacked(king_pos, not self.to_move)
        if not is_in_check:
            return False
        king = self.board.get_piece(king_pos)
        if not king:
            raise ValueError("A king must exist on the board")
        valid_moves = king.get_valid_moves(self.board)
        for move in valid_moves:
            if not self.board.is_square_attacked(move, not self.to_move):
                return False
        return True

    def is_stalemate(self):
        king_pos = self.board.king_position[self.to_move]
        is_in_check = self.board.is_square_attacked(king_pos, not self.to_move)
        if is_in_check:
            return False
        candidate_pieces = [piece for piece in self.board.get_all_pieces() if piece.is_white == self.to_move]
        for p in candidate_pieces:
            valid_moves = p.get_valid_moves(self.board)
            fx, fy = p.square
            for m in valid_moves:
                tx, ty = m
                occupant_at_to = self.board.get_piece((tx, ty))
                move = Move(
                is_white=self.to_move,
                from_square=(fx, fy),
                to_square=(tx,ty),
                piece=p,
                captured_piece=occupant_at_to
                )
                # Promotion piece is ignored for non-promotions
                self.board.apply_move(move, "Q")
                square_to_check = king_pos
                if str(p) == REPR_KING:
                    square_to_check = (tx, ty)
                is_covered = self.board.is_square_attacked(square_to_check, not self.to_move)
                self.board.undo_move(move)

                if not is_covered:
                    return False
            if str(p) == REPR_KING and p.move_count == 0:
                to_castle_short = (fx+2, fy)
                to_castle_long = (fx-2, fy)
                if self._valid_castling(p, to_castle_long) or self._valid_castling(p, to_castle_short):
                    return False
            if str(p) == REPR_PAWN:
                direction = 1 if self.to_move else -1
                to_en_passant_left = (fx-1, fy+direction)
                to_en_passant_right = (fx+1, fy+direction)
                if self._valid_en_passant(p, to_en_passant_left) or self._valid_en_passant(p, to_en_passant_right):
                    return False
        return True

    def determine_move_legality(
            self,
            from_square_name: str,
            to_square_name:str,
            promotion_piece:str|None=None
    ): 
        if self.game_state != IN_PROGRESS:
            return False

        fx, fy = self.board.get_square_from_name(from_square_name)
        tx, ty = self.board.get_square_from_name(to_square_name)

        is_en_passant = False
        is_castling = False
        is_promotion = False
        captured_piece = None

        if (fx, fy) == (tx, ty):
            return False

        if not self.board.is_valid_square((fx, fy)) or not self.board.is_valid_square((tx, ty)):
            return False

        occupant_at_from = self.board.get_piece((fx, fy))
        occupant_at_to = self.board.get_piece((tx, ty))

        if not occupant_at_from or occupant_at_from.is_white != self.to_move:
            return False

        if occupant_at_to:
            if occupant_at_to.is_white == self.to_move:
                return False
            else:
                captured_piece = occupant_at_to

        # MOVEMENT RULES
        piece_valid_moves = occupant_at_from.get_valid_moves(self.board)
        if (tx, ty) not in piece_valid_moves:
            if self._valid_en_passant(occupant_at_from, (tx, ty)):
                is_en_passant = True
                cx, cy = tx, fy
                captured_piece = self.board.get_piece((cx, cy))
            elif self._valid_castling(occupant_at_from, (tx, ty)):
                is_castling = True
            else:    
                return False

        # PROMOTION
        promotion_rank = 7 if occupant_at_from.is_white else 0
        if ty == promotion_rank and str(occupant_at_from) == REPR_PAWN:
            if (
                not promotion_piece or 
                promotion_piece not in [CODE_KNIGHT, CODE_BISHOP, CODE_ROOK, CODE_QUEEN]
                ):
                return False
            is_promotion = True
        elif promotion_piece is not None:
            return False

        move = Move(
            is_white=self.to_move,
            from_square=(fx, fy),
            to_square=(tx,ty),
            piece=occupant_at_from,
            captured_piece=captured_piece,
        )

        move.is_castling = is_castling
        move.is_en_passant = is_en_passant
        move.is_promotion = is_promotion

        if not is_castling:
            self.board.apply_move(move, promotion_piece)
            king_pos = self.board.king_position[self.to_move]
            if str(occupant_at_from) == REPR_KING:
                king_pos = (tx, ty)
            is_in_check = self.board.is_square_attacked(king_pos, not self.to_move)
            self.board.undo_move(move)

            if is_in_check:
                return False

        return move

    def undo_move(self):
        if not self.move_history:
            raise ValueError("Cannot undo a move when no moves have been played yet")

        position_key = self.get_position_key()
        self.position_count[position_key] = self.position_count.get(position_key, 0) - 1
        if self.position_count[position_key] == 0:
            del self.position_count[position_key]
        last_move = self.move_history.pop()
        self.board.undo_move(last_move)
        self.to_move = not self.to_move
        self.half_move_counter -= 1
        self.game_state = IN_PROGRESS
    
    def play_move(
            self,
            from_square_name: str,
            to_square_name:str,
            promotion_piece:str|None=None
    ): 
        if self.game_state != IN_PROGRESS:
            raise ValueError("The game is finished")
        move = self.determine_move_legality(from_square_name, to_square_name, promotion_piece)
        if not move:
            raise ValueError("This move is invalid")
        self.board.apply_move(move, promotion_piece)
        self.move_history.append(move)
        if move.captured_piece or str(move.piece) == REPR_PAWN:
            self.half_move_counter = 0
        else:
            self.half_move_counter += 1
        self.to_move = not self.to_move
        position_key = self.get_position_key()
        self.position_count[position_key] = self.position_count.get(position_key, 0) + 1

        if self.position_count[position_key] >= 5:
            self.game_state = FIVEFOLD_REPETITION

        elif self.is_checkmate():
            if self.to_move:
                self.game_state = BLACK_WIN
            else:
                self.game_state = WHITE_WIN

        elif self.is_stalemate():
            self.game_state = STALEMATE

        elif self.is_insufficient_material():
            self.game_state = INSUFFICIENT_MATERIAL

        elif self.half_move_counter == 150:
            self.game_state = DRAW_BY_75_MOVES_RULE

    def draw_present(self):
        if self.game_state != IN_PROGRESS:
            return (False, "")

        if self.half_move_counter == 100:
            return (True, DRAW_BY_50_MOVES_RULE)

        for pk, repetition in self.position_count.items():
            if repetition == 3 and self.get_position_key() == pk:
                return (True, THREEFOLD_REPETITION)

    def claim_draw(self):
        draw = self.draw_present()
        if draw[0]:
            self.game_state = draw[1]

    def reset(self):
        self.to_move = True
        self.game_state = IN_PROGRESS
        self.load_FEN()
        self.half_move_counter = 0
        self.move_history = []
        self.position_count = {}

    def _valid_en_passant(self, occupant_at_from: Piece, to_square: tuple[int, int]):
        fx, fy = occupant_at_from.square
        tx, ty = to_square
        if not self.board.is_valid_square((fx, fy)):
            return False
        if not self.board.is_valid_square(to_square):
            return False
        if str(occupant_at_from) != REPR_PAWN:
            return False
        occupant_at_to = self.board.get_piece(to_square)
        if occupant_at_to is not None:
            return False
        en_passant_from_rank = 4 if self.to_move else 3
        en_passant_to_rank = 5 if self.to_move else 2
        if fy != en_passant_from_rank or ty != en_passant_to_rank:
            return False
        if abs(tx-fx) != 1:
            return False
        cx, cy = tx, fy
        captured_piece = self.board.get_piece((cx, cy))
        if not captured_piece or str(captured_piece) != REPR_PAWN:
            return False
        if captured_piece.is_white == self.to_move:
            return False
        if not self.move_history:
            return False
        last_move = self.move_history[-1]
        # Second condition ensure double push
        if last_move.piece is not captured_piece:
            return False
        if abs(last_move.to_square[1] - last_move.from_square[1]) != 2:
            return False
        return True

    def _valid_castling(self, occupant_at_from: Piece, to_square: tuple[int, int]):
        fx, fy = occupant_at_from.square
        tx, ty = to_square
        if not self.board.is_valid_square((fx, fy)):
            return False
        if not self.board.is_valid_square(to_square):
            return False
        if str(occupant_at_from) != REPR_KING:
            return False
        occupant_at_to = self.board.get_piece(to_square)
        if occupant_at_to is not None:
            return False
        castling_rank = 0 if self.to_move else 7
        if fy != ty:
            return False
        if fy != castling_rank:
            return False
        if occupant_at_from.move_count != 0:
            return False
        if fx != 4:
            return False
        if tx not in (2, 6):
            return False
        rook_from_square, rook_to_square = self.board._get_castling_rook_squares(self.to_move, tx)
        rook = self.board.get_piece(rook_from_square)
        if not rook:
            return False
        if rook.is_white != self.to_move:
            return False
        if str(rook) != REPR_ROOK:
            return False
        if rook.move_count != 0:
            return False

        if self.board.is_square_attacked(
            occupant_at_from.square, not self.to_move
        ):
            return False

        in_between_squares = [rook_to_square, (tx, ty)]
        for square in in_between_squares:
            if self.board.get_piece(square) is not None:
                return False
            elif self.board.is_square_attacked(square, not self.to_move):
                return False
        if tx == 2:
            if self.board.get_piece((1, fy)) is not None:
                return False
        
        return True

if __name__ == "__main__":
    game = Game()

    game.play_move("b1", "c3")
    game.play_move("b8", "c6")
    game.play_move("c3", "b1")
    game.play_move("c6", "b8")

    game.play_move("b1", "c3")
    game.play_move("b8", "c6")
    game.play_move("c3", "b1")
    game.play_move("c6", "b8")

    game.claim_draw()

    print(game.game_state)