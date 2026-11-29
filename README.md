# Card Scanner

Phone web app for scanning baseball, football and Pokémon cards for eBay listings.

- Mount your phone over a card slot, tap **Calibrate** with the slot empty.
- Drop a card in — when it's still, the app photographs it, straightens it and crops it.
- **Fronts** pass: scan a whole stack face up. **Backs** pass: flip the stack and scan again —
  each back is matched to its front by order (`card-001-front.jpg`, `card-001-back.jpg`).
- Scans page shows each pair side by side and warns if counts don't match.
- **Share** saves to Photos in front/back order (in batches of 40), or download a ZIP.

Everything runs in the browser; scans are stored on the phone only.
Camera access needs HTTPS, so open it from the GitHub Pages link, then use *Add to Home Screen*.
