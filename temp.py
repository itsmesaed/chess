import os
import urllib.request

PIECE_DIR = "cburnett"
os.makedirs(PIECE_DIR, exist_ok=True)

pieces = ["wp", "wn", "wb", "wr", "wq", "wk",
          "bp", "bn", "bb", "br", "bq", "bk"]

for p in pieces:
    url = f"https://raw.githubusercontent.com/lichess-org/lila/master/public/piece/cburnett/{p}.png"
    path = os.path.join(PIECE_DIR, f"{p}.png")
    urllib.request.urlretrieve(url, path)
    print(f"Downloaded {path}")

print("All pieces downloaded!")
