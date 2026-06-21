"""Aplicatie 2D de sah cu scor calculat din piesele capturate.

Rulare:
    python chess_game.py

Aplicatia foloseste doar biblioteca standard Python (tkinter), deci nu are
dependinte externe. Mutarile respecta regulile de baza pentru fiecare piesa si
nu permit capturarea propriilor piese. Nu implementeaza sah/sah-mat, rocada,
en-passant sau promovarea pionului.
"""

from __future__ import annotations

import tkinter as tk
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

BOARD_SIZE = 8
SQUARE_SIZE = 72
LIGHT_COLOR = "#f0d9b5"
DARK_COLOR = "#b58863"
SELECTED_COLOR = "#f7ec6e"
MOVE_COLOR = "#9bd67a"
CAPTURE_COLOR = "#e57373"

Position = Tuple[int, int]

PIECE_SYMBOLS: Dict[Tuple[str, str], str] = {
    ("white", "king"): "♔",
    ("white", "queen"): "♕",
    ("white", "rook"): "♖",
    ("white", "bishop"): "♗",
    ("white", "knight"): "♘",
    ("white", "pawn"): "♙",
    ("black", "king"): "♚",
    ("black", "queen"): "♛",
    ("black", "rook"): "♜",
    ("black", "bishop"): "♝",
    ("black", "knight"): "♞",
    ("black", "pawn"): "♟",
}

PIECE_VALUES: Dict[str, int] = {
    "pawn": 1,
    "knight": 3,
    "bishop": 3,
    "rook": 5,
    "queen": 9,
    "king": 0,
}

PIECE_NAMES_RO: Dict[str, str] = {
    "pawn": "pion",
    "knight": "cal",
    "bishop": "nebun",
    "rook": "turn",
    "queen": "regină",
    "king": "rege",
}


@dataclass(frozen=True)
class Piece:
    color: str
    kind: str

    @property
    def symbol(self) -> str:
        return PIECE_SYMBOLS[(self.color, self.kind)]


