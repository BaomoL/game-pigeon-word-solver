scores_table = {
        3: 100,
        4: 400,
        5: 800,
        6: 1400,
    }

# organize list of words and score them
# requires a list of words

def score(word_list):

    organized_list = {}
    score_per_length = {}

    while word_list:
        word = word_list.pop()
        if len(word) in organized_list:
            organized_list[len(word)].append(word)
        else:
            organized_list[len(word)] = [word]

    # add up score from each category of length

    for length in organized_list.keys():
        if length < 7:
            worth = scores_table[length]
        else:
            worth = 1400 + 400 * (length-6)

        score_per_length[length] = worth * len(organized_list[length])

    # get total score by summing those up

    total_score = 0

    for points in score_per_length.values():
        total_score += points

    return total_score, score_per_length, organized_list

def print_scores(total_score, score_per_length, organized_list):

    print(f'\ntotal possible score: {total_score}\n')

    for length in sorted(organized_list, reverse=True):
        words = sorted(organized_list[length])
        print(f'length: {length}')
        print(f'total: {len(words)}')
        print(f'worth: {score_per_length[length] // len(words)}')
        print(f'total worth: {score_per_length[length]}\n')
        for word in words:
            print(word)
        print()