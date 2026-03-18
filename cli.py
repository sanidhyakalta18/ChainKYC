from pathlib import Path
import argparse

from chainkyc.pan_image_processing import enhance_pan_image
from chainkyc.pan_model import classify_pan_image
from chainkyc.ocr_extraction import extract_pan_fields
from chainkyc.pan_verification import verify_pan


def run_cli(image_path: Path) -> None:
    print(f"[ChainKYC CLI] Verifying PAN image: {image_path}")

    if not image_path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")

    _, _ = enhance_pan_image(image_path)
    label, confidence, _ = classify_pan_image(image_path)
    print(f"PAN model prediction: {label} (confidence: {confidence:.2%})")

    fields = extract_pan_fields(image_path)
    print("Extracted fields:")
    for key in ["name", "father_name", "pan_number", "dob"]:
        print(f"  {key}: {fields.get(key)}")

    verification = verify_pan(
        fields.get("pan_number"),
        fields.get("name"),
        fields.get("dob"),
    )
    print("Verification result:")
    print(verification)


def main():
    parser = argparse.ArgumentParser(description="ChainKYC CLI – PAN image verification")
    parser.add_argument("image", type=str, help="Path to PAN card image")
    args = parser.parse_args()

    run_cli(Path(args.image))


if __name__ == "__main__":
    main()

