# Contributing to Ember

Thanks for helping. Ember is small and young, so every report counts.

## Most useful right now

1. **Real-hardware reports.** Boot the live USB on your computer, follow
   [docs/HARDWARE-TEST.md](docs/HARDWARE-TEST.md), run `ember-hwcheck` and
   open an issue titled `Hardware: <maker> <model>` with the report file and
   your ticks. Reports of things that *work* are useful too.
2. **Bug reports.** Say what you did, what you expected, what happened, and
   whether it was the live session or an installed system. Attach the output
   of `ember-hwcheck` if hardware may matter.
3. **Small fixes** to packages, settings, the installer, the Ember tools or
   the documentation.

## Pull requests

- One topic per pull request; explain *why* in the description.
- Package additions: the ISO must stay under 2 GiB (CI fails at 2 GiB), so
  say how much a package adds (`apt-cache show <pkg> | grep Installed-Size`).
  Check that the package exists in Debian 13 "trixie".
- Shell scripts: POSIX `sh` where possible, `set -e`, and run `sh -n` (and
  `shellcheck` if you have it).
- Test what you change. CI builds the ISO on every pull request; for
  installer or boot changes, also install the ISO in a VM (BIOS and UEFI if
  you can) and describe what you checked.
- By submitting a pull request you agree that your contribution is licensed
  under the GNU GPL v3.0 or later, like the rest of the repository.

## Scope

Ember stays close to Debian: Debian packages first, Flathub for desktop apps,
Distrobox for the rest. Changes that make the system heavier, less secure by
default, or harder for beginners need a good reason.

## Conduct

Be kind and constructive. Harassment or personal attacks lead to removal from
the project's spaces.
