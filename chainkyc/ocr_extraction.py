from pathlib import Path
from typing import Any, Dict, Optional

import re
import shutil

import pytesseract
from PIL import Image

# PAN format: 5 letters + 4 digits + 1 letter (e.g., ABCDE1234F)
PAN_REGEX = re.compile(r"[A-Z]{5}[0-9]{4}[A-Z]")

# Simple Indian phone number patterns:
# - +91XXXXXXXXXX
# - 91XXXXXXXXXX
# - XXXXXXXXXX (10 digits starting with 6-9)
PHONE_REGEXES = [
    re.compile(r"\+91[-\s]*([6-9]\d{9})"),
    re.compile(r"\b91[-\s]*([6-9]\d{9})\b"),
    re.compile(r"\b([6-9]\d{9})\b"),
]

# Common patterns for DOB (DD/MM/YYYY or DD-MM-YYYY)
DOB_PATTERNS = [
    re.compile(r"\b\d{2}/\d{2}/\d{4}\b"),
    re.compile(r"\b\d{2}-\d{2}-\d{4}\b"),
]

# Common patterns for names (usually uppercase)
NAME_PATTERN = re.compile(r"^[A-Z\s]{3,}$")  # At least 3 uppercase letters and spaces


def _load_image(image_path: Path) -> Image.Image:
    return Image.open(image_path)

def _configure_tesseract() -> None:
    """
    Ensure pytesseract can find the tesseract binary.
    On macOS with Homebrew, the binary is commonly at /opt/homebrew/bin/tesseract or /usr/local/bin/tesseract.
    """
    if shutil.which("tesseract"):
        return

    candidates = [
        "/opt/homebrew/bin/tesseract",
        "/usr/local/bin/tesseract",
    ]
    for c in candidates:
        if Path(c).exists():
            pytesseract.pytesseract.tesseract_cmd = c
            return


def extract_text(image_path: Path) -> str:
    _configure_tesseract()
    img = _load_image(image_path)
    # Using psm 6 (Assume a single uniform block of text) can sometimes improve accuracy for documents
    return pytesseract.image_to_string(img, lang="eng", config="--psm 6")


def _extract_phone(lines: list[str]) -> Optional[str]:
    for line in lines:
        digits_only = re.sub(r"[^\d+]", "", line)
        for regex in PHONE_REGEXES:
            m = regex.search(digits_only)
            if not m:
                continue
            number = m.group(1)
            # Normalize to E.164 with +91
            if not number.startswith("+91"):
                number = "+91" + number[-10:]
            return number
    return None


def extract_pan_fields(image_path: Path) -> Dict[str, Any]:
    raw_text = extract_text(image_path)
    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]

    pan_number: Optional[str] = None
    dob: Optional[str] = None
    name: Optional[str] = None
    father_name: Optional[str] = None
    phone_number: Optional[str] = None

    for line in lines:
        match = PAN_REGEX.search(line.replace(" ", "").upper())
        if match:
            pan_number = match.group(0)
            break

    for line in lines:
        for pattern in DOB_PATTERNS:
            m = pattern.search(line)
            if m:
                dob = m.group(0)
                break
        if dob:
            break

    # Heuristic: pick first two plausible uppercase lines as name / father name
    candidate_names = [l.upper() for l in lines if NAME_PATTERN.search(l.upper()) and len(l.split()) >= 2]
    if candidate_names:
        name = candidate_names[0]
        if len(candidate_names) > 1:
            father_name = candidate_names[1]

    phone_number = _extract_phone(lines)

    return {
        "raw_text": raw_text,
        "lines": lines,
        "name": name,
        "father_name": father_name,
        "pan_number": pan_number,
        "dob": dob,
        "phone_number": phone_number,
    }
