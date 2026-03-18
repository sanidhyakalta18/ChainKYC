from __future__ import annotations

import functools

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import pandas as pd

from .config import MOCK_DB_CSV, DATA_DIR


@dataclass
class PanRecord:
    pan_number: str
    name: str
    dob: str


def init_mock_db(path: Path = MOCK_DB_CSV) -> None:
    """
    Initialize a small mock PAN database if it does not exist already.
    """
    if path.exists():
        return

    DATA_DIR.mkdir(exist_ok=True)
    df = pd.DataFrame(
        [
            {"PAN": "ABCDE1234F", "Name": "RAHUL SHARMA", "DOB": "01/01/1990"},
            {"PAN": "PQRSX5678Z", "Name": "PRIYA VERMA", "DOB": "15/08/1988"},
            {"PAN": "LMNOP9999Q", "Name": "AMIT KUMAR", "DOB": "10/10/1995"},
        ]
    )
    df.to_csv(path, index=False)


@functools.lru_cache(maxsize=1)
def load_mock_db(path: Path = MOCK_DB_CSV) -> pd.DataFrame:
    init_mock_db(path)
    return pd.read_csv(path)


def verify_pan(
    pan_number: Optional[str],
    name: Optional[str],
    dob: Optional[str],
    path: Path = MOCK_DB_CSV,
) -> dict:
    """
    Match extracted PAN details against the mock database.
    Performs case-insensitive comparison for name and string match for DOB.
    """
    db = load_mock_db(path)

    if not pan_number:
        return {"status": False, "reason": "PAN number not detected", "record": None}

    upper_pan_number = pan_number.upper()
    recs = db[db["PAN"] == upper_pan_number]
    if recs.empty:
        return {"status": False, "reason": "PAN not found in mock database", "record": None}

    rec = recs.iloc[0]
    
    upper_name_from_input = name.upper() if name else None
    name_match = bool(upper_name_from_input and rec["Name"] == upper_name_from_input)
    
    dob_match = bool(dob and rec["DOB"] == dob)

    status = bool(name_match and dob_match)
    reason = "Verified successfully" if status else "Mismatch in name or DOB"

    return {
        "status": status,
        "reason": reason,
        "record": {
            "PAN": rec["PAN"],
            "Name": rec["Name"],
            "DOB": rec["DOB"],
        },
        "name_match": name_match,
        "dob_match": dob_match,
    }
