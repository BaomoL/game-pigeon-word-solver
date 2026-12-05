
# used to create stencils for each letter

import os
import cv2 as cv
from ocr import clean_crop
def crop_stencils(boxes, mask, letters):

    for box, letter in zip(boxes, letters):
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stencils', letter + '.png')
        if os.path.exists(path):
            continue
        crop = clean_crop(mask, box)
        cv.imwrite(path, crop)
        print("saved", letter)