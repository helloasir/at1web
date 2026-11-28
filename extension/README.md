# AT1 – Daily Bible Verse Chrome Extension

This folder contains the Chrome Manifest V3 extension for AT1.in.

## Features

- Shows the current daily Bible verse image.
- Previous / Next navigation.
- Jump back to Today.
- Share the AT1 verse link.
- Download the verse image.
- Open AT1.in.

## Content source

The extension reads the existing website data from:

- https://at1.in/verses.json
- https://at1.in/images/

The existing AT1 website is not modified by this extension.

## Test locally

1. Clone or pull the repository.
2. Open Chrome and go to chrome://extensions.
3. Enable Developer mode.
4. Click Load unpacked.
5. Select the repository's extension folder.
6. Click the AT1 extension icon and test the popup.

## Important

The extension intentionally does not include Google Tag Manager or other website-only scripts.

For Chrome Web Store publication, add suitable PNG icons (16x16, 32x32, 48x48 and 128x128) and add the icon paths to manifest.json.
