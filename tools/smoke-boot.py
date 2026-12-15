#!/usr/bin/env python3
"""Smoke-boot the Ember live ISO in QEMU and check the live session.

The ISO boots through its real boot loader: isolinux for BIOS, or shim and
GRUB under OVMF with Secure Boot enforced for UEFI. The script presses keys
through the QEMU monitor to add console=ttyS0 to the kernel command line,
logs in as the live user on the serial console and checks that:

  - the system finished starting with no failed units,
  - the display manager runs and the live user reached the Plasma desktop,
  - for UEFI, Secure Boot is enabled.

It prints EMBER-SMOKE-PASS or EMBER-SMOKE-FAIL and exits 0 or 1.

Usage: smoke-boot.py --fw bios|uefi --iso FILE [--out DIR] [--no-kvm]
Needs: qemu-system-x86_64, and for UEFI the OVMF Secure Boot firmware.
Standard library only.
"""

import argparse
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time


class Abort(Exception):
    pass

LIVE_USER = "user"
LIVE_PASSWORD = "live"
EXTRA_ARGS = " console=ttyS0"

OVMF_CODE = ["/usr/share/OVMF/OVMF_CODE_4M.ms.fd", "/usr/share/OVMF/OVMF_CODE.ms.fd"]
OVMF_VARS = ["/usr/share/OVMF/OVMF_VARS_4M.ms.fd", "/usr/share/OVMF/OVMF_VARS.ms.fd"]

KEYS = {
    " ": "spc", "/": "slash", "-": "minus", ".": "dot", ",": "comma", "=": "equal",
    "@": "shift-2", "_": "shift-minus", ":": "shift-semicolon", ";": "semicolon",
}

ANSI = re.compile(rb"\x1b\[[0-9;?]*[a-zA-Z]|\x1b[()][0-9A-B]|\r")


def first_existing(paths):
    for p in paths:
        if os.path.exists(p):
            return p
    sys.exit("missing OVMF Secure Boot firmware, looked for: " + ", ".join(paths))


def connect(path, timeout=30):
    end = time.time() + timeout
    while True:
        try:
            s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            s.connect(path)
            return s
        except OSError:
            s.close()
            if time.time() > end:
                raise
            time.sleep(0.2)


class Serial:
    """Serial console: keeps everything read so far, logs it to a file."""

    def __init__(self, path, log):
        self.sock = connect(path)
        self.sock.setblocking(False)
        self.log = open(log, "wb")  # noqa: SIM115 (open for the whole run)
        self.buf = b""

    def pump(self, wait=0.2):
        end = time.time() + wait
        while True:
            try:
                data = self.sock.recv(65536)
                if not data:
                    break
                self.buf += data
                self.log.write(data)
                self.log.flush()
                continue
            except BlockingIOError:
                pass
            except OSError:  # QEMU exited
                break
            if time.time() >= end:
                break
            time.sleep(0.05)

    def text(self, start=0):
        return ANSI.sub(b"", self.buf[start:]).decode("utf-8", "replace")

    def wait_for(self, pattern, timeout, start=0):
        """Wait until regex `pattern` appears after byte offset `start`."""
        rx = re.compile(pattern, re.DOTALL)
        end = time.time() + timeout
        while time.time() < end:
            self.pump(0.5)
            m = rx.search(self.text(start))
            if m:
                return m
        return None

    def send(self, s):
        self.sock.sendall(s.encode())


class Monitor:
    def __init__(self, path):
        self.sock = connect(path)
        self.sock.settimeout(5)
        self._drain()

    def _drain(self):
        time.sleep(0.1)
        try:
            self.sock.settimeout(0.3)
            while self.sock.recv(65536):
                pass
        except OSError:
            pass
        self.sock.settimeout(5)

    def cmd(self, c):
        self.sock.sendall((c + "\n").encode())
        self._drain()

    def key(self, k):
        self.cmd("sendkey " + k)
        time.sleep(0.05)

    def type(self, text):
        for c in text:
            if c.isupper():
                self.key("shift-" + c.lower())
            else:
                self.key(KEYS.get(c, c))


def start_qemu(args, tmp):
    mon = os.path.join(tmp, "mon")
    ser = os.path.join(tmp, "ser")
    q = [
        "qemu-system-x86_64", "-m", "4096", "-smp", "4",
        "-cdrom", args.iso, "-boot", "d",
        "-vga", "virtio", "-display", "none",
        "-nic", "user,model=virtio-net-pci",
        "-monitor", f"unix:{mon},server=on,wait=off",
        "-serial", f"unix:{ser},server=on,wait=off",
    ]
    q += ["-enable-kvm", "-cpu", "host"] if not args.no_kvm else ["-cpu", "max"]
    if args.fw == "uefi":
        vars_copy = os.path.join(tmp, "vars.fd")
        shutil.copy(first_existing(OVMF_VARS), vars_copy)
        q += [
            "-machine", "q35,smm=on",
            "-global", "driver=cfi.pflash01,property=secure,value=on",
            "-drive", f"if=pflash,format=raw,unit=0,readonly=on,file={first_existing(OVMF_CODE)}",
            "-drive", f"if=pflash,format=raw,unit=1,file={vars_copy}",
        ]
    print("qemu:", " ".join(q), flush=True)
    proc = subprocess.Popen(q)
    return proc, Monitor(mon), Serial(ser, os.path.join(args.out, f"serial-{args.fw}.log"))


