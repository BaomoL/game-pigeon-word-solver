import random
import string

# weights of standard letter distribution

weights = [8, 2, 3, 4, 12, 2, 2, 6, 7, 1, 1, 4, 2, 7, 8, 2, 1, 6, 6, 9, 3, 1, 2, 1, 2, 1]

def test_board(game_mode, length = None):

    if game_mode == 'anagrams' or game_mode == 'word hunt':

        # makes random board using standard letter weights
        return random.choices(string.ascii_lowercase, weights, k=length)

    elif game_mode == 'word bites':
        def rand_letters(k):
            return ''.join(random.choices(string.ascii_lowercase, weights=weights, k=k))

        return {
            'single':     [rand_letters(1) for _ in range(6)],
            'horizontal': [rand_letters(2) for _ in range(4)],
            'vertical':   [rand_letters(2) for _ in range(4)],
        }