# Scorecard: Ember vs Ubuntu, Linux Mint and Windows 11

Ember entries without a build number describe the configuration in this repository and are verified in the next build.

Goal: beat Ubuntu 24.04, Linux Mint 22 and Windows 11 wherever the OS itself
decides the outcome, and say plainly where it cannot.

Every number below must come from a measurement in this repository's test
setup: the same virtual machine (KVM, 4 cores, 4 GB RAM, 30 GB disk) for
every system, idle for 5 minutes after login, unless a row says otherwise.
"TBD" means not measured yet. Do not fill in numbers from other sources.

## Speed and size

| Metric | Ember | Ubuntu 24.04 | Mint 22 | Windows 11 |
|---|---|---|---|---|
| ISO / installer size | 2013 MiB (0.1, 384e96c) | TBD | TBD | TBD |
| Idle RAM after login, live session | 1,327 MB (0.1 dev build) | TBD | TBD | n/a |
| Idle RAM after login, installed | TBD | TBD | TBD | TBD |
| Boot to desktop (systemd-analyze / stopwatch) | 9.4 s installed, encrypted (4.6 s kernel + 4.9 s userspace; 0.1, 384e96c); 12.7 s live (dev build) | TBD | TBD | TBD |
| Disk used after install | TBD | TBD | TBD | TBD |

## Security and privacy defaults

| Default | Ember | Ubuntu | Mint | Windows 11 |
|---|---|---|---|---|
| Full-disk encryption ticked in installer | yes (LUKS2 + Argon2id, small unencrypted /boot; verified BIOS + UEFI Secure Boot installs) | to check | to check | to check |
| Firewall blocks incoming by default | yes (firewalld) | to check | to check | to check |
| Mandatory access control | AppArmor enforced | to check | to check | to check |
| Kernel sysctl hardening | yes | to check | to check | to check |
| Automatic security updates | yes | to check | to check | to check |
| Wi-Fi MAC randomisation | yes | to check | to check | to check |
| Telemetry | none | to check | to check | to check |
| SSH server | installed, off, unique keys | to check | to check | to check |
| Hardened memory allocator | opt-in (hardened_malloc) | to check | to check | to check |

Comparison columns are filled in only after checking fresh installs of each system.

## Apps

| | Ember | Ubuntu | Mint | Windows 11 |
|---|---|---|---|---|
| Native repository | Debian 13 | Ubuntu | Ubuntu | Microsoft Store |
| Flathub in the app store | yes | no (Snap) | yes | n/a |
| Run other distros' packages | Distrobox | manual | manual | WSL |
| Windows apps | Wine/Bottles (planned) | manual | manual | native |
| Games | Steam + Proton | Steam + Proton | Steam + Proton | native |

## Ease of use (timed tasks, to measure)

| Task | Ember | Ubuntu | Mint | Windows 11 |
|---|---|---|---|---|
| Install from USB to desktop | TBD | TBD | TBD | TBD |
| Connect to Wi-Fi | TBD | TBD | TBD | TBD |
| Add a printer | TBD | TBD | TBD | TBD |
| Open an SSH tunnel (local port forward) | TBD (tunnel app planned) | terminal only | terminal only | terminal only |

## Where it cannot win (outside the OS's control)

- Games with kernel-level anti-cheat that refuse to run on Linux.
- Software published only for Windows/macOS (Microsoft Office desktop,
  Adobe Creative Cloud, some vendor utilities); alternatives and web versions
  only.
- Hardware vendors test drivers against Windows first; some very new or
  unusual devices may lack Linux drivers.
