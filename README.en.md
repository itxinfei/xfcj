# Xinfei Lottery (xfcj)

[中文](README.md) · English

A live-draw program for events, built to run on the projector in a meeting room: two windows (operator and audience), works with no network, and results that can be reproduced afterwards.

Three things go wrong at real events, and this program answers each of them:

- **It just runs.** Packaged by PyInstaller into one folder — copy it to the venue machine, double-click, no Python install, no internet.
- **It reads from the back of the room.** Large type, high contrast, driven by a few keys.
- **The result can be checked.** The draw is computed first and animated second, so a dropped frame cannot change who won.

## Features

- **Roster** — Enter to add names one by one; import from Excel, CSV or TXT and export the same formats. Pick which column is the name and which is the employee ID, add a group column for group quotas, and choose the encoding (UTF-8 with BOM by default, GBK as fallback).
- **Draw** — five award tiers plus custom tiers, quota per tier, no one drawn twice in a round, per-person weights, a cap on how many times one person can win, per-group limits. A wrong pick can be voided (stock and eligibility returned) or redrawn for the same tier without touching earlier results.
- **Big screen** — F11 fullscreen, Esc to exit, Space to draw, arrow keys to change tier; all of these can be remapped or disabled. After a name is revealed the card stays until the host moves on.

## Tech

Python 3.10+, PySide6 for the GUI, JSON + SQLite for storage, 160 tests passing, PyInstaller for distribution. Windows, macOS and Linux.

## Docs

Usage, packaging, project layout and FAQ are in the [Chinese README](README.md).

## License

Apache License 2.0 — see [LICENSE](LICENSE).
## Contact

Questions, bug reports, cooperation and commercial licensing — reach me directly:

- Email: [itxinfei@gmail.com](mailto:itxinfei@gmail.com)
- QQ: 747011882 · QQ group: [661543188](https://qm.qq.com/cgi-bin/qm/qr?k=gNgch-wCkfUu-QbI7DZSudrax2BN7vY0)
- WeChat official account: 心飞为你飞 · scan to follow
  <img src="docs/心飞为你飞.jpg" alt="Xinfei WeChat official account QR code" width="160">
- Gitee: [gitee.com/itxinfei](https://gitee.com/itxinfei) · GitHub: [github.com/itxinfei](https://github.com/itxinfei)