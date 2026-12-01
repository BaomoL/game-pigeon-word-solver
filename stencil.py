
# used to create stencils for each letter

import os
import cv2 as cv
def crop_stencils(boxes, mask, letters):

    def clean_crop(mask, box):
        x, y, w, h = box

        # Crop the tile, trimming the edges
        margin = int(w * 0.1)
        tile = mask[y + margin : y + h - margin, x + margin : x + w - margin]

        # Make the letter white and the background black
        tile = cv.bitwise_not(tile)

        # Crop tightly around the letter
        points = cv.findNonZero(tile)
        if points is None:
            return None
        lx, ly, lw, lh = cv.boundingRect(points)
        letter = tile[ly : ly + lh, lx : lx + lw]

        # Pad the shorter side with black so it becomes a square
        size = max(lw, lh)
        top = (size - lh) // 2
        bottom = size - lh - top
        left = (size - lw) // 2
        right = size - lw - left
        letter = cv.copyMakeBorder(letter, top, bottom, left, right, cv.BORDER_CONSTANT, value=0)

        # Resize to a standard size
        letter = cv.resize(letter, (32, 32), interpolation=cv.INTER_NEAREST)

        return letter

    for box, letter in zip(boxes, letters):
        path = os.path.join("/Users/bob/Documents/Github/word-hunt-solver/stencils", letter + ".png")
        if os.path.exists(path):
            continue
        crop = clean_crop(mask, box)
        cv.imwrite(path, crop)
        print("saved", letter)