"""Ember SSH tunnels: shared code for the `ember-tunnel` command and the
Tunnels app.

A tunnel is saved as ~/.config/ember/tunnels/NAME.json (the settings) plus
NAME.conf (the ssh arguments, read by the systemd user unit
ember-tunnel@NAME.service). systemd restarts ssh whenever it drops, so a tunnel keeps running
when the app is closed and reconnects after network changes or sleep.
"""

import json
import os
import re
import shlex
import subprocess
from dataclasses import asdict, dataclass, fields
from pathlib import Path

CONF_DIR = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "ember" / "tunnels"
UNIT = "ember-tunnel@{}.service"

KINDS = {
    "local": "Open a service on the server here",
    "remote": "Share a service on this computer with the server",
    "socks": "Browse the web through the server (SOCKS proxy)",
}

NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,39}$")
HOST_RE = re.compile(r"^[A-Za-z0-9_.:-]{1,253}$")
USER_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_.-]{0,31}$")


@dataclass
class Tunnel:
    name: str
    kind: str = "local"          # local | remote | socks
    host: str = ""               # server, or a Host alias from ~/.ssh/config
    user: str = ""               # empty: ssh's default (or ~/.ssh/config)
    port: int = 22               # ssh port of the server
    listen_port: int = 0         # local: port here; remote: port on the server; socks: proxy port here
    target_host: str = "localhost"  # local: as seen from the server
    target_port: int = 0         # local: port on the server; remote: port on this computer

    def validate(self):
        """Return a list of problems (empty if the tunnel is usable)."""
        p = []
        if not NAME_RE.match(self.name):
            p.append("Name: letters, digits, - and _ only (max 40), starting with a letter or digit")
        if self.kind not in KINDS:
            p.append("Unknown tunnel type")
        if not HOST_RE.match(self.host):
            p.append("Server: enter a host name, IP address or ~/.ssh/config alias")
        if self.user and not USER_RE.match(self.user):
            p.append("User name contains characters ssh does not accept")
        for label, v in (("SSH port", self.port), ("Port", self.listen_port)):
            if not 1 <= int(v) <= 65535:
                p.append(f"{label} must be between 1 and 65535")
        if self.kind != "socks":
            if not 1 <= int(self.target_port) <= 65535:
                p.append("Service port must be between 1 and 65535")
            if not HOST_RE.match(self.target_host or ""):
                p.append("Service host: enter a host name or IP address")
        return p

    def destination(self):
        return f"{self.user}@{self.host}" if self.user else self.host

    def forward_args(self):
        if self.kind == "local":
            # bound to 127.0.0.1: other machines on the network cannot use it
            return ["-L", f"127.0.0.1:{self.listen_port}:{self.target_host}:{self.target_port}"]
        if self.kind == "remote":
            return ["-R", f"{self.listen_port}:{self.target_host}:{self.target_port}"]
        return ["-D", f"127.0.0.1:{self.listen_port}"]

    def ssh_args(self):
        args = []
        if int(self.port) != 22:
            args += ["-p", str(self.port)]
        return args + self.forward_args()

    def command(self):
        """The equivalent plain ssh command, for the curious and for scripts."""
        return shlex.join(["ssh", "-N", *self.ssh_args(), self.destination()])

    def summary(self):
        if self.kind == "local":
            return f"localhost:{self.listen_port} → {self.target_host}:{self.target_port} on {self.host}"
        if self.kind == "remote":
            return f"{self.host}:{self.listen_port} → this computer's {self.target_host}:{self.target_port}"
        return f"SOCKS proxy on localhost:{self.listen_port} via {self.host}"


# --- storage ---------------------------------------------------------------

def load_all():
    tunnels = []
    if CONF_DIR.is_dir():
        for f in sorted(CONF_DIR.glob("*.json")):
            try:
                data = json.loads(f.read_text())
                known = {fl.name for fl in fields(Tunnel)}
                tunnels.append(Tunnel(**{k: v for k, v in data.items() if k in known}))
            except (ValueError, TypeError):
                continue
    return tunnels


def load(name):
    for t in load_all():
        if t.name == name:
            return t
    return None


