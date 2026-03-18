from pathlib import Path
from types import SimpleNamespace

from unittest.mock import patch

from chainkyc import storage_ipfs


def test_upload_to_pinata_uses_jwt_and_returns_hash(tmp_path):
    # Create a temporary dummy image file
    img_path = tmp_path / "pan.jpg"
    img_path.write_bytes(b"fake-image-bytes")

    fake_response = SimpleNamespace(
        status_code=200,
        json=lambda: {"IpfsHash": "QmFakeHash123"},
        raise_for_status=lambda: None,
    )

    # Force use of JWT path so we can assert on Authorization header
    storage_ipfs.PINATA_JWT = "test-jwt-token"

    with patch("chainkyc.storage_ipfs.requests.post", return_value=fake_response) as mock_post:
        ipfs_hash = storage_ipfs.upload_to_pinata(img_path)

    assert ipfs_hash == "QmFakeHash123"
    assert mock_post.called
    args, kwargs = mock_post.call_args
    # Check URL and headers
    assert storage_ipfs.PINATA_BASE_URL in args[0]
    headers = kwargs.get("headers", {})
    assert headers.get("Authorization") == "Bearer test-jwt-token"


def test_upload_to_pinata_raises_for_missing_file(tmp_path):
    missing = tmp_path / "does_not_exist.png"
    try:
        storage_ipfs.upload_to_pinata(missing)
        assert False, "Expected FileNotFoundError"
    except FileNotFoundError:
        assert True

