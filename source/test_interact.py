"""Clicks through a skin: playlist window, hover, resize, fullscreen controller.

    python test_interact.py <skin.vlt> <video> <outprefix>
"""
import ctypes, ctypes.wintypes as wt, os, shutil, subprocess, sys, tempfile, time
from PIL import ImageGrab

VLC = r"C:\Program Files\VideoLAN\VLC\vlc.exe"
skin, video, pre = sys.argv[1:4]
cfg = os.path.join(tempfile.gettempdir(), "vlcskin-test-vlcrc")
shutil.copyfile(os.path.join(os.environ["APPDATA"], "vlc", "vlcrc"), cfg)
proc = subprocess.Popen([VLC, "--config=" + cfg, "--no-one-instance", "--no-one-instance-when-started-from-file",
                         "-I", "skins", "--skins2-last=" + os.path.normpath(skin), "--gain=0", "--avcodec-hw=none",
                         "--start-time=40", "--no-video-title-show", video])
time.sleep(6)
u = ctypes.windll.user32
u.SetProcessDPIAware()
vx, vy = u.GetSystemMetrics(76), u.GetSystemMetrics(77)

def wins():
    out = []
    def cb(h, _):
        pid = wt.DWORD(); u.GetWindowThreadProcessId(h, ctypes.byref(pid))
        if pid.value == proc.pid and u.IsWindowVisible(h):
            r = wt.RECT(); u.GetWindowRect(h, ctypes.byref(r))
            if r.right - r.left > 100 and r.bottom - r.top > 60:
                out.append((r.left, r.top, r.right, r.bottom, h))
        return True
    u.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)(cb), 0)
    return out

def shot(name, box=None):
    im = ImageGrab.grab(all_screens=True)
    if box:
        im = im.crop((box[0] - vx, box[1] - vy, box[2] - vx, box[3] - vy))
    im.save(pre + name + ".png"); print("saved", name, box)

def click(x, y, hold=0.05):
    u.SetCursorPos(x, y); time.sleep(0.15)
    u.mouse_event(2, 0, 0, 0, 0); time.sleep(hold); u.mouse_event(4, 0, 0, 0, 0); time.sleep(0.6)

def drag(x0, y0, x1, y1):
    u.SetCursorPos(x0, y0); time.sleep(0.15); u.mouse_event(2, 0, 0, 0, 0)
    for i in range(1, 21):
        u.SetCursorPos(x0 + (x1 - x0) * i // 20, y0 + (y1 - y0) * i // 20); time.sleep(0.03)
    u.mouse_event(4, 0, 0, 0, 0); time.sleep(0.8)

old = wt.POINT(); u.GetCursorPos(ctypes.byref(old))
try:
    main = max(wins(), key=lambda r: (r[2] - r[0]) * (r[3] - r[1]))
    L, T, R, B = main[:4]
    u.SetForegroundWindow(main[4]); time.sleep(0.4)
    # hover the stop button
    u.SetCursorPos(L + 94 + 17, B - 78 + 41 + 15); time.sleep(0.6)
    shot("_hover", main[:4])
    # open the playlist window
    click(L + 208 + 17, B - 78 + 41 + 15)
    ws = wins(); print("windows after playlist click:", ws)
    l = min(w[0] for w in ws); t = min(w[1] for w in ws); r = max(w[2] for w in ws); b = max(w[3] for w in ws)
    shot("_playlist", (l, t, r, b))
    click(L + 208 + 17, B - 78 + 41 + 15)  # hide again
    # resize the main window larger with the grip
    drag(R - 8, B - 8, R + 200, B + 120)
    main2 = max(wins(), key=lambda r: (r[2] - r[0]) * (r[3] - r[1]))
    shot("_resized", main2[:4])
    # fullscreen
    L, T, R, B = main2[:4]
    click(L + 174 + 17, B - 78 + 41 + 15)
    time.sleep(1.0)
    u.SetCursorPos(L + 300, T + 200); time.sleep(0.2); u.SetCursorPos(L + 320, T + 210); time.sleep(1.2)
    shot("_fullscreen")
finally:
    proc.kill()
    u.SetCursorPos(old.x, old.y)
