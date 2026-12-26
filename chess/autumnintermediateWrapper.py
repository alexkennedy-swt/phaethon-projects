from chesswrapper import ChessWrapper
import autumnchess as ChessEngine

class IntermediateWrapper(ChessWrapper):
    """Intermediate wrapper class that connects the Tkinter chess GUI to the underlying chess engine."""

    def __init__(self):
        """Initialise the chess board to the standard starting position, set turn to White, and clear history"""
        self.turn = 0
        self.colours = ["white", "black"]
        self.board = ChessEngine.Board()
        self.move_history = []

    def GetCoordinateFromSquareName(self, square_name: str) -> tuple[int, int]:
        row, column = int(square_name[1]), square_name[0]
        column = (self.board.columns.index(column)) + 1
        return row, column

    def get_piece(self, square_name: str) -> str | None:
        row, column = self.GetCoordinateFromSquareName(square_name)
        return self.board.GetPieceVisual(row, column)

    def is_friendly_piece(self, square_name: str) -> bool:
        row, column = self.GetCoordinateFromSquareName(square_name)
        pieceColour = self.board.GetPiece(row, column).GetColour()
        return pieceColour == self.colours[(self.turn)%2]

    def get_legal_targets(self, square_name: str) -> list[str]:
        targets = []
        for i in range(1, 9):
            for j in range(1, 9):
                if self.board.IsLegalMove(*self.GetCoordinateFromSquareName(square_name), i, j):
                    targets.append(f"{self.board.columns[j-1]}{i}")
        return targets

    def make_move(self, start_sq: str, end_sq: str) -> bool:
        start_row, start_column = self.GetCoordinateFromSquareName(start_sq)
        end_row, end_column = self.GetCoordinateFromSquareName(end_sq)
        if self.board.MovePiece(start_row, start_column, end_row, end_column):
            self.turn += 1
            moveCompleted = ""
            if  not self.board.GetPiece(end_row, end_column).GetType() == "pawn":
                moveCompleted += self.board.GetPiece(end_row, end_column).GetType()[0].upper()
            elif self.board.GetPiece(end_row, end_column).GetType() == "knight":
                moveCompleted += "N"
            moveCompleted += end_sq
            self.move_history.append(moveCompleted)
            return True
        return False

    def get_turn(self) -> str:
        return self.colours[self.turn % 2][0]

    def get_move_history(self) -> list[str]:
        return self.move_history

    def get_material_info(self) -> dict[str, list[str] | int]:
        whiteCaptured = []
        blackCaptured = []
        for piece in self.board.piecesTaken:
            if piece == "-":
                self.board.piecesTaken.remove(piece)
            elif piece.upper() == piece:
                blackCaptured.append(piece)
            elif piece.lower() == piece:
                whiteCaptured.append(piece)
        whiteScore = 0
        blackScore = 0
        for piece in whiteCaptured:
            if piece == "p":
                whiteScore += 1
            elif piece == "n" or piece == "b":
                whiteScore += 3
            elif piece == "r":
                whiteScore += 5
            elif piece == "q":
                whiteScore += 9
        for piece in blackCaptured:
            if piece == "P":
                blackScore += 1
            elif piece == "N" or piece == "B":
                blackScore += 3
            elif piece == "R":
                blackScore += 5
            elif piece == "Q":
                blackScore += 9
        whiteAdvantage = whiteScore - blackScore
        blackAdvantage = blackScore - whiteScore
        return {"white_captured": whiteCaptured, "black_captured": blackCaptured, "white_advantage": whiteAdvantage, "black_advantage": blackAdvantage}

    def get_game_result(self) -> str:
        if self.board.LegalMovesExist(self.colours[self.turn % 2]):
            return ""
        elif self.board.IsCheck(self.colours[self.turn % 2]):
            return f"{self.colours[(self.turn + 1) % 2].capitalize()} wins by checkmate."
        elif self.board.GetLastTurnWithTake() + 50 <= self.turn:
            return "Draw by 50-move rule."
        else:
            return "Draw by stalemate."

    def is_checkmate(self) -> bool:
        return not self.board.LegalMovesExist(self.colours[self.turn % 2]) and self.board.IsCheck(self.colours[self.turn % 2])

    def is_in_check(self) -> bool:
        return self.board.IsCheck(self.colours[self.turn % 2])
    
    def is_game_over(self) -> bool:
        return not self.board.LegalMovesExist(self.colours[self.turn % 2])

    def reset(self) -> None:
        """Reset the chess board to the standard starting position, set turn to White, and clear history."""
        self.turn = 0
        self.board = ChessEngine.ChessBoard()
        self.move_history = []