# Security policy

## Reporting a vulnerability

Please **do not open a public issue** for security problems. Use GitHub's
private reporting instead: on the repository page open **Security →
Report a vulnerability**. Only the maintainer can see the report.

Include what is affected (ISO, installed system, an Ember tool, the
installer), how to reproduce it, and the impact you see. You will get a
reply as soon as possible; fixes are released in a new ISO and noted in the
release notes.

## What is in scope

- Ember's own code and configuration in this repository: the Ember tools
  (`ember-*`, `driver-helper`, Tunnels), installer settings and jobs, build
  hooks, default security settings (encryption, firewall, AppArmor, sysctl,
  automatic updates).
- Problems Ember introduces in how it packages or configures Debian software.

Vulnerabilities in Debian packages themselves should go to the
[Debian security team](https://www.debian.org/security/); Ember receives
their fixes through automatic security updates. Third-party apps installed on
first boot (Warp, Visual Studio Code, Proton Mail) come from their makers'
repositories; report issues in them to their makers.

## Supported versions

Only the latest release is supported while Ember is in preview (0.x).
