from trie import create_trie
from score import score, print_scores

# for testing random boards
import random
import string

# board = random.choices(string.ascii_lowercase, weights=[
#     8, 2, 3, 4, 12, 2, 2, 6, 7, 1, 1, 4, 2,
#     7, 8, 2, 1, 6, 6, 9, 3, 1, 2, 1, 2, 1
# ], k=6)

length = input("Enter Board Length: ")

while not length.isdigit():
    length = input('Try again: ').lower()

length = int(length)

board = input("Letters: ").lower()

while not (board.isalpha() and len(board) == length):
    board = input('Try again: ').lower()

board = list(board)

trie = create_trie(3, length)

class Letters:

    def __init__(self, char):
        self.char = char
        self.neighbors = []
        self.used = False

def solver(board):
    words_list = set()

    # make neighbors every letters except itself <- use object to track if used later

    letters = []
    for letter in board:
        letters.append(Letters(letter))
        for i in letters[:-1]:
            letters[-1].neighbors.append(i)
            i.neighbors.append(letters[-1])

    def helper(current_letter, current_trie, cul_letters):

        if current_letter.char not in current_trie:
            return
        
        current_trie = current_trie[current_letter.char]
        cul_letters = cul_letters + [current_letter.char]

        if "*" in current_trie:
            words_list.add(''.join(cul_letters))


        # mark as used for future
        
        current_letter.used = True
        for i in current_letter.neighbors:
            if not i.used:
                helper(i, current_trie, cul_letters)

        # undo after entire tree has been explored
        current_letter.used = False

    for letter in letters:
        helper(letter, trie, [])

    return list(words_list)

print_scores(*score(solver(board)))