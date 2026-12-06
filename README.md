# Student Performance Prediction Using Machine Learning

A beginner-friendly Flask + SQLite + scikit-learn project with an admin login, student records, Random Forest score prediction, responsive UI, and basic PWA files.

## 1. Run locally (Windows PowerShell)

Install Python 3.11 or 3.12 and Git. Open this folder in VS Code, then run:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

Initial demo login:
- Username: `admin`
- Password: `admin123`

Change these before public deployment using environment variables.

## 2. Deploy on Render

1. Create a GitHub account and a new empty repository.
2. Upload this project's files to the repository.
3. In Render, choose **New + → Web Service**, then connect the repository.
4. Build command: `pip install -r requirements.txt`
5. Start command: `gunicorn app:app`
6. Add environment variables:
   - `SECRET_KEY`: a long random secret
   - `ADMIN_USERNAME`: your chosen admin username
   - `ADMIN_PASSWORD`: a strong unique password
7. Deploy. Open the Render URL and test `/health`.

Important: Render's free web service may sleep when idle. Its local filesystem may be ephemeral, so SQLite records can be lost after redeploy/restart. For persistent real use, attach a persistent disk or migrate to a managed PostgreSQL database. This starter is for learning/demo use, not production-grade student data storage.

## 3. Android APK path

This web app is responsive and includes a PWA manifest. First deploy it and confirm the public HTTPS URL works on a phone. You can install it from a supported mobile browser using **Add to Home screen / Install app**.

To create a separately installable Android APK, use the included `capacitor-wrapper` folder as a starting point. Install Node.js LTS and Android Studio, set the deployed URL in `capacitor.config.json`, then run:

```bash
npm install
npx cap add android
npx cap sync android
npx cap open android
```

In Android Studio, build the APK from **Build → Build Bundle(s) / APK(s) → Build APK(s)**. Keep the deployed site HTTPS. This wrapper loads the hosted web app; it needs internet access.

## Notes

- The sample CSV is generated automatically on first run for demonstration/training.
- Model prediction is an estimate, not a guaranteed exam result.
- Do not use real student personal data in a public demo without appropriate permission and security controls.