def edit_boot_entry(fw, mon, menu_wait, extra, shot=lambda name: None):
    # Arrow keys stop the boot menu countdown and are harmless before the menu
    # appears; the default entry is the first, so "up" leaves it selected.
    end = time.time() + menu_wait
    while time.time() < end:
        mon.key("up")
        time.sleep(0.5)
    shot("1-menu")
    if fw == "bios":
        # isolinux: Tab opens the command line with the cursor at its end
        mon.key("tab")
        time.sleep(1)
        mon.type(extra)
        mon.key("ret")
    else:
        # GRUB editor: line 1 "setparams ...", line 2 blank, line 3 "linux ...".
        # Ctrl-N moves down one line, Ctrl-E to the end of the line.
        mon.key("e")
        time.sleep(1.5)
        shot("2-editor")
        mon.key("ctrl-n")
        mon.key("ctrl-n")
        mon.key("ctrl-e")
        time.sleep(0.3)
        mon.type(extra)
        time.sleep(0.3)
        shot("3-edited")
        mon.key("ctrl-x")


def run(ser, command, timeout):
    """Run a shell command on the serial console, return its output."""
    tag = f"S{int(time.time() * 1000) % 100000}"
    start = len(ser.buf)
    # The markers are split so that the echoed command line does not match
    ser.send(f"echo @@{tag}B; {command}; echo @@{tag}E\r")
    m = ser.wait_for(rf"@@{tag}B\n(.*?)@@{tag}E", timeout, start)
    return m.group(1).strip() if m else None


def login(ser, timeout):
    """Log in as the live user; returns True when a shell answers."""
    end = time.time() + timeout
    while time.time() < end:
        ser.send("\r")
        if ser.wait_for(r"login:\s*$", 5, max(0, len(ser.buf) - 200)):
            ser.send(LIVE_USER + "\r")
            if ser.wait_for(r"[Pp]assword:\s*$", 10, max(0, len(ser.buf) - 200)):
                ser.send(LIVE_PASSWORD + "\r")
            time.sleep(3)
            ser.send("exec bash --norc\r")
            time.sleep(2)
            if run(ser, "whoami", 10) == LIVE_USER:
                return True
        elif run(ser, "whoami", 5) == LIVE_USER:  # already logged in
            return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fw", choices=["bios", "uefi"], required=True)
    ap.add_argument("--iso", required=True)
    ap.add_argument("--out", default=".")
    ap.add_argument("--no-kvm", action="store_true")
    ap.add_argument("--menu-wait", type=float, default=25, help="seconds of arrow keys before editing the entry")
    ap.add_argument("--extra-args", default="", help='more kernel arguments, e.g. " systemd.mask=sddm.service" to see a failure')
    ap.add_argument("--debug-shots", action="store_true", help="screen dumps while editing the boot entry")
    ap.add_argument("--boot-timeout", type=float, default=300)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    tmp = tempfile.mkdtemp(prefix="ember-smoke-")
    proc, mon, ser = start_qemu(args, tmp)
    failures = []
    t0 = time.time()
    try:
        def shot(name):
            if args.debug_shots:
                mon.cmd(f"screendump {os.path.join(os.path.abspath(args.out), f'{args.fw}-{name}.ppm')}")

        edit_boot_entry(args.fw, mon, args.menu_wait, EXTRA_ARGS + args.extra_args, shot)
        # "quiet" hides the kernel banner; systemd status lines come first
        if not ser.wait_for(r"\S", 90):
            failures.append("no kernel output on serial (boot entry edit or boot loader failed)")
            raise Abort
        print(f"serial output at {time.time() - t0:.0f} s", flush=True)
        if not login(ser, args.boot_timeout):
            failures.append(f"no serial login within {args.boot_timeout:.0f} s")
            raise Abort
        print(f"logged in at {time.time() - t0:.0f} s", flush=True)

        state = run(ser, "systemctl is-system-running --wait", 180)
        print("system state:", state, flush=True)
        if state != "running":
            failed = run(ser, "systemctl --failed --no-legend --plain", 15)
            failures.append(f"system state {state!r}; failed units: {failed}")
        print(run(ser, "systemd-analyze | head -1", 15), flush=True)

        dm = run(ser, "systemctl is-active display-manager", 15)
        if dm != "active":
            failures.append(f"display manager {dm!r}")
        shell = None
        for _ in range(24):
            shell = run(ser, f"pgrep -u {LIVE_USER} -x plasmashell >/dev/null && echo yes || echo no", 10)
            if shell == "yes":
                break
            time.sleep(5)
        if shell != "yes":
            failures.append("plasmashell not running for the live user")

        if args.fw == "uefi":
            sb = run(ser, "mokutil --sb-state 2>&1 || od -An -tu1 -j4 -N1 /sys/firmware/efi/efivars/SecureBoot-*", 15)
            print("secure boot:", sb, flush=True)
            if not sb or ("enabled" not in sb and sb.strip() != "1"):
                failures.append(f"Secure Boot not enabled: {sb!r}")
    except Abort:
        pass
    finally:
        try:
            mon.cmd(f"screendump {os.path.join(os.path.abspath(args.out), f'screen-{args.fw}.ppm')}")
            mon.cmd("quit")
        except OSError:
            pass
        try:
            proc.wait(20)
        except subprocess.TimeoutExpired:
            proc.kill()
        ser.pump(0.5)
        shutil.rmtree(tmp, ignore_errors=True)

    if failures:
        for f in failures:
            print("::error::" + f if os.environ.get("GITHUB_ACTIONS") else "FAIL: " + f)
        print(f"EMBER-SMOKE-FAIL fw={args.fw}")
        return 1
    print(f"EMBER-SMOKE-PASS fw={args.fw} ({time.time() - t0:.0f} s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
