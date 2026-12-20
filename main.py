#Skeleton Program code for the AQA A Level Paper 1 Summer 2027 examination
#this code should be used in conjunction with the Preliminary Material
#written by the AQA Programmer Team
#developed in the Python 3.9 programming environment

import math
import random

def Main():
  PlayAgain = True
  while PlayAgain == True:
      Board = []
      Players = []
      Discard = []
      TurnsSinceMatch = 0
      WhoseTurn = 0
      MaxScore = 10 #each player just needs 10 points to win
      FILE_EXTENSION = ".txt"
      FileName = input("\nEnter filename to load or just press Enter to play the default game: ") + FILE_EXTENSION
      UseDataFromFile = False
      if FileName != FILE_EXTENSION:
          UseDataFromFile, Board, Players, Discard, MaxScore, WhoseTurn, TurnsSinceMatch = LoadGame(FileName)   
          if UseDataFromFile == False:
              print("Setting up default game")
      if UseDataFromFile == False:
          while True:
            try:
              boardWidth = int(input("Enter length of rect board width 3-10: "))
              boardHeight = int(input("Enter height of rect board width 3-10: "))
              if 3 <= boardWidth <= 10 and 3 <= boardHeight <= 10:
                break
              else:
                print("3 to 10 length/height only...")
            except ValueError:
              print("error in board size try again integer...")
          names = []
          while True:
            try:
              NPlayers = int(input("How many players are playing? "))
              if NPlayers > 1:
                break
            except:
              print("invalid number of players")
          for p in range(1, NPlayers+1):
              name = input(f"Please enter the name of Player {p}: ")
              while name in names:
                name = input(f"Name used already...Please enter the name of Player {p}: ")
              Players.append(Player(name, 0))
          
          for Count in range(1, boardWidth * boardHeight + 1): #if file not loaded, by default, there will be a board of 6 by 6 piles
              P = Pile(3, 0) #3 is the maximum number of tiles per pile and 0 is the bonus
              P.Add(Tile("A", 1)) #"A" is the symbol and 1 point
              P.Add(Tile("B", 2)) #"B" is the symbol and 2 points
              P.Add(Tile("A", 1)) #"A" is the symbol and 1 point
              random.shuffle(P.GetTiles())
              Board.append(P)
      ThisGame = Game(Board, Players, Discard, WhoseTurn, MaxScore, TurnsSinceMatch, boardWidth, boardHeight)
      play = ThisGame.PlayGame()
      
      if play == False:
        PlayAgain = False
        print("Bye...")
      

def LoadGame(FileName):
    Board = []
    Players = []
    Discard = []
    MaxScore = 0
    WhoseTurn = 0
    TurnsSinceMatch = 0
    try:
        with open(FileName) as File:
            LineFromFile = File.readline()
            BoardSize = int(LineFromFile) #the first line in game1 is 16 so board size is 4 by 4
            for i in range(1, BoardSize + 1):
                LineFromFile = File.readline()
                Items = LineFromFile.split(",")
                PileSize = len(Items) // 2
                P = Pile(PileSize, int(Items[0]))
                for TileNo in range(len(Items) - 2, -1, -2):
                    P.Add(Tile(Items[TileNo], int(Items[TileNo + 1])))  #e.g. on line 1 of game1, first tile has symbol J with 2 points
                Board.append(P)
            LineFromFile = File.readline()
            NoOfPlayers = int(LineFromFile)
            for i in range (1, NoOfPlayers + 1):
                LineFromFile = File.readline()
                Items = LineFromFile.split(",")
                Players.append(Player(Items[0], int(Items[1])))
            LineFromFile = File.readline()
            Items = LineFromFile.split(",")
            
            for i in range(0, len(Items) - 1, 2):
                Discard.append(Tile(Items[i], int(Items[i + 1])))
            LineFromFile = File.readline()
            MaxScore = int(LineFromFile)
            LineFromFile = File.readline()
            WhoseTurn = int(LineFromFile)
            LineFromFile = File.readline()
            TurnsSinceMatch = int(LineFromFile)
    except:
        print("File not loaded")
        return False, Board, Players, Discard, MaxScore, WhoseTurn, TurnsSinceMatch
    return True, Board, Players, Discard, MaxScore, WhoseTurn, TurnsSinceMatch

