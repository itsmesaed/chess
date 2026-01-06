import csv
import random
import chess
import pygame
import time
import io
import cairosvg
import os

from chess import QUEEN, KNIGHT


class ChessPuzzlePlayer:
    def __init__(self, csv_file, piece_folder="cburnett", sample_size=5, square_size=60):
        self.csv_file = csv_file
        self.piece_folder = piece_folder
        self.sample_size = sample_size
        self.square_size = square_size

        self.light = (240, 217, 181)
        self.dark = (181, 136, 99)

        self.puzzles = self.load_random_puzzles()

        pygame.init()
        self.screen = pygame.display.set_mode((8 * square_size, 8 * square_size))
        pygame.display.set_caption("Chess Puzzle Player")
        self.font = pygame.font.SysFont(None, 24)
        self.clock = pygame.time.Clock()

        self.pieces = self.load_pieces()

    # ---------- PIECES ----------
    def load_pieces(self):
        pieces = {}
        mapping = {
            "P": "wp", "N": "wn", "B": "wb", "R": "wr", "Q": "wq", "K": "wk",
            "p": "bp", "n": "bn", "b": "bb", "r": "br", "q": "bq", "k": "bk"
        }
        for sym, name in mapping.items():
            path = os.path.join(self.piece_folder, name + ".svg")
            png = cairosvg.svg2png(url=path,
                                   output_width=self.square_size,
                                   output_height=self.square_size)
            pieces[sym] = pygame.image.load(io.BytesIO(png)).convert_alpha()
        return pieces

    # ---------- DRAW ----------
    def draw_board(self, board, flip):
        for rank in range(8):
            for file in range(8):
                color = self.light if (rank + file) % 2 == 0 else self.dark
                rect = pygame.Rect(
                    file * self.square_size,
                    rank * self.square_size,
                    self.square_size,
                    self.square_size
                )
                pygame.draw.rect(self.screen, color, rect)

                sq_file = 7 - file if flip else file
                sq_rank = rank if flip else 7 - rank
                square = chess.square(sq_file, sq_rank)

                piece = board.piece_at(square)
                if piece:
                    self.screen.blit(self.pieces[piece.symbol()], rect.topleft)

        pygame.display.flip()

    # ---------- BUTTON ----------
    def wait_for_click(self):
        btn = pygame.Rect(0, 0, 200, 50)
        btn.center = (4 * self.square_size, 4 * self.square_size)

        while True:
            pygame.draw.rect(self.screen, (60, 140, 60), btn)
            txt = self.font.render("Start Puzzle", True, (255, 255, 255))
            self.screen.blit(txt, (btn.x + 35, btn.y + 15))
            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()
                if event.type == pygame.MOUSEBUTTONDOWN and btn.collidepoint(event.pos):
                    return

            self.clock.tick(30)

    # ---------- PUZZLE FILTER ----------
    def load_random_puzzles(self):
        reservoir = []
        seen = 0

        with open(self.csv_file, newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            for row in reader:
                try:
                    rating = int(row[3])
                    themes = row[7].split("_")
                    if not (2400 <= rating <= 2800 and any("mateIn" in t for t in themes)):
                        continue

                    board = chess.Board(row[1])
                    moves = row[2].split()

                    first_move = board.parse_san(moves[0])
                    first_piece = board.piece_at(first_move.from_square)
                    first_color = not first_piece.color

                    rook = bishop = False
                    rook_origins = set()
                    second_rook = False
                    just_rook_and_bishop = True
                    board.push(first_move)

                    for mv in moves[1:]:
                        move = board.parse_san(mv)
                        piece = board.piece_at(move.from_square)

                        if piece and piece.color == first_color:
                            if piece.piece_type == chess.ROOK:
                                rook = True
                                if rook_origins:
                                    if move.from_square not in rook_origins:
                                        second_rook = True
                                    else:
                                        rook_origins.remove(move.from_square)
                                rook_origins.add(move.to_square)
                            elif piece.piece_type == chess.BISHOP:
                                bishop = True
                            elif piece.piece_type == QUEEN or piece.piece_type == KNIGHT:
                                just_rook_and_bishop = False
                        board.push(move)


                    if rook and second_rook and bishop and just_rook_and_bishop :
                        seen += 1
                        if len(reservoir) < self.sample_size:
                            reservoir.append(row)
                        else:
                            i = random.randint(0, seen - 1)
                            if i < self.sample_size:
                                reservoir[i] = row

                except Exception:
                    continue

        return reservoir

    # ---------- PLAY ----------
    def play(self):
        for puzzle in self.puzzles:
            print(puzzle[0])
            board = chess.Board(puzzle[1])
            moves = puzzle[2].split()
            # apply first move → starting position
            board.push(board.parse_san(moves[0]))
            puzzle_moves = moves[1:]

            flip = board.turn == chess.BLACK
            self.draw_board(board, flip)
            self.wait_for_click()

            for mv in puzzle_moves:

                piece = board.piece_at(board.parse_san(mv).from_square)
                COLOR = {chess.WHITE: "White", chess.BLACK: "Black"}
                PIECE = {
                    chess.PAWN: "Pawn",
                    chess.KNIGHT: "Knight",
                    chess.BISHOP: "Bishop",
                    chess.ROOK: "Rook",
                    chess.QUEEN: "Queen",
                    chess.KING: "King",
                }
                print(f"{COLOR[piece.color]} {PIECE[piece.piece_type]}")

                board.push(board.parse_san(mv))
                self.draw_board(board, flip)
                time.sleep(1.3)

        pygame.quit()


# ---------- RUN ----------
if __name__ == "__main__":
    ChessPuzzlePlayer("puzzles.csv").play()
