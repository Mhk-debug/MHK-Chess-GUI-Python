from GameLogic.Pieces.knight import Knight
from GameLogic.Pieces.pawn import Pawn
from GameLogic.Pieces.rook import Rook
from GameLogic.Pieces.bishop import Bishop
from GameLogic.Pieces.queen import Queen
from GameLogic.Pieces.king import King

from GameLogic.constant import (
    CODE_BISHOP,
    CODE_KING,
    CODE_KNIGHT,
    CODE_PAWN,
    CODE_QUEEN,
    CODE_ROOK
)

PIECE_MAPPING = {
    CODE_PAWN: Pawn,
    CODE_ROOK: Rook,
    CODE_KNIGHT: Knight,
    CODE_BISHOP: Bishop,
    CODE_QUEEN: Queen,
    CODE_KING: King
}
