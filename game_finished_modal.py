import customtkinter as ctk

class GameFinishedToplevelWindow(ctk.CTkToplevel):

    def __init__(
        self,
        parent,
        outcome_title: str,
        reason_text: str,
        move_count: int | None = None,
        on_new_game=None,
    ):
        super().__init__(parent)
        self.on_new_game = on_new_game

        self.title("Game Over")
        self.resizable(False, False)
        self.transient(parent)

        # Acquire modal grab after window mapping is scheduled
        self.after(10, self._safe_grab)
        self.protocol("WM_DELETE_WINDOW", self._close_only)

        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(padx=24, pady=20)

        ctk.CTkLabel(
            container,
            text=outcome_title,
            font=ctk.CTkFont(size=22, weight="bold"),
        ).pack(pady=(0, 6))

        ctk.CTkLabel(
            container,
            text=reason_text,
            font=ctk.CTkFont(size=14),
            text_color=("gray30", "gray75"),
            wraplength=320,
            justify="center",
        ).pack(pady=(0, 12))

        if move_count is not None:
            ctk.CTkLabel(
                container,
                text=f"Total moves: {move_count}",
                font=ctk.CTkFont(size=12),
                text_color=("gray45", "gray60"),
            ).pack(pady=(0, 16))

        actions = ctk.CTkFrame(container, fg_color="transparent")
        actions.pack()

        ctk.CTkButton(
            actions,
            text="Play Again",
            width=120,
            command=self._handle_new_game,
        ).grid(row=0, column=0, padx=6)

        ctk.CTkButton(
            actions,
            text="View Board",
            width=110,
            fg_color=("gray75", "gray28"),
            hover_color=("gray65", "gray36"),
            text_color=("#111111", "#F3F4F6"),
            command=self._close_only,
        ).grid(row=0, column=1, padx=6)

        self._center_on_parent(parent)

    def _safe_grab(self):
        if self.winfo_exists():
            try:
                self.grab_set()
                self.focus_force()
            except Exception:
                pass

    def _release_and_destroy(self):
        if self.winfo_exists():
            try:
                self.grab_release()
            except Exception:
                pass
            self.destroy()

    def _close_only(self):
        self._release_and_destroy()

    def _handle_new_game(self):
        self._release_and_destroy()
        if callable(self.on_new_game):
            self.on_new_game()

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