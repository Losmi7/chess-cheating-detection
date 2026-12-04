# Chess Cheating Detection with Machine Learning

A course project by Miloš Ikodinović at the University of Belgrade School of Electrical Engineering. It uses game-level statistics from chess PGN files to distinguish Lichess games from games generated with simulated engine assistance.

## Method

The primary dataset includes 400 Lichess games, 200 games of Stockfish self-play, and 200 simulated engine-assisted games. In the assisted simulation, the generator chooses Stockfish's best move with probability 0.6 and samples from the engine's top five candidates otherwise. The two generated groups share the `cheat` label. The Lichess examples carry the `human` label.

The Python pipeline extracts 11 features, including game length, check frequency, and castling rate. Four classifiers were evaluated in Weka using stratified 10-fold cross-validation. The target represents the dataset's generation procedure. The metrics measure classification performance on this experimental dataset.

| Classifier | Accuracy on 800 games | ROC AUC |
| --- | ---: | ---: |
| Random Forest | 94.63% | 0.980 |
| J48 | 93.25% | 0.939 |
| Naive Bayes | 84.25% | 0.920 |
| Logistic Regression | 82.13% | 0.881 |

| Top-five experiment | Weka dataset | Random Forest accuracy |
| --- | --- | ---: |
| 800 games | [final_dataset_800_60_top5_weka.csv](dataset/final_dataset_800_60_top5_weka.csv) | 94.63% |
| 2,000 games | [final_dataset_2000_60_top5_weka.csv](dataset/final_dataset_2000_60_top5_weka.csv) | 93.05% |
| 5,000 games | [final_dataset_5000_60_top5_weka.csv](dataset/final_dataset_5000_60_top5_weka.csv) | 93.56% |

## Run the project

### Evaluate the original dataset in Weka

1. Open `dataset/final_dataset_800_60_top5_weka.csv` in Weka Explorer.
2. In **Classify**, select `trees → RandomForest`, set `label` as the class attribute, and select **Cross-validation** with 10 folds.
3. Click **Start**. See the [original Weka output](docs/report/RandomForest_real.png) for the recorded run.

### Build a new feature dataset

From the repository root, run the following commands with Python 3.10 or newer. The dataset builder reads the bundled Lichess PGN directly from its compressed file and pairs it with the original 400 generated games.

```sh
python -m pip install -r requirements.txt
python src/build_final_dataset.py
```

The output is `generated/dataset.csv`. To generate a new set of engine games, first install [Stockfish](https://stockfishchess.org/), then run these commands with the executable path for your system. Keep the original CSV above for comparison with the recorded Weka run.

```sh
python src/generate_engine_games.py --stockfish "C:/path/to/stockfish.exe"
python src/build_final_dataset.py --engine-pgn generated/engine_games.pgn
```

The scripts accept `--help` for options. The regeneration seed and Stockfish version can affect generated games or output row order.

## Files

- `src/` contains the game generation and feature extraction scripts.
- `data/` contains the original synthetic PGN files and the January 2013 rated standard games export from the [Lichess Open Database](https://database.lichess.org/), distributed under CC0. The original `games.pgn` is losslessly compressed as `games.pgn.bz2`.
- `dataset/` contains the original CSVs for the final and earlier experiments.
- `docs/` contains the [report](docs/report/report.pdf), [slides](docs/slides/presentation.pdf), [poster](docs/poster.pdf), editable sources, and Weka outputs.
