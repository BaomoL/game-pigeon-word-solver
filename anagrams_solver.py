from trie import create_trie
from score import score, print_scores
from samples import test_board

# trie between 3 and 7 long
trie = create_trie(3, 7)

class Letters:

    def __init__(self, char, position):
        self.char = char
        self.neighbors = []
        self.used = False
        self.position = position

def solver(board):
    words_list = []
    tuple_list = []

    # make neighbors every letters except itself <- use object to track if used later

    letters = []
    for i in range(len(board)):
        letter = board[i]
        letters.append(Letters(letter, i + 1))
        for i in letters[:-1]:
            letters[-1].neighbors.append(i)
            i.neighbors.append(letters[-1])

    def helper(current_letter, current_trie, cul_letters, cul_coords):

        if current_letter.char not in current_trie:
            return
        
        current_trie = current_trie[current_letter.char]
        cul_letters = cul_letters + [current_letter.char]
        cul_coords = cul_coords + [current_letter.position]

        if "*" in current_trie:
            word = ''.join(cul_letters)
            if word not in words_list:
                words_list.append(word)
                tuple_list.append((word, cul_coords))

        # mark as used for future
        
        current_letter.used = True
        for i in current_letter.neighbors:
            if not i.used:
                helper(i, current_trie, cul_letters, cul_coords)

        # undo after entire tree has been explored
        current_letter.used = False

    for letter in letters:
        helper(letter, trie, [], [])

    return words_list, tuple_list