def save(t):
    problems = t.validate()
    if problems:
        raise ValueError("; ".join(problems))
    CONF_DIR.mkdir(parents=True, exist_ok=True)
    (CONF_DIR / f"{t.name}.json").write_text(json.dumps(asdict(t), indent=2) + "\n")
    # systemd splits $SSH_ARGS on spaces; validate() keeps values space-free
    (CONF_DIR / f"{t.name}.conf").write_text(
        f"SSH_ARGS={' '.join(t.ssh_args())}\nSSH_DEST={t.destination()}\n")
    if is_active(t.name):
        systemctl("restart", t.name)


def remove(name):
    systemctl("disable", name, "--now")
    for ext in ("json", "conf"):
        (CONF_DIR / f"{name}.{ext}").unlink(missing_ok=True)


# --- systemd user units ----------------------------------------------------

def systemctl(action, name, *extra):
    r = subprocess.run(["systemctl", "--user", action, *extra, UNIT.format(name)],
                       capture_output=True, text=True, check=False)
    return r.returncode == 0, (r.stdout + r.stderr).strip()


def listening(port):
    """True if something listens on TCP `port` here (read from /proc, no connection made)."""
    want = f":{int(port):04X}"
    for table in ("/proc/net/tcp", "/proc/net/tcp6"):
        try:
            with open(table) as f:
                next(f)
                for line in f:
                    cols = line.split()
                    if cols[1].endswith(want) and cols[3] == "0A":  # 0A = LISTEN
                        return True
        except OSError:
            continue
    return False


def state(name):
    """'running', 'connecting', 'failed' or 'stopped'.

    For local and SOCKS tunnels, 'running' also needs the local port to be open:
    ssh opens it only after logging in to the server.
    """
    r = subprocess.run(["systemctl", "--user", "show", "-p", "ActiveState,SubState",
                        UNIT.format(name)], capture_output=True, text=True, check=False)
    info = dict(line.split("=", 1) for line in r.stdout.split() if "=" in line)
    active, sub = info.get("ActiveState", ""), info.get("SubState", "")
    if active == "active" and sub == "running":
        t = load(name)
        if t and t.kind in ("local", "socks") and not listening(t.listen_port):
            return "connecting"
        return "running"
    if active in ("activating", "reloading") or sub == "auto-restart":
        return "connecting"
    if active == "failed":
        return "failed"
    return "stopped"


def is_active(name):
    return state(name) in ("running", "connecting")


def is_enabled(name):
    return systemctl("is-enabled", name)[0]


def log(name, lines=30):
    r = subprocess.run(["journalctl", "--user", "-u", UNIT.format(name), "-n", str(lines),
                        "--no-pager", "-o", "short-iso"], capture_output=True, text=True, check=False)
    return r.stdout.strip()


# --- ssh helpers -----------------------------------------------------------

def ssh_config_hosts():
    """Host aliases from ~/.ssh/config (no wildcards), for autocompletion."""
    hosts, cfg = [], Path.home() / ".ssh" / "config"
    try:
        for line in cfg.read_text().splitlines():
            parts = line.strip().split()
            if len(parts) > 1 and parts[0].lower() == "host":
                hosts += [h for h in parts[1:] if not any(c in h for c in "*?!")]
    except OSError:
        pass
    return sorted(set(hosts))


def test_command(t):
    """ssh command that only checks login works without a password."""
    args = ["-p", str(t.port)] if int(t.port) != 22 else []
    return ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=8",
            "-o", "StrictHostKeyChecking=accept-new", *args, t.destination(), "true"]


KEY = Path.home() / ".ssh" / "id_ed25519"


def ensure_key():
    """Create ~/.ssh/id_ed25519 if the user has no key yet. Returns the public key path.

    The key has no passphrase so tunnels can start in the background; the disk
    itself is encrypted.
    """
    if not KEY.exists():
        KEY.parent.mkdir(mode=0o700, exist_ok=True)
        subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(KEY),
                        "-C", f"{os.environ.get('USER', 'user')}@{os.uname().nodename}"], check=True)
    return KEY.with_suffix(".pub")


def copy_id_command(t):
    args = ["-p", str(t.port)] if int(t.port) != 22 else []
    return ["ssh-copy-id", "-i", str(ensure_key()), *args, t.destination()]
