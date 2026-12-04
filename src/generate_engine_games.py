import argparse
import random
from datetime import datetime
from pathlib import Path

import chess
import chess.pgn
import chess.engine

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MAX_PLIES = 80
ENGINE_DEPTH = 8

def get_best_move(engine, board):
    result = engine.play(board, chess.engine.Limit(depth=ENGINE_DEPTH))
    return result.move

def get_human_like_move(engine, board):
    result = engine.analyse(
        board,
        chess.engine.Limit(depth=6),
        multipv=5
    )
    candidate_moves = []
    for line in result:
        if "pv" in line and len(line["pv"]) > 0:
            candidate_moves.append(line["pv"][0])
    if candidate_moves:
        return random.choice(candidate_moves)
    return random.choice(list(board.legal_moves))

def create_game_header(game, event):
    game.headers["Event"] = event
    game.headers["Site"] = "Generated"
    game.headers["Date"] = datetime.now().strftime("%Y.%m.%d")
    game.headers["White"] = "Engine"
    game.headers["Black"] = "Engine" if event == "engine_vs_engine" else "HumanSim"
    game.headers["Result"] = "*"

def generate_engine_vs_engine(engine):
    board = chess.Board()
    game = chess.pgn.Game()
    create_game_header(game, "engine_vs_engine")
    node = game
    for _ in range(MAX_PLIES):
        if board.is_game_over():
            break
        move = get_best_move(engine, board)
        board.push(move)
        node = node.add_variation(move)
    game.headers["Result"] = board.result() if board.is_game_over() else "*"
    return game

def generate_engine_assisted(engine, assist_probability=0.6):
    board = chess.Board()
    game = chess.pgn.Game()
    create_game_header(game, "engine_assisted")
    node = game
    for _ in range(MAX_PLIES):
        if board.is_game_over():
            break
        if random.random() < assist_probability:
            move = get_best_move(engine, board)
        else:
            move = get_human_like_move(engine, board)
        board.push(move)
        node = node.add_variation(move)
    game.headers["Result"] = board.result() if board.is_game_over() else "*"
    return game

def main():
    parser = argparse.ArgumentParser(description="Generate Stockfish self-play and assisted chess games.")
    parser.add_argument("--stockfish", default="stockfish", help="Stockfish executable name or path")
    parser.add_argument("--games-per-type", type=int, default=200)
    parser.add_argument("--output", type=Path, default=PROJECT_ROOT / "generated/engine_games.pgn")
    parser.add_argument("--seed", type=int, default=1)
    args = parser.parse_args()
    if args.games_per_type < 1:
        parser.error("--games-per-type must be positive")

    random.seed(args.seed)
    games = []
    with chess.engine.SimpleEngine.popen_uci(args.stockfish) as engine:
        print("Generating engine vs engine games...")
        for i in range(args.games_per_type):
            games.append(generate_engine_vs_engine(engine))
            if (i + 1) % 20 == 0:
                print(f"Engine vs engine: {i + 1}/{args.games_per_type}")
        print("Generating engine-assisted games...")
        for i in range(args.games_per_type):
            games.append(generate_engine_assisted(engine))
            if (i + 1) % 20 == 0:
                print(f"Engine-assisted: {i + 1}/{args.games_per_type}")
        engine.quit()

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as f:
        for game in games:
            print(game, file=f, end="\n\n")
    print(f"\nSaved {len(games)} generated games to {args.output}")

if __name__ == "__main__":
    main()
