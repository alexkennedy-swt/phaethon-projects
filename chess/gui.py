import tkinter as tk
import tkinter.ttk as ttk
from tkinter import messagebox
import chess
from abc import ABC, abstractmethod
from autumnintermediateWrapper import IntermediateWrapper

# chess logic
# currently using chess module but will eventually build own

class ChessWrapper(ABC):
    """Abstract interface separating the Tkinter chess GUI from the underlying chess engine."""

    @abstractmethod
    def __init__(self):
        """Initialise the chess board to the standard starting position, set turn to White, and clear history"""
        pass

    @abstractmethod
    def get_piece(self, square_name: str) -> str | None:
        """Return the piece symbol located at the given square.
        
        Args:
            square_name (str): Algebraic square coordinate from 'a1' to 'h8' (e.g., 'e2').
            
        Returns:
            str | None: Single-character FEN piece symbol—uppercase for White 
            ('K', 'Q', 'R', 'B', 'N', 'P') and lowercase for Black 
            ('k', 'q', 'r', 'b', 'n', 'p')—Or None if the square is empty
        """
        pass

    @abstractmethod
    def is_friendly_piece(self, square_name: str) -> bool:
        """Check whether the square holds a piece belonging to the active player.

        Args:
            square_name (str): Algebraic square coordinate from 'a1' to 'h8'.

        Returns:
            bool: True if a piece is on square_name and its color matches the current turn;
                False if the square is empty or holds an opponent's piece.
        """
        pass

    @abstractmethod
    def get_legal_targets(self, square_name: str) -> list[str]:
        """Get all valid destination squares for the piece on the given square.

        Args:
            square_name (str): Algebraic square coordinate of the piece to move (e.g., 'g1').

        Returns:
            list[str]: Legal destination square coordinates (e.g., ['f3', 'h3']).
                Returns an empty list if the square is empty, belongs to the opponent,
                or has no legal moves.
        """
        pass

    @abstractmethod
    def make_move(self, start_sq: str, end_sq: str) -> bool:
        """Validate and execute a move from start_sq to end_sq.

        If the move is legal, updates the internal board state, switches the active turn,
        appends the move to the SAN move history, and handles special rules (castling,
        en passant, and default promotion to Queen).

        Args:
            start_sq (str): Starting square coordinate (e.g., 'e2').
            end_sq (str): Destination square coordinate (e.g., 'e4').

        Returns:
            bool: True if the move was legal and executed; False if illegal (leaving
                board state unchanged).
        """
        pass

    @abstractmethod
    def get_turn(self) -> str:
        """Return the active player's color identifier.

        Returns:
            str: 'w' if it is White's turn to move, or 'b' if it is Black's turn.
        """
        pass

    @abstractmethod
    def get_move_history(self) -> list[str]:
        """Return the chronological list of moves played in the current game.

        Returns:
            list[str]: Moves formatted in Standard Algebraic Notation (SAN),
                such as ['e4', 'e5', 'Nf3', 'Nc6'].
        """
        pass

    @abstractmethod
    def get_material_info(self) -> dict:
        """Calculate captured pieces and net material advantage for both sides.

        Uses standard piece values (P=1, N=3, B=3, R=5, Q=9).

        Returns:
            dict: A dictionary containing:
                - 'white_captured' (list[str]): Lowercase symbols of Black pieces captured by White.
                - 'black_captured' (list[str]): Uppercase symbols of White pieces captured by Black.
                - 'white_advantage' (int): White's net material point difference (can be negative).
                - 'black_advantage' (int): Black's net material point difference (can be negative).
        """
        pass

    @abstractmethod
    def get_game_result(self) -> str:
        """Return a human-readable description of the final game outcome.

        Returns:
            str: Summary string for the end-game popup (e.g., 'White wins by Checkmate!'
                or 'Draw by Stalemate.'), or an empty string if the game is still in progress.
        """
        pass

    @abstractmethod
    def is_checkmate(self) -> bool:
        """Check whether the current board position is checkmate.

        Returns:
            bool: True if the active player's King is in check with no legal moves;
                False otherwise.
        """
        pass

    @abstractmethod
    def is_in_check(self) -> bool:
        """Check whether the current board position puts a king in check.
        
        Returns:
            bool: True if the active player's King is in check;
                False otherwise.
        """
        pass

    @abstractmethod
    def is_game_over(self) -> bool:
        """Check whether the game has ended by any termination condition.

        Covers checkmate, stalemate, insufficient material, threefold repetition,
        and the 50-move rule.

        Returns:
            bool: True if no further moves can be played; False otherwise.
        """
        pass

    @abstractmethod
    def reset(self) -> None:
        """Reset the board state, turn tracker, and move history to a fresh game."""
        pass
    

