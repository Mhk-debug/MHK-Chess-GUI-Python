STARTING_FEN = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"

REPR_PAWN = "Pawn"
REPR_KNIGHT = "Knight"
REPR_BISHOP = "Bishop"
REPR_ROOK = "Rook"
REPR_QUEEN = "Queen"
REPR_KING = "King"

CODE_PAWN = "p"
CODE_KNIGHT = "n"
CODE_BISHOP = "b"
CODE_ROOK = "r"
CODE_QUEEN = "q"
CODE_KING = "k"

REPR_TO_PIECE_CODE = {
    REPR_PAWN: CODE_PAWN,
    REPR_BISHOP: CODE_BISHOP,
    REPR_KING: CODE_KING,
    REPR_KNIGHT: CODE_KNIGHT,
    REPR_ROOK: CODE_ROOK,
    REPR_QUEEN: CODE_QUEEN
}

CODE_TO_SYMBOL = {
    "k": "\u2654",  # ♔ Black King
    "q": "\u2655",  # ♕ Black Queen
    "r": "\u2656",  # ♖ Black Rook
    "b": "\u2657",  # ♗ Black Bishop
    "n": "\u2658",  # ♘ Black Knight
    "p": "\u2659",  # ♙ Black Pawn
    "K": "\u265A",  # ♚ White King
    "Q": "\u265B",  # ♛ White Queen
    "R": "\u265C",  # ♜ White Rook
    "B": "\u265D",  # ♝ White Bishop
    "N": "\u265E",  # ♞ White Knight
    "P": "\u265F",  # ♟ White Pawn
}

IN_PROGRESS = "In progress"
WHITE_WIN = "White won"
BLACK_WIN = "Black won"
STALEMATE = "Stalemate"
DRAW_BY_50_MOVES_RULE = "50 moves rule (claim)"
DRAW_BY_75_MOVES_RULE = "75 moves rule"
INSUFFICIENT_MATERIAL = "Insufficient checkmating material"
THREEFOLD_REPETITION = "3-fold repetition (claim)"
FIVEFOLD_REPETITION = "5-fold repetition (claim)"