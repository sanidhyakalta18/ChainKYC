from pathlib import Path
from typing import Dict, Any

import requests

from .config import PINATA_BASE_URL, PINATA_JWT, PINATA_API_KEY, PINATA_API_SECRET


def upload_to_pinata(image_path: Path, metadata: Dict[str, Any] | None = None) -> str:
    """
    Upload a verified PAN image to IPFS via Pinata.

    Returns the IPFS hash (CID).
    """
    if not image_path.exists():
        raise FileNotFoundError(f"Image file not found: {image_path}")

    headers = {}
    if PINATA_JWT:
        headers["Authorization"] = f"Bearer {PINATA_JWT}"
    else:
        headers["pinata_api_key"] = PINATA_API_KEY
        headers["pinata_secret_api_key"] = PINATA_API_SECRET

    files = {"file": (image_path.name, image_path.open("rb"))}
    data = {}
    if metadata:
        data["pinataMetadata"] = (
            None,
            '{"name": "ChainKYC-PAN", "keyvalues": {}}',
            "application/json",
        )

    resp = requests.post(PINATA_BASE_URL, files=files, headers=headers)
    resp.raise_for_status()
    payload = resp.json()
    return payload.get("IpfsHash", "")

