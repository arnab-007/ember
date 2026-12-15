# Testing Ember on a real computer

About 20 minutes. Nothing on the computer's disk changes unless you choose to install.

## 0. Get the ISO

You need a 64-bit Intel or AMD PC (Apple Silicon Macs cannot boot it).
Download the `iso` artifact of the latest green "Build ISO" run on GitHub
Actions, or from a terminal:

    run=$(gh run list --repo arnab-007/ember --workflow build-iso.yml --branch main \
          --status success --limit 1 --json databaseId -q '.[0].databaseId')
    gh run download "$run" --repo arnab-007/ember --name iso
    sha256sum -c SHA256SUMS        # Mac: shasum -a 256 -c SHA256SUMS

The check must print `OK`. Artifacts expire after 7 days.

## 1. Make the USB stick (8 GB or larger; it will be erased)

- **Mac:** open the ISO's folder in Terminal, find the stick with `diskutil list` (e.g. `/dev/disk4`), then
  `diskutil unmountDisk /dev/disk4 && sudo dd if=ember-0.1-amd64.hybrid.iso of=/dev/rdisk4 bs=4m status=progress`
- **Windows / Linux / Mac with a window:** [balenaEtcher](https://etcher.balena.io) or Rufus (DD mode): pick the ISO and the stick, then Flash.

Double-check the disk name: `dd` overwrites whatever you point it at.

## 2. Boot it

Plug it in, restart, and press the boot-menu key while the maker's logo shows
(often F12, F11, F10, F9, Esc; on Macs hold Option). Choose the USB stick
(the "UEFI" entry if there are two). If the PC refuses to start it, turn off
Secure Boot in the firmware settings for now and note that in your results.

## 3. Run the automatic check

Open Konsole (dock or Meta key → type "Konsole") and run:

    ember-hwcheck

It prints PASS/WARN lines and saves the report to your home folder. The report
contains no MAC addresses or serial numbers.

## 4. Check by hand (tick what works)

| Check | How |
|---|---|
| Wi-Fi connects | top bar → network icon → pick your network |
| Sound plays | play any video in Firefox; try headphones too |
| Microphone | System Settings → Sound → Input: level moves when you talk |
| Camera | open Kamoso |
| Brightness and volume keys | press them |
| Touchpad scrolling and tap | two-finger scroll, tap to click |
| Sleep and wake | close the lid (or Power → Sleep), wait 10 s, open |
| Shut down and restart | Power → Shut Down, and Power → Restart: both finish within a minute |
| Power button | a short press shuts down within a minute, also when the screen is locked |
| External monitor | plug it in |
| Bluetooth | pair headphones or a phone |
| NVIDIA (if any) | open **Driver Manager**; it is refused in the live session, so test after installing |
| Proton Mail app (after installing: tick it in **Welcome to Ember**, needs network) | open it and sign in |
| Tunnels | open **Tunnels**, add a server, **Test login** |
| Hardened Memory | after installing: switch to Balanced, restart, use the apps for a while |

## 5. Optional: install

Double-click **Install Ember** on the desktop. Erase disk + encryption are the
defaults. On start-up, the Ember splash screen asks for the disk passphrase
once (unlocking takes about 2 s). After installing, run `ember-hwcheck` again. **Welcome to Ember** opens
after the first login: choose **Install** (the computer must be online) and
check that Warp, VS Code and Proton Mail appear in the app menu.

## 6. Send the results

The `ember-hwcheck-*.txt` file, your ticks from step 4, the computer model, and
anything odd you noticed.
