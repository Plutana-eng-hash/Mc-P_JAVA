# Plt-JAVA — Minecraft Java 1.16.5 browser build

This web target now builds an actual browser JVM/runtime using [ikvmcraft](https://github.com/r58Playz/ikvmcraft), rather than presenting an empty folder setup page.

## What the build does

- Compiles the upstream IKVM + Mono WebAssembly runtime and browser frontend.
- Sets the launcher's default game version to **Minecraft Java 1.16.5**.
- Sets the default Fabric Loader to **0.16.14**.
- Publishes the complete static site to the `web-build` branch.
- Adds cross-origin isolation headers needed for `SharedArrayBuffer`, threaded WebAssembly, and the browser filesystem.

The game client, libraries, and assets are downloaded into browser storage after you sign in. This repository does not contain or redistribute Mojang's Minecraft JARs/assets.

## Requirements

- A current Chromium-based browser with WebAssembly, WebGPU/WebGL support, OPFS, and `SharedArrayBuffer`.
- A legitimate Minecraft: Java Edition account. The upstream launcher uses Microsoft sign-in.
- Enough device memory. The upstream runtime translates Java bytecode in WebAssembly and can be demanding; a low-memory phone may not be able to run it smoothly.
- Serve the published site from a host that preserves the headers in `_headers`. **A raw GitHub file URL is not a playable website**, and GitHub Pages does not let this repository set the required response headers.

## Hosting

After the `Build Minecraft Java 1.16.5 for the browser` workflow succeeds, deploy the contents of the `web-build` branch as a static site using Cloudflare Pages or Netlify. Keep the included `_headers` file at the site root. The headers are:

- `Cross-Origin-Opener-Policy: same-origin`
- `Cross-Origin-Embedder-Policy: require-corp`

Without cross-origin isolation, the runtime will report that the browser is unsupported because `SharedArrayBuffer` is unavailable.

## Build source and license

The browser runtime is built from the pinned upstream revision:

- Repository: https://github.com/r58Playz/ikvmcraft
- Revision: `62b4a29c483a2a4e80d85e689edf868958e5625c`
- License: GNU AGPL v3; the upstream license and source reference are included in the published site.

This is an unofficial project and is not approved by or associated with Mojang or Microsoft.

## Android/APK isolation

The web workflow only builds files under `web/` and the web runtime output. It does not edit the Android application source or `.github/workflows/android.yml`.
