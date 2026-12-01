from score import score, print_scores
from samples import test_board
from solvers import word_bites_solver

print("Word Bites Solver\n\nSeparate entries using commas\nPress enter on a blank line to return to the previous line\n")

# create board

board = {}

def parse(raw):
    return [p.strip() for p in raw.lower().split(',') if p.strip()]

kinds = (('horizontal', 2), ('vertical', 2), ('single', 1))
i = 0

while i < len(kinds):
    kind, size = kinds[i]
    raw = input(f'{kind.capitalize()}: ')

    while True:
        if raw.strip() == '' and i > 0:      # blank: go back one step
            i -= 1
            break

        pieces = parse(raw)
        if pieces and all(p.isalpha() and len(p) == size for p in pieces):
            board[kind] = pieces
            i += 1
            break

        raw = input('Try again: ')

print('\nYour Pieces:')
for kind, _ in kinds:
    print(f'{kind.capitalize() + ":":<12}' + '  '.join(board[kind]))
print()

words_list = word_bites_solver(board)

print_scores(*score(words_list))