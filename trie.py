import os

# sets dictionary to 'enable1.txt' unless a dictionary is given

folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wordlists')
self_provided = os.path.join(folder, 'dictionary.txt')
enable_path = os.path.join(folder, 'enable1.txt')

if os.path.exists(self_provided):
    word_list_path = self_provided
else:
    word_list_path = enable_path

print(f'Using word list: {os.path.basename(word_list_path)}\n')

with open(word_list_path, 'r') as f:
    dictionary = f.read().split()

# create trie by either following an existing branch or creating a new one;
# '*': True marks the end of a complete word (but doesn't end the branch)
def create_trie(lower_bound, upper_bound):

    new_dictionary = [x.lower() for x in dictionary if len(x) >=lower_bound and len(x) <= upper_bound]

    trie = {}

    for word in new_dictionary:
        current = trie
        for char in word:
            if char not in current:
                current[char] = {}
            current = current[char]
        current['*'] = True

    return trie