class ChessEngine(ChessWrapper):
    def __init__(self):
        self.board = chess.Board()
        self.move_history = []

    def get_piece(self, square_name):
        piece = self.board.piece_at(chess.parse_square(square_name))
        if piece:
            return piece.symbol()
        else:
            return None

    def is_friendly_piece(self, square_name):
        piece = self.board.piece_at(chess.parse_square(square_name))
        if piece and piece.color == self.board.turn:
            return True
        return False

    def get_legal_targets(self, square_name):
        from_sq = chess.parse_square(square_name)
        targets = []
        for move in self.board.legal_moves:
            if move.from_square == from_sq:
                targets.append(chess.square_name(move.to_square))
        return targets

    def make_move(self, start_sq, end_sq):
        uci = start_sq + end_sq
        if chess.Move.from_uci(uci + "q") in self.board.legal_moves:
            uci += "q"

        move = chess.Move.from_uci(uci)
        if move in self.board.legal_moves:
            san = self.board.san(move)
            self.board.push(move)
            self.move_history.append(san)
            return True
        return False

    def get_turn(self):
        if self.board.turn == chess.WHITE:
            return "w"
        else:
            return "b"

    def get_move_history(self):
        return self.move_history
    
    def get_material_info(self):
        starting_counts = {
            "Q": 1, "R": 2, "B": 2, "N": 2, "P": 8,
            "q": 1, "r": 2, "b": 2, "n": 2, "p": 8,
        }
        piece_values = {
            "Q": 9, "R": 5, "B": 3, "N": 3, "P": 1,
            "q": 9, "r": 5, "b": 3, "n": 3, "p": 1,
        }
        current_counts = {}
        for piece in self.board.piece_map().values():
            sym = piece.symbol()
            if sym in current_counts:
                current_counts[sym] += 1
            else:
                current_counts[sym] = 1
        white_captured = []
        black_captured = []
        white_score = 0
        black_score = 0

        for sym, start_qty in starting_counts.items():
            alive_qty = current_counts.get(sym, 0)
            missing = start_qty - alive_qty
            for _ in range(missing):
                if sym.islower():
                    white_captured.append(sym)
                    white_score += piece_values[sym]
                else:
                    black_captured.append(sym)
                    black_score += piece_values[sym]

        return {
            "white_captured": white_captured,
            "black_captured": black_captured,
            "white_advantage": white_score - black_score,
            "black_advantage": black_score - white_score,
        }

    def get_game_result(self):
        outcome = self.board.outcome()
        if not outcome:
            return ""
        reason = outcome.termination.name.replace("_", " ").title()
        if outcome.winner == chess.WHITE:
            return f"White wins by {reason}"
        elif outcome.winner == chess.BLACK:
            return f"Black wins by {reason}"
        else:
            return f"Draw by {reason}"

    def is_checkmate(self):
        return self.board.is_checkmate()

    def is_in_check(self):
        return self.board.is_check()

    def is_game_over(self):
        return self.board.is_game_over()

    def reset(self):
        self.board.reset()
        self.move_history = []

PIECE_SYMBOLS = {
    "K": "♚", "Q": "♛", "R": "♜", "B": "♝", "N": "♞", "P": "♟",
    "k": "♚", "q": "♛", "r": "♜", "b": "♝", "n": "♞", "p": "♟",
}
LEGAL_TARGET = "◯"

game_state = {
    "engine": ChessEngine(),
    "selected": None,
    "legal_targets": [],
    "last_move": None
}

widgets = {}
COLUMNS = ("a","b","c","d","e","f","g","h")
ROWS = (8,7,6,5,4,3,2,1)
LIGHT = "EEEED2"
DARK = "769656"
WHITEHIGHLIGHT = "f5f681"
BLACKHIGHLIGHT = "b9ca42"
CAPTUREHIGHLIGHT = "D96B52"
CHECKHIGHLIGHT = "f33e42"

SIDEBAR_BG = "262522"
BACKGROUND = "302e2b"
BORDER = "21201e"

def create_window():
    window = tk.Tk()
    window.title("Chess GUI")
    window.geometry("960x540")
    widgets["window"] = window
    return window

def create_main_layout(window):
    main_frame = tk.Frame(window, bg=f'#{BACKGROUND}')
    main_frame.pack(fill="both", expand=True)

    left_area = tk.Frame(main_frame, bg=f'#{BACKGROUND}')
    left_area.pack(side="left", fill="both", expand=True)

    top_material = tk.Label(
        left_area,
        text="Black: ",
        bg=f"#{BACKGROUND}",
        fg="#CCCCCC",
        font = ("Segoe UI Symbol", 14),
        anchor="w",
        padx=20,
        pady=6
    )
    top_material.pack(side="top", fill="x")
    widgets["top_material"] = top_material

    bottom_material = tk.Label(
        left_area,
        text="White: ",
        fg="#FFFFFF",
        bg=f"#{BACKGROUND}",
        font=("Segoe UI Symbol", 14),
        anchor="w",
        padx=20,
        pady=6
    )
    bottom_material.pack(side="bottom", fill="x")
    widgets["bottom_material"] = bottom_material

    chess_container = tk.Frame(left_area, bg=f"#{BACKGROUND}")
    widgets["chess_container"] = chess_container
    chess_container.pack(fill="both", expand=True)
    chess_container.bind("<Configure>", resize_chess_board)

    sidebar = tk.Frame(main_frame, width=260, bg=f"#{SIDEBAR_BG}", padx=12, pady=12)
    sidebar.pack(side="right", fill="y")
    sidebar.pack_propagate(False)

    turn_label = tk.Label(
        sidebar,
        text="White to Move",
        bg=f"#{SIDEBAR_BG}",
        fg="#FFFFFF",
        font=("Segoe UI", 14, "bold"),
        pady=8
    )
    turn_label.pack(fill="x")
    widgets["turn_label"] = turn_label

    reset_btn = tk.Button(
        sidebar,
        text="New Game",
        command=reset_game,
        bg=f"#{DARK}",
        fg="#FFFFFF",
        font=("Segoe UI", 11, "bold"),
        bd = 0,
        pady=8,
        cursor="hand2"
    )
    reset_btn.pack(side="bottom", fill="x", pady=(6, 0))

    log_frame = tk.Frame(sidebar, bg=f"#{SIDEBAR_BG}")
    log_frame.pack(side="top", fill="both", expand=True, pady=8)

    scrollbar = ttk.Scrollbar(log_frame)
    scrollbar.pack(side="right", fill="y")

    move_log = tk.Text(
        log_frame,
        bg=f"#{BORDER}",
        fg="#eeeeee",
        font=("Consolas", 12),
        state="disabled",
        wrap="word",
        yscrollcommand=scrollbar.set,
        bd=0,
        padx=8,
        pady=8
    )
    move_log.pack(side="left", fill="both", expand=True)
    scrollbar.config(command=move_log.yview)
    widgets["move_log"] = move_log

    return chess_container

def resize_chess_board(event):
    size = min(event.width, event.height) - 20
    if size > 0 and "chessboardFrame" in widgets:
        widgets["chessboardFrame"].place_configure(width=size, height=size)
        font_size = max(12, int(size / 18))
        if "chessboard" in widgets:
            for cell in widgets["chessboard"].values():
                cell.config(font=("Segoe UI Symbol", font_size))

def reset_game():
    if "popup" in widgets and widgets["popup"].winfo_exists():
        widgets["popup"].destroy()

    game_state["engine"].reset()
    game_state["selected"] = None
    game_state["legal_targets"] = []
    game_state["last_move"] = None
    update_board_ui()

def on_cell_click(event):
    engine = game_state["engine"]
    if engine.is_game_over():
        return

    square_name = event.widget.square_name
    selected = game_state["selected"]

    if selected == square_name:
        game_state["selected"] = None
        game_state["legal_targets"] = []
    elif engine.is_friendly_piece(square_name):
        game_state["selected"] = square_name
        game_state["legal_targets"] = engine.get_legal_targets(square_name)
    elif selected and engine.make_move(selected, square_name):
        game_state["last_move"] = (selected, square_name)
        game_state["selected"] = None
        game_state["legal_targets"] = []
    else:
        game_state["selected"] = None
        game_state["legal_targets"] = []

    update_board_ui()

    if engine.is_game_over():
        show_game_over_popup()

def update_board_ui():
    engine = game_state["engine"]
    selected = game_state["selected"]
    legal_targets = game_state["legal_targets"]
    last_move = game_state["last_move"]
    turn = engine.get_turn()
    in_check = engine.is_in_check()

    if turn == "w":
        king_symbol = "K"
    else:
        king_symbol = "k"

    for name, cell in widgets["chessboard"].items():
        if turn == "w":
            display_col = cell.base_col
            display_row = cell.base_row
        else:
            display_col = 7 - cell.base_col
            display_row = 7 - cell.base_row

        cell.grid(column = display_col, row=display_row, sticky="nsew")

        symbol = engine.get_piece(name)

        if symbol in PIECE_SYMBOLS:
            cell.config(text=PIECE_SYMBOLS[symbol])
            if symbol.isupper():
                cell.config(fg="#FFFFFF")
            else:
                cell.config(fg="#1a1a1a")
        elif name in legal_targets:
            cell.config(text=LEGAL_TARGET, fg="#555555")
        else:
            cell.config(text="")

        if name == selected:
            cell.config(bg=cell.highlight)
        elif name in legal_targets and symbol in PIECE_SYMBOLS:
            cell.config(bg=f"#{CAPTUREHIGHLIGHT}")
        elif in_check and symbol == king_symbol:
            cell.config(bg=f"#{CHECKHIGHLIGHT}")
        elif last_move and name in last_move:
            cell.config(bg=cell.highlight)
        else:
            cell.config(bg=cell.base_colour)

    update_sidebar_and_material()
        
    

def add_chess_board(parent):
    chessboardFrame = tk.Frame(parent, padx=15, pady=15, bg=f"#{BACKGROUND}")
    widgets["chessboardFrame"] = chessboardFrame
    chessboardFrame.place(relx=0.5, rely=0.5, anchor="center")
    
    chessCellDict = {}
    # assembling chess board
    for columnid, column in enumerate(COLUMNS):
        for rowid, row in enumerate(ROWS):
            if (columnid + rowid) % 2 == 0:
                base_colour = f"#{LIGHT}"
                highlight = f"#{WHITEHIGHLIGHT}"
            else:
                base_colour = f"#{DARK}"
                highlight = f"#{BLACKHIGHLIGHT}"
            chessCell = tk.Label(chessboardFrame, bg=base_colour,
                                 fg = "#111111", cursor="hand2",
                                 font=("Segoe UI Symbol", 38))
            name = f"{column}{row}"
            chessCell.square_name = name
            chessCell.base_colour = base_colour
            chessCell.highlight = highlight
            chessCell.base_col = columnid
            chessCell.base_row = rowid
            chessCellDict[name] = chessCell

            chessCell.bind("<Button-1>", on_cell_click)
            chessCell.grid(column=columnid,row=rowid, sticky="nsew")

    widgets["chessboard"] = chessCellDict

    # resizing
    for i in range(len(ROWS)):
        chessboardFrame.grid_rowconfigure(i, weight=1, uniform="row")
    for j in range(len(ROWS)):
        chessboardFrame.grid_columnconfigure(j, weight=1, uniform="col")

    update_board_ui()

def show_game_over_popup():
    engine = game_state["engine"]
    result_text = engine.get_game_result()

    if engine.is_checkmate():
        window_title = "Checkmate!"
        header_text = "♚ CHECKMATE ♚"
        accent_color = f"#{DARK}"
    else:
        window_title = "Game Drawn"
        header_text = "DRAW"
        accent_color = "#555555"

    popup = tk.Toplevel(widgets["window"])
    popup.title(window_title)
    popup.geometry("340x210")
    popup.configure(bg=f"#{SIDEBAR_BG}")
    popup.transient(widgets["window"])
    popup.grab_set()
    widgets["popup"] = popup

    banner = tk.Label(
        popup,
        text=header_text,
        bg=accent_color,
        fg="#FFFFFF",
        font=("Segoe UI Symbol", 14, "bold"),
        pady=10
    )
    banner.pack(fill="x")

    msg_label = tk.Label(
        popup,
        text=result_text,
        bg=f"#{SIDEBAR_BG}",
        fg="#FFFFFF",
        font=("Segoe UI", 13),
        wraplength=300,
        pady=20
    )
    msg_label.pack()

    play_again_btn = tk.Button(
        popup,
        text="Play Again",
        command=reset_game,
        bg=accent_color,
        fg="#FFFFFF",
        font=("Segoe UI", 11, "bold"),
        bd=0,
        padx=20,
        pady=8,
        cursor="hand2"
    )
    play_again_btn.pack()

def format_captured_text(label_prefix, captured_list, advantage):
    symbols = []
    for sym in captured_list:
        symbols.append(PIECE_SYMBOLS[sym])
    pieces_str = "".join(symbols)
    if advantage > 0:
        return f"{label_prefix}: {pieces_str} (+{advantage})"
    else:
        return f"{label_prefix}: {pieces_str}"

def update_sidebar_and_material():
    engine = game_state["engine"]
    turn = engine.get_turn()

    if turn == "w":
        widgets["turn_label"].config(text="White to Move")
    else:
        widgets["turn_label"].config(text="Black to Move")

    material = engine.get_material_info()
    white_text = format_captured_text(
        "White", material["white_captured"], material["white_advantage"]
    )
    black_text = format_captured_text(
        "Black", material["black_captured"], material["black_advantage"]
    )

    if turn == "w":
        widgets["bottom_material"].config(text=white_text)
        widgets["top_material"].config(text=black_text)
    else:
        widgets["bottom_material"].config(text=black_text)
        widgets["top_material"].config(text=white_text)

    history = engine.get_move_history()
    lines = []
    for i in range(0, len(history), 2):
        move_num = (i // 2) + 1
        white_move = history[i]
        if i + 1 < len(history):
            black_move = history[i+1]
            lines.append(f"{move_num}. {white_move:<7} {black_move}")
        else:
            lines.append(f"{move_num}. {white_move}")

    log_widget = widgets["move_log"]
    log_widget.config(state="normal")
    log_widget.delete("1.0", "end")
    log_widget.insert("end", "\n".join(lines))
    log_widget.see("end")
    log_widget.config(state="disabled")




def run():
    window = create_window()
    chess_container = create_main_layout(window)
    add_chess_board(chess_container)
    window.mainloop()

if __name__ == "__main__":
    run()