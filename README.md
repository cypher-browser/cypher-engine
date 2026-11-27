# Cypher Engine

A private, fast, AI-friendly browser engine built on Mozilla Gecko (Firefox ESR 153).

This repository holds the changes made to Firefox's own code:
- ~1.5 million lines of Mozilla services removed (telemetry, studies, Pocket/new tab, accounts/Sync UI,
  Mozilla AI features, VPN, crash reporting, remote settings and other connections to Mozilla)
- rebranding, privacy-first defaults, and hooks the Kobra features plug into

Building on Firefox means these changes are published under the Mozilla Public License 2.0 (see `LICENSE`).
Kobra's own features — the Shield blocker, AI search, Cloud and the Kobra window — are developed separately
and are not part of this repository.

## Apply the patches
```
git clone https://github.com/mozilla-firefox/firefox  # check out ESR 153, commit d72d693daf
./apply-patches.sh /path/to/firefox
```
