from copy import deepcopy


class Cell():
    def __init__(self, row, column, piece):
        self.piece = piece
        self.row = int(row)
        self.column = column
    def GetRow(self):
        return self.row
    def GetColumn(self):
        return self.column
    def GetPiece(self):
        return self.piece
    def ChangePiece(self, piece):
        self.piece = piece

class Piece():
    def __init__(self, colour, distanceMoved):
        self.type = "empty"
        self.colour = colour
        self.distanceMoved = distanceMoved
    def GetType(self):
        return self.type
    def GetColour(self):
        return self.colour
    def GetDistanceMoved(self):
        return self.distanceMoved
    def ChangeDistanceMoved(self, distanceMoved):
        self.distanceMoved = distanceMoved

class Pawn(Piece):
    def __init__(self, colour, distanceMoved):
        super().__init__(colour, distanceMoved)
        self.type = "pawn"

class Rook(Piece):
    def __init__(self, colour, distanceMoved):
        super().__init__(colour, distanceMoved)
        self.type = "rook"

class Bishop(Piece):
    def __init__(self, colour, distanceMoved):
        super().__init__(colour, distanceMoved)
        self.type = "bishop"

class Knight(Piece):
    def __init__(self, colour, distanceMoved):
        super().__init__(colour, distanceMoved)
        self.type = "knight"

class Queen(Piece):
    def __init__(self, colour, distanceMoved):
        super().__init__(colour, distanceMoved)
        self.type = "queen"
class King(Piece):
    def __init__(self, colour, distanceMoved):
        super().__init__(colour, distanceMoved)
        self.type = "king"


