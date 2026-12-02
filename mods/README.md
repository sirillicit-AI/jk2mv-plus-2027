# JK2MV+ 2027 Character Creator

Open **Character Creator** on the multiplayer home screen or in the in-match **Setup** menu. Choose a face, headwear, eyewear, earrings, top, legwear, shoes, and accessory. Click or use the arrow keys to cycle the focused option.

Choose one of six slots, enter an outfit name, and select **Save to slot**. **Load outfit** copies the saved selections into the editor. **Equip outfit** sets the player and team model used when joining a match and keeps the choice across client restarts.

The first clothing library uses the installed Reborn model. Caps, headphones, glasses, jewelry, shorts, and other variations are texture treatments on its existing geometry.

## Download and run

The Linux x86-64 preview archive contains the client, Character Creator, Reborn 1337 Precision, Bespin Streets textures, and animated HUD. You need your own Jedi Outcast installation.

1. Extract the archive to a writable directory.
2. Run `./run-jk2mv-plus` from that directory.
3. For a custom Steam library or another installation, run `JK2_DATA_DIR="/path/to/GameData/base" ./run-jk2mv-plus`.

The launcher links the original game archives from that directory.

## Multiplayer visibility

Outfits use shared model identifiers from `z_wardrobe_2027.pk3`. Other players need the same pack to see the outfits. Pure and forced-skin servers can restrict them. A server administrator can distribute the pack and configure their server to permit it. This preview was tested on Linux in local multiplayer. Windows binaries and public-server compatibility are unverified.

## Visual packs

- `z_wardrobe_2027.pk3` contains the shared clothing library.
- `reborn-1337-precision.pk3` provides `model reborn/1337`.
- `z_bespin_2027.pk3` replaces material images used on Bespin Streets. Some materials are shared with other Bespin maps.
- `z_hud_2027.pk3` restyles the standard multiplayer HUD.

A regular JK2MV client can load the visual packs on compatible servers. The Character Creator itself requires the JK2MV+ preview build.

## Build from source

Clone this branch with submodules. On Linux, configure with the upstream dependencies and build the client and SDK:

```sh
cmake -S . -B build-preview -DCMAKE_BUILD_TYPE=Release -DBuildPortableVersion=OFF -DBuildMVDED=OFF -DBuildMVSDK=ON -DUseInternalMiniZip=ON
cmake --build build-preview --parallel
cmake --install build-preview --prefix ./jk2mv-plus-preview
cp mods/*.pk3 ./jk2mv-plus-preview/share/jk2mv/base/
cp mods/run-jk2mv-plus ./jk2mv-plus-preview/
```

To regenerate the wardrobe archive with Pillow:

```sh
python tools/build_wardrobe.py mods/reborn-1337-precision.pk3 mods/z_wardrobe_2027.pk3
```