class Game():
    def __init__(self, B, P, D, WT, MS, TSM, GW, GH):
        self.__Board = B
        self.__Players = P
        self.__Discard = D
        self.__WhoseTurn = WT
        self.__MaxScore = MS
        self.__TurnsSinceMatch = TSM
        self.__GameOver = False
        #self.__GridSize = int(math.sqrt(len(self.__Board)))
        self.__GridWidth = GW
        self.__GridHeight = GH
      

    def PlayGame(self):
        while self.__GameOver == False:
            Choice = ""
            while Choice != "T":
                self.__DisplayMenu()
                Choice = self.__GetChoice()
                if Choice == "B":
                    self.__DisplayBoard()
                elif Choice == "D":
                    self.__DisplayDiscard()
                elif Choice == "S":
                    self.__DisplayScores()
                elif Choice == "Q":
                    WinnerIndex = (self.__WhoseTurn + 1) % len(self.__Players)
                    print(f"{self.__Players[self.__WhoseTurn].GetName()} quit. {self.__Players[WinnerIndex].GetName()} won")
                    return False
            Pile1 = self.__ChoosePile() #coordinates of first pile
            Pile2 = self.__ChoosePile() #coordinates of second pile
            while Pile1 == Pile2: #safeguard to ensure both choices for tops of piles by a player are different piles
                Pile2 = self.__ChoosePile()
            self.__TurnsSinceMatch += 1
            if self.__Board[Pile1].Empty() == False and self.__Board[Pile2].Empty() == False:
                if self.__Board[Pile1].GetSymbolOfTopTile() == self.__Board[Pile2].GetSymbolOfTopTile(): #if both symbols are the same
                    self.__TurnsSinceMatch = 0 #turns resets back to zero
                    Tile1 = self.__Board[Pile1].Remove() #get both tiles from pile and remove them but return them to variable Tile1, Tile2
                    Tile2 = self.__Board[Pile2].Remove()
                    self.__Discard.append(Tile1) #add them to pile of discarded tiles
                    self.__Discard.append(Tile2)
                    ScoreIncrease = 0
                    ScoreIncrease += Tile1.GetPoints() + Tile2.GetPoints() #player gets points from both tiles
                    self.__Players[self.__WhoseTurn].ChangeScore(ScoreIncrease)
                    print(f"{self.__Players[self.__WhoseTurn].GetName()}, you had two matching {Tile1.GetSymbol()} tiles; your score has increased by {ScoreIncrease}")
                    if self.__Board[Pile1].Empty():
                      Bonus = self.__Board[Pile1].GetBonus()
                      self.__Players[self.__WhoseTurn].ChangeScore(Bonus)
                      print(f"You emptied a pile and got a bonus of {Bonus}")
                    if self.__Board[Pile2].Empty():
                      Bonus = self.__Board[Pile2].GetBonus()
                      self.__Players[self.__WhoseTurn].ChangeScore(Bonus)
                      print(f"You emptied a pile and got a bonus of {Bonus}")
                else:
                    print("You did not find a matching pair.")
                    print(f"The first pile you chose had a {self.__Board[Pile1].GetSymbolOfTopTile()}")
                    print(f"The second pile you chose had a {self.__Board[Pile2].GetSymbolOfTopTile()}")
            else:
                print("You chose an empty pile")
            print()
            self.__UpdateWhoseTurn()
            self.__GameOver = self.__MaxScoreReached() or self.__NoMoreTilesLeft() # game ends if player reaches 10 pts or if a single pile has no tiles in it
        HighestScore = max(p.GetScore() for p in self.__Players)
        Winners = [p.GetName() for p in self.__Players if p.GetScore() == HighestScore]
        if len(Winners) == 1:
          print(f"{Winners[0]} has won!")
        else:
          print(f"Its a tie between {', '.join(Winners)} with {HighestScore} points")

    def __DisplayScores(self):
        print()
        for P in self.__Players:
            print(f"{P.GetName()}: has a score of {P.GetScore()}")
        print()

    def __DisplayMenu(self):
        print()
        print()
        print("MENU")
        print("B. Display the board")
        print("D. Display the discard")
        print("T. Take turn")
        print("S. Display scores")
        print("Q. Quit game")
        print()

    def __GetChoice(self):
        Choice = input(f"{self.__Players[self.__WhoseTurn].GetName()}, enter your choice: ")
        return Choice.upper()

    def __DisplayBoard(self):
        for y in range (self.__GridHeight, 0, -1):
            print(f"{y}|", end="")
            for x in range(1, self.__GridWidth + 1):
                print(self.__Board[self.__GetIndex(x, y)].GetNumberOfTiles(), end="")
            print()
        print("  ", end="")
        for x in range(1, self.__GridWidth + 1):
            print("-", end="")
        print()
        print("  ", end="")
        for x in range (1, self.__GridWidth + 1):
            print(x, end="")
        print()

    def __DisplayDiscard(self):
        print()
        print()
        print("Discard: ", end="")
        if len(self.__Discard) == 0:
            print("Empty")
        else:
            discardOption = int(input("Press 1 for default display and 2 for RLE display: "))
            if discardOption == 1:
              print(self.__Discard[0].GetSymbol(), end="")
              Count = 1
              while Count < len(self.__Discard):
                  print(f", {self.__Discard[Count].GetSymbol()}", end="") #only displays the symbol of the tiles that were discarded
                  Count += 1
            elif discardOption == 2:
              symbols = {}
              for i in range(0, len(self.__Discard)):
                s = self.__Discard[i].GetSymbol()
                if s not in symbols:
                  symbols[s] = 1
                else:
                  symbols[s] += 1
              print(", ".join(f"{val},{key}" for key, val in symbols.items()), end="")
        print()
        print()

    def __ChoosePile(self):
        x = 0
        y = 0
        while True:
          try:
            x = int(input("Enter x coordinate: "))
            y = int(input("Enter y coordinate: "))
            if x >= 1 and x <= self.__GridWidth and y >= 1 and y <= self.__GridHeight:
              return self.__GetIndex(x, y)
            else:
              print("Invalid x or y")
          except:
            print("data error, try again")
        

    def __GetIndex(self, x, y):
        return x - 1 + ((y - 1) * self.__GridWidth)

    def __UpdateWhoseTurn(self):
        self.__WhoseTurn = (self.__WhoseTurn + 1) % len(self.__Players)

    def __NoMoreTilesLeft(self):
        for P in self.__Board:
            if P.Empty() == False:
                return False
        return True

    def __MaxScoreReached(self):
        for P in self.__Players:
            if P.GetScore() >= self.__MaxScore:
                return True
        return False

