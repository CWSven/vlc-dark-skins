# VLC Dark Skins

20 dark skins for **VLC 3** (Skins2 `.vlt` format), with cyan, violet, purple and neon accents. They keep a layout close to VLC's normal window, so nothing moves around: title bar with the VLC menu, video in the main window, seek bar, the usual controls, and volume.

![Cheat sheet of all 20 skins](Skins%20Cheat%20Sheet.png)

Use **`Skins Cheat Sheet.png`** (above) to choose a skin without loading each one. Every skin is labeled with its `.vlt` file name. `previews/` has a full-size screenshot of each.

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
   Copy-Item .\*.vlt "C:\Program Files\VideoLAN\VLC\skins\"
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

| # | File | Accent |
|---|------|--------|
| 1 | `Neon Violet.vlt` | violet → cyan |
| 2 | `Cyan Pulse.vlt` | electric cyan |
| 3 | `Synthwave.vlt` | hot pink → cyan on deep purple |
| 4 | `Midnight.vlt` | sky blue → violet |
| 5 | `Amethyst.vlt` | orchid → purple |
| 6 | `Deep Sea.vlt` | aqua → ocean blue |
| 7 | `Royal.vlt` | periwinkle → violet on navy |
| 8 | `Aurora.vlt` | mint → violet |
| 9 | `Neon Synth.vlt` | magenta → cyan |
| 10 | `Vaporwave.vlt` | pink → cyan |
| 11 | `Pure Black.vlt` | ice blue on true black (OLED) |
| 12 | `Matrix.vlt` | terminal green on black |
| 13 | `Neon Lime.vlt` | lime → cyan |
| 14 | `Toxic.vlt` | violet → acid green |
| 15 | `Ultraviolet.vlt` | UV purple → neon pink |
| 16 | `Cyberpunk.vlt` | yellow → cyan |
| 17 | `Graphite.vlt` | plain white and grey |
| 18 | `Crimson.vlt` | red → orange |
| 19 | `Arctic.vlt` | ice blue → mint |
| 20 | `Night Drive.vlt` | sunset orange → pink |

## Make your own

All 20 skins come from `source/build_skins.py`. Each skin is one line of colours in the `SKINS` list at the top, so you can change a colour or add a new skin there and rebuild:

```powershell
pip install pillow
python source/build_skins.py              # every skin
python source/build_skins.py "Matrix"     # just one
```

The script reads VLC's bundled FreeSans fonts from `C:\Program Files\VideoLAN\VLC\skins\fonts`, so change `VLC_FONTS` if VLC is installed somewhere else. `source/test_skin.py` opens a skin in a separate VLC instance, using a copy of your settings, plays a video and saves a screenshot.

## License

The skins and code are MIT licensed (see `LICENSE`). Each `.vlt` contains the FreeSans font from GNU FreeFont, which VLC also ships. It is GPLv3 with the font exception.
