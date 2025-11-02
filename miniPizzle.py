# mini_puzzle.py
# Tkinter + Pillow 3x3
# Features: open image, slice into 3x3 tiles, shuffle, swap by two clicks, move counter, win detection

"""
Mini Puzzle - Game Description

Mini Puzzle is a delightful image puzzle game designed for players of all ages
who enjoy relaxing yet brain-teasing challenges. Choose any picture you like,
watch it transform into a 3×3 grid, and test your observation skills by swapping
tiles to restore the full image. With its colorful design, smooth gameplay, and
move counter to track your progress, Mini Puzzle offers a satisfying mix of fun
and logic. Perfect for students, casual gamers, and anyone looking for a short,
creative break, it’s simple to play but surprisingly addictive!
"""

import random
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk

GRID = 3           # 3x3 puzzle grid
TILE_SIZE = 150    # Size of each tile (pixels)
BOARD_SIZE = GRID * TILE_SIZE  # Canvas total size

class MiniPuzzleApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Mini Puzzle (3×3)")
        self.root.resizable(False, False)

        # --- Top control panel ---
        toolbar = tk.Frame(root, pady=6)
        toolbar.pack()

        self.open_btn = tk.Button(toolbar, text="Open Image…", command=self.open_image)
        self.open_btn.grid(row=0, column=0, padx=4)

        self.shuffle_btn = tk.Button(toolbar, text="Shuffle", state=tk.DISABLED, command=self.shuffle_tiles)
        self.shuffle_btn.grid(row=0, column=1, padx=4)

        self.reset_btn = tk.Button(toolbar, text="Reset", state=tk.DISABLED, command=self.reset_board)
        self.reset_btn.grid(row=0, column=2, padx=4)

        self.moves_var = tk.StringVar(value="Moves: 0")
        tk.Label(toolbar, textvariable=self.moves_var).grid(row=0, column=3, padx=12)

        # --- Puzzle board area ---
        self.board = tk.Frame(root, width=BOARD_SIZE, height=BOARD_SIZE, bg="#f2f2f2")
        self.board.pack(padx=8, pady=8)

        # --- Game state data ---
        self.original_image = None     # PIL.Image object
        self.tiles_images = []         # List of PhotoImages for each tile (must hold reference)
        self.correct_order = []        # Correct sequence [0..8]
        self.current_order = []        # Current sequence (length 9, values 0..8)
        self.buttons = []              # List of 9 tile buttons
        self.first_pick_index = None   # Index of first clicked tile (0..8)
        self.moves = 0

        # --- Initialize button layout (placeholders first) ---
        for idx in range(GRID * GRID):
            btn = tk.Button(self.board, width=TILE_SIZE, height=TILE_SIZE, relief="flat", bd=0)
            r, c = divmod(idx, GRID)
            btn.grid(row=r, column=c, padx=1, pady=1)
            btn.config(command=lambda i=idx: self.on_tile_click(i))
            self.buttons.append(btn)

    # --- Select an image ---
    def open_image(self):
        path = filedialog.askopenfilename(title="Choose an image")

        if not path:
            return

        # Open image, crop to square, and resize to BOARD_SIZE
        img = Image.open(path).convert("RGB")
        w, h = img.size
        side = min(w, h)
        left = (w - side) // 2
        top = (h - side) // 2
        img = img.crop((left, top, left + side, top + side)).resize((BOARD_SIZE, BOARD_SIZE), Image.LANCZOS)
        self.original_image = img

        # Slice into 3x3 tiles
        self.slice_image()
        self.reset_board(enable_controls=True)
        self.shuffle_tiles()

    # --- Slice the image into 9 tiles ---
    def slice_image(self):
        self.tiles_images.clear()
        self.correct_order = list(range(GRID * GRID))  # [0..8]
        if self.original_image is None:
            return
        for r in range(GRID):
            for c in range(GRID):
                box = (c * TILE_SIZE, r * TILE_SIZE, (c + 1) * TILE_SIZE, (r + 1) * TILE_SIZE)
                tile = self.original_image.crop(box)
                self.tiles_images.append(ImageTk.PhotoImage(tile))  # Keep reference

    # --- Render the board based on current_order ---
    def render_board(self, highlight_index=None):
        for idx, btn in enumerate(self.buttons):
            if not self.tiles_images:
                btn.config(image="", state=tk.DISABLED)
                continue

            tile_id = self.current_order[idx]
            btn.config(image=self.tiles_images[tile_id], state=tk.NORMAL, bd=2, relief="flat")

            # Highlight the first selected tile
            if highlight_index is not None and highlight_index == idx:
                btn.config(highlightthickness=2, highlightbackground="#2b90ff")
            else:
                btn.config(highlightthickness=0)

    # --- Shuffle tiles randomly ---
    def shuffle_tiles(self):
        if not self.tiles_images:
            return
        # Randomly shuffle until it's different from correct order
        self.current_order = self.correct_order[:]
        while True:
            random.shuffle(self.current_order)
            if self.current_order != self.correct_order:
                break

        self.moves = 0
        self.moves_var.set(f"Moves: {self.moves}")
        self.first_pick_index = None
        self.render_board()

    # --- Reset the board (restore correct order) ---
    def reset_board(self, enable_controls=False):
        if not self.tiles_images:
            return
        self.current_order = self.correct_order[:]
        self.moves = 0
        self.moves_var.set(f"Moves: {self.moves}")
        self.first_pick_index = None
        self.render_board()
        if enable_controls:
            self.shuffle_btn.config(state=tk.NORMAL)
            self.reset_btn.config(state=tk.NORMAL)

    # --- Handle tile click: swap after two clicks ---
    def on_tile_click(self, index):
        if not self.tiles_images:
            return

        # First click: record and highlight
        if self.first_pick_index is None:
            self.first_pick_index = index
            self.render_board(highlight_index=index)
            return

        # Second click: swap with the first (cancel if same tile)
        if index == self.first_pick_index:
            self.first_pick_index = None
            self.render_board()
            return

        # Swap two positions in current_order
        a, b = self.first_pick_index, index
        self.current_order[a], self.current_order[b] = self.current_order[b], self.current_order[a]
        self.first_pick_index = None
        self.moves += 1
        self.moves_var.set(f"Moves: {self.moves}")
        self.render_board()

        # Force update UI before checking for win
        self.root.update_idletasks()

        # Win detection
        if self.current_order == self.correct_order:
            # Delay message slightly so user sees final swap
            self.root.after(100, lambda: messagebox.showinfo("Congrats!", f"Puzzle solved in {self.moves} moves 🎉"))

def main():
    root = tk.Tk()
    app = MiniPuzzleApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
