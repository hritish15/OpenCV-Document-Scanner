import cv2 as cv
import numpy as np
import pytesseract as pyt
from tkinter import Tk
from tkinter.filedialog import askopenfilename

#opening file dialog to select image

Tk().withdraw() #to hide tkinter symbol

filename = askopenfilename()

#to load image

image = cv.imread(filename)

#defining endpoints of an image

pts1 = np.float32([[110,190], [600,75], [725,315], [185,490]])
pts2 = np.float32([[100,100], [700,100], [700,500], [100,500]])

#calculate perspective from the given points

M = cv.getPerspectiveTransform(pts1, pts2)

#applying perspective transform to get image

dst = cv.warpPerspective(image, M, (800,600))

#converting image to grayscale

dst_gray = cv.cvtColor(dst, cv.COLOR_BGR2GRAY)

#smoothing

dst_gray_smooth = cv.GaussianBlur(dst_gray, (5,5), 0)

#thresholding

ret, dst_gray_smooth_thresh = cv.threshold(dst_gray_smooth, 180, 255, cv.THRESH_BINARY)

#canny edge detection

dst_gray_smooth_edge = cv.Canny(dst_gray_smooth_thresh, 150, 300)

#to find contours

contours, hierarchy = cv.findContours(dst_gray_smooth_edge, cv.RETR_TREE, cv.CHAIN_APPROX_NONE)

#finding contours with 4 corners

for contour in contours:

    perimeter = cv.arcLength(contour, True)
    approx = cv.approxPolyDP(contour, 0.02 * perimeter, True)

    if len(approx) == 4:
        (x, y, w, h) = cv.boundingRect(approx)
        final_image = cv.rectangle(dst, (x, y), (x+w, y+h), (0,0,255), 3)
        break

#to display original image

cv.imshow("original", image)
cv.waitKey(2000)

#display transformed image

cv.imshow("detected", final_image)
cv.waitKey(2000)

cv.destroyAllWindows()

#extract text from final image

text = pyt.image_to_string(final_image)
print(text)
