# Mc-P Java Web — Minecraft 1.16.5 workspace

This is an **independent browser-side project**. It does not modify, compile, or replace the Android APK.

## Build

The GitHub Actions workflow `.github/workflows/web.yml` validates and packages `web/index.html` as a downloadable artifact named `mc-p-java-web`. The artifact contains a standalone HTML file.

## Local use

1. Download the `mc-p-java-web` artifact and extract `index.html`.
2. Open it in a recent Chromium-based browser. If the browser blocks folder access from `file://`, serve the containing folder from localhost.
3. Choose the folder containing the HTML file (or another folder you want to use). Approve read/write access.
4. The page creates `.Minecraft/` and standard subfolders in that selected directory.

The browser File System Access API requires an explicit user gesture and permission. Browsers do not allow a page to silently write beside itself.

## Runtime limitation — read before use

This artifact is currently a **storage/workspace bootstrap, not a playable Minecraft client**. The available Minecraft 1.16.5 WebAssembly port (giangnam0201/minecraft-web) is incomplete: essential game initialization and runtime systems are not implemented, so it cannot yet launch a playable world. This workflow deliberately does not package a fake launcher or report a playable build.

A complete 1.16.5 browser runtime still needs a functioning Java-to-WebAssembly port, game initialization, rendering, audio, input, threading and filesystem integration. The browser workspace is separated so that work can be added without touching the Android build.

## Storage

The selected folder contains `.Minecraft/` with `versions`, `libraries`, `assets`, `saves`, `mods`, `resourcepacks`, `shaderpacks`, `config`, `logs` and `screenshots`. A directory handle is remembered in IndexedDB where supported; browser permission may need to be granted again.

## Upstream research

- [giangnam0201/minecraft-web](https://github.com/giangnam0201/minecraft-web) — 1.16.5 TeaVM/WebAssembly experiment; currently incomplete.
- [chiikabu/webcraft](https://github.com/chiikabu/webcraft) — a more mature browser client, but for Minecraft 26.3, not 1.16.5. Its build cannot be substituted for the requested version.
