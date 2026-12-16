import cv2 as cv
import numpy as np
import mss, os, pyautogui, time
from solvers import word_hunt_solver
from ocr import filtered_contours, clean_crop, load_stencils, read_letter
from pynput import keyboard
from score import print_scores, score

# 1 second grace period

print("Starting in 1 second")

time.sleep(1)

# capture screenshot 

with mss.mss() as sct:
    monitor = sct.monitors[1]
    shot = sct.grab(monitor)

img = cv.cvtColor(np.array(shot), cv.COLOR_BGRA2BGR)

# for debugging only, don't touch
# word_hunt = cv.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test_screenshots', 'wordhunttest.png'))
# word_bite = cv.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test_screenshots', 'wordbitetest.png'))
# anagrams = cv.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'test_screenshots', 'anagramstest.png'))

# img = word_hunt

# match the screen-point size pyautogui clicks in
screen_w, screen_h = pyautogui.size()
img = cv.resize(img, (screen_w, screen_h), interpolation=cv.INTER_AREA)

copy = img.copy()

# convert to hsv scale

hsv = cv.cvtColor(img, cv.COLOR_BGR2HSV)

# mask to pre-determined color range; every wood grained color is white and everything else is black

mask = cv.inRange(hsv, (10, 50, 180), (30, 150, 255))

# find contour in order to get the dimensions of the grid
# external gives outer edges of each white island (skips letter holes)
# simple approximation only gives corners of squares

contours, hierarchy = cv.findContours(mask, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)

def word_hunt_organize_boxes(boxes):

    # sort all boxes by only y value
    boxes = sorted(boxes, key=lambda box: box[1])

    # group boxes into rows
    rows = []
    current_row = [boxes[0]]

    for box in boxes[1:]:
        y = box[1]
        tile_height = box[3]
        row_y = current_row[0][1]

        # check if y within range

        if y - row_y < tile_height / 2:
            current_row.append(box)
        else:
            # start new row if not within range
            rows.append(current_row)
            current_row = [box]

    rows.append(current_row)

    # sort each row by x and then combine
    sorted_boxes = []
    for row in rows:
        row = sorted(row, key=lambda box: box[0])
        sorted_boxes.extend(row)

    return sorted_boxes

# organizes boxes into a center point in pixels and a letter
def create_lists(boxes, mask, stencils, columns):
    final_letter_list = []
    coordinates = {}
    board_x, board_y = 1, 1

    for box in boxes:
        if box:
            x, y, w, h = box
            center = (x + w // 2, y + h // 2)

            crop = clean_crop(mask, box)
            if crop is None:
                letter = "?"
            else:
                letter = read_letter(crop, stencils)

            final_letter_list.append(letter.lower())

            coordinates[(board_x, board_y)] = center
        else:
            final_letter_list.append('#')

        # move to the next spot, move to next row at end of a row
        board_x += 1
        if board_x > columns:
            board_x = 1
            board_y += 1

    return final_letter_list, coordinates

def read_screen():
    # first filter boxes
    boxes = filtered_contours(contours)
    # then grab stencils
    stencils = load_stencils(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stencils'))

    # organized boxes by x then y
    boxes = word_hunt_organize_boxes(boxes)

    if len(boxes) == 16:
        columns = 4

    # 20 means it is an O shape
    elif len(boxes) == 20:
        new_boxes = []
        columns = 5
        while boxes:
            if len(new_boxes) in (0, 4, 12, 20, 24):
                new_boxes.append(None)
            else:
                new_boxes.append(boxes.pop(0))
        new_boxes.append(None)
        boxes = new_boxes

    # 21 means it is an X shape
    elif len(boxes) == 21:
        new_boxes = []
        columns = 5
        while boxes:
            if len(new_boxes) in (2, 10, 14, 22):
                new_boxes.append(None)
            else:
                new_boxes.append(boxes.pop(0))
        boxes = new_boxes
    elif len(boxes) == 25:
        columns = 5
    else:
        print("an error occured.")

    letters, coords = create_lists(boxes, mask, stencils, columns)



    return letters, coords, columns

letters, coords_dict, columns = read_screen()

words_list, tuple_list = word_hunt_solver(letters, columns)

print_scores(*score(words_list))

sorted_tuple = sorted(tuple_list, key=lambda t: len(t[0]), reverse=True)

start_time = time.perf_counter()
# works for 79 seconds 
stop = False

def on_press(key):
    global stop
    if key == keyboard.Key.esc:
        stop = True
        return False  # stop listening

listener = keyboard.Listener(on_press=on_press)
listener.start()

pyautogui.PAUSE = 0

for word, path in sorted_tuple:
    if stop or time.perf_counter() - start_time > 79:
        break

    pyautogui.moveTo(*coords_dict[path[0]])
    pyautogui.mouseDown(button='left')
    time.sleep(0.02)

    for coord in path[1:]:
        pyautogui.dragTo(*coords_dict[coord], duration=0, button='left', mouseDownUp=False)
        time.sleep(0.02)

    pyautogui.mouseUp(button='left')
    time.sleep(0.02)
            