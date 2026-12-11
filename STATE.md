# STATE: custom Linux distro — name chosen: Ember (2026-12-11; ID `ember`)

Started 2026-12-11. Folder: ~/Codes/project-distro.

## Decisions (user, 2026-12-11)
- Base: Debian 13 "trixie" stable, built with live-build (Mint/MX style).
- Desktop: KDE Plasma 6 (lean set, not task-kde-desktop).
- Open source; public repo https://github.com/arnab-007/project-distro (created 2026-12-11, renamable).

## More decisions (user, 2026-12-11)
- SSH preinstalled (client+server); server OFF by default; per-machine host keys.
- SSH tunnelling must be easier than Ubuntu/Mint: custom GUI tunnel manager (milestone).
- Wi-Fi must work out of the box (wpasupplicant + firmware); real-hardware test needed.
- Warp terminal: preconfigured official repo, installed on first boot (ToS s.1.3 forbids
  bundling Warp's binary; client source is AGPL-3.0).
- Default shell zsh + Oh My Zsh, attractive theme, for all users.
- Security "like GrapheneOS" (as far as PC hardware allows): Secure Boot, LUKS2
  full-disk encryption ON by default, firewall default-deny, AppArmor, kernel
  sysctl hardening, unattended security updates, MAC randomisation, Flatpak
  permissions UI; hardened_malloc as opt-in switch.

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
  package list, Flathub + zram hooks, Actions workflow.
- First CI build OK 2026-12-10 (run 48633658041, ~20 min): live-image-amd64.hybrid.iso
  1.8 GB, sha256 b26c1c9f...68b; artifact id 16449388982 expires 2026-12-17.
  Hooks ran; Calamares, Plasma, SDDM, Firefox installed. Not booted yet.
  Log note: "No zstd ... using gzip" (add zstd for initramfs).
- Lab test 2026-12-11: first ISO stopped at SDDM login (user-setup missing: it is
  only a Recommends of live-config). Fixed (24b17cc: user-setup, live-tools,
  keyboard-configuration, locales, iproute2) + zstd (02e6584). Rebuilt on lab:
  boots to Plasma desktop (screens in ~/Codes/project-distro-screens). Pushed.
- 2026-12-11 lab: earlier lab ISOs were broken by chown -R of the work tree
  (cache got uid-1000 files, setgid lost, unlock failed). Fixed with
  scripts/docker-build.sh (only chowns outputs) + lb clean --purge (d85ca00).
  Clean ISO: idle RAM 1327 MB (VM 4 GB), boot 12.7 s, 1.86 GB ISO; lock/unlock
  verified (LockedHint yes->no); Calamares opens; Discover loads Debian apps;
  Flathub remote reachable. Screens: ~/Codes/project-distro-screens/ui-v2.
- Open: Discover "Update Issue" popup in live session (check details);
  no visual identity yet (stock Breeze); measure Ubuntu 24.04 in same VM.
- Old open issues seen: no installer icon on desktop; network tray icon may show
  disconnected; 12-hour US clock (locale default); boot menu waits for Enter;
  Debian/live-build branding in boot menu.

## Next
1. Fix open issues above, then test Calamares install to the VM disk.
   Lab VM setup: test on lab machine (ssh arnab: Mint 22.3, x86_64 i7-2600, 15 GB, 119 GB free,
   docker yes, /dev/kvm only via docker --device, no sudo w/o password).
   Clone at ~/Codes/project-distro there; build in privileged debian:trixie container
   (log ~/Codes/project-distro-build.log); boot with QEMU+KVM in a container, VNC on
   localhost, view from Mac via ssh -L. Name: Ember (no Linux distro clash found 2026-12-11).
2. Fix missing packages from first build log; boot ISO in a VM.
3. Branding (name, logo, wallpaper, SDDM/Plasma theme), welcome app.
4. Benchmarks vs Ubuntu 24.04 in the same VM.
