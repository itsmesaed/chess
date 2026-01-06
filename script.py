import pygame
import chess

# -------- CONFIG --------
FEN = "r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3"
UPCOMING_MOVES = ["Bb5", "a6", "Ba4", "Nf6"]
MOVE_DELAY = 500  # milliseconds
PIECE_DIR = "cburnett"  # must contain wp.png, bp.png, etc.
SIZE = 640
# ------------------------

pygame.init()
SQ = SIZE // 8
screen = pygame.display.set_mode((SIZE, SIZE))
pygame.display.set_caption("Chess Playback")
clock = pygame.time.Clock()

LIGHT = (240, 217, 181)
DARK = (181, 136, 99)

board = chess.Board(FEN)

# load pieces
# load pieces (proportional scaling)
def load_piece(path, SQ):
    img = pygame.image.load(path)
    # scale while maintaining aspect ratio
    w, h = img.get_size()
    factor = SQ / max(w, h)
    new_size = (int(w*factor), int(h*factor))
    img = pygame.transform.smoothscale(img, new_size)
    return img

pieces = {}
for color in ["w", "b"]:
    for p in ["p", "n", "b", "r", "q", "k"]:
        img_path = f"{PIECE_DIR}/{color}{p}.svg"
        pieces[color + p] = load_piece(img_path, SQ)  # << use the new function

def draw_board():
    for r in range(8):
        for f in range(8):
            color = LIGHT if (r + f) % 2 == 0 else DARK
            pygame.draw.rect(screen, color, (f*SQ, r*SQ, SQ, SQ))



def draw_pieces():
    for square in chess.SQUARES:
        piece = board.piece_at(square)
        if piece:
            col = "w" if piece.color == chess.WHITE else "b"
            key = col + piece.symbol().lower()
            f = chess.square_file(square)
            r = 7 - chess.square_rank(square)
            screen.blit(pieces[key], (f*SQ, r*SQ))

def redraw():
    draw_board()
    draw_pieces()
    pygame.display.flip()

# --------- Timer-based move playback ---------
MOVE_EVENT = pygame.USEREVENT + 1
pygame.time.set_timer(MOVE_EVENT, MOVE_DELAY)
move_index = 0

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == MOVE_EVENT:
            if move_index < len(UPCOMING_MOVES):
                move = board.parse_san(UPCOMING_MOVES[move_index])
                board.push(move)
                move_index += 1
    redraw()
    clock.tick(60)  # keeps 60 FPS

pygame.quit()
