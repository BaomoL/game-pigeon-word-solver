from trie import create_trie

def word_hunt_solver(board, column_num):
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

    return solver(board, column_num)


def anagrams_solver(board):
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

    return solver(board)

def word_bites_solver(board):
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

    return solver(board)