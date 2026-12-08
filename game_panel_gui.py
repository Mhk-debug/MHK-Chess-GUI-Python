from tkinter import colorchooser

import customtkinter as ctk

try:
    from CTkColorPicker import AskColor
    HAS_CTK_COLOR_PICKER = True
except ImportError:
    HAS_CTK_COLOR_PICKER = False

class GamePanelGUI(ctk.CTkFrame):

    DARK_DEFAULT = "#B58863"

    def __init__(self, 
                parent, 
                on_undo=lambda s, e: None,
                on_reset=lambda: None,
                update_square_color=lambda sc: None, 
                initial_dark_color: str = DARK_DEFAULT,
                move_count = 0,
                width: int = 330
            ):
        super().__init__(parent, width=width, corner_radius=12)

        self.move_count = move_count
        self.on_undo = on_undo
        self.on_reset = on_reset
        self.dark_color = initial_dark_color
        self.update_square_color = update_square_color

        ctk.CTkLabel(
            self,
            text="Game Controls",
            font=ctk.CTkFont(size=17, weight="bold"),
        ).pack(padx=16, pady=(16, 10), anchor="w")

        # 1. Move Count Card
        stats_card = ctk.CTkFrame(self, corner_radius=10)
        stats_card.pack(fill="x", padx=14, pady=6)

        ctk.CTkLabel(
            stats_card,
            text="Moves Played",
            font=ctk.CTkFont(size=12),
            text_color=("gray35", "gray70"),
        ).pack(padx=12, pady=(10, 2), anchor="w")

        self.move_count_label = ctk.CTkLabel(
            stats_card,
            text="0",
            font=ctk.CTkFont(size=24, weight="bold"),
        )
        self.move_count_label.pack(padx=12, pady=(0, 10), anchor="w")

        # 2. Dark Square Color Wheel Section
        theme_card = ctk.CTkFrame(self, corner_radius=10)
        theme_card.pack(fill="x", padx=14, pady=6)

        ctk.CTkLabel(
            theme_card,
            text="Dark Square Color",
            font=ctk.CTkFont(size=12),
            text_color=("gray35", "gray70"),
        ).pack(padx=12, pady=(10, 6), anchor="w")

        color_row = ctk.CTkFrame(theme_card, fg_color="transparent")
        color_row.pack(fill="x", padx=12, pady=(0, 10))

        self.swatch_btn = ctk.CTkButton(
            color_row,
            text="",
            width=34,
            height=34,
            corner_radius=8,
            fg_color=self.dark_color,
            hover_color=self.dark_color,
            border_width=2,
            border_color=("gray50", "gray60"),
            command=self.open_color_wheel,
        )
        self.swatch_btn.pack(side="left", padx=(0, 8))

        # 3. Undo and Reset Buttons
        actions_card = ctk.CTkFrame(self, fg_color="transparent")
        actions_card.pack(fill="x", padx=14, pady=(12, 16))

        self.undo_btn = ctk.CTkButton(
            actions_card,
            text="Undo Move",
            height=36,
            fg_color=("gray75", "gray28"),
            hover_color=("gray65", "gray36"),
            text_color=("#111111", "#F3F4F6"),
            command=self._handle_undo,
        )
        self.undo_btn.pack(fill="x", pady=(0, 8))

        self.reset_btn = ctk.CTkButton(
            actions_card,
            text="Reset Game",
            height=36,
            fg_color="#A63A3A",
            hover_color="#872C2C",
            command=self._handle_reset,
        )
        self.reset_btn.pack(fill="x")

    def set_dark_color(self, hex_color: str):
        self.dark_color = hex_color
        self.swatch_btn.configure(fg_color=hex_color, hover_color=hex_color)

    def open_color_wheel(self):
        chosen = None
        if HAS_CTK_COLOR_PICKER:
            picker = AskColor(initial_color=self.dark_color)
            chosen = picker.get()
        else:
            _, chosen = colorchooser.askcolor(
                color=self.dark_color,
                title="Choose Dark Square Color",
                parent=self.winfo_toplevel(),
            )

        if chosen:
            self.set_dark_color(chosen)
            if callable(self.update_square_color):
                self.update_square_color(chosen)

    def _handle_undo(self):
        if callable(self.on_undo):
            self.on_undo()

    def _handle_reset(self):
        if callable(self.on_reset):
            self.on_reset()