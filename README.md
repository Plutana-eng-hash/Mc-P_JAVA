# Plt-JAVA

An Android companion launcher for Minecraft: Java Edition. Plt-JAVA manages official Minecraft client downloads and profiles, then hands off game execution to a compatible Android Java/LWJGL runtime such as a current PojavLauncher/Amethyst build.

> **Runtime requirement:** Android cannot execute desktop Minecraft JARs by itself. A compatible Android JVM, LWJGL/OpenGL translation layer, audio libraries, and runtime-specific launch integration are required. This initial app manages version metadata and client artifacts; it does not bundle or impersonate those runtime components.

## Features
- Official Mojang version manifest and client JAR downloads with SHA-1 verification.
- Release, snapshot, and historical versions exposed only when present in the manifest.
- Local offline display-name profiles (not Microsoft authentication).
- Download progress, installed-version list, storage and memory preferences.
- Touch-control layout reference/settings for use with the runtime.
- GitHub Actions debug APK build and artifact upload.

## Build
Open in Android Studio or run `./gradlew assembleDebug`. GitHub Actions builds on pushes and pull requests.

## Runtime
Install a compatible Android Minecraft Java runtime separately. Use its own supported import/instance workflow to launch downloaded client versions. Plt-JAVA currently does not claim automatic runtime handoff because third-party launch intent APIs are not stable or standardized.

Minecraft is © Mojang/Microsoft. This project is unofficial and is not affiliated with Mojang or Microsoft. Client downloads are retrieved from Mojang's version metadata endpoints. The community-maintained gist is used as a supplementary version reference only.
