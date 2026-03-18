from chainkyc.pan_verification import verify_pan, init_mock_db
from chainkyc.config import MOCK_DB_CSV


def test_verify_pan_success(tmp_path):
    # Use a copy of the mock DB to keep tests isolated
    init_mock_db(MOCK_DB_CSV)
    result = verify_pan("ABCDE1234F", "RAHUL SHARMA", "01/01/1990", path=MOCK_DB_CSV)
    assert result["status"] is True
    assert result["name_match"] is True
    assert result["dob_match"] is True


def test_verify_pan_fail_wrong_name(tmp_path):
    init_mock_db(MOCK_DB_CSV)
    result = verify_pan("ABCDE1234F", "SOMEONE ELSE", "01/01/1990", path=MOCK_DB_CSV)
    assert result["status"] is False
    assert result["name_match"] is False
    assert result["dob_match"] is True

