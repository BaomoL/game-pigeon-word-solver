import cv2 as cv
import numpy as np
import mss, os, pyautogui, time
from solvers import anagrams_solver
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


def anagrams_organize_boxes(boxes):
    # all tiles are in one row, so just sort left to right by x
    return sorted(boxes, key=lambda box: box[0])

# organizes anagram boxes into a letter list and a dictionary of
# position in the row -> center point in pixels
def create_lists(boxes, mask, stencils):
    final_letter_list = []
    coordinates = {}
    position = 1

    for box in boxes:
        x, y, w, h = box
        center = (x + w // 2, y + h // 2)

        crop = clean_crop(mask, box)
        if crop is None:
            letter = "?"
        else:
            letter = read_letter(crop, stencils)

        final_letter_list.append(letter.lower())
        coordinates[position] = center

        position += 1

    return final_letter_list, coordinates

def enter_button(boxes):
    first = boxes[0]
    last = boxes[-1]

    row_left = first[0]
    row_right = last[0] + last[2]
    row_width = row_right - row_left
    tile_center_y = first[1] + first[3] // 2

    enter_x = (row_left + row_right) // 2
    enter_y = tile_center_y - row_width // 2

    return (enter_x, enter_y)


def read_screen():
    # first filter boxes
    boxes = filtered_contours(contours)
    # then grab stencils
    stencils = load_stencils(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stencils'))

    # organized boxes by x then y
    boxes = anagrams_organize_boxes(boxes)

    # grab letters list and coordinates list returned as final letter list, coordinates

    letters, coords = create_lists(boxes, mask, stencils)
    enter_button_coords = enter_button(boxes)
    return letters, coords, enter_button_coords

letters, coords_dict, enter_button_coords = read_screen()

words_list, tuple_list = anagrams_solver(letters)
print_scores(*score(words_list))
sorted_tuple = sorted(tuple_list, key=lambda t: len(t[0]), reverse=True)

start_time = time.perf_counter()
# works for 59 seconds 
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
    if stop or time.perf_counter() - start_time > 59:
        break

    for position in path:
        pyautogui.click(*coords_dict[position])
        time.sleep(0.08)

    pyautogui.click(*enter_button_coords)
    time.sleep(0.08)
            