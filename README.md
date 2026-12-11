# Ember

A lightweight, beginner-friendly Linux distribution based on **Debian 13 "trixie"** with **KDE Plasma 6**.

- **Light:** a lean Plasma set instead of the full KDE task, no Snap, zram swap.
- **Lots of apps:** Debian's repositories plus Flathub in Discover, and Distrobox to run software packaged for Ubuntu, Fedora or Arch.
- **Easy to install:** live ISO with the Calamares installer.

## Build

The ISO is built by GitHub Actions on every push (see `.github/workflows/build-iso.yml`) and attached as a workflow artifact.

To build on any Linux machine with Docker: `scripts/docker-build.sh` (add `--purge` for a fully clean build).

To build directly on a Debian 13 machine or VM (root required):

```sh
sudo apt install live-build
sudo lb config
sudo lb build
```

## Layout

- `auto/config`: live-build options (release, architecture, installer, ISO labels)
- `config/package-lists/`: packages on the ISO
- `config/hooks/normal/`: scripts run inside the image while it is built
- `config/includes.chroot/`: files copied into the image

## License

To be decided (GPL-3.0-or-later suggested, matching most of the stack).

## Ember tools

- **Tunnels** (`ember-tunnels`, `ember-tunnel`): SSH port forwards, reverse
  forwards and SOCKS proxies in a few clicks; each runs as a systemd user
  service, reconnects by itself and can start at login.
- **Hardened Memory** (`ember-hardened-memory`, `sudo ember-hardened-malloc`):
  switch GrapheneOS's hardened_malloc on for all programs (Balanced or Strong).
- **Driver Manager** (`driver-helper`): recommended NVIDIA driver, Secure Boot signing.
- **Hardware check** (`ember-hwcheck`): PASS/WARN report for a real PC; see
  [docs/HARDWARE-TEST.md](docs/HARDWARE-TEST.md).
