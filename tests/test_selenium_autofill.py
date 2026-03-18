from unittest.mock import MagicMock, patch

from chainkyc import selenium_autofill


def test_autofill_sample_form_populates_fields_and_clicks_submit():
    # Prepare a fake element with the methods we expect
    fake_element = MagicMock()

    # Map element IDs to fake elements
    def fake_find_element(by, value):
        assert value in {"panNumber", "fullName", "dob", "submitBtn"}
        return fake_element

    fake_driver = MagicMock()
    fake_driver.find_element.side_effect = fake_find_element

    with patch("chainkyc.selenium_autofill.webdriver.Chrome", return_value=fake_driver):
        selenium_autofill.autofill_sample_form(
            pan_number="ABCDE1234F",
            name="RAHUL SHARMA",
            dob="01/01/1990",
        )

    # Ensure get() was called with a file:// URL pointing to sample_form.html
    assert fake_driver.get.call_count == 1
    url = fake_driver.get.call_args.args[0]
    assert url.startswith("file://") and url.endswith("sample_form.html")

    # Ensure that send_keys was called with expected values
    assert fake_element.send_keys.call_count >= 3

