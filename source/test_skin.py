"""Opens a skin in a separate, throwaway VLC instance, plays a video, and screenshots it.

    python test_skin.py <skin.vlt> <video> <out.png> [seconds] [--fs]

The instance runs on a copy of your vlcrc (--config), so your real settings are never written.
Add --quiet to open the window off-screen and capture it without it popping up.
"""
import os, ctypes, ctypes.wintypes as wt, subprocess, sys, time
from PIL import ImageGrab

VLC = r"C:\Program Files\VideoLAN\VLC\vlc.exe"
skin, video, out = sys.argv[1:4]
wait = float(sys.argv[4]) if len(sys.argv) > 4 and not sys.argv[4].startswith("--") else 6
fs = "--fs" in sys.argv
log = out.rsplit(".", 1)[0] + ".log"

video = video if video == "-" else os.path.normpath(video)
args = [VLC, "--no-one-instance", "--no-one-instance-when-started-from-file",
        "-I", "skins", "--skins2-last=" + os.path.normpath(skin), "--gain=0", "--avcodec-hw=none",
        "--start-time=40", "--no-video-title-show", "--file-logging", "--logfile=" + log, "--log-verbose=2"] + ([] if video == "-" else [video])
if fs:
    args.insert(1, "--fullscreen")
import shutil, tempfile
cfg = os.path.join(tempfile.gettempdir(), "vlcskin-test-vlcrc")
import re
with open(os.path.join(os.environ["APPDATA"], "vlc", "vlcrc"), encoding="utf-8-sig") as fh:
    rc = fh.read()
# --quiet: open the window far off-screen and capture it with PrintWindow, so
# nothing pops up or steals focus on the desktop while someone is using the PC.
quiet = "--quiet" in sys.argv
if quiet:
    rc = re.sub(r"(?m)^#?skins2-config=.*$", '[skins2-config=["main" "mainlayout" -9000 100 720 460 1]', rc).replace("[skins2-config=", "skins2-config=")
with open(cfg, "w", encoding="utf-8") as fh:
    fh.write(rc)
args.insert(1, "--config=" + cfg)
proc = subprocess.Popen(args)
time.sleep(wait)

user32 = ctypes.windll.user32
user32.SetProcessDPIAware()
rects = []
def cb(hwnd, _):
    pid = wt.DWORD(); user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    if pid.value == proc.pid and user32.IsWindowVisible(hwnd):
        r = wt.RECT(); user32.GetWindowRect(hwnd, ctypes.byref(r))
        if r.right - r.left > 200 and r.bottom - r.top > 80:
            rects.append((r.left, r.top, r.right, r.bottom, hwnd))
    return True
CB = ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)(cb)
for _ in range(40):                  # wait up to 20 s more for the skin window
    rects.clear(); user32.EnumWindows(CB, 0)
    if rects:
        time.sleep(1.0); rects.clear(); user32.EnumWindows(CB, 0); break
    time.sleep(0.5)
print("windows:", rects)
if not rects:
    proc.kill(); sys.exit("no VLC skin window found; nothing captured")
if fs:
    ImageGrab.grab(all_screens=False).save(out)
else:
    big = max(rects, key=lambda r: (r[2] - r[0]) * (r[3] - r[1]))
    if quiet:
        from PIL import Image
        g = ctypes.windll.gdi32; l, t, r, b, h = big; w, hh = r - l, b - t
        class BIH(ctypes.Structure):
            _fields_ = [("a", wt.DWORD), ("w", ctypes.c_long), ("h", ctypes.c_long), ("p", wt.WORD), ("b", wt.WORD), ("c", wt.DWORD), ("s", wt.DWORD), ("x", ctypes.c_long), ("y", ctypes.c_long), ("u", wt.DWORD), ("i", wt.DWORD)]
        def grab(flag):
            hdc = user32.GetWindowDC(h); mdc = g.CreateCompatibleDC(hdc); bmp = g.CreateCompatibleBitmap(hdc, w, hh)
            g.SelectObject(mdc, bmp); user32.PrintWindow(h, mdc, flag)
            buf = ctypes.create_string_buffer(w * hh * 4); bi = BIH(40, w, -hh, 1, 32, 0, 0, 0, 0, 0, 0)
            g.GetDIBits(mdc, bmp, 0, hh, buf, ctypes.byref(bi), 0)
            g.DeleteObject(bmp); g.DeleteDC(mdc); user32.ReleaseDC(h, hdc)
            return Image.frombuffer("RGB", (w, hh), buf, "raw", "BGRX", 0, 1)
        chrome = grab(0)                      # flag 0 has the skin
        if video != "-":                      # flag 2 has the video picture
            box = (0, 30, w, hh - 78)
            chrome.paste(grab(2).crop(box), box[:2])
        chrome.save(out)
        proc.kill(); print("saved", out); sys.exit(0)
    user32.SetForegroundWindow(big[4]); time.sleep(0.6)
    vx, vy = user32.GetSystemMetrics(76), user32.GetSystemMetrics(77)
    l, t, r, b = big[:4]
    ImageGrab.grab(all_screens=True).crop((l - vx, t - vy, r - vx, b - vy)).save(out)
proc.kill()
print("saved", out)
