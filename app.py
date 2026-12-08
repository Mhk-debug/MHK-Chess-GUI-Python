import math
from pathlib import Path

import customtkinter as ctk

from GameLogic.constant import BLACK_WIN, DRAW_BY_50_MOVES_RULE, DRAW_BY_75_MOVES_RULE, FIVEFOLD_REPETITION, IN_PROGRESS, INSUFFICIENT_MATERIAL, REPR_PAWN, THREEFOLD_REPETITION, WHITE_WIN
from GameLogic.game import Game
from board_gui import ChessBoardGUI
from game_finished_modal import GameFinishedToplevelWindow
from game_panel_gui import GamePanelGUI
from promotion_modal import PromotionToplevelWindow
from PIL import Image, ImageTk

base_dir = Path(__file__).resolve().parent

class ChessApp(ctk.CTk):
    
    asset_path = base_dir / "assets"

    def __init__(self, fen=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        ctk.CTkLabel(
            self,
            text="Min Hein Ko's Chess (Python GUI)",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=("gray35", "gray70"),
        ).pack(padx=12, pady=(20, 10), anchor="center")
        
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(padx=20, pady=(10, 15))
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_columnconfigure(1, weight=0, minsize=340)
        self.dark_color = "#B58863"

        self.piece_images = {}
        self.load_images()
        
        # board
        self.board_gui = ChessBoardGUI(
            self.main_frame,
            square_dark=self.dark_color,
            on_move=self.handle_move,
            piece_images=self.piece_images,
        )
        self.board_gui.grid(row=0, column=0, padx=(20, 10), pady=20)
        self.game = Game()
        if fen: self.game.load_FEN(fen)
        self.board_gui.draw_board(self.game.board)

        # game panel
        self.game_panel = GamePanelGUI(
            self.main_frame,
            initial_dark_color=self.dark_color,
            update_square_color=self.on_dark_color_change,
            on_reset=self.reset,
            on_undo=self.undo_move
        )
        self.game_panel.grid(row=0, column=1, sticky="nsew", padx=(10, 20), pady=20)

        self.promotion_dialog = None

        self.game_finish_dialog = None

        self.bottom_row = ctk.CTkFrame(self, fg_color="transparent", height=10)
        self.bottom_row.columnconfigure(0, weight=1)
        self.bottom_row.columnconfigure(1, weight=1)
        self.bottom_row.pack(padx=20, pady=(0, 10), fill="x")

        self.error = ctk.StringVar(value="")
        self.error_label = ctk.CTkLabel(
            self.bottom_row,
            textvariable=self.error,
            text_color=("#B91C1C", "#F87171"),
            font=ctk.CTkFont(size=15, weight="bold"),
            wraplength=360,
        )
        self.error.trace_add("write", self._on_error_changed)
        # Hide initially until an error exists
        self.error_label.grid_forget()

        self.claim_draw_btn = ctk.CTkButton(
            self.bottom_row,
            text="Claim Draw",
            height=36,
            fg_color=("gray75", "gray28"),
            hover_color=("gray65", "gray36"),
            text_color=("#111111", "#F3F4F6"),
            command=self.claim_draw,
        )
        self.claim_draw_btn.grid_forget()

    def on_dark_color_change(self, color):
        self.dark_color = color
        self.board_gui.square_dark = color
        self.board_gui.draw_board(self.game.board)

    def load_images(self):
        for side in ["b", "w"]:
            for piece in ["K", "N", "B", "Q", "R", "P"]:
                icon_path = self.asset_path/f"{side}{piece}.png"
                pil_img = Image.open(icon_path)
                pil_img = pil_img.resize(
                    (50, 50), 
                    Image.Resampling.LANCZOS,
                )
                self.piece_images[f"{side}{piece}"] = ImageTk.PhotoImage(pil_img)

    def undo_move(self):
        try:
            self.game.undo_move()
            self.error.set("")
            self.refresh_ui()
        except Exception as e:
            self.error.set(str(e))

    def reset(self):
        self.game.reset()
        self.error.set("")
        self.refresh_ui()

    def refresh_ui(self):
        self._determine_draw_claim_present()
        self.board_gui.draw_pieces(self.game.board)
        move_count = math.ceil(len(self.game.move_history) / 2)
        self.game_panel.move_count_label.configure(text=str(move_count))
        self.game_panel.undo_btn.configure(state="normal" if move_count != 0 else "disabled")
        if self.game.game_state != IN_PROGRESS:
            self.show_game_finish_dialog()

    def show_promotion_dialog(self, on_select):
        if self.promotion_dialog is None or not self.promotion_dialog.winfo_exists():
            self.promotion_dialog = PromotionToplevelWindow(
                self,
                is_white=self.game.to_move,
                on_select=on_select,
                piece_images=self.piece_images
            )
        else:
            self.promotion_dialog.focus()

    def show_game_finish_dialog(self):
        if self.game_finish_dialog is None or not self.game_finish_dialog.winfo_exists():
            reason_text = ""
            if self.game.game_state in [BLACK_WIN, WHITE_WIN]:
                reason_text = f"{"White" if not self.game.to_move else "Black"} has won via checkmate"
            elif self.game.game_state in [THREEFOLD_REPETITION, FIVEFOLD_REPETITION]:
                reason_text = f"The exact same position has repeated multiple times"
            elif self.game.game_state == INSUFFICIENT_MATERIAL:
                reason_text = f"There is not enough material on the board to force a checkmate"
            elif self.game.game_state in [DRAW_BY_50_MOVES_RULE, DRAW_BY_75_MOVES_RULE]:
                reason_text = f"No pawn moves or captures have occured in either: 50 moves (draw by claim), or 75 moves (automatic draw)"
            self.game_finish_dialog = GameFinishedToplevelWindow(
                self,
                outcome_title=self.game.game_state,
                reason_text=reason_text,
                move_count=len(self.game.move_history)//2,
                on_new_game=self.reset
            )
        else:
            self.game_finish_dialog.focus()

    def handle_move(self, start, end):
        try:
            start_sq_name = self.game.board.get_name_from_square(start)
            end_sq_name = self.game.board.get_name_from_square(end)
            piece = self.game.board.get_piece(start)

            # piece already exist at this point
            is_promotion = (
                end[1] in [0, 7]
                and piece is not None
                and str(piece) == REPR_PAWN
                and end in piece.get_valid_moves(self.game.board)
                and piece.is_white == self.game.to_move
            )
            if is_promotion:        
                def promote_pawn(code):
                    self.game.play_move(start_sq_name, end_sq_name, code)
                    self.error.set("")
                    self.refresh_ui()

                self.show_promotion_dialog(promote_pawn)
                return None
            else:
                self.game.play_move(start_sq_name, end_sq_name)

            self.refresh_ui()
            self.error.set("")
            return True
        except Exception as e:
            self.error.set(str(e))
            return False

    def claim_draw(self):
        self.game.claim_draw()
        self.refresh_ui()

    def _determine_draw_claim_present(self):
        if self.game.draw_present():
            if not self.claim_draw_btn.winfo_manager():
                self.claim_draw_btn.grid(column=0, row=0, padx=(12, 0), pady=12, sticky="w")
        else:
            if self.claim_draw_btn.winfo_manager():
                self.claim_draw_btn.grid_forget()

    def _on_error_changed(self, *_args):
        message = self.error.get().strip()
        if message:
            if not self.error_label.winfo_manager():
                self.error_label.grid(column=1, row=0, padx=(0, 12), sticky="e")
        else:
            if self.error_label.winfo_manager():
                self.error_label.grid_forget()

if __name__ == "__main__":
    app = ChessApp()
    app.mainloop()