from pathlib import Path

from chainkyc.ocr_extraction import PAN_REGEX


def test_pan_regex_valid():
    text = "ABCDE1234F"
    assert PAN_REGEX.fullmatch(text)


def test_pan_regex_invalid():
    invalid_samples = [
        "ABCD1234F",  # 4 letters
        "ABCDE123F",  # 3 digits
        "ABCDE12345F",  # 5 digits
        "abcde1234f",  # lowercase
    ]
    for s in invalid_samples:
        assert not PAN_REGEX.fullmatch(s)

