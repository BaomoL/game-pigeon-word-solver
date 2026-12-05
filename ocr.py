import os
import cv2 as cv

# filter down to only the boxes for the game

def filtered_contours(contours):

    # keep only square-ish boxes that aren't tiny specks
    squares = []
    for contour in contours:
        x, y, w, h = cv.boundingRect(contour)
        if w > 20 and h > 20 and 0.8 < w / h < 1.25:
            squares.append((x, y, w, h))

    if not squares:
        return []

    # tiles are all the same size, so keep boxes close to the typical (median) width
    widths = sorted(box[2] for box in squares)
    typical = widths[len(widths) // 2]

    boxes = []
    for box in squares:
        if 0.75 * typical < box[2] < 1.25 * typical:
            boxes.append(box)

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
