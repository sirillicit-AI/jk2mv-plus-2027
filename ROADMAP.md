# JK2MV+ 2027 roadmap

JK2MV+ 2027 is a public fork of JK2MV for Jedi Knight II: Jedi Outcast multiplayer. The first milestone is a reproducible Linux setup for players who own the game.

## Verified local setup

- Installed the official 64-bit JK2MV 1.4.1 client in a user-local directory with the binary, menu library and engine assets in the package layout the client expects.
- Linked the four required game archives (`assets0.pk3`, `assets1.pk3`, `assets2.pk3` and `assets5.pk3`) from an existing Steam installation.
- Added a desktop launcher and a client-scoped compatibility shim for the legacy `__atan2f_finite` symbol used by the bundled menu library on current Linux.
- Configured Steam’s **Launch Multiplayer** option to invoke JK2MV. The launcher passes Steam’s single-player command through to Proton. The multiplayer route was tested by replaying Steam’s recorded launch command.
- Restored the saved fullscreen setting after windowed testing. The multiplayer launcher initialized at 1920×1080 on the test machine.

These changes describe the tested local installation. The fork currently carries the upstream engine source.

## Proposed 2027 milestones

- [ ] Package a reproducible Linux install that detects a player's Steam game archives, registers the desktop launcher and provides a clean uninstall.
- [ ] Evaluate rebuilding the menu library with a current Linux toolchain and removing the need for the local compatibility shim.
- [ ] Verify launching both Steam modes end to end and test fullscreen and windowed startup at multiple desktop resolutions.
- [ ] Smoke-test joining a server and playing a match on the upstream-supported multiplayer versions before preparing a public build.
- [ ] Add gameplay priorities and project milestones as the maintainer decides what to build and play.

## Upstream

JK2MV is licensed under GPL-2.0. Players supply their own copy of Jedi Outcast and its game data. [Upstream JK2MV](https://github.com/mvdevs/jk2mv)
