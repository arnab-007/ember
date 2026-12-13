# STATE: custom Linux distro — name chosen: Ember (2026-12-11; ID `ember`)

Started 2026-12-11. Folder: ~/Codes/project-distro.

## Decisions (user, 2026-12-11)
- Base: Debian 13 "trixie" stable, built with live-build (Mint/MX style).
- Desktop: KDE Plasma 6 (lean set, not task-kde-desktop).
- Open source; public repo https://github.com/arnab-007/ember (created 2026-12-11, renamable).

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

## Ember rebrand + fixes (commit db71cdd, 2026-12-11; build on lab)
- Done in config: logo (branding/ember-logo.svg), wallpaper (tools/make-art.py),
  accent #D65418 (EmberLight colours), Plymouth theme, Calamares branding,
  os-release via dpkg-divert, SDDM/lock wallpaper, About page, ISO name.
- GRUB_DISTRIBUTOR and Calamares bootloaderEntryName stay "Debian": signed
  GRUB expects EFI/debian. Rename only after an OVMF Secure Boot install test.
- Fixes: firewall page (firewalld desktop polkit policy), live Welcome page
  (--live-environment autostart; kded module off), no wallet popup in live,
  eza without icons, hidden calamares.desktop for the Wayland window icon.
- Proton Mail desktop times out in the VM only (curl/Firefox fine): real HW test.

