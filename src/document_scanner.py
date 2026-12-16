"""Automatic document scanner built on the class exercise "text scanner.py".

The original script applied a perspective transform using four hardcoded
corner points, then used grayscale, Gaussian blur, thresholding, Canny edges
and contour approximation to find a four-cornered shape and run OCR.

This version keeps that image-processing pipeline but detects the document
outline automatically, so no corner coordinates are hardcoded. The detected
corners are ordered, warped to a flat rectangle, and the result can be saved.
An optional black-and-white mode applies the grayscale/threshold step from the
original script to the flattened document.
"""

import argparse
import sys
import time
from pathlib import Path

import cv2 as cv
import numpy as np

MIN_CONTOUR_AREA_RATIO = 0.05  # ignore contours covering less than 5% of the image
PREVIEW_WINDOW = "Document Scanner"
RESULT_WINDOW = "Scanned Document"


def order_corners(points):
    """Order four points as top-left, top-right, bottom-right, bottom-left."""
    points = np.array(points, dtype=np.float32).reshape(4, 2)
    ordered = np.zeros((4, 2), dtype=np.float32)

    # Top-left has the smallest x+y; bottom-right has the largest x+y.
    sums = points.sum(axis=1)
    ordered[0] = points[np.argmin(sums)]
    ordered[2] = points[np.argmax(sums)]

    # Top-right has the smallest y-x; bottom-left has the largest y-x.
    differences = np.diff(points, axis=1).ravel()
    ordered[1] = points[np.argmin(differences)]
    ordered[3] = points[np.argmax(differences)]
    return ordered


def _largest_quad(edges, image_shape):
    """Find the largest contour that approximates to four corners."""
    height, width = image_shape[:2]
    min_area = MIN_CONTOUR_AREA_RATIO * height * width

    contours, hierarchy = cv.findContours(edges, cv.RETR_TREE, cv.CHAIN_APPROX_NONE)
    # Check the biggest contours first, as in the original script.
    contours = sorted(contours, key=cv.contourArea, reverse=True)

    for contour in contours:
        area = cv.contourArea(contour)
        if area < min_area:
            break  # every remaining contour is smaller
        perimeter = cv.arcLength(contour, True)
        approx = cv.approxPolyDP(contour, 0.02 * perimeter, True)
        if len(approx) == 4:
            return approx.reshape(4, 2).astype(np.float32)
    return None


def find_document_corners(image, threshold_value=180):
    """Detect the document outline. Returns four (x, y) corners or None.

    First tries the original pipeline: Gaussian blur -> binary threshold ->
    Canny edges. If that finds nothing, falls back to Canny edges on the
    blurred grayscale image with a small dilation to close gaps.
    """
    gray = cv.cvtColor(image, cv.COLOR_BGR2GRAY)
    blurred = cv.GaussianBlur(gray, (5, 5), 0)

    # Strategy 1: preprocessing order from the original "text scanner.py".
    _, binary = cv.threshold(blurred, threshold_value, 255, cv.THRESH_BINARY)
    edges = cv.Canny(binary, 150, 300)
    corners = _largest_quad(edges, image.shape)
    if corners is not None:
        return corners

    # Strategy 2: fallback for scenes where a fixed threshold is not suitable.
    edges = cv.Canny(blurred, 75, 200)
    edges = cv.dilate(edges, np.ones((3, 3), dtype=np.uint8), iterations=1)
    return _largest_quad(edges, image.shape)


def warp_document(image, corners):
    """Flatten the document using a perspective transform to its own size."""
    top_left, top_right, bottom_right, bottom_left = order_corners(corners)

    width = int(max(
        np.linalg.norm(top_right - top_left),
        np.linalg.norm(bottom_right - bottom_left),
    ))
    height = int(max(
        np.linalg.norm(bottom_left - top_left),
        np.linalg.norm(bottom_right - top_right),
    ))
    if width == 0 or height == 0:
        raise ValueError("The detected document outline has zero width or height.")

    destination = np.array(
        [[0, 0], [width - 1, 0], [width - 1, height - 1], [0, height - 1]],
        dtype=np.float32,
    )
    source = np.array([top_left, top_right, bottom_right, bottom_left], dtype=np.float32)
    matrix = cv.getPerspectiveTransform(source, destination)
    return cv.warpPerspective(image, matrix, (width, height))


def make_black_and_white(scanned, threshold_value=180):
    """Apply the grayscale, blur and threshold steps from the original script."""
    gray = cv.cvtColor(scanned, cv.COLOR_BGR2GRAY)
    smooth = cv.GaussianBlur(gray, (5, 5), 0)
    _, binary = cv.threshold(smooth, threshold_value, 255, cv.THRESH_BINARY)
    return binary


def draw_detected_corners(image, corners):
    """Return a copy of the image with the document outline and corners drawn."""
    preview = image.copy()
    cv.polylines(preview, [corners.astype(np.int32)], True, (0, 255, 0), 3)
    for corner in corners:
        cv.circle(preview, (int(corner[0]), int(corner[1])), 6, (0, 0, 255), -1)
    return preview


