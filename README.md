ChainKYC
ChainKYC is an AI-based KYC verification system that automates document validation and reduces repeated verification across platforms.
It combines OCR, fraud detection, and decentralized storage to process identity documents efficiently while minimizing manual intervention.
Why this exists
KYC today is repetitive and inefficient. Users are required to upload the same documents (like PAN card) across multiple platforms, leading to redundant verification and delays.
This project aims to:
Automate document verification
Detect fraudulent submissions
Reduce repeated KYC processes
Improve efficiency using AI + system design
What I Built
OCR pipeline using Tesseract to extract data from identity documents
Fraud detection model (Inception CNN) trained on labelled dataset
REST API to handle KYC requests and validation
OTP-based authentication using Twilio
IPFS integration for decentralized storage of document references
System Flow
User uploads KYC document
OCR extracts key fields (PAN, name, etc.)
Backend validates extracted data
Fraud detection model analyzes document authenticity
Verification result is generated
Document reference is stored on IPFS
Results
Achieved 94% accuracy in fraud detection using CNN model
Reduced verification time by ~40% using automated OCR pipeline
Processed 500+ identities with no data exposure incidents
Challenges I Faced
This was the most important part of the project.
PAN card validation issues:
Acceptance and validation of PAN data was inconsistent across datasets and formats
Data collection problems:
Getting clean and usable KYC datasets was harder than expected
Synthetic dataset generation:
Creating datasets that realistically represent multiple classes required multiple iterations
On-chain vs off-chain decisions:
Figuring out what should go on IPFS vs stay off-chain for privacy and performance
Debugging issues:
Many problems didn’t throw clear errors — things would just not work as expected, which made debugging time-consuming
I also used AI tools to speed up debugging and explore approaches, but most implementation and integration decisions were made manually.
Tech Stack
Python
Inception CNN (Fraud Detection Model)
Tesseract OCR (Document Processing)
Scikit-learn
REST API
Twilio (OTP Authentication)
IPFS (Decentralized Storage)
Demo
Upload interface
OCR output
Verification result
How to Run
git clone https://github.com/sanidhyakalta18/ChainKYC.git
cd ChainKYC
pip install -r requirements.txt
python app.py
(Update commands if your entry point is different)
Future Improvements
Better real-world dataset integration
Stronger validation mechanisms
Improved UI/UX
Scaling for multiple services and higher load
Project Status
Work in progress — focused more on solving real-world problems and learning system design rather than making it production-ready.
Author
Sanidhya Kalta