- Round 2 (8339a96) verified in VM: boot menu Ember, splash flame+spinner,
  live welcome page, 'Ember Live User', hostname ember, installer 'Ember' label,
  firewall Enabled, About Ember 0.1. Pending rebuild: 614cd7b (orange isolinux
  highlight #AARRGGBB, hide boot text flash). Test harness: keys.sh needed '@'.

- b218168 (2026-12-11): Tunnels app/CLI (systemd user units, plain ssh), hardened_malloc
  switch (CXX_ALLOCATOR=false for Firefox), ember-hwcheck + docs/HARDWARE-TEST.md. ISO
  built and verified in VM. Repo renamed to github.com/arnab-007/ember (pushed ecd1331).

- ecd1331 ISO verified 2026-12-12: About page + installer footer links = github.com/arnab-007/ember,
  no old links, 0 failed units. ISO now 2.72 GB (>2 GB GitHub limit; squashfs 2.5 GB incl.
  Steam i386 libs; initrd 143 MB) -> must trim.
- 2026-12-12 install tests on ISO with a61fe16 (lab): BIOS and OVMF Secure Boot installs PASS
  (LUKS1+btrfs, GRUB asks passphrase once, SDDM login works, 0 failed units, firewall/AppArmor on,
  Warp+VS Code installed by firstboot; UEFI ESP has shimx64/grubx64/mmx64, mokutil SecureBoot enabled).
- 074817a rebuilt + BIOS install verified 2026-12-12: tester shell /bin/zsh, calamares pkg+launcher gone,
  graphical.target 7.9 s (firstboot no longer blocks), firstboot installs Warp+Code, 0 failed units.
  All commits pushed (24a3ee7); lab repo reset to origin/main.
- ISO trim analysis (2.72 GB; squashfs xz 2.39 GiB of 6.5 GB installed): apt lists+pkgcache 381 MB,
  server firmware (netronome/prestera/tesla-gsp/cavium/qlogic..) ~280 MB (from --firmware-chroot),
  docs 193 MB, Steam i386 340 MB, Proton Mail 326 MB, locales 708 MB. MKSQUASHFS_OPTIONS env passes
  to lb (try -b 1M -Xbcj x86). Experiment script: lab /tmp/exp.sh -> /tmp/exp-out.
- User chose (2026-12-12): Proton Mail moves to first boot; Steam stays on ISO.
- 690d810 trim: ISO 2004 MiB (limit 2048). BIOS install FAILED: Calamares removal list has
  never-installed names (live-boot-doc, live-task-*); without image apt lists apt can't locate them.
  Fix 9298c08 (hook keeps installed names only).
- 9298c08 ISO (2004 MiB) verified 2026-12-12, BIOS + OVMF Secure Boot installs PASS: live pkgs and
  installer removed, zsh, startup 16.5 s, 0 failed units, SecureBoot enabled, ESP shim/grub/mm,
  firstboot installed Warp + Code + Proton Mail. Pushed.
- Open: Calamares hwclock job logs "failed to run command 'hwclock'" (util-linux-extra missing;
  non-fatal). Margin under 2 GiB only 44 MiB: watch size on every package addition.
- Full test: lab ~/distro-vm/ti.sh bios|uefi (log ti-FW.log). UEFI installed-boot login can race
  the getty: re-login by hand if "== installed" section is empty.
- Lab VM: ~/distro-vm/vm.sh FW(bios|uefi) BOOT(cd|hd) [new]; disks disk-$FW.qcow2; uefi = OVMF
  ms.fd (Secure Boot). Test user: Ember Tester / tester / ember-test, pass emberpass1.
  ember-shots.sh ends by locking the screen: unlock (sudo loginctl unlock-session 1) before typing.

## Next
1. Done (ce5635d, 2026-12-12): util-linux-extra + CI size check (fails at >=2 GiB; CI run 48980269496
   green, 2006 MiB, margin 41 MiB). Lab ISO 2007 MiB, BIOS install PASS: Calamares hwclock job
   "Hwclock set using RTC method", /usr/sbin/hwclock present, RTC readable, 16.1 s startup, 0 failed
   units, firstboot installed Warp+Code+Proton Mail. ti.sh now greps hwclock (backup ti.sh.bak).
   tester PATH lacks /usr/sbin; sudo over serial run.sh can hang (wedged console). Old flow: vm.sh bios cd new; boot.sh; login.sh;
   install.sh go (Calamares stays on Finish page; check session.log "completion: succeeded");
   post.sh via base64 over run.sh; vm.sh bios hd; hdboot.sh; serial login tester. Lab: ssh arnab; build scripts/docker-build.sh (log BUILD_EXIT);
   VM container distro-vm (QEMU, VNC 5900, /vm/mon, /vm/ser, run.sh/vrun.sh).
1b. Kernel boot time (2026-12-13): installed VM kernel 8.7 s; 7 s was initramfs LUKS unlock
   (keyfile tried passphrase slot 0 first, ~2 s, then its own ~1.75M-iteration slot, ~2 s).
   4e82f9a: Calamares job ember-luks-keyslot (after fstab) moves keyfile to a 1000-iteration slot +
   crypttab key-slot=. Manual test on VM: kernel 4.4 s, total 9.4 s. Loop-image test of helper PASS.
   Lab ISO 2007 MiB; ti.sh bios + uefi(Secure Boot) PASS: job ran, crypttab key-slot=2, kernel
   4.5 s (bios) / 4.7 s (uefi), first-boot total 12.0 / 12.8 s, 0 failed units, firstboot apps OK. Left in kernel
   time (VM): crng init ~1.4 s, btrfs raid6 benchmark 0.56 s, floppy probe. GRUB passphrase unlock
   (slot 0, 1.75M iter) is slow too but is a security trade-off: user decision.
   384e96c: Ember /etc/motd + console-setup. Lab ISO 2013 MiB (margin 35 MiB); BIOS install PASS:
   motd Ember, 0 setupcon warnings, key-slot=2, kernel 4.9 s, 0 failed units, firstboot apps OK. VM view: VNCPW=ember123 ./vm.sh bios hd (macOS Screen Sharing needs a VNC
   password), Mac: /usr/bin/ssh -N -L 5902:172.17.0.2:5901 arnab (Warp's ssh wrapper breaks -L).
2. Real-hardware test (Wi-Fi, NVIDIA, Proton Mail, sleep).
3. SSH tunnel GUI, hardened_malloc switch, CI smoke boot, benchmarks.
