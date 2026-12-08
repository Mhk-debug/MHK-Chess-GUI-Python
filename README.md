
# Min Hein Ko's Chess (Python GUI)

A desktop chess application built with Python and CustomTkinter, implementing complete FIDE-style chess rules, state validation, FEN loading, and a customizable dark-mode board interface.

![App Screenshot](/assets/preview1.png)
![Second screenshot](/assets/preview2.png)

## Features

### Complete Chess Rules & Move Validation
* **Standard Piece Movement:** Full legal move generation and path-blocking validation for Pawns, Knights, Bishops, Rooks, Queens, and Kings, including pin and self-check prevention.
* **Castling:** Supports both kingside (`O-O`) and queenside (`O-O-O`) castling with proper rook/king movement history and attacked-square checks.
* **En Passant:** Tracks pawn double-step targets and validates diagonal en-passant captures.
* **Pawn Promotion:** Modal promotion dialog allowing promotion to Queen, Rook, Bishop, or Knight upon reaching the back rank.

### Game Termination & Draw Rules
* **Checkmate & Stalemate Detection:** Automatically detects checkmate and stalemate when a player has no legal moves.
* **50-Move & 75-Move Rules:** Tracks half-move clocks since the last pawn push or capture, supporting draw claims at 50 moves and automatic draws at 75 moves.
* **Threefold & Fivefold Repetition:** Detects repeated board positions to allow claiming a draw at 3-fold repetition and enforces an automatic draw at 5-fold repetition.

### Interface & Game Controls
* **FEN String Support:** Load custom board positions, castling rights, active turns, and move clocks directly from Forsyth–Edwards Notation (FEN). Although the GUI does not support a smooth fen import, you can change the fen through the ChessApp class in app.py
* **Move History & Undo:** Step backward through played moves cleanly (`Undo Move`) or start fresh (`Reset Game`).
* **Live Move Counter:** Tracks total moves played in real time.
* **Board Customization:** Interactive color picker (`Dark Square Color`) to customize dark square colors on the fly.

## Tech Stack
* **Language:** Python 3.10+
* **GUI Framework:** CustomTkinter (`customtkinter`)
* **Image Handling:** Pillow (`PIL`)

## Installation & Setup

1. **Clone the repository:**
```bash
   git clone [https://github.com/your-username/your-repo-name.git](https://github.com/your-username/your-repo-name.git)
   cd your-repo-name
```

2. **Install dependencies:**
```bash
pip install customtkinter pillow CTkColorPicker

```


*(Note: If `CTkColorPicker` is not installed, the color picker falls back to Tkinter's built-in `colorchooser`.)*
3. **Run the application:**
```bash
python app.py

```



## Usage

* **Move Pieces:** Click a piece of the active color to select it, then click a valid destination square.
* **Promote a Pawn:** Move a pawn to the 8th (White) or 1st (Black) rank and choose a piece from the popup dialog.
* **Undo / Reset:** Use the **Undo Move** button in the **Game Controls** panel to revert the previous move, or **Reset Game** to return to the starting position.
* **Customize Theme:** Click the color swatch under **Dark Square Color** to pick a new board color.

