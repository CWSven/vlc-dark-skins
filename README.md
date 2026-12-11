# VLC Dark Skins

50 dark skins for **VLC 3** (Skins2 `.vlt` format), with cyan, violet, purple, neon and more accents. They keep a layout close to VLC's normal window, so nothing moves around: title bar with the VLC menu, video in the main window, seek bar, the usual controls, and volume.

![Cheat sheet of all 50 skins](Skins%20Cheat%20Sheet.png)

Use **`Skins Cheat Sheet.png`** (above) to choose a skin without loading each one. Every skin is labeled with its `.vlt` file name. They're numbered in colour order: red, orange, yellow, green, cyan, blue, violet and pink run diagonally across the sheet, from the light neutrals at the top left to Pure Black at the bottom right. The numbers also keep VLC's skin list in that order. `previews/` has a full-size screenshot of each.

Tested on VLC 3.0.24 for Windows.

## Install

1. Download this repo: click **Code → Download ZIP**, then unzip it.
2. Copy **all the `.vlt` files** into VLC's skins folder:

   | System | Skins folder |
   |--------|--------------|
   | Windows (all users) | `C:\Program Files\VideoLAN\VLC\skins` (needs admin rights) |
   | Windows (just you) | `%APPDATA%\vlc\skins` (create the `skins` folder if it isn't there) |
   | Linux (just you) | `~/.local/share/vlc/skins2` |
   | Linux (all users) | `/usr/share/vlc/skins2` |

   On Windows you can do it from PowerShell, run as administrator, inside the unzipped folder:

   ```powershell
   Copy-Item .\*.vlt "C:\Program Files\VideoLAN\VLC\skins\" -Force
   ```

   macOS isn't covered, because VLC for Mac doesn't support skins.

3. Turn skins on: in VLC open **Tools → Preferences** (Ctrl+P). On the Interface tab choose **Use custom skin**, click **Choose…** next to *Skin resource file*, pick any `.vlt`, click **Save**, then restart VLC.

## Switch between skins

With a skin on, click the **≡** button at the top left, then **Interface → Select skin**. Every skin you copied into the skins folder is listed there by name, so check the cheat sheet and pick one. It changes straight away, with no restart.

You can also use **≡ → Interface → Open skin…** (Ctrl+Shift+S) to load a `.vlt` file from anywhere.

## Back to the normal VLC interface

Click **≡ → Interface → Preferences**, choose **Use native style**, click **Save**, and restart VLC.

If VLC ever gets stuck in a skin, start it once with `vlc -I qt` and change the setting back there.

## What's in each skin

- **Title bar:** **≡** opens VLC's menu (Interface → Preferences, Effects and Filters, skins; Playlist; Open Media; and Audio, Video and Subtitle while something plays). On the right are minimize, maximize and quit. Double-click the title bar to maximize.
- **Video** plays in the main window. Double-click it to go fullscreen.
- **Seek bar** with elapsed and total time.
- **Controls:** Play/Pause, Previous, Stop, Next | Fullscreen, Playlist, Open Media | Loop (all → one → off), Shuffle | Mute and Volume.
- **Playlist window** with Add, Remove and Sort.
- **Fullscreen controller:** appears at the bottom of the screen when you move the mouse in fullscreen.
- Resize with the grip in the bottom-right corner. All keyboard shortcuts work as usual.

VLC's own dialogs (Preferences, Open Media and the menus) keep VLC's standard look. Skins only change the player window, the playlist and the fullscreen controller.

## The skins

| # | File | Accent colours |
|---|------|----------------|
| 1 | `01 Graphite.vlt` | `#ffffff` → `#9a9a9a` |
| 2 | `02 Steel.vlt` | `#b0bec5` → `#eceff1` |
| 3 | `03 Blood Moon.vlt` | `#d50032` → `#7a3cff` |
| 4 | `04 Night Drive.vlt` | `#ff6b3d` → `#ff2bd6` |
| 5 | `05 Tangerine.vlt` | `#ff9100` → `#ff2bd6` |
| 6 | `06 Cherry Neon.vlt` | `#ff1744` → `#ff4fd8` |
| 7 | `07 Crimson.vlt` | `#ff5370` → `#ff9d3a` |
| 8 | `08 Lava.vlt` | `#ff3d00` → `#ffb000` |
| 9 | `09 Amber Terminal.vlt` | `#ffb000` → `#ffd54f` |
| 10 | `10 Acid.vlt` | `#b6ff00` → `#ff2bd6` |
| 11 | `11 Ember.vlt` | `#ff7961` → `#ffb74d` |
| 12 | `12 Copper.vlt` | `#e8a27a` → `#ff7961` |
| 13 | `13 Gold.vlt` | `#ffd54f` → `#ffb000` |
| 14 | `14 Radioactive.vlt` | `#76ff03` → `#fcee0a` |
| 15 | `15 Aurora.vlt` | `#2ee6a6` → `#c55cff` |
| 16 | `16 Sunset.vlt` | `#ffb74d` → `#ff4fd8` |
| 17 | `17 Cyberpunk.vlt` | `#fcee0a` → `#00f0ff` |
| 18 | `18 Matrix.vlt` | `#00ff41` → `#7dff3a` |
| 19 | `19 Deep Sea.vlt` | `#64ffda` → `#00b3ff` |
| 20 | `20 Cyan Pulse.vlt` | `#00e5ff` → `#00a2ff` |
| 21 | `21 Neon Lime.vlt` | `#c6ff00` → `#2bf0ff` |
| 22 | `22 Mint.vlt` | `#98ffcc` → `#a5d8ff` |
| 23 | `23 Turquoise.vlt` | `#1de9b6` → `#00b3ff` |
| 24 | `24 Ice.vlt` | `#d6f2ff` → `#8fd3ff` |
| 25 | `25 Cobalt.vlt` | `#3d8bff` → `#8c9eff` |
| 26 | `26 Emerald.vlt` | `#00e676` → `#64ffda` |
| 27 | `27 Lagoon.vlt` | `#00bfa5` → `#c6ff00` |
| 28 | `28 Midnight.vlt` | `#8fd3ff` → `#a970ff` |
| 29 | `29 Electric Blue.vlt` | `#2979ff` → `#00e5ff` |
| 30 | `30 Toxic.vlt` | `#b388ff` → `#7dff3a` |
| 31 | `31 Teal Noir.vlt` | `#26c6da` → `#64ffda` |
| 32 | `32 Azure.vlt` | `#4fc3ff` → `#a5d8ff` |
| 33 | `33 Royal.vlt` | `#8c9eff` → `#c55cff` |
| 34 | `34 Neon Violet.vlt` | `#a970ff` → `#3dd6ff` |
| 35 | `35 Plasma.vlt` | `#e040fb` → `#00e5ff` |
| 36 | `36 Arctic.vlt` | `#a5d8ff` → `#5ef2c2` |
| 37 | `37 Indigo.vlt` | `#5c6bff` → `#a970ff` |
| 38 | `38 Ultraviolet.vlt` | `#7a3cff` → `#ff3cf0` |
| 39 | `39 Orchid.vlt` | `#da70d6` → `#a970ff` |
| 40 | `40 Bubblegum.vlt` | `#ff8ad8` → `#8fd3ff` |
| 41 | `41 Lavender Haze.vlt` | `#b9a7ff` → `#f0c6ff` |
| 42 | `42 Deep Purple.vlt` | `#9c27ff` → `#3dd6ff` |
| 43 | `43 Neon Synth.vlt` | `#ff2bd6` → `#2bf0ff` |
| 44 | `44 Vaporwave.vlt` | `#ff4fb8` → `#22d3ee` |
| 45 | `45 Rose.vlt` | `#f8a5c2` → `#ce93d8` |
| 46 | `46 Amethyst.vlt` | `#ce93d8` → `#9b6bff` |
| 47 | `47 Synthwave.vlt` | `#ff4fd8` → `#2bf0ff` |
| 48 | `48 Hot Magenta.vlt` | `#ff00aa` → `#ff6bd6` |
| 49 | `49 Pink Lemonade.vlt` | `#ff80ab` → `#fcee0a` |
| 50 | `50 Pure Black.vlt` | `#8fd3ff` → `#8fd3ff` |

## Make your own

All the skins come from `source/build_skins.py`. Each skin is one line of colours in the `SKINS` list (or a `tinted(...)` line, which derives the dark backgrounds from the accent), so you can change a colour or add a new skin there and rebuild:

```powershell
pip install pillow
python source/build_skins.py              # every skin, numbered in colour order
python source/build_skins.py "Matrix"     # just one
python source/make_cheatsheet.py          # cheat sheet + skins table (after new previews)
```

The script reads VLC's bundled FreeSans fonts from `C:\Program Files\VideoLAN\VLC\skins\fonts`, so change `VLC_FONTS` if VLC is installed somewhere else. `source/test_skin.py` opens a skin in a separate VLC instance, using a copy of your settings, plays a video and saves a screenshot.

## License

The skins and code are MIT licensed (see `LICENSE`). Each `.vlt` contains the FreeSans font from GNU FreeFont, which VLC also ships. It is GPLv3 with the font exception.
