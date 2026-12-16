# Demonstration Capture Guide

No screenshots or GIFs have been captured yet. This file explains how to record them and what to expect.

## 1. Image Mode (Included Sample)

**Run:**

```bash
python src/document_scanner.py --input assets/Final_image.jpg --output output/scanned.png --show
```

**Expected output:** Two OpenCV windows appear: `Detected Document Boundary` (the original business-card photo with a green outline and red corner dots) and `Scanned Document` (the flattened card). The terminal prints the ordered corners, the output size (651x356 for the bundled sample) and the saved path. The scan is saved to `output/scanned.png`.

**Screenshots to capture:**

1. The detected-boundary window showing the green quadrilateral on the card.
2. The flattened colour scan.
3. Optionally a combined before/after image.

## 2. Black-and-White Mode

**Run:**

```bash
python src/document_scanner.py --input assets/Final_image.jpg --output output/scanned_bw.png --bw --show
```

**Expected output:** The `Scanned Document` window shows the flattened card converted to black text on white, using grayscale, Gaussian blur and thresholding at 180.

**Screenshot to capture:** the black-and-white scan window.

## 3. Webcam Mode

**Run:**

```bash
python src/document_scanner.py --webcam
```

**Expected output:** A preview window opens. Hold a rectangular sheet of paper or card in view; when it is detected, its outline turns green and the status line reads "Document detected - press SPACE to scan". Pressing `SPACE` opens the `Scanned Document` window and saves a timestamped PNG under `output/`. Press `ESC` or `q` to exit.

**Screenshots to capture:**

1. Live preview with the green outline around the document.
2. The flattened scan window after pressing `SPACE`.

**Good GIF idea:** Hold the document steady so the outline locks on, then press `SPACE` and show the flattened result. Keep it under 8 seconds. A second clip slowly moving the paper in and out of view shows detection working live.

## Notes

- Do not label test outputs (such as the synthetic scanner output) as screenshots of a live demo.
- Only add files to this folder after they have actually been captured.
