# Security

MedCheck reads a medicine photo or typed text and compares it with a local CDSCO "not of standard quality" list. It gives information, not medical advice.

## Report a problem
Open a private security advisory on GitHub ("Security" tab, "Report a vulnerability"), or email shashank.edu02@gmail.com. Please do not file public issues for vulnerabilities. Expect a reply within a week.

## What is protected
- **Uploads**: photos are checked (size, real image type, pixel limit) and processed in memory. They are not saved or logged. OCR runs a local program with the image sent through stdin, no temp file, no shell.
- **No outside services**: no external OCR or AI call, no analytics.
- **Dependencies**: runtime pins in `requirements.txt`, test tools in `requirements-dev.txt`. Dependabot and `pip-audit` run in CI.
- **Data**: the dataset is rebuilt from the official extraction in CI (`build_dataset.py --check`).

## Not covered
Hosted use uploads the photo to the host's server (see `docs/DEPLOYMENT.md`). There is no login.
