from chainkyc.otp_service import generate_otp, verify_otp, _otp_store


def test_otp_generate_and_verify():
    phone = "+911234567890"
    otp = generate_otp(phone)
    assert len(otp) == 6
    assert phone in _otp_store

    assert verify_otp(phone, otp) is True
    # Second attempt should fail because OTP is consumed
    assert verify_otp(phone, otp) is False

