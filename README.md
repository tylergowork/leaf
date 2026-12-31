# Leaf · Markdown Reader

[Official website](https://tylergowork.github.io/leaf/) · [简体中文](https://tylergowork.github.io/leaf/zh/) · [Install from the Chrome Web Store](https://chromewebstore.google.com/detail/khibkdjnekdmolhjlgdlcdcmognjglfm)

This repository contains Leaf’s public website. The Leaf name, logo, screenshots and promotional artwork are reserved.

## Multilingual site

Run `python3 tools/build.py` from the repository root and commit the generated pages and sitemap together with their sources. The build uses the Python standard library. Each locale has its own static URLs and metadata. The home page matches the browser language, and a manual selection is saved locally for this site. Other locales fall back to English.

Edit the translated text in `locales/`, and edit the localized layout in `tools/build.py`. The original long-form pages in `templates/` are maintained separately. Keep the translated summaries aligned with the originals.
For the mobile language regression check, install Playwright for development with `npm install --no-save --package-lock=false playwright`, install Chromium with `npx playwright install chromium`, then run `node tools/check.cjs`. The test uses a disposable browser and local files only.