class Board():
    def __init__(self):
        self.piecesTaken = []
        self.columns = ["a","b","c","d","e","f","g","h"]
        self.board = []
        for i in range(1,9):
            for j in range(1,9):
                self.board.append(Cell(i,j,Piece("none", 0)))
        for i in [1, 8]:
            for j in [[1, "white"], [8,"black"]]:    
                self.ChangePiece(j[0], i, Rook(j[1], 0) )
        for i in [2,7]:
                for j in [[1, "white"], [8,"black"]]:    
                    self.ChangePiece(j[0], i, Knight(j[1], 0) )
        for i in [3,6]:
            for j in [[1, "white"], [8,"black"]]:    
                self.ChangePiece(j[0], i, Bishop(j[1], 0) )
        for i in [[1, "white"],[8, "black"]]:
            self.ChangePiece(i[0], 5, King(i[1], 0))
        for i in [[1, "white"],[8, "black"]]:
                    self.ChangePiece(i[0], 4, Queen(i[1], 0))
        for i in [[2, "white"],[7, "black"]]:
            for j in range(1,9):
                self.ChangePiece(i[0], j, Pawn(i[1], 0))            

    def GetPiece(self, row, column):
        for cell in self.board:
            if cell.GetRow() == row and cell.GetColumn() == column:
                return cell.GetPiece()
    def ChangePiece(self, row, column, piece):
        for cell in self.board:
                    if cell.GetRow() == row and cell.GetColumn() == column:
                        self.board[self.board.index(cell)].ChangePiece(piece)
    def GetLastTurnWithTake(self):
        return self.lastTurnWithTake

    def MovePiece(self, row1, column1, row2, column2):
        if self.IsLegalMove(row1, column1, row2, column2):
            piece = self.GetPiece(row1, column1)
            piece.ChangeDistanceMoved(int(((row2 - row1)**2 + (column2 - column1)**2)**0.5))
            if self.IsEnPassant(row1, column1, row2, column2):
                if piece.GetColour() == "black":
                    self.piecesTaken.append(self.GetPieceVisual(row2 + 1, column2))
                    self.ChangePiece(row2 + 1, column2, Piece("none", 0))
                else:
                    self.piecesTaken.append(self.GetPieceVisual(row2 - 1, column2))
                    self.ChangePiece(row2 - 1, column2, Piece("none", 0))
            self.piecesTaken.append(self.GetPieceVisual(row2, column2))
            if self.GetPieceVisual(row2, column2) == "-":
                self.lastTurnWithTake = self.turn
            self.ChangePiece(row1, column1, Piece("none", 0))
            self.ChangePiece(row2, column2, piece)
            return True
        else:
            return False

    def IsEnPassant(self, row1, column1, row2, column2):
        piece = self.GetPiece(row1, column1)
        if piece.GetType() == "pawn":
            if piece.GetColour() == "black":
                if self.GetPiece(row2 + 1, column2).GetColour() == "white" and self.GetPiece(row2 + 1, column2).GetType() == "pawn" and self.GetPiece(row2 + 1, column2).GetDistanceMoved() == 2:
                    return True
                else:
                    return False
            else:
                if self.GetPiece(row2 - 1, column2).GetColour() == "black" and self.GetPiece(row2 - 1, column2).GetType() == "pawn" and self.GetPiece(row2 - 1, column2).GetDistanceMoved() == 2:
                    return True
                else:
                    return False
        else:
            return False



    def IsLegalMove(self, row1, column1, row2, column2):
        legal = True
        piece = self.GetPiece(row1, column1)
        if piece.GetColour() == self.GetPiece(row2, column2).GetColour():
            legal = False
        elif piece.GetType() == "empty":
            legal = False
        else:
            if piece.GetType() == "pawn":
                direction = 1 if piece.GetColour() == "white" else -1
                rowDelta = row2 - row1
                columnDelta = column2 - column1
                destination = self.GetPiece(row2, column2)
                if columnDelta == 0:
                    legal = destination.GetType() == "empty" and rowDelta == direction
                    startingRow = 2 if piece.GetColour() == "white" else 7
                    if (destination.GetType() == "empty" and row1 == startingRow
                            and rowDelta == 2 * direction
                            and self.GetPiece(row1 + direction, column1).GetType() == "empty"):
                        legal = True
                elif abs(columnDelta) == 1 and rowDelta == direction:
                    if destination.GetType() != "empty":
                        legal = destination.GetColour() != piece.GetColour()
                    else:
                        legal = self.IsEnPassant(row1, column1, row2, column2)
                else:
                    legal = False
            elif piece.GetType() == "knight":
                combos = [[1,2],[2,1],[-1,2],[2,-1],[1,-2],[-2,1],[-1,-2],[-2,-1]]
                legal = False
                for i in combos:
                    if row2 == (row1 + i[0]) and column2 == (column1 + i[1]):
                        legal = True
            elif piece.GetType() == "rook":
                if row1 == row2:
                    direction = 1 if column2 > column1 else -1
                    for i in range(column1 + direction, column2, direction):
                        if self.GetPiece(row1, i).GetType() != "empty":
                            legal = False
                elif column1 == column2:
                    direction = 1 if row2 > row1 else -1
                    for i in range(row1 + direction, row2, direction):
                        if self.GetPiece(i, column1).GetType() != "empty":
                            legal = False
                else:
                    legal = False
            elif piece.GetType() == "bishop":
                if abs(row2 - row1) == abs(column2 - column1):
                    direction_row = 1 if row2 > row1 else -1
                    direction_column = 1 if column2 > column1 else -1
                    for i in range(row1 + direction_row, row2, direction_row):
                        for j in range(column1 + direction_column, column2, direction_column):
                            if self.GetPiece(i, j).GetType() != "empty":
                                legal = False
                else:
                    legal = False
            elif piece.GetType() == "queen":
                if row1 == row2:
                    direction = 1 if column2 > column1 else -1
                    for i in range(column1 + direction, column2, direction):
                        if self.GetPiece(row1, i).GetType() != "empty":
                            legal = False
                elif column1 == column2:
                    direction = 1 if row2 > row1 else -1
                    for i in range(row1 + direction, row2, direction):
                        if self.GetPiece(row1, i).GetType() != "empty":
                            legal = False
                elif abs(row2 - row1) == abs(column2 - column1):
                    direction_row = 1 if row2 > row1 else -1
                    direction_column = 1 if column2 > column1 else -1
                    for i in range(row1 + direction_row, row2, direction_row):
                        for j in range(column1 + direction_column, column2, direction_column):
                            if self.GetPiece(i, j).GetType() != "empty":
                                legal = False                
                else:
                    legal = False                
            elif piece.GetType() == "king":
                combos = [[0,1],[1,0],[1,1],[0,-1],[-1,0],[-1,-1],[-1,1],[1,-1]]
                legal = False
                for i in combos:
                    if row2 == (row1 + i[0]) and column2 == (column1 + i[1]):
                        legal = True
        if legal:
            tempBoard = deepcopy(self)
            tempPiece = tempBoard.GetPiece(row1, column1)
            tempBoard.ChangePiece(row1, column1, Piece("none", 0))
            tempBoard.ChangePiece(row2, column2, tempPiece)
            legal = not tempBoard.IsCheck(tempPiece.GetColour())
        return legal

    def IsCheck(self, colour):
        isCheck = False
        kingRow = -1
        kingColumn = -1
        for cell in self.board:
            if cell.GetPiece().GetType() == "king" and cell.GetPiece().GetColour() == colour:
                kingRow = cell.GetRow()
                kingColumn = cell.GetColumn()
        combos = [[1,2],[2,1],[-1,2],[2,-1],[1,-2],[-2,1],[-1,-2]]
        for combo in combos:
            if not (kingRow + combo[0] > 8 or kingRow + combo[0] < 1 or kingColumn + combo[1] > 8 or kingColumn + combo[1] < 1):
                if self.GetPiece(kingRow + combo[0], kingColumn + combo[1]).GetType() == "knight" and self.GetPiece(kingRow + combo[0], kingColumn + combo[1]).GetColour() != colour:
                    isCheck = True
        if colour == "black":
            for i in [-1, 1]:#
                if not (kingRow - 1 < 1 or kingColumn + i < 1 or kingColumn + i > 8):
                    if self.GetPiece(kingRow - 1, kingColumn + i).GetType() == "pawn" and self.GetPiece(kingRow - 1, kingColumn + i).GetColour() != colour:
                        isCheck =  True
        else:
            for i in [-1, 1]:
                if not (kingRow + 1 > 8 or kingColumn + i < 1 or kingColumn + i > 8):
                    if self.GetPiece(kingRow + 1, kingColumn + i).GetType() == "pawn" and self.GetPiece(kingRow + 1, kingColumn + i).GetColour() != colour:
                        isCheck = True
        i = kingRow
        pieceNotFound = True
        while pieceNotFound:
            i -= 1
            if i < 1:
                pieceNotFound = False
            elif self.GetPiece(i, kingColumn).GetColour() == colour:
                pieceNotFound = False
            elif (self.GetPiece(i, kingColumn).GetType() == "rook" or self.GetPiece(i, kingColumn).GetType() == "queen") and self.GetPiece(i, kingColumn).GetColour != colour:
                pieceNotFound, isCheck = False, True
        i = kingRow
        pieceNotFound = True
        while pieceNotFound:
            i += 1
            if i > 8:
                pieceNotFound = False
            elif self.GetPiece(i, kingColumn).GetColour() == colour:
                pieceNotFound = False
            elif (self.GetPiece(i, kingColumn).GetType() == "rook" or self.GetPiece(i, kingColumn).GetType() == "queen") and self.GetPiece(i, kingColumn).GetColour != colour:
                pieceNotFound, isCheck = False, True
        i = kingColumn
        pieceNotFound = True
        while pieceNotFound:
            i -= 1
            if i < 1:
                pieceNotFound = False
            elif self.GetPiece(kingRow, i).GetColour() == colour:
                pieceNotFound = False
            elif (self.GetPiece(kingRow, i).GetType() == "rook" or self.GetPiece(kingRow, i).GetType() == "queen") and self.GetPiece(kingRow, i).GetColour != colour:
                pieceNotFound, isCheck = False, True
        i = kingColumn
        pieceNotFound = True
        while pieceNotFound:
            i += 1
            if i > 8:
                pieceNotFound = False
            elif self.GetPiece(kingRow, i).GetColour() == colour:
                pieceNotFound = False
            elif (self.GetPiece(kingRow, i).GetType() == "rook" or self.GetPiece(kingRow, i).GetType() == "queen") and self.GetPiece(kingRow, i).GetColour != colour:
                pieceNotFound, isCheck = False, True
        for direction in [[-1,-1],[-1,1],[1,-1],[1,1]]:
            for distance in range(1, 8):
                row = kingRow + distance * direction[0]
                column = kingColumn + distance * direction[1]
                if not (1 <= row <= 8 and 1 <= column <= 8):
                    break
                piece = self.GetPiece(row, column)
                if piece.GetType() == "empty":
                    continue
                if piece.GetColour() != colour and piece.GetType() in ("bishop", "queen"):
                    isCheck = True
                break
        return isCheck

    def LegalMovesExist(self, colour):
        legalMovesExist = False
        for cell in self.board:
            if cell.GetPiece().GetColour() == colour:
                for row in range(1, 9):
                    for column in range(1, 9):
                        if self.IsLegalMove(cell.GetRow(), cell.GetColumn(), row, column):
                            legalMovesExist = True
        return legalMovesExist

    def DisplayBoard(self):
        print("  abcdefgh")
        for i in range(8, 0, -1):
            row = str(i) + " "
            for j in range(1, 9):
                row = row + self.GetPieceVisual(i, j)
            row = row + " " + str(i)
            print(row)
        print("  abcdefgh")
    def GetPieceVisual(self, row, column):
        piece = self.GetPiece(row, column).GetType()
        if piece == "king":
            piece = "k"
        if piece == "knight":
            piece = "n"
        elif piece == "empty":
            piece = "-"
        else:
            piece = piece[0]
        if self.GetPiece(row, column).GetColour() == "white":
            piece = piece.upper()
        else:
            piece = piece.lower()
        return piece





if __name__ in "__main__":
    turn = 0
    colours = ["white", "black"]
    isGameRunning = True
    mainBoard = Board()
    mainBoard.DisplayBoard()
    while isGameRunning:
        move = input(colours[turn%2] + "'s turn: ")
        square1, square2 = move.split(" ")[0], move.split(" ")[1]
        row1, column1 = int(square1[1]), square1[0]
        row2, column2 = int(square2[1]), square2[0]
        column1, column2 = (mainBoard.columns.index(column1)) + 1, (mainBoard.columns.index(column2)) + 1
        if mainBoard.MovePiece(row1, column1, row2, column2):
            turn += 1
        if mainBoard.IsCheck(colours[turn%2]):
            if not mainBoard.LegalMovesExist(colours[turn%2]):
                print("Checkmate! " + colours[(turn + 1)%2] + " wins!")
                isGameRunning = False
            else:
                print("Check!")
        elif not mainBoard.LegalMovesExist(colours[turn%2]):
            print("Stalemate!")
            isGameRunning = False
        mainBoard.DisplayBoard()       

