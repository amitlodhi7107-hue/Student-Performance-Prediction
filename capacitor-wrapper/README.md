# Android wrapper

1. Install Node.js LTS and Android Studio.
2. Replace `YOUR-RENDER-APP-URL` in `capacitor.config.json` with your real Render HTTPS URL.
3. Open terminal in this folder and run:
   ```bash
   npm install
   npx cap add android
   npx cap sync android
   npx cap open android
   ```
4. Android Studio: Build → Build Bundle(s) / APK(s) → Build APK(s).

This is a WebView wrapper around the deployed web app, so the phone needs internet connectivity.
