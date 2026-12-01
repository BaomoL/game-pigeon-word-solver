import cv2 as cv
import numpy as np
import mss, os, math, pyautogui, time
from stencil import crop_stencils
from solvers import word_hunt_solver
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


# organizes boxes into a center point in 1080p pixels and a letter
def create_lists(boxes, mask, stencils, columns):
    final_letter_list = []
    coordinates = {}
    board_x, board_y = 1, 1

    for box in boxes:
        x, y, w, h = box
        center = (x + w // 2, y + h // 2)

        crop = clean_crop(mask, box)
        if crop is None:
            letter = "?"
        else:
            letter = read_letter(crop, stencils)

        final_letter_list.append(letter.lower())

        coordinates[(board_x, board_y)] = center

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
    stencils = load_stencils("/Users/bob/Documents/Github/word-hunt-solver/stencils")

    # organized boxes by x then y
    boxes = word_hunt_organize_boxes(boxes)

    columns = round(math.sqrt(len(boxes)))

    # grab letters list and coordinates list returned as final letter list, coordinates

    letters, coords = create_lists(boxes, mask, stencils, columns)
    return letters, coords, columns

letters, coords_dict, columns = read_screen()

words_list, tuple_list = word_hunt_solver(letters, columns)

sorted_tuple = sorted(tuple_list, key=lambda t: len(t[0]), reverse=True)


print("Starting in 1 second")

time.sleep(1)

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
            