# Card Scanner — App Store / Google Play build

This folder wraps the web app (`../index.html`) as a native app using [Capacitor](https://capacitorjs.com). The scanning code is the same; inside the app, sharing uses the phone's native share sheet.

## What you need
- **iPhone app:** a Mac with Xcode installed (free from the Mac App Store), plus an Apple Developer account ($99/year).
- **Android app:** Android Studio (Mac, Windows or Linux), plus a Google Play developer account ($25, one time).
- Node.js 20 or newer.

## First-time setup
```bash
cd app
npm install
npx cap add ios        # creates the ios/ project
npx cap add android    # creates the android/ project
npm run icons          # makes every icon size from resources/icon.png
```

### Camera permission (required)
**iOS:** open `ios/App/App/Info.plist` and add this inside `<dict>`:
```xml
<key>NSCameraUsageDescription</key>
<string>Card Scanner uses the camera to photograph your trading cards.</string>
```

**Android:** open `android/app/src/main/AndroidManifest.xml` and add this above `<application>`:
```xml
<uses-permission android:name="android.permission.CAMERA" />
```

## Build and run
```bash
npm run ios       # copies the latest index.html, syncs, opens Xcode
npm run android   # same for Android Studio
```
- **Xcode:** pick your team under *Signing & Capabilities*, plug in your iPhone, and press ▶ to test. To publish, use *Product → Archive → Distribute App → App Store Connect*.
- **Android Studio:** press ▶ to test on a phone. To publish, use *Build → Generate Signed App Bundle* and upload the `.aab` to Google Play Console.

After you change `../index.html`, run `npm run ios` or `npm run android` again to pick up the update.

## Selling it as a one-time purchase
- **App Store Connect:** create the app, set **Price** to a paid tier (one-time, no subscription), and enroll in the App Store Small Business Program for the reduced 15% commission.
- **Privacy:** the app collects no data. Everything stays on the phone. Answer "Data Not Collected" in the App Privacy section and use `../privacy.html` as your privacy policy link.
- **Screenshots:** you need 6.9" and 6.5" iPhone screenshots. Take them on a phone, or in the Xcode simulator with sample card photos.
- **Before you launch,** make the GitHub repo **private**, so nobody can copy the code for free. GitHub Pages on a private repo needs a paid GitHub plan; you can move the free web version to Cloudflare Pages, or drop the web version entirely.
