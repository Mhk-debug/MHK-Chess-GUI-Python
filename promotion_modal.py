import customtkinter as ctk
from GameLogic.constant import CODE_BISHOP, CODE_KNIGHT, CODE_QUEEN, CODE_ROOK

class PromotionToplevelWindow(ctk.CTkToplevel):
    PIECE_OPTIONS = [
        (CODE_QUEEN, "Queen"),
        (CODE_ROOK, "Rook"),
        (CODE_KNIGHT, "Knight"),
        (CODE_BISHOP, "Bishop"),
    ]

    def __init__(
            self, 
            parent,
            piece_images,
            is_white: bool,
            on_select=None, 
            *args, 
            **kwargs
        ):
        super().__init__(parent, *args, **kwargs)
        self.promotion_piece = CODE_QUEEN
        self.is_white = is_white
        self.piece_images = piece_images
        self.on_select = on_select
        self.resizable(False, False)
        self.transient(parent)
        self.title("Promote Pawn")
        self.after(10, self.grab_set)
        self.protocol("WM_DELETE_WINDOW", self._on_cancel_or_default)

        header_text = "Choose Promotion Piece (White)" if is_white else "Choose Promotion Piece (Black)"
        ctk.CTkLabel(
            self,
            text=header_text,
            font=ctk.CTkFont(size=15, weight="bold"),
        ).pack(padx=16, pady=(14, 10))

        button_row = ctk.CTkFrame(self, fg_color="transparent")

        button_row.pack(padx=8, pady=(0, 8))
        for col_idx, (code, text) in enumerate(self.PIECE_OPTIONS):
            img = self.piece_images.get(f"{"w" if self.is_white else "b"}{code.upper()}")
            btn = ctk.CTkButton(
                button_row,
                text="" if img else text,
                image=img,
                width=76,
                height=84,
                corner_radius=10,
                fg_color=("#EAECEF", "#2B2D31"),
                hover_color=("#D0D7DE", "#3E424A"),
                text_color=("#111111", "#F3F4F6"),
                font=ctk.CTkFont(size=13, weight="bold"),
                command=lambda c=code: self._choose(c),
            )
            btn.grid(row=0, column=col_idx, padx=6)

            ctk.CTkLabel(
                button_row,
                text=text,
                font=ctk.CTkFont(size=11),
                text_color=("gray35", "gray70"),
            ).grid(row=1, column=col_idx, pady=(4, 0))

        self._center_on_parent(parent)

    def _center_on_parent(self, parent):
        self.update_idletasks()
        px = parent.winfo_rootx()
        py = parent.winfo_rooty()
        pw = parent.winfo_width()
        ph = parent.winfo_height()
        dw = self.winfo_reqwidth()
        dh = self.winfo_reqheight()

        x = px + max(0, (pw - dw) // 2)
        y = py + max(0, (ph - dh) // 2)
        self.geometry(f"+{x}+{y}")

    def _choose(self, piece_code: str):
        self._chosen_piece = piece_code
        self.grab_release()
        self.destroy()
        if callable(self.on_select):
            self.on_select(piece_code)

    def _close_only(self):
        self._release_and_destroy()

    def _on_cancel_or_default(self):
        self._choose(CODE_QUEEN)