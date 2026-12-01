from trie import create_trie
from samples import test_board

# create trie with bounds 3 and grid dimensions

trie = create_trie(3, 25)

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

def solver(board, column_num):
    words_list = []
    tuple_list = []

    x = create_board(board, column_num)

    def helper(letter, current_trie, cul_letters, cul_coords, used):
        if letter.char not in current_trie:
            return
        
        current_trie = current_trie[letter.char]
        cul_letters = cul_letters + [letter.char]
        cul_coords = cul_coords + [(letter.x, letter.y)]
        used = used + [letter]

        if '*' in current_trie:
            word = ''.join(cul_letters)
            if word not in words_list:
                words_list.append(word)
                tuple_list.append((word, cul_coords))

        for neighbor in letter.neighbors:

            # each tile can only be used once per word

            if neighbor not in used:
                helper(neighbor, current_trie, cul_letters, cul_coords, used)
        
    for letters in x:
        helper(letters, trie, [], [], [])
    return words_list, tuple_list
