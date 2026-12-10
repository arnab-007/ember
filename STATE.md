# STATE: custom Linux distro (working name: ProjectDistro)

Started 2026-12-11. Folder: ~/Codes/project-distro.

## Decisions (user, 2026-12-11)
- Base: Debian 13 "trixie" stable, built with live-build (Mint/MX style).
- Desktop: KDE Plasma 6 (lean set, not task-kde-desktop).
- Open source; public GitHub repo (not created yet).

## Goals
- Lighter than Ubuntu (measure: idle RAM, ISO size, install size, boot time, same VM).
- More apps than Ubuntu: Debian repos + Flathub in Discover + Distrobox.
- User-friendly, well-structured UI: welcome app, settings hub, theme (later).

## Constraints
- Mac is arm64, 8 GB RAM, ~24 GB free, no Docker/QEMU: build on GitHub Actions
  (amd64 runner, privileged debian:trixie container). Test ISO in a VM.
- GitHub release files max 2 GB: keep ISO under 2 GB or host elsewhere.
- No "Ubuntu"/Canonical branding.

## Done
- Scaffold: auto/config (trixie, amd64, Calamares, no recommends, firmware),
  package list, Flathub + zram hooks, Actions workflow. Not built yet.

## Next
1. User: pick a name; create GitHub repo (needs OK); first CI build.
2. Fix missing packages from first build log; boot ISO in a VM.
3. Branding (name, logo, wallpaper, SDDM/Plasma theme), welcome app.
4. Benchmarks vs Ubuntu 24.04 in the same VM.
