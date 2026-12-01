import cv2 as cv
import numpy as np
import mss, os, pyautogui, time
from stencil import crop_stencils
from solvers import anagrams_solver
from pynput import keyboard

# capture screenshot 

with mss.mss() as sct:
    shot = sct.grab(sct.monitors[1])

img = cv.cvtColor(np.array(shot), cv.COLOR_BGRA2BGR)

"""tests"""
# word_hunt = cv.imread('/Users/bob/Documents/Github/word-hunt-solver/test_screenshots/wordhunttest.png')
# word_bite = cv.imread('/Users/bob/Documents/Github/word-hunt-solver/test_screenshots/wordbitetest.png')
# anagrams = cv.imread('/Users/bob/Documents/Github/word-hunt-solver/test_screenshots/anagramstest.png')

# img = word_hunt

# rescale image to 1080p

img = cv.resize(img, (1920, 1080), interpolation=cv.INTER_AREA)

copy = img.copy()

# convert to hsv scale

hsv = cv.cvtColor(img, cv.COLOR_BGR2HSV)

# mask to pre-determined color range; every wood grained color is white and everything else is black

mask = cv.inRange(hsv, (10, 50, 180), (30, 150, 255))

# find contour in order to get the dimensions of the grid
# external gives outer edges of each white island (skips letter holes)
# simple approximation only gives corners of squares

contours, hierarchy = cv.findContours(mask, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)

# filter down to only the boxes for the game

def filtered_contours(contours):

    boxes = []
    for contour in contours:
        x, y, w, h = cv.boundingRect(contour)
        if 50 < w < 100 and 50 < h < 100 and 0.8 < w / h < 1.25:
            boxes.append((x, y, w, h))

    return boxes

# crops each letter box

def clean_crop(mask, box):
    x, y, w, h = box

    # crop the tile, trimming the edges
    margin = int(w * 0.1)
    tile = mask[y + margin : y + h - margin, x + margin : x + w - margin]

    # make the letter white and the background black
    tile = cv.bitwise_not(tile)

    # crop tightly around the letter
    points = cv.findNonZero(tile)
    if points is None:
        return None
    lx, ly, lw, lh = cv.boundingRect(points)
    letter = tile[ly : ly + lh, lx : lx + lw]

    # pad the shorter side with black so it becomes a square
    size = max(lw, lh)
    top = (size - lh) // 2
    bottom = size - lh - top
    left = (size - lw) // 2
    right = size - lw - left
    letter = cv.copyMakeBorder(letter, top, bottom, left, right, cv.BORDER_CONSTANT, value=0)

    # resize to a standard size
    letter = cv.resize(letter, (32, 32), interpolation=cv.INTER_NEAREST)

    return letter

def anagrams_organize_boxes(boxes):
    # all tiles are in one row, so just sort left to right by x
    return sorted(boxes, key=lambda box: box[0])

# load stencils into a dictionary

def load_stencils(folder):
    stencils = {}
    for filename in os.listdir(folder):
        if filename.endswith(".png"):
            letter = filename[:-4]  # "A.png" -> "A"
            path = os.path.join(folder, filename)
            stencils[letter] = cv.imread(path, cv.IMREAD_GRAYSCALE)
    return stencils

# read letters and compare to stencil to find match

def read_letter(crop, stencils):
    best_letter = "?"
    best_score = float("inf")

    for letter, stencil in stencils.items():
        score = cv.absdiff(crop, stencil).mean()  # lower = more similar
        if score < best_score:
            best_score = score
            best_letter = letter

    return best_letter


# organizes anagram boxes into a letter list and a dictionary of
# position in the row -> center point in 1080p pixels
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
    stencils = load_stencils("/Users/bob/Documents/Github/word-hunt-solver/stencils")

    # organized boxes by x then y
    boxes = anagrams_organize_boxes(boxes)

    # grab letters list and coordinates list returned as final letter list, coordinates

    letters, coords = create_lists(boxes, mask, stencils)
    enter_button_coords = enter_button(boxes)
    return letters, coords, enter_button_coords


letters, coords_dict, enter_button_coords = read_screen()

words_list, tuple_list = anagrams_solver(letters)

sorted_tuple = sorted(tuple_list, key=lambda t: len(t[0]), reverse=True)


print("Starting in 1 seconds")

time.sleep(1)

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
        time.sleep(0.1)

    pyautogui.click(*enter_button_coords)
    time.sleep(0.1)
            