from abc import ABC, abstractmethod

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