# ChainKYC – AI-powered PAN KYC System

ChainKYC is an end-to-end, AI-powered KYC verification system for **Indian PAN cards**, built with:

- **Python**
- **Streamlit** (web UI)
- **OpenCV** (image processing)
- **TensorFlow/Keras** (InceptionV3 PAN detection model)
- **Tesseract OCR** via `pytesseract`
- **Twilio API** (OTP authentication)
- **IPFS via Pinata API** (decentralized storage)
- **Selenium** (automated form filling)

> This is a **reference/learning implementation**, not production-ready. It uses an untrained model head, a mock PAN database, and simple heuristics for OCR parsing.

---

## 1. Project structure

- `requirements.txt` – Python dependencies.
- `streamlit_app.py` – main Streamlit web interface.
- `chainkyc/`
  - `__init__.py` – package init.
  - `config.py` – environment & path configuration.
  - `pan_image_processing.py` – OpenCV-based preprocessing & cropping.
  - `pan_model.py` – InceptionV3-based classifier (PAN / Not PAN / Suspicious).
  - `ocr_extraction.py` – Tesseract OCR + regex extraction for PAN, name, DOB.
  - `pan_verification.py` – mock PAN database (CSV) and verification logic.
  - `otp_service.py` – Twilio SMS OTP send/verify.
  - `storage_ipfs.py` – upload to IPFS through Pinata.
  - `selenium_autofill.py` – Selenium automation to fill a sample verification form.
  - `sample_form.html` – local HTML form used by Selenium.

When first run, a mock database is created at:

- `data/mock_pan_db.csv`

---

## 2. Prerequisites

### Python & virtual environment

```bash
cd ChainKYC
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
```

### Tesseract OCR

Make sure Tesseract is installed and on your PATH.

- **macOS (Homebrew)**:

```bash
brew install tesseract
```

- **Ubuntu/Debian**:

```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
```

### Twilio setup (OTP)

Create a `.env` file in the project root (`ChainKYC/.env`) with:

```env
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_FROM_NUMBER=+1XXXXXXXXXX  # Twilio phone number
```

### Pinata / IPFS setup

In the same `.env` file, add **either** a JWT **or** API key/secret:

```env
PINATA_JWT=your_pinata_jwt   # preferred

# or (legacy API key/secret):
PINATA_API_KEY=your_pinata_api_key
PINATA_API_SECRET=your_pinata_api_secret
```

### Selenium & browser driver

Install Chrome (or a Chromium-based browser) and the matching ChromeDriver.

Example (macOS with Homebrew, adjust as needed):

```bash
brew install --cask google-chrome
brew install --cask chromedriver
```

Selenium will use the default `chromedriver` in your PATH.

---

## 3. Running ChainKYC (Streamlit UI)

From the `ChainKYC` directory with your virtualenv active:

```bash
streamlit run streamlit_app.py
```

This opens the Streamlit app in your browser (usually `http://localhost:8501`).

### Flow in the UI

1. **Upload PAN card image** (JPG/PNG).
2. **Enter phone number** in E.164 format (e.g., `+91XXXXXXXXXX`).
3. App performs:
   - OpenCV preprocessing (grayscale, denoise, contrast, edge detection, crop).
   - PAN card detection via InceptionV3-based model:
     - `PAN Card`, `Not PAN Card`, or `Suspicious`.
   - OCR with Tesseract to extract:
     - Name
     - Father's Name
     - PAN Number (`[A-Z]{5}[0-9]{4}[A-Z]`)
     - Date of Birth
   - PAN verification against mock CSV DB (`data/mock_pan_db.csv`).
4. If PAN verification succeeds:
   - **Send OTP** via Twilio.
   - User enters OTP, which is verified.
5. Upon successful OTP:
   - Upload the verified PAN image to Pinata (IPFS).
   - Display **IPFS hash** (CID).
6. Optionally:
   - Trigger **Selenium automation** to autofill `sample_form.html` with the extracted details.
7. A final report shows:
   - Extracted PAN details
   - PAN verification status
   - OTP status
   - IPFS hash

---

## 4. Mock PAN database

On first run, `chainkyc.pan_verification.init_mock_db()` creates `data/mock_pan_db.csv` with a few sample records, e.g.:

- `ABCDE1234F`, `RAHUL SHARMA`, `01/01/1990`
- `PQRSX5678Z`, `PRIYA VERMA`, `15/08/1988`

Use images whose OCR output approximates these details to see "Verified" status in the demo.

---

## 5. Training the PAN detection model on a real dataset

Out of the box, the InceptionV3 model uses an ImageNet backbone with a randomly
initialised classification head, so accuracy on real PAN images will be limited.

I’ve added a **training script**: `train_pan_model.py`.

### 5.1. Prepare your dataset

You must provide your own **legal** / **consented** dataset of PAN-like images,
or a synthetic dataset that mimics PAN cards. Create folders like:

```text
ChainKYC/
  data/
    pan_dataset/
      train/
        PAN Card/
          img1.jpg
          ...
        Not PAN Card/
          ...
        Suspicious/
          ...
      val/
        PAN Card/
        Not PAN Card/
        Suspicious/
```

Make sure the folder names match the class names exactly:

- `PAN Card`
- `Not PAN Card`
- `Suspicious`

### 5.2. Run training

From the `ChainKYC` directory with your virtualenv active:

```bash
python train_pan_model.py
```

This will:

- Fine‑tune the classifier head on your dataset.
- Save best weights (by validation accuracy) to:
  - `models/pan_inception_v3.h5`

The main app automatically loads these weights on startup via
`chainkyc.pan_model.get_model()`, so once training finishes, rerun the
Streamlit app and you should see much better predictions on real PAN cards.

> Tip: You can rerun training with more epochs or data as you gather a better dataset.

---

## 6. VS Code integration

With the `ChainKYC` folder opened in VS Code:

- Use the **Run & Debug** panel and pick:
  - `Streamlit: run ChainKYC` – launches the Streamlit app.
  - `Pytest: run tests` – runs the full test suite.
- Or use **Terminal → Run Task…**:
  - `Install dependencies`
  - `Run Streamlit app`
  - `Run tests`

---

## 7. Docker deployment

You can containerize ChainKYC using the provided `Dockerfile`.

Build the image:

```bash
cd ChainKYC
docker build -t chainkyc:latest .
```

Run the container:

```bash
docker run --rm -p 8501:8501 --env-file .env chainkyc:latest
```

Then open `http://localhost:8501` in your browser.

> Note: the Dockerfile installs Tesseract OCR; for Selenium automation inside the container, you would need to add a headless Chrome + driver setup, which is intentionally omitted here to keep the image smaller.

---

## 8. Notes & next steps

- **Model training**: The InceptionV3 top layer in `pan_model.py` is untrained. For real use, fine-tune it on a curated PAN dataset and load your trained weights.
- **OCR robustness**: The current heuristics work for demo purposes; in production, add layout-aware parsing, better DOB normalization, and error handling.
- **Security**: Never log OTPs or expose them in the UI; use secure storage (e.g., Redis) instead of in-memory dicts for OTP state.
- **Compliance**: Real KYC flows must comply with RBI/SEBI and data protection regulations; this project is for educational use only.

