# ChainKYC

ChainKYC is an AI-based KYC verification system that automates document validation and reduces repeated verification across platforms using OCR, fraud detection, and decentralized storage.

## What I Built
- OCR pipeline using Tesseract to extract data from documents  
- Fraud detection model (Inception CNN) trained on labelled dataset  
- REST API for KYC processing and validation  
- OTP authentication using Twilio  
- IPFS integration for decentralized storage  

## System Flow
1. User uploads document  
2. OCR extracts fields (PAN, name, etc.)  
3. Backend validates data  
4. CNN model checks for fraud  
5. Result generated + stored (IPFS reference)  

## Results
- 94% accuracy in fraud detection  
- ~40% faster verification using OCR  
- Processed 500+ identities with no data exposure  

## Challenges
- PAN validation was inconsistent across datasets  
- Collecting clean KYC data was harder than expected  
- Generating realistic synthetic datasets took multiple iterations  
- Deciding what to store on IPFS vs off-chain  
- Debugging issues with no clear errors  

Used AI tools for debugging and exploring approaches, but implementation decisions were done manually.

## Tech Stack
Python · Inception CNN · Tesseract OCR · Scikit-learn · REST API · Twilio · IPFS  

## Demo

<img width="1440" height="900" alt="Chain_KYC" src="https://github.com/user-attachments/assets/477788da-3d1d-446f-bb9a-7e06fb934239" />

<img width="1440" height="900" alt="chain_kyc1" src="https://github.com/user-attachments/assets/e6c20432-5af0-474c-abe8-c038a617f408" />


## How to Run
```bash
git clone https://github.com/sanidhyakalta18/ChainKYC.git
cd ChainKYC
pip install -r requirements.txt
python app.py







