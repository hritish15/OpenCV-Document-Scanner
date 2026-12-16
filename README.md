# OpenCV Document Scanner

An automatic document scanner built with OpenCV. Load a photo (or capture one with a webcam), and the application finds the document outline, works out its four corners, applies a perspective transform and saves a flattened scan.

This project is an extension of my class exercise `text scanner.py`, which used the same preprocessing and contour pipeline but relied on hardcoded corner points. Here the corners are detected automatically from the image.

## Features

- Load an image file or capture from a webcam.
- Automatic document boundary detection (no hardcoded corner coordinates).
- Four-corner ordering (top-left, top-right, bottom-right, bottom-left).
- Perspective transformation to a flat, correctly proportioned rectangle.
- Optional black-and-white scan mode using grayscale, Gaussian blur and thresholding.
- Saves the scanned result; webcam scans get a timestamped filename by default.
- Optional preview windows showing the detected boundary and the final scan.
- Webcam is released and windows are closed cleanly on exit.

## Demonstration

> Screenshots and GIFs are not included yet. See [demonstrations/README.md](demonstrations/README.md) for capture instructions.

Good captures for this project:

- Before/after screenshot: the detected boundary overlay on `Final_image.jpg` next to the flattened colour scan.
- Screenshot of the black-and-white scan (`--bw`).
- GIF of the webcam mode: the green outline locking onto the document, followed by pressing `SPACE` and the flattened result appearing.

## Technologies Used

- Python 3
- OpenCV (`opencv-python`)
- NumPy

## Computer Vision Concepts

- Grayscale conversion (`cv.cvtColor`)
- Gaussian blur (`cv.GaussianBlur`)
- Binary thresholding (`cv.threshold`)
- Edge detection (`cv.Canny`)
- Contour detection (`cv.findContours`)
- Contour perimeter (`cv.arcLength`) and polygon approximation (`cv.approxPolyDP`)
- Sorting contours by area and selecting the largest four-corner candidate
- Corner ordering from coordinate sums and differences
- Perspective transform (`cv.getPerspectiveTransform`, `cv.warpPerspective`)

## Installation

1. Clone the repository and enter its folder:

   ```bash
   git clone https://github.com/<your-username>/opencv-document-scanner.git
   cd opencv-document-scanner
   ```

2. (Recommended) Create a virtual environment:

   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS / Linux
   source .venv/bin/activate
   ```

3. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

### Dependencies

- `opencv-python>=4.8`
- `numpy>=1.24`

## Execution

Scan the included sample business card:

```bash
python src/document_scanner.py --input assets/Final_image.jpg --output output/scanned.png --show
```

Without `--show` the program still detects, warps and saves the scan but does not open windows, which also works on machines without a display.

Scan from a webcam:

```bash
python src/document_scanner.py --webcam
```

In webcam mode a live preview is shown with the detected outline drawn in green. Press `SPACE` to scan the current frame and `ESC` or `q` to quit.

## Usage Examples

Save a black-and-white scan:

```bash
python src/document_scanner.py --input assets/Final_image.jpg --output output/scanned_bw.png --bw
```

Use a different camera and output file, with a timestamped default output name:

```bash
python src/document_scanner.py --webcam --camera 1 --output output/my_scan.png
```

Adjust the intensity threshold when detection fails on a darker or brighter photo:

```bash
python src/document_scanner.py --input assets/Final_image.jpg --threshold 150 --show
```

### Command-line options

| Option | Description |
| --- | --- |
| `--input PATH` | Input image file |
| `--webcam` | Capture from the webcam instead of a file |
| `--camera N` | Webcam index (default: `0`) |
| `--output PATH` | Output image path (default: `output/scanned.png` for images, timestamped file for webcam) |
| `--threshold N` | Intensity threshold used for edge detection and `--bw` (default: `180`, as in the original script) |
| `--bw` | Save a black-and-white scan using grayscale, blur and thresholding |
| `--show` | Show the detected boundary and scanned result windows |

## Project Structure

```text
opencv-document-scanner/
├── README.md
├── requirements.txt
├── .gitignore
├── LICENSE
├── src/
│   └── document_scanner.py
├── assets/
│   └── Final_image.jpg
├── learning_exercises/
│   └── text_scanner.py
└── demonstrations/
    └── README.md
```

The `learning_exercises/text_scanner.py` file is the original class script. It uses a Tkinter file dialog, hardcoded corner points and Tesseract OCR, so running it needs `pytesseract` and the Tesseract engine (see the OCR Toolkit project) — it is kept for reference and comparison with the improved scanner.

## How It Works

1. Convert to grayscale, blur with a 5x5 Gaussian filter, threshold at 180 and run Canny edge detection (the original script's preprocessing order).
2. Find contours and sort them by area, largest first. Ignore contours covering less than 5% of the image.
3. Approximate each contour with `cv.approxPolyDP` (2% of its perimeter). The first contour with exactly four corners is the document.
4. If the threshold-based attempt finds nothing, fall back to Canny edges on the blurred image with a small dilation.
5. Order the four corners, compute the output width and height from the distances between them, and warp with `cv.warpPerspective`.
6. Optionally apply grayscale, blur and thresholding to produce a black-and-white scan.

## Known Limitations

- Detection assumes the document is the largest bright four-cornered object with reasonable contrast against the background. Cluttered backgrounds, heavy shadows, curled pages or very low contrast can prevent detection.
- The default threshold of 180 comes from the original training script and suits bright documents on dark backgrounds; use `--threshold` or add lighting for other scenes.
- Only the document outline is detected; pages with multiple panels or a non-rectangular outline are not handled.
- Very small or heavily skewed documents may have slightly stretched proportions because the output size is based on the detected quadrilateral.
- OCR is not part of this project; the flattened image is meant to be passed to a separate OCR tool such as the OCR Toolkit project.
- **Validation note:** image mode (colour and `--bw`) was run successfully on `assets/Final_image.jpg` with OpenCV 5.1 headless; it found corners `(132, 220), (693, 86), (833, 362), (215, 567)` and produced a 651x356 scan. Webcam mode and window-based previews were syntax-checked only and could not be runtime-tested without a camera/display.

## Future Improvements

- Add adaptive or Otsu thresholding as additional detection strategies.
- Improve corner line fitting (for example, intersecting fitted lines) for cleaner edges.
- Add automatic brightness/contrast clean-up and optional shadow removal.
- Add a multi-page batch mode for scanning a folder of photos.
- Optionally hand the flattened scan to the OCR Toolkit directly.

## Acknowledgements

This project builds on my OpenCV training exercise `text scanner.py` (perspective transform, grayscale, Gaussian blur, thresholding, Canny edges, contour approximation) together with the thresholding and contour-feature exercises from the same course. The original hardcoded corner points were replaced with automatic detection, and webcam capture, saving and preview options were added.
