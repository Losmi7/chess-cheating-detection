import argparse
import bz2
import random
from pathlib import Path

import chess
import chess.pgn
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]

def extract_features(game, label):
    board = game.board()
    moves = 0
    captures = 0
    checks = 0
    castles = 0
    promotions = 0
    legal_moves_sum = 0
    piece_count_sum = 0
    material_sum = 0
    for move in game.mainline_moves():
        legal_moves_sum += board.legal_moves.count()
        if board.is_capture(move):
            captures += 1
        if board.is_castling(move):
            castles += 1
        if move.promotion:
            promotions += 1
        board.push(move)
        if board.is_check():
            checks += 1
        piece_count_sum += len(board.piece_map())
        values = {
            chess.PAWN: 1,
            chess.KNIGHT: 3,
            chess.BISHOP: 3,
            chess.ROOK: 5,
            chess.QUEEN: 9
        }
        material = 0
        for piece in board.piece_map().values():
            material += values.get(piece.piece_type, 0)
        material_sum += material
        moves += 1
    if moves == 0:
        return None
    return {
        "moves": moves,
        "captures": captures,
        "checks": checks,
        "castles": castles,
        "promotions": promotions,
        "capture_rate": captures / moves,
        "check_rate": checks / moves,
        "castle_rate": castles / moves,
        "avg_legal_moves": legal_moves_sum / moves,
        "avg_piece_count": piece_count_sum / moves,
        "avg_material": material_sum / moves,
        "label": label
    }

def read_games(path, label, limit=None):
    rows = []
    open_pgn = bz2.open if path.suffix.lower() == ".bz2" else open
    with open_pgn(path, "rt", encoding="utf-8", errors="ignore") as pgn:
        count = 0
        while True:
            game = chess.pgn.read_game(pgn)
            if game is None:
                break
            features = extract_features(game, label)
            if features is not None:
                rows.append(features)
                count += 1
            if limit and count >= limit:
                break
    return rows

def main():
    parser = argparse.ArgumentParser(description="Extract chess game features into a Weka-ready CSV.")
    parser.add_argument("--human-pgn", type=Path, default=PROJECT_ROOT / "data/games.pgn.bz2")
    parser.add_argument("--engine-pgn", type=Path, default=PROJECT_ROOT / "data/engine_games_400_60_top5.pgn")
    parser.add_argument("--human-games", type=int, default=400)
    parser.add_argument("--output", type=Path, default=PROJECT_ROOT / "generated/dataset.csv")
    parser.add_argument("--seed", type=int, default=1)
    args = parser.parse_args()
    if args.human_games < 1:
        parser.error("--human-games must be positive")

    print("Loading human games...")
    human_rows = read_games(
        args.human_pgn,
        "human",
        limit=args.human_games
    )
    print("Loading cheat games...")
    cheat_rows = read_games(
        args.engine_pgn,
        "cheat"
    )
    if len(human_rows) != args.human_games or not cheat_rows:
        parser.error("input PGNs must contain the requested number of human games and at least one engine game")

    rows = human_rows + cheat_rows
    random.Random(args.seed).shuffle(rows)
    df = pd.DataFrame(rows)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(args.output, index=False)
    print("\nDataset created successfully")
    print(df["label"].value_counts())
    print(f"\nSaved to {args.output}")

if __name__ == "__main__":
    main()
