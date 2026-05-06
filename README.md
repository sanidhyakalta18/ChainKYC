ChainKYC
ChainKYC is a blockchain-based system that allows users to complete KYC once and reuse it securely across multiple platforms, reducing repeated verification and improving efficiency.
Why this exists
KYC today is repetitive and inefficient.
Users have to upload the same documents (like PAN card) again and again for different services.
This project tries to solve that by:
Storing verification status securely
Allowing reuse across platforms
Reducing redundant verification steps
What I built
A system where users can submit KYC data once
Verification status can be reused instead of reprocessed
Basic handling of user data and verification flow
Separation of sensitive data (off-chain) vs verification logic (on-chain)
Challenges I faced
This was the most interesting part of the project.
PAN card validation issues:
Acceptance and validation of PAN data was inconsistent across datasets and formats
Data collection problems:
Getting clean, usable KYC data was harder than expected
Synthetic dataset generation:
I had to generate synthetic datasets that mimic different user classes, which took multiple iterations to make realistic
On-chain vs off-chain decisions:
Figuring out what data should go on blockchain vs stored off-chain for privacy and performance
Debugging and iteration:
A lot of time went into debugging flows where things didn’t fail explicitly but didn’t work correctly either
I also used AI tools to speed up debugging and explore approaches, but the actual implementation decisions and integration were done manually.
## Tech Stack

- Python
- Inception CNN (Fraud Detection Model)
- Tesseract OCR (Document Processing)
- Scikit-learn
- REST API
- Twilio (OTP Authentication)
- IPFS (Decentralized Storage)
How to Run
git clone https://github.com/sanidhyakalta18/ChainKYC.git
cd ChainKYC
# install dependencies
# run the project
(Fill exact commands based on your project)
Future Improvements
Better real-world dataset integration
Stronger validation mechanisms
Improved UI/UX
Scaling the system for multiple services
Project Status
Work in progress / learning project — focused more on solving real problems than making it production-ready.
Author
Sanidhya Kalta