class ChessGame(tk.Tk):
    """Fereastra principala si logica jocului de sah 2D."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Șah 2D - scor pe piese capturate")
        self.resizable(False, False)

        self.board: List[List[Optional[Piece]]] = self._initial_board()
        self.turn = "white"
        self.selected: Optional[Position] = None
        self.legal_targets: List[Position] = []
        self.captured: Dict[str, List[Piece]] = {"white": [], "black": []}

        self.canvas = tk.Canvas(
            self,
            width=BOARD_SIZE * SQUARE_SIZE,
            height=BOARD_SIZE * SQUARE_SIZE,
            highlightthickness=0,
        )
        self.canvas.grid(row=0, column=0, padx=12, pady=12)
        self.canvas.bind("<Button-1>", self.on_click)

        side_panel = tk.Frame(self, padx=8, pady=8)
        side_panel.grid(row=0, column=1, sticky="n")

        self.status_label = tk.Label(side_panel, font=("Arial", 14, "bold"), anchor="w")
        self.status_label.pack(fill="x", pady=(0, 12))

        self.score_label = tk.Label(
            side_panel,
            font=("Arial", 12),
            justify="left",
            anchor="w",
            width=32,
        )
        self.score_label.pack(fill="x")

        tk.Button(side_panel, text="Joc nou", command=self.reset_game).pack(fill="x", pady=(16, 0))
        tk.Label(
            side_panel,
            text="Click pe o piesă, apoi pe o căsuță validă.\nScorul crește după valoarea pieselor capturate.",
            justify="left",
            wraplength=230,
        ).pack(fill="x", pady=(16, 0))

        self.draw_board()

    def _initial_board(self) -> List[List[Optional[Piece]]]:
        order = ["rook", "knight", "bishop", "queen", "king", "bishop", "knight", "rook"]
        board: List[List[Optional[Piece]]] = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        board[0] = [Piece("black", kind) for kind in order]
        board[1] = [Piece("black", "pawn") for _ in range(BOARD_SIZE)]
        board[6] = [Piece("white", "pawn") for _ in range(BOARD_SIZE)]
        board[7] = [Piece("white", kind) for kind in order]
        return board

    def reset_game(self) -> None:
        self.board = self._initial_board()
        self.turn = "white"
        self.selected = None
        self.legal_targets = []
        self.captured = {"white": [], "black": []}
        self.draw_board()

    def on_click(self, event: tk.Event) -> None:
        row = event.y // SQUARE_SIZE
        col = event.x // SQUARE_SIZE
        if not self._inside(row, col):
            return

        piece = self.board[row][col]
        clicked = (row, col)

        if self.selected and clicked in self.legal_targets:
            self.move_piece(self.selected, clicked)
            return

        if piece and piece.color == self.turn:
            self.selected = clicked
            self.legal_targets = self.get_legal_moves(row, col)
        else:
            self.selected = None
            self.legal_targets = []
        self.draw_board()

    def move_piece(self, source: Position, target: Position) -> None:
        src_row, src_col = source
        dst_row, dst_col = target
        moving_piece = self.board[src_row][src_col]
        captured_piece = self.board[dst_row][dst_col]

        if moving_piece is None:
            return
        if captured_piece:
            self.captured[moving_piece.color].append(captured_piece)

        self.board[dst_row][dst_col] = moving_piece
        self.board[src_row][src_col] = None
        self.turn = "black" if self.turn == "white" else "white"
        self.selected = None
        self.legal_targets = []
        self.draw_board()

    def get_legal_moves(self, row: int, col: int) -> List[Position]:
        piece = self.board[row][col]
        if piece is None:
            return []

        if piece.kind == "pawn":
            return self._pawn_moves(row, col, piece.color)
        if piece.kind == "knight":
            return self._jump_moves(row, col, piece.color, [(-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)])
        if piece.kind == "king":
            return self._jump_moves(row, col, piece.color, [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)])
        if piece.kind == "bishop":
            return self._slide_moves(row, col, piece.color, [(-1, -1), (-1, 1), (1, -1), (1, 1)])
        if piece.kind == "rook":
            return self._slide_moves(row, col, piece.color, [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if piece.kind == "queen":
            return self._slide_moves(row, col, piece.color, [(-1, -1), (-1, 1), (1, -1), (1, 1), (-1, 0), (1, 0), (0, -1), (0, 1)])
        return []

    def _pawn_moves(self, row: int, col: int, color: str) -> List[Position]:
        moves: List[Position] = []
        direction = -1 if color == "white" else 1
        start_row = 6 if color == "white" else 1
        one_step = row + direction

        if self._inside(one_step, col) and self.board[one_step][col] is None:
            moves.append((one_step, col))
            two_step = row + 2 * direction
            if row == start_row and self._inside(two_step, col) and self.board[two_step][col] is None:
                moves.append((two_step, col))

        for dc in (-1, 1):
            capture_col = col + dc
            if self._inside(one_step, capture_col):
                target = self.board[one_step][capture_col]
                if target and target.color != color:
                    moves.append((one_step, capture_col))
        return moves

    def _jump_moves(self, row: int, col: int, color: str, offsets: List[Position]) -> List[Position]:
        moves: List[Position] = []
        for dr, dc in offsets:
            target_row, target_col = row + dr, col + dc
            if self._can_land(target_row, target_col, color):
                moves.append((target_row, target_col))
        return moves

    def _slide_moves(self, row: int, col: int, color: str, directions: List[Position]) -> List[Position]:
        moves: List[Position] = []
        for dr, dc in directions:
            target_row, target_col = row + dr, col + dc
            while self._inside(target_row, target_col):
                target = self.board[target_row][target_col]
                if target is None:
                    moves.append((target_row, target_col))
                else:
                    if target.color != color:
                        moves.append((target_row, target_col))
                    break
                target_row += dr
                target_col += dc
        return moves

    def _can_land(self, row: int, col: int, color: str) -> bool:
        if not self._inside(row, col):
            return False
        target = self.board[row][col]
        return target is None or target.color != color

    def _inside(self, row: int, col: int) -> bool:
        return 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE

    def draw_board(self) -> None:
        self.canvas.delete("all")
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                color = LIGHT_COLOR if (row + col) % 2 == 0 else DARK_COLOR
                if self.selected == (row, col):
                    color = SELECTED_COLOR
                elif (row, col) in self.legal_targets:
                    color = CAPTURE_COLOR if self.board[row][col] else MOVE_COLOR
                x1 = col * SQUARE_SIZE
                y1 = row * SQUARE_SIZE
                x2 = x1 + SQUARE_SIZE
                y2 = y1 + SQUARE_SIZE
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline=color)
                piece = self.board[row][col]
                if piece:
                    self.canvas.create_text(
                        x1 + SQUARE_SIZE / 2,
                        y1 + SQUARE_SIZE / 2,
                        text=piece.symbol,
                        font=("DejaVu Sans", 40),
                    )
        self.update_labels()

    def update_labels(self) -> None:
        current_player = "Alb" if self.turn == "white" else "Negru"
        self.status_label.config(text=f"La mutare: {current_player}")

        white_score = self._score("white")
        black_score = self._score("black")
        white_captures = self._captured_text("white")
        black_captures = self._captured_text("black")
        self.score_label.config(
            text=(
                f"Alb: {white_score} puncte\n"
                f"Piese capturate: {white_captures}\n\n"
                f"Negru: {black_score} puncte\n"
                f"Piese capturate: {black_captures}"
            )
        )

    def _score(self, color: str) -> int:
        return sum(PIECE_VALUES[piece.kind] for piece in self.captured[color])

    def _captured_text(self, color: str) -> str:
        if not self.captured[color]:
            return "niciuna"
        return ", ".join(f"{piece.symbol} {PIECE_NAMES_RO[piece.kind]}" for piece in self.captured[color])


if __name__ == "__main__":
    ChessGame().mainloop()