class Tile(): #Tiles are cards that contain a Symbol and Points. Tiles make up the piles
    def __init__(self, S, P):
        self._Symbol = S
        self._Points = P

    def GetPoints(self):
        return self._Points

    def GetSymbol(self):
        return self._Symbol

class Player(): #There are two players with names and scores
    def __init__(self, N, S):
        self._Name = N
        self._Score = S

    def GetScore(self):
        return self._Score

    def GetName(self):
        return self._Name

    def ChangeScore(self, Change):
        self._Score += Change

class Pile(): #Each pile (square) contains tiles. Max is the maximum number of tiles in a pile. B is the bonus for the pile
    def __init__(self, M, B):
        self._Tiles = []
        self._Max = M
        self._Bonus = B
    
    def GetTiles(self):
      return self._Tiles
  
    def Add(self, T): #Add a tile to the top of the pile
        if len(self._Tiles) < self._Max:
            self._Tiles.insert(0, T)

    def GetSymbolOfTopTile(self):
        return self._Tiles[0].GetSymbol()

    def GetPointsOfTopTile(self):
        return self._Tiles[0].GetPoints()

    def Remove(self): #Remove a tile to the top of the pile
        Temp = self._Tiles[0]
        self._Tiles.pop(0)
        return Temp

    def Empty(self):
        if len(self._Tiles) == 0:
            return True
        else:
            return False

    def GetNumberOfTiles(self):
        return len(self._Tiles)

    def GetBonus(self):
      return self._Bonus

if __name__ == "__main__":
    Main()
