"""Launch a single Guitar Desk monitor in the current Windows session."""
import ctypes
import sys
from ctypes import wintypes


def show_running_window():
    user32 = ctypes.windll.user32
    for title in ("Guitar Desk — Monitoring", "Guitar Desk"):
        handle = user32.FindWindowW(None, title)
        if handle:
            if user32.IsIconic(handle):
                user32.ShowWindow(handle, 9)
            user32.SetForegroundWindow(handle)
            break


def main():
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateMutexW.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR]
    kernel32.CreateMutexW.restype = wintypes.HANDLE
    lock = kernel32.CreateMutexW(None, False, r"Local\GuitarDeskAudioMonitor")
    if not lock:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        if ctypes.get_last_error() == 183:
            show_running_window()
            return 0
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("GuitarDesk.Studio")
        from desk_ui import run
        return run()
    finally:
        kernel32.CloseHandle(wintypes.HANDLE(lock))


if __name__ == "__main__":
    sys.exit(main())
