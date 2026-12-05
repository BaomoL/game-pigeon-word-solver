# Word Hunt Solver

Solvers for all three GamePigeon Word Games, plus screen-reading bots that take a screenshot, read the board, and play Word Hunt and Anagrams automatically.

<p align="center">
  <img width="300" alt="Word Hunt Bot Demo" src="https://github.com/user-attachments/assets/64a6a3d0-0746-4c06-9641-38a3a83e0871" />
  <img width="300" alt="Anagrams Bot Demo" src="https://github.com/user-attachments/assets/78de35d8-d852-4fa7-b95d-c0384b77f9a2" />
</p>

<p align="center"><i>The screen-reading bots playing Word Hunt (5x5) and Anagrams</i></p>


*The bot playing a 5x5 Word Hunt board on its own*

## Features

- **Word Hunt:** finds every word on a board of any size (4x4, 5x5 and others), including Pigeon Plus boards that have blank tiles
- **Anagrams:** finds every word you can make from a row of letters
- **Word Bites:** finds every word you can build from horizontal, vertical and single-letter pieces
- **Screen-reading bots** for Word Hunt and Anagrams: they detect the tiles, read each letter, then drag or click through every word, longest first
- Every word is ranked by its in-game point value

## How it works

### Solving

The word list is loaded into a **trie** (prefix tree). Each solver then runs a **depth-first search** over the board:

- **Word Hunt:** the search starts from every tile and moves to any of the 8 neighboring tiles without reusing one.
- **Anagrams:** the search tries the letters in any order, using each tile once.
- **Word Bites:** the search chains pieces together. Words are read either left to right or top to bottom. A piece that matches the word's direction adds both of its letters in order. A piece going the other way adds just one of its letters, and single-letter pieces fit either direction.

As soon as the letters so far aren't the start of any real word, that path is dropped. This pruning is what makes it fast enough to check every path on the board instantly. The solvers return each word along with the tile path that spells it, which the bots use to play it.

### Reading the screen

1. **Capture:** the bot takes a screenshot and scales it to the screen size that pyautogui clicks in, so it works on Retina and non-Retina displays.
2. **Find the tiles:** the image is converted to HSV and masked to the wood-grain tile color. Contours of that mask give a box for each tile. Boxes that aren't roughly square, or that are far from the median tile size, are thrown out.
3. **Order the tiles:** boxes are grouped into rows by their y position, then sorted left to right. For Word Hunt the grid size comes from the number of tiles (16 tiles makes a 4x4 board, 25 makes a 5x5), so the bot works on any square board with no setup.
4. **Read the letters:** each tile is cropped, trimmed to the letter, padded to a square, and scaled to 32×32. It's then compared with a stencil image for each letter A–Z (in `stencils/`), and the closest match wins.
5. **Play:** the solver runs on the letters it read. The bot then plays words from longest to shortest: it drags through the tiles in Word Hunt, and in Anagrams it clicks each tile and then Enter. It stops when the round timer is about to run out (79 s for Word Hunt, 59 s for Anagrams).

## Requirements

- Python 3.6+
- The text-input solvers need no packages
- The screen-reading bots need:

```bash
pip install opencv-python numpy mss pyautogui pynput
```

On macOS, the app you run Python from (Terminal, VS Code, etc.) needs **Screen Recording** permission to take screenshots, **Accessibility** permission to control the mouse, and **Input Monitoring** permission so Esc can stop the bot. You can turn all three on in System Settings → Privacy & Security.

## Usage

```bash
git clone https://github.com/BaomoL/word-hunt-solver.git
cd word-hunt-solver
```

On Windows, use `python` instead of `python3`.

### Word Hunt

```bash
python3 word_hunt.py
```

Enter the number of columns and rows, then type the board one row at a time. Use `#` for a blank tile on Pigeon Plus boards.

```
Columns: 4
Rows: 4
Row 1: ihyn
Row 2: vlsi
Row 3: rnpt
Row 4: shee
```

| Board | Solver output |
| --- | --- |
| <img width="420" alt="Playing sheepishly in Word Hunt" src="https://github.com/user-attachments/assets/b5c65e5d-24fd-4608-8862-1a22e5118e9f" /> | <img width="239" alt="Solver output" src="https://github.com/user-attachments/assets/158eda6b-617f-4eea-b70f-7f530f2347ea" /> |

*Playing "sheepishly" (+3000), the longest word found on the board above*

### Anagrams

```bash
python3 anagrams.py
```

Enter how many letters there are, then the letters.

### Word Bites

```bash
python3 word_bite.py
```

Enter the pieces of each kind, separated by commas: first the horizontal pieces, then the vertical pieces, then the single letters. Press Enter on a blank line to go back to the previous kind.

```
Horizontal: th, er, in, an
Vertical: st, re, on, ed
Single: a, e, i, o, s, t
```

Each solver prints the total possible score, then every word grouped by length.

### Screen-reading bots

Open the game so the whole board is visible on your main display, then run:

```bash
python3 ocr_word_hunt.py   # Word Hunt
python3 ocr_anagrams.py    # Anagrams
```

The bot reads the board and starts playing after one second. Press **Esc** to stop it at any time.

## Word lists

By default the solvers use `wordlists/enable1.txt`, the public-domain ENABLE word list (about 172,000 words).

To use your own word list instead, save it as `wordlists/dictionary.txt`. It should be a plain text file with one word per line (upper or lower case both work). If that file exists, the solvers use it automatically. For results that match the games most closely, use a Scrabble tournament list such as Collins Scrabble Words, if you have a copy.

## Scoring

| Word length | Points |
| --- | --- |
| 3 | 100 |
| 4 | 400 |
| 5 | 800 |
| 6 | 1400 |
| 7 | 1800 |
| 8 | 2200 |
| 9+ | 2600, plus 400 for each extra letter |

## Project structure

| File | What it does |
| --- | --- |
| `word_hunt.py`, `anagrams.py`, `word_bite.py` | Text-input solvers for each game |
| `ocr_word_hunt.py`, `ocr_anagrams.py` | Screen-reading auto-players |
| `ocr.py` | Shared screen-reading helpers: finding tiles, cropping letters, and matching them to stencils |
| `solvers.py` | The search for all three games; returns words and their tile paths |
| `trie.py` | Loads the word list and builds the trie |
| `score.py` | Groups words by length and adds up their points |
| `stencil.py`, `stencils/` | Builds the A–Z letter stencils and stores them |
| `samples.py` | Random test boards that use standard letter frequencies |
