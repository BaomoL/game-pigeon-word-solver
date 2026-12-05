from score import score, print_scores
from solvers import anagrams_solver

print("Anagrams Solver\n")

length = input("Enter Board Length: ")

while not length.isdigit():
    length = input('Try again: ').lower()

length = int(length)

board = input("Letters: ").lower()

while not (board.isalpha() and len(board) == length):
    board = input('Try again: ').lower()

board = list(board)
words_list, tuple_list = anagrams_solver(board)
print_scores(*score(words_list))