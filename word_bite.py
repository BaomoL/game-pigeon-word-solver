from trie import create_trie
from score import score, print_scores
from samples import test_board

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


trie = create_trie(3, 9)

class Letters:

    def __init__(self, chars, direction):
        self.neighbors = []
        self.direction = direction
        self.chars = chars
        self.used = False

def solver(board):
    words_list = set()

    items = []
    for direction in board.keys():
        for item in board[direction]:

            items.append(Letters(item, direction))
            for i in items[:-1]:
                items[-1].neighbors.append(i)
                i.neighbors.append(items[-1])

    def helper(current_item, current_trie, cul_letters, direction):

        if current_item.direction == "single":
            c = current_item.chars[0]
            if c in current_trie:
                continue_from(current_item, current_trie[c], cul_letters + [c], direction)

        # both letters stringed together must be in the current trie
        elif current_item.direction == direction:
            c0, c1 = current_item.chars[0], current_item.chars[1]
            if c0 in current_trie and c1 in current_trie[c0]:
                continue_from(current_item, current_trie[c0][c1], cul_letters + [c0, c1], direction)


        # atleast one of two letters must be in current trie; explore both branches
        else:
            for c in current_item.chars:
                if c in current_trie:
                    continue_from(current_item, current_trie[c], cul_letters + [c], direction)

    # explore branches without modifying items; needed in order to return to previous branches
    def continue_from(current_item, current_trie, cul_letters, direction):
        if "*" in current_trie:
            if not (direction == 'horizontal' and len(cul_letters) > 8):
                words_list.add(''.join(cul_letters))

        # mark as used for future
        
        current_item.used = True
        for i in current_item.neighbors:
            if not i.used:
                helper(i, current_trie, cul_letters, direction)

        # undo after entire tree has been explored
        current_item.used = False

    for direction in ('horizontal', 'vertical'):
        for letter in items:
            helper(letter, trie, [], direction)

    return list(words_list)

print_scores(*score(solver(board)))