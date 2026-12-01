from solvers import word_hunt_solver
from score import print_scores, score
from samples import test_board

print("Word Hunt Solver\n\nUse '#' for Pigeon Plus Boards")

print("\nEnter Grid Dimensions\n")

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

    while not (row.replace('#', '').isalpha() and len(row) == column_num):
        row = input('Try again: ').lower()

    rows.append(row)
    board += row

print('\nYour Board:')
for row in rows:
    print(' '.join(row))
print()

word_list, tuple_list = word_hunt_solver(board, column_num)

print_scores(*score(word_list))