# Plt-JAVA

Plt-JAVA is a branded Android distribution of the Amethyst Minecraft: Java Edition launcher/runtime. It uses the upstream Android implementation for actual game execution: Java runtimes, LWJGL, graphics translation, audio, touch controls, version installation, and game launching.

## Build

GitHub Actions checks out this repository and the upstream Amethyst Android source (branch `v3_openjdk`), applies Plt-JAVA application branding, builds the complete Android application, and uploads `Plt-JAVA.apk`.

1. Open **Actions → Build Plt-JAVA (full Android Java runtime)**.
2. Select a successful run.
3. Download the `Plt-JAVA-Android-APK` artifact and install `Plt-JAVA.apk`.

## Runtime

The actual Minecraft Java execution engine is provided by upstream Amethyst Android, not by trying to execute a desktop JAR directly on Android. It supplies compatible JVMs, LWJGL/native graphics and audio components, Minecraft version management, touchscreen controls, and the game launch pipeline. Supported versions and device compatibility depend on upstream runtime support.

The small native prototype under `app/` documents the earlier version-browser experiment; the distributable APK is built from the full runtime source in CI.

## Upstream and licensing

- Runtime source: https://github.com/AngelAuraMC/Amethyst-Android
- Runtime build instructions: https://github.com/AngelAuraMC/Amethyst-Android/blob/v3_openjdk/README.md
- Amethyst is licensed under GNU LGPLv3. Retain applicable license notices and provide corresponding source for modified LGPL-covered components. The upstream source is checked out during CI; this repository does not claim ownership of it.
- Minecraft is © Mojang/Microsoft. Plt-JAVA is unofficial and is not affiliated with Mojang or Microsoft.

A Microsoft account is required for normal authenticated online play. Offline profiles, where supported, do not grant access to authenticated multiplayer servers.
