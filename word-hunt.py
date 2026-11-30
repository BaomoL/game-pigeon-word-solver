from trie import create_trie
from score import score, print_scores

# for testing random boards
import random
import string

# board = random.choices(string.ascii_lowercase, weights=[
#     8, 2, 3, 4, 12, 2, 2, 6, 7, 1, 1, 4, 2,   # a–m
#     7, 8, 2, 1, 6, 6, 9, 3, 1, 2, 1, 2, 1     # n–z
# ], k=25)

print("Enter Grid Dimensions\n")

column_num = input("Columns: ")
while not column_num.isdigit():
    column_num = input('Try again: ').lower()

row_num = input("Rows: ")
while not row_num.isdigit():
    row_num = input('Try again: ').lower()

column_num = int(column_num)
row_num = int(row_num)

# take player input; anything that isn't exactly four letters gets rejected (uppercase is converted to lowercase)

board = []
rows = []

for row_number in range(row_num):
    row = input(f'Row {row_number+1}: ').lower()

    while not (row.isalpha() and len(row) == column_num):
        row = input('Try again: ').lower()

    rows.append(row)
    board += row

print('\nYour Board:')
for row in rows:
    print(' '.join(row))
print()


# create trie with bounds 3 and 16

trie = create_trie(3, 16)

# each tile stores its letter and its neighbors (tiles within one x AND one y, so diagonals count)

def create_board(board, columns):
    x = 1
    y = 1
    lits = []
    for letter in board:
        if x > columns:
            x = 1
            y += 1
        lits = lits + [Letters(letter, x, y)]
        x +=1

    for i in range(len(lits)):
        for j in range(len(lits)):
            if abs(lits[i].x - lits[j].x) <= 1 and abs(lits[i].y - lits[j].y) <= 1:
                if lits[j] not in lits[i].neighbors and not lits[j] is lits[i]:
                    lits[i].neighbors += [lits[j]]
    return lits

class Letters:

    def __init__ (self, char, x, y):
        self.char = char
        self.x = x
        self.y = y
        self.neighbors = []

# set means only unique words are added; using a trie means branches are pruned the
# moment a new letter can't be used to create ANY word

def solver(board):
    words_list = set()
    x = create_board(board, column_num)

    def helper(letter, current_trie, cul_letters, used):
        if letter.char not in current_trie:
            return
        
        current_trie = current_trie[letter.char]
        cul_letters = cul_letters + [letter.char]
        used = used + [letter]

        if '*' in current_trie:
            words_list.add(''.join(cul_letters))

        for neighbor in letter.neighbors:

            # each tile can only be used once per word

            if neighbor not in used:
                helper(neighbor, current_trie, cul_letters, used)
        
    for letters in x:
        helper(letters, trie, [], [])
    return words_list

print_scores(*score(list(solver(board))))

