from pathlib import Path
from typing import Optional

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options as ChromeOptions


def _get_sample_form_url() -> str:
    """
    Build a file:// URL pointing to the local sample_form.html.
    """
    html_path = Path(__file__).resolve().parent / "sample_form.html"
    return html_path.resolve().as_uri()


def autofill_sample_form(
    pan_number: str,
    name: str,
    dob: str,
    driver: Optional[webdriver.Chrome] = None,
) -> None:
    """
    Open a sample verification form in a browser and autofill it using Selenium.

    The HTML form is stored as sample_form.html in the same package.
    """
    close_driver = False
    if driver is None:
        options = ChromeOptions()
        options.add_argument("--start-maximized")
        driver = webdriver.Chrome(options=options)
        close_driver = True

    url = _get_sample_form_url()
    driver.get(url)

    driver.find_element(By.ID, "panNumber").clear()
    driver.find_element(By.ID, "panNumber").send_keys(pan_number)

    driver.find_element(By.ID, "fullName").clear()
    driver.find_element(By.ID, "fullName").send_keys(name)

    driver.find_element(By.ID, "dob").clear()
    driver.find_element(By.ID, "dob").send_keys(dob)

    # Click submit button (optional)
    try:
        driver.find_element(By.ID, "submitBtn").click()
    except Exception:
        pass

    if close_driver:
        # Keep the browser open for a short while for visual inspection
        import time

        time.sleep(5)
        driver.quit()