def save_image(path, image):
    """Save an image, creating the output folder if necessary."""
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if not cv.imwrite(str(output_path), image):
        raise OSError(f"Could not write image to {output_path}")
    return output_path


def scan_frame(frame, threshold_value=180, black_and_white=False):
    """Detect, warp and optionally threshold one frame.

    Returns (corners, result). Both are None when no document is found.
    """
    corners = find_document_corners(frame, threshold_value)
    if corners is None:
        return None, None
    scanned = warp_document(frame, corners)
    if black_and_white:
        scanned = make_black_and_white(scanned, threshold_value)
    return corners, scanned


def run_image(args):
    """Scan a single image file."""
    image = cv.imread(args.input)
    if image is None:
        print(f"Error: could not read image '{args.input}'.", file=sys.stderr)
        return 1

    corners, scanned = scan_frame(image, args.threshold, args.bw)
    if corners is None:
        print(
            "Error: no four-cornered document outline was found. "
            "Try a different --threshold value or an image with more contrast.",
            file=sys.stderr,
        )
        return 1

    output_path = args.output or "output/scanned.png"
    try:
        saved_path = save_image(output_path, scanned)
    except OSError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    ordered = order_corners(corners)
    corner_text = ", ".join(f"({int(x)}, {int(y)})" for x, y in ordered)
    print(f"Document corners (top-left, top-right, bottom-right, bottom-left): {corner_text}")
    print(f"Scanned document size: {scanned.shape[1]}x{scanned.shape[0]} pixels")
    print(f"Saved scanned document to {saved_path}")

    if args.show:
        cv.imshow("Detected Document Boundary", draw_detected_corners(image, corners))
        cv.imshow(RESULT_WINDOW, scanned)
        print("Press any key in an OpenCV window to close.")
        cv.waitKey(0)
        cv.destroyAllWindows()

    return 0


def run_webcam(args):
    """Scan a document held in front of the webcam."""
    camera = cv.VideoCapture(args.camera)
    if not camera.isOpened():
        print(f"Error: could not open webcam {args.camera}.", file=sys.stderr)
        return 1

    try:
        while True:
            ok, frame = camera.read()
            if not ok:
                print("Error: failed to read a frame from the webcam.", file=sys.stderr)
                break

            corners = find_document_corners(frame, args.threshold)
            preview = frame.copy()
            if corners is not None:
                cv.polylines(preview, [corners.astype(np.int32)], True, (0, 255, 0), 3)
                status = "Document detected - press SPACE to scan"
                color = (0, 255, 0)
            else:
                status = "No document detected"
                color = (0, 0, 255)
            cv.putText(preview, status, (10, 30), cv.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
            cv.putText(preview, "SPACE: scan   ESC / q: quit", (10, 60), cv.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv.imshow(PREVIEW_WINDOW, preview)

            key = cv.waitKey(1) & 0xFF
            if key in (27, ord("q")):
                break

            if key == 32:  # SPACE
                if corners is None:
                    print("No document outline found. Move the document fully into view and try again.")
                    continue
                try:
                    scanned = warp_document(frame, corners)
                    if args.bw:
                        scanned = make_black_and_white(scanned, args.threshold)
                    output_path = args.output or f"output/scan_{time.strftime('%Y%m%d_%H%M%S')}.png"
                    saved_path = save_image(output_path, scanned)
                    print(f"Saved scanned document to {saved_path}")
                    cv.imshow(RESULT_WINDOW, scanned)
                except (ValueError, OSError) as error:
                    print(f"Error: {error}", file=sys.stderr)
    finally:
        camera.release()
        cv.destroyAllWindows()

    return 0


def parse_args():
    parser = argparse.ArgumentParser(description="Detect, flatten and save a document from an image or webcam.")
    parser.add_argument("--input", help="Path to the input image")
    parser.add_argument("--webcam", action="store_true", help="Capture from the webcam instead of reading a file")
    parser.add_argument("--camera", type=int, default=0, help="Webcam index (default: 0)")
    parser.add_argument("--output", help="Output image path (default: output/scanned.png for images)")
    parser.add_argument(
        "--threshold",
        type=int,
        default=180,
        help="Intensity threshold used for edge detection and --bw (default: 180, as in the original script)",
    )
    parser.add_argument("--bw", action="store_true", help="Save a black-and-white scan using grayscale and thresholding")
    parser.add_argument("--show", action="store_true", help="Show the detected boundary and scanned result")
    return parser.parse_args()


def main():
    args = parse_args()
    if not args.input and not args.webcam:
        print("Error: provide --input PATH or use --webcam.", file=sys.stderr)
        return 1
    if args.input and args.webcam:
        print("Error: use either --input or --webcam, not both.", file=sys.stderr)
        return 1

    if args.webcam:
        return run_webcam(args)
    return run_image(args)


if __name__ == "__main__":
    sys.exit(main())
