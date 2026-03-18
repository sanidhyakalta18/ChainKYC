from pathlib import Path
from typing import Optional
import tempfile
import hashlib

import streamlit as st
from PIL import Image

from chainkyc.pan_image_processing import enhance_pan_image
from chainkyc.pan_model import classify_pan_image
from chainkyc.ocr_extraction import extract_pan_fields
from chainkyc.pan_verification import verify_pan
from chainkyc.otp_service import send_otp_via_twilio, verify_otp
from chainkyc.storage_ipfs import upload_to_pinata
from chainkyc.selenium_autofill import autofill_sample_form


st.set_page_config(
    page_title="ChainKYC - PAN Verification",
    page_icon="🔗",
    layout="wide",
)

with st.sidebar:
    st.markdown("### 🔗 ChainKYC")
    st.markdown("AI-powered KYC for Indian PAN cards.")
    st.markdown("---")
    st.markdown("**Steps**")
    st.markdown("1. Upload PAN image\n2. Auto-extract phone\n3. Verify PAN\n4. Complete OTP\n5. Upload to IPFS")

st.markdown(
    "<h1 style='text-align: center;'>ChainKYC – PAN Verification</h1>",
    unsafe_allow_html=True,
)
st.markdown(
    "<p style='text-align: center; color: #9ca3af;'>"
    "Deep-learning powered PAN verification with OCR, OTP, and decentralized storage."
    "</p>",
    unsafe_allow_html=True,
)


