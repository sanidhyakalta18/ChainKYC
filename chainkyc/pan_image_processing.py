from pathlib import Path
from typing import Tuple

import cv2
import numpy as np


def preprocess_image_for_model(image_path: Path, target_size: Tuple[int, int] = (299, 299)) -> np.ndarray:
    """
    Preprocess image for InceptionV3 model:
    - read
    - convert to RGB
    - resize
    - scale to [0, 1]
    """
    img = cv2.imread(str(image_path))
    if img is None:
        raise ValueError(f"Unable to read image at {image_path}")
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img_resized = cv2.resize(img_rgb, target_size)
    img_norm = img_resized.astype("float32") / 255.0
    return img_norm


def enhance_pan_image(image_path: Path) -> Tuple[np.ndarray, np.ndarray]:
    """
    Apply OpenCV-based preprocessing:
    - grayscale
    - denoise
    - contrast enhancement
    - edge detection
    - contour-based cropping of the largest rectangle (PAN region heuristic)

    Returns:
    - processed_gray: enhanced grayscale image
    - cropped_color: cropped color image focused on PAN card area (or original if crop fails)
    """
    img = cv2.imread(str(image_path))
    if img is None:
        raise ValueError(f"Unable to read image at {image_path}")

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    denoised = cv2.GaussianBlur(gray, (5, 5), 0)

    # Contrast Limited Adaptive Histogram Equalization (CLAHE)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    contrast = clahe.apply(denoised)

    edges = cv2.Canny(contrast, threshold1=50, threshold2=150)

    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    cropped = img
    if contours:
        # Largest contour by area
        c = max(contours, key=cv2.contourArea)
        x, y, w, h = cv2.boundingRect(c)
        if w > 0 and h > 0:
            cropped = img[y : y + h, x : x + w]

    return contrast, cropped

