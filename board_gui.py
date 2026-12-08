import customtkinter as ctk

from GameLogic.board import ChessBoard
from GameLogic.constant import REPR_TO_PIECE_CODE

class ChessBoardGUI(ctk.CTkFrame):

    def __init__(self, 
                parent,
                piece_images, 
                square_dark = "#B58863",
                on_move=lambda s, e: None, 
                square_size=50,
                *args,
                **kwargs
            ):
        super().__init__(parent, *args, **kwargs)

        self.on_move = on_move
        self.square_size = square_size
        self.board_size = self.square_size * 8
        self.piece_images = piece_images
        self.canvas = ctk.CTkCanvas(
            self, 
            width=self.board_size, 
            height=self.board_size
        )
        self.square_light = "#F0D9B5"
        self.square_dark = square_dark
        self.canvas.bind("<Button-1>", self.on_mouse_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_release)
        self.selected_square = None
        self.canvas.pack()
        self.piece_items = {}

    def draw_board(self, board: ChessBoard):
        for row in range(8):
            for col in range(8):

                x1 = col * self.square_size
                y1 = row * self.square_size

                x2 = x1 + self.square_size
                y2 = y1 + self.square_size

                color = self.square_light if (row + col) % 2 == 0 else self.square_dark

                self.canvas.create_rectangle(
                    (x1, y1, x2, y2),
                    fill=color,
                    outline=""
                )
        self.draw_pieces(board)

    def square_to_pixel(self, x, y):
        pixel_x = x * self.square_size
        pixel_y = (7-y) * self.square_size

        return pixel_x, pixel_y

    def pixel_to_square(self, pixel_x, pixel_y):
        x = pixel_x // self.square_size
        y = 7 - pixel_y // self.square_size

        if 0 <= x < 8 and 0 <= y < 8:
            return x, y

        return None

    def on_mouse_down(self, event):
        self.selected_square = self.pixel_to_square(event.x, event.y)

    def on_mouse_drag(self, event):
        x = event.x
        y = event.y
        selected_piece = self.piece_items.get(self.selected_square)
        if selected_piece:
            self.canvas.tag_raise(selected_piece)
            self.canvas.coords(selected_piece, x, y)

    def on_mouse_release(self, event):
        end_square = self.pixel_to_square(event.x, event.y)
        selected_piece = self.piece_items.get(self.selected_square)
        if selected_piece:
            board_action = self.on_move(
                self.selected_square, 
                end_square
            )
            if not board_action:
                starting_coords = self.square_to_pixel(self.selected_square[0], self.selected_square[1])
                start_x = starting_coords[0] + self.square_size // 2
                start_y = starting_coords[1] + self.square_size // 2
                if starting_coords:
                    self.canvas.coords(selected_piece, start_x, start_y)

    def draw_pieces(self, board: ChessBoard):
        for id in self.piece_items.values():
            self.canvas.delete(id)
        self.piece_items = {}
        for rank in range(8):
            row = 7-rank
            for file in range(8):
                piece = board.get_piece((file, rank))
                if not piece:
                    continue
                side = "w" if piece.is_white else "b"
                piece_code = REPR_TO_PIECE_CODE[str(piece)].upper()
                image_x = file * self.square_size + self.square_size // 2
                image_y = row * self.square_size + self.square_size //2
                image_id = self.canvas.create_image(
                            image_x, image_y,
                            image=self.piece_images[f"{side}{piece_code}"],
                            tags=("piece",)
                        )
                self.piece_items[(file, rank)] = image_id