def main():
    uploaded_file = st.file_uploader("Upload PAN Card Image", type=["png", "jpg", "jpeg"])

    if uploaded_file is None:
        st.info("Upload a PAN card image to start verification.")
        return

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir) / uploaded_file.name
        tmp_path.write_bytes(uploaded_file.getvalue())

        # Hash of the PAN image to show decentralized value alongside IPFS
        image_bytes = tmp_path.read_bytes()
        pan_image_hash = hashlib.sha256(image_bytes).hexdigest()

        tab_overview, tab_ocr, tab_verification, tab_report = st.tabs(
            ["📷 Image & Model", "🔍 OCR", "✅ Verification & OTP", "📄 Final Report"]
        )

        # Run OCR and field extraction early so we can cross-check the CNN decision
        try:
            fields = extract_pan_fields(tmp_path)
        except Exception as exc:
            msg = str(exc)
            if "TesseractNotFoundError" in msg or "tesseract is not installed" in msg.lower():
                st.error(
                    "OCR engine (Tesseract) is not installed or not found in PATH.\n\n"
                    "**macOS fix (Homebrew):**\n"
                    "- Run: `brew install tesseract`\n"
                    "- Then restart the Streamlit app.\n\n"
                    "If you already installed it, ensure `tesseract` is available in your terminal: `which tesseract`."
                )
                return
            st.error(f"OCR failed: {exc}")
            return

        with tab_overview:
            st.subheader("Image Preview & Processing")
            st.image(Image.open(tmp_path), caption="Uploaded PAN Image", use_column_width=True)

            processed_gray, cropped_color = enhance_pan_image(tmp_path)
            col_g1, col_g2 = st.columns(2)
            with col_g1:
                st.image(processed_gray, caption="Enhanced Grayscale (for OCR)", clamp=True)
            with col_g2:
                st.image(cropped_color, caption="Detected PAN Region (heuristic crop)", use_column_width=True)

            label, confidence, probs = classify_pan_image(tmp_path)
            st.markdown(f"**Model Prediction:** `{label}` &nbsp;&nbsp; • &nbsp;&nbsp; Confidence: `{confidence:.2%}`")

            has_pan_number = bool(fields.get("pan_number"))
            raw_text_upper = (fields.get("raw_text") or "").upper()
            looks_like_pan_text = "INCOME TAX" in raw_text_upper or "PERMANENT ACCOUNT NUMBER" in raw_text_upper

            # Hybrid gating logic:
            # - If CNN says "Not PAN Card" AND we see no PAN-like number / keywords -> hard reject.
            # - If CNN says "Not PAN Card" BUT regex/keywords strongly suggest PAN -> continue with strong warning.
            # - "Suspicious" continues with warning (existing behaviour).
            if label == "Not PAN Card" and not (has_pan_number or looks_like_pan_text):
                st.error(
                    "The uploaded image does not look like a PAN card and no valid PAN number "
                    "could be detected. Please upload a clearer PAN image."
                )
                return
            elif label == "Not PAN Card" and (has_pan_number or looks_like_pan_text):
                st.warning(
                    "The model thinks this is **Not PAN Card**, but OCR detected a PAN-like number or PAN-related "
                    "text. Continuing with verification, but treat this result with caution."
                )
            elif label == "Suspicious":
                st.warning("The uploaded image looks suspicious. Proceeding with caution.")

        with tab_ocr:
            st.subheader("OCR Extraction")
            st.text_area("Raw OCR Text", value=fields["raw_text"], height=200)

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Name", fields.get("name") or "N/A")
                st.metric("Father's Name", fields.get("father_name") or "N/A")
            with col2:
                st.metric("PAN Number", fields.get("pan_number") or "N/A")
                st.metric("Date of Birth", fields.get("dob") or "N/A")
                st.metric("Phone (extracted)", fields.get("phone_number") or "N/A")

        verification = verify_pan(fields.get("pan_number"), fields.get("name"), fields.get("dob"))
        otp_verified = False
        ipfs_hash: Optional[str] = None

        with tab_verification:
            st.subheader("Mock PAN Database Verification")
            if verification["status"]:
                st.success("PAN details verified against mock database.")
            else:
                st.error(f"PAN verification failed: {verification['reason']}")

            with st.expander("Show verification details"):
                st.json(verification)

            if verification["status"]:
                st.markdown("---")
                st.subheader("OTP Authentication")
                phone_number = fields.get("phone_number")
                if not phone_number:
                    st.warning(
                        "No phone number could be extracted from the PAN image. "
                        "OTP verification cannot proceed."
                    )
                else:
                    st.info(f"Using extracted phone number: **{phone_number}**")

                    if st.button("Send OTP via Twilio"):
                        try:
                            send_otp_via_twilio(phone_number)
                            st.success("OTP sent to extracted phone number. Please check your phone.")
                            st.session_state["otp_sent_to"] = phone_number
                        except Exception as exc:
                            st.error(f"Failed to send OTP: {exc}")

                    if "otp_sent_to" in st.session_state and st.session_state["otp_sent_to"] == phone_number:
                        user_otp = st.text_input("Enter OTP received on phone", type="password")
                        if st.button("Verify OTP"):
                            if verify_otp(phone_number, user_otp):
                                st.success("OTP verified successfully.")
                                st.session_state["otp_verified"] = True
                            else:
                                st.error("Invalid or expired OTP.")

                otp_verified = bool(st.session_state.get("otp_verified", False))

                if otp_verified:
                    st.markdown("---")
                    st.subheader("Upload to IPFS (Pinata)")
                    if st.button("Upload verified PAN to IPFS"):
                        try:
                            ipfs_hash = upload_to_pinata(tmp_path)
                            st.success(f"Uploaded to IPFS via Pinata. Hash: `{ipfs_hash}`")
                            st.session_state["ipfs_hash"] = ipfs_hash
                        except Exception as exc:
                            st.error(f"Failed to upload to IPFS: {exc}")

                    ipfs_hash = st.session_state.get("ipfs_hash")

                    st.markdown("---")
                    st.subheader("Selenium Automation (Optional)")
                    if st.button("Autofill Sample Web Form with Extracted Details"):
                        try:
                            autofill_sample_form(
                                pan_number=fields.get("pan_number") or "",
                                name=fields.get("name") or "",
                                dob=fields.get("dob") or "",
                            )
                            st.success("Launched browser and autofilled sample form.")
                        except Exception as exc:
                            st.error(f"Failed to run Selenium automation: {exc}")

        with tab_report:
            st.subheader("Final Verification Report")

            st.write("**Extracted PAN Details**")
            st.json(
                {
                    "name": fields.get("name"),
                    "father_name": fields.get("father_name"),
                    "pan_number": fields.get("pan_number"),
                    "dob": fields.get("dob"),
                    "phone_number": fields.get("phone_number"),
                }
            )

            st.write("**Statuses**")
            st.json(
                {
                    "pan_verification_status": verification["status"],
                    "pan_verification_reason": verification["reason"],
                    "otp_status": bool(st.session_state.get("otp_verified", False)),
                    "ipfs_hash": st.session_state.get("ipfs_hash"),
                    "pan_image_hash_sha256": pan_image_hash,
                }
            )


if __name__ == "__main__":
    main()

