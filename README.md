# Ember

A lightweight, beginner-friendly Linux distribution based on **Debian 13 "trixie"** with **KDE Plasma 6**, secure by default.

> **Status: 0.1, first preview.** Installs and boots in virtual machines
> (BIOS and UEFI with Secure Boot). It has **not been tested on real
> hardware yet**: try it from the USB stick before installing, and please
> report what works and what does not (see [Testing on a real computer](#testing-on-a-real-computer)).

## Why Ember

- **Light:** a lean Plasma set instead of the full KDE task, no Snap, zram swap.
- **Lots of apps:** Debian's repositories plus Flathub in Discover, and Distrobox to run software packaged for Ubuntu, Fedora or Arch.
- **Secure by default:** full-disk encryption on by default (LUKS2 with Argon2id; one passphrase prompt at start-up), firewall on (firewalld, "public" zone; the SSH server is installed but off), AppArmor, kernel hardening settings, automatic security updates, Wi-Fi MAC address randomisation, and an optional hardened memory allocator.
- **Easy to install:** live USB with the Calamares installer; erase disk + encryption are the defaults.
- **Friendly terminal:** zsh with Oh My Zsh, autosuggestions and syntax highlighting for every user.
- **Optional apps in one window:** after the first login, **Welcome to Ember** offers Visual Studio Code, Warp and Proton Mail (from their official sources; their licences or size keep them off the ISO) and GIMP, Inkscape and Kdenlive, with tick boxes. Open it again any time from the app menu.
- **Smaller installs:** the installer keeps only the translations of the languages you choose (English is always kept), saving about 700 MB.

### Measured so far

Same virtual machine for every number (KVM, 4 cores, 4 GB RAM, 30 GB disk); details in [docs/SCORECARD.md](docs/SCORECARD.md).

| | Ember 0.1 |
|---|---|
| ISO size | 2.0 GB (2013 MiB) |
| Boot, installed (`systemd-analyze`, encrypted disk) | 9.4 s |
| Idle RAM, live session | 1.3 GB |

Comparisons with Ubuntu and Linux Mint in the same VM are planned.

## Ember tools

- **Tunnels** (`ember-tunnels`, `ember-tunnel`): SSH port forwards, reverse
  forwards and SOCKS proxies in a few clicks; each runs as a systemd user
  service, reconnects by itself and can start at login.
- **Hardened Memory** (`ember-hardened-memory`, `sudo ember-hardened-malloc`):
  switch GrapheneOS's hardened_malloc on for all programs (Balanced or Strong).
- **Welcome to Ember** (`ember-welcome`): tick boxes for the optional apps.
- **Driver Manager** (`driver-helper`): recommended NVIDIA driver, Secure Boot signing.
- **Hardware check** (`ember-hwcheck`): PASS/WARN report for a real PC.

## Download and install

1. Download `ember-0.1-amd64.hybrid.iso` and `SHA256SUMS` from the
   [Releases page](https://github.com/arnab-007/ember/releases).
2. Check the download: `sha256sum -c SHA256SUMS` (on a Mac: `shasum -a 256 -c SHA256SUMS`). It must print `OK`.
3. Write it to a USB stick of 8 GB or more (it will be erased) with
   [balenaEtcher](https://etcher.balena.io), Rufus (DD mode) or `dd`.
4. Boot the computer from the stick, try Ember, then double-click **Install Ember**.

Needs a 64-bit Intel or AMD PC (Apple Silicon Macs cannot run it). Tested
with 4 GB RAM and a 30 GB disk.

## Testing on a real computer

Real-hardware reports are the most useful contribution right now. Follow
[docs/HARDWARE-TEST.md](docs/HARDWARE-TEST.md) (about 20 minutes, nothing
is installed unless you choose to), run `ember-hwcheck`, and open an issue
with the report.

## Build

The ISO is built by GitHub Actions on every push (see `.github/workflows/build-iso.yml`) and attached as a workflow artifact. The build fails if the ISO reaches 2 GiB (GitHub's release file limit). A smoke test then boots the ISO in QEMU, under BIOS and under UEFI with Secure Boot, and checks the live session over the serial console (`tools/smoke-boot.py`; run it locally with `python3 tools/smoke-boot.py --fw uefi --iso ember-*.iso`).

To build on any Linux machine with Docker: `scripts/docker-build.sh` (add `--purge` for a fully clean build).

To build directly on a Debian 13 machine or VM (root required):

```sh
sudo apt install live-build
sudo lb config
sudo lb build
```

### Layout

- `auto/config`: live-build options (release, architecture, installer, ISO labels)
- `config/package-lists/`: packages on the ISO
- `config/hooks/normal/`: scripts run inside the image while it is built
- `config/includes.chroot/`: files copied into the image (Ember tools, installer settings, branding)
- `branding/`, `tools/make-art.py`: logo and wallpaper sources

## Contributing

Bug reports, hardware reports and pull requests are welcome: see
[CONTRIBUTING.md](CONTRIBUTING.md). Security problems: see [SECURITY.md](SECURITY.md).

## Licence

Ember's own files in this repository (build configuration, scripts, tools,
artwork) are licensed under the **GNU General Public License v3.0 or later**;
see [LICENSE](LICENSE).

The ISO contains software from Debian and other projects under their own
licences; each package's licence is in `/usr/share/doc/<package>/copyright`
on the installed system. Source code for the Debian packages on a release
ISO is available from Debian (including [snapshot.debian.org](https://snapshot.debian.org)
for exact versions); each release lists the packages and versions it contains.
Also included: [Oh My Zsh](https://github.com/ohmyzsh/ohmyzsh) (MIT) and
[hardened_malloc](https://github.com/GrapheneOS/hardened_malloc) (MIT), built
from pinned upstream commits.

Ember is not affiliated with or endorsed by Debian, KDE, Canonical or the
makers of the third-party apps it installs.
