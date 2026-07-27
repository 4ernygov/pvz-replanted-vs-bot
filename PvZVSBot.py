from __future__ import annotations
import ctypes
from ctypes import wintypes
import json
import logging
import math
import os
import random
import sys
import threading
import time
import traceback
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable
import cv2
import mss
import numpy as np
APP_NAME = 'PvZ Replanted VS Bot'
VERSION = '0.1.0'
WM_DESTROY = 2
WM_PAINT = 15
WM_CLOSE = 16
WM_ERASEBKGND = 20
WM_TIMER = 275
WM_HOTKEY = 786
WM_NCHITTEST = 132
WM_MOUSEACTIVATE = 33
WS_POPUP = 2147483648
WS_EX_TOPMOST = 8
WS_EX_TRANSPARENT = 32
WS_EX_TOOLWINDOW = 128
WS_EX_LAYERED = 524288
WS_EX_NOACTIVATE = 134217728
LWA_COLORKEY = 1
WDA_EXCLUDEFROMCAPTURE = 17
HWND_TOPMOST = -1
SW_SHOWNOACTIVATE = 4
SWP_NOSIZE = 1
SWP_NOMOVE = 2
SWP_NOACTIVATE = 16
SWP_SHOWWINDOW = 64
HTTRANSPARENT = -1
MA_NOACTIVATEANDEAT = 4
MOD_CONTROL = 2
MOD_SHIFT = 4
MOD_NOREPEAT = 16384
VK_F6 = 117
VK_F7 = 118
VK_F8 = 119
VK_F9 = 120
VK_F10 = 121
VK_F11 = 122
TRANSPARENT = 1
PS_SOLID = 0
NULL_BRUSH = 5
DEFAULT_GUI_FONT = 17
PROCESS_QUERY_LIMITED_INFORMATION = 4096
GA_ROOT = 2
DT_TOP = 0
DT_LEFT = 0
DT_CENTER = 1
DT_WORDBREAK = 16
DT_SINGLELINE = 32
MOUSEEVENTF_LEFTDOWN = 2
MOUSEEVENTF_LEFTUP = 4
VK_SPACE = 32
KEYEVENTF_EXTENDEDKEY = 1
KEYEVENTF_KEYUP = 2
KEYEVENTF_SCANCODE = 8
INPUT_KEYBOARD = 1
SPACE_SCANCODE = 57
MAPVK_VK_TO_VSC = 0
MB_ICONERROR = 16
MB_OK = 0
HUD_TIMER_ID = 1
HUD_TIMER_MS = 120
LRESULT = ctypes.c_ssize_t
WPARAM = ctypes.c_size_t
LPARAM = ctypes.c_ssize_t
UINT_PTR = ctypes.c_size_t
ATOM = wintypes.WORD
HGDIOBJ = wintypes.HANDLE
HPEN = wintypes.HANDLE
HBRUSH = wintypes.HANDLE
HCURSOR = wintypes.HANDLE
HMENU = wintypes.HANDLE
ULONG_PTR = ctypes.c_size_t

class MOUSEINPUT(ctypes.Structure):
    _fields_ = [('dx', wintypes.LONG), ('dy', wintypes.LONG), ('mouseData', wintypes.DWORD), ('dwFlags', wintypes.DWORD), ('time', wintypes.DWORD), ('dwExtraInfo', ULONG_PTR)]

class KEYBDINPUT(ctypes.Structure):
    _fields_ = [('wVk', wintypes.WORD), ('wScan', wintypes.WORD), ('dwFlags', wintypes.DWORD), ('time', wintypes.DWORD), ('dwExtraInfo', ULONG_PTR)]

class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [('uMsg', wintypes.DWORD), ('wParamL', wintypes.WORD), ('wParamH', wintypes.WORD)]

class INPUT_UNION(ctypes.Union):
    _fields_ = [('mi', MOUSEINPUT), ('ki', KEYBDINPUT), ('hi', HARDWAREINPUT)]

class INPUT(ctypes.Structure):
    _anonymous_ = ('data',)
    _fields_ = [('type', wintypes.DWORD), ('data', INPUT_UNION)]
if sys.platform != 'win32':
    raise RuntimeError('This bot runs on Windows only.')
user32 = ctypes.WinDLL('user32', use_last_error=True)
gdi32 = ctypes.WinDLL('gdi32', use_last_error=True)
kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
winmm = ctypes.WinDLL('winmm', use_last_error=True)

class PAINTSTRUCT(ctypes.Structure):
    _fields_ = [('hdc', wintypes.HDC), ('fErase', wintypes.BOOL), ('rcPaint', wintypes.RECT), ('fRestore', wintypes.BOOL), ('fIncUpdate', wintypes.BOOL), ('rgbReserved', ctypes.c_byte * 32)]

class MSG(ctypes.Structure):
    _fields_ = [('hwnd', wintypes.HWND), ('message', wintypes.UINT), ('wParam', WPARAM), ('lParam', LPARAM), ('time', wintypes.DWORD), ('pt', wintypes.POINT), ('lPrivate', wintypes.DWORD)]
WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wintypes.HWND, wintypes.UINT, WPARAM, LPARAM)

class WNDCLASSW(ctypes.Structure):
    _fields_ = [('style', wintypes.UINT), ('lpfnWndProc', WNDPROC), ('cbClsExtra', ctypes.c_int), ('cbWndExtra', ctypes.c_int), ('hInstance', wintypes.HINSTANCE), ('hIcon', wintypes.HICON), ('hCursor', HCURSOR), ('hbrBackground', HBRUSH), ('lpszMenuName', wintypes.LPCWSTR), ('lpszClassName', wintypes.LPCWSTR)]
ENUMWINDOWSPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

def configure_win32_signatures() -> None:
    kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
    kernel32.GetModuleHandleW.restype = wintypes.HMODULE
    user32.RegisterClassW.argtypes = [ctypes.POINTER(WNDCLASSW)]
    user32.RegisterClassW.restype = ATOM
    user32.UnregisterClassW.argtypes = [wintypes.LPCWSTR, wintypes.HINSTANCE]
    user32.UnregisterClassW.restype = wintypes.BOOL
    user32.CreateWindowExW.argtypes = [wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.HWND, HMENU, wintypes.HINSTANCE, wintypes.LPVOID]
    user32.CreateWindowExW.restype = wintypes.HWND
    user32.DefWindowProcW.argtypes = [wintypes.HWND, wintypes.UINT, WPARAM, LPARAM]
    user32.DefWindowProcW.restype = LRESULT
    user32.DestroyWindow.argtypes = [wintypes.HWND]
    user32.DestroyWindow.restype = wintypes.BOOL
    user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.ShowWindow.restype = wintypes.BOOL
    user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.UINT]
    user32.SetWindowPos.restype = wintypes.BOOL
    user32.SetLayeredWindowAttributes.argtypes = [wintypes.HWND, wintypes.COLORREF, wintypes.BYTE, wintypes.DWORD]
    user32.SetLayeredWindowAttributes.restype = wintypes.BOOL
    user32.SetWindowDisplayAffinity.argtypes = [wintypes.HWND, wintypes.DWORD]
    user32.SetWindowDisplayAffinity.restype = wintypes.BOOL
    user32.SetTimer.argtypes = [wintypes.HWND, UINT_PTR, wintypes.UINT, wintypes.LPVOID]
    user32.SetTimer.restype = UINT_PTR
    user32.KillTimer.argtypes = [wintypes.HWND, UINT_PTR]
    user32.KillTimer.restype = wintypes.BOOL
    user32.InvalidateRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT), wintypes.BOOL]
    user32.InvalidateRect.restype = wintypes.BOOL
    user32.BeginPaint.argtypes = [wintypes.HWND, ctypes.POINTER(PAINTSTRUCT)]
    user32.BeginPaint.restype = wintypes.HDC
    user32.EndPaint.argtypes = [wintypes.HWND, ctypes.POINTER(PAINTSTRUCT)]
    user32.EndPaint.restype = wintypes.BOOL
    user32.FillRect.argtypes = [wintypes.HDC, ctypes.POINTER(wintypes.RECT), HBRUSH]
    user32.FillRect.restype = ctypes.c_int
    user32.DrawTextW.argtypes = [wintypes.HDC, wintypes.LPCWSTR, ctypes.c_int, ctypes.POINTER(wintypes.RECT), wintypes.UINT]
    user32.DrawTextW.restype = ctypes.c_int
    gdi32.SetBkMode.argtypes = [wintypes.HDC, ctypes.c_int]
    gdi32.SetBkMode.restype = ctypes.c_int
    gdi32.SetTextColor.argtypes = [wintypes.HDC, wintypes.COLORREF]
    gdi32.SetTextColor.restype = wintypes.COLORREF
    user32.RegisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.UINT, wintypes.UINT]
    user32.RegisterHotKey.restype = wintypes.BOOL
    user32.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.UnregisterHotKey.restype = wintypes.BOOL
    user32.GetMessageW.argtypes = [ctypes.POINTER(MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT]
    user32.GetMessageW.restype = ctypes.c_int
    user32.TranslateMessage.argtypes = [ctypes.POINTER(MSG)]
    user32.TranslateMessage.restype = wintypes.BOOL
    user32.DispatchMessageW.argtypes = [ctypes.POINTER(MSG)]
    user32.DispatchMessageW.restype = LRESULT
    user32.PostQuitMessage.argtypes = [ctypes.c_int]
    user32.PostQuitMessage.restype = None
    user32.EnumWindows.argtypes = [ENUMWINDOWSPROC, wintypes.LPARAM]
    user32.EnumWindows.restype = wintypes.BOOL
    user32.IsWindowVisible.argtypes = [wintypes.HWND]
    user32.IsWindowVisible.restype = wintypes.BOOL
    user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
    user32.GetWindowTextLengthW.restype = ctypes.c_int
    user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    user32.GetWindowTextW.restype = ctypes.c_int
    user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
    user32.GetWindowRect.restype = wintypes.BOOL
    user32.GetForegroundWindow.argtypes = []
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    user32.GetWindowThreadProcessId.restype = wintypes.DWORD
    user32.GetAncestor.argtypes = [wintypes.HWND, wintypes.UINT]
    user32.GetAncestor.restype = wintypes.HWND
    kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    kernel32.OpenProcess.restype = wintypes.HANDLE
    kernel32.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)]
    kernel32.QueryFullProcessImageNameW.restype = wintypes.BOOL
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL
    user32.SetCursorPos.argtypes = [ctypes.c_int, ctypes.c_int]
    user32.SetCursorPos.restype = wintypes.BOOL
    user32.GetCursorPos.argtypes = [ctypes.POINTER(wintypes.POINT)]
    user32.GetCursorPos.restype = wintypes.BOOL
    user32.mouse_event.argtypes = [wintypes.DWORD, wintypes.DWORD, wintypes.DWORD, wintypes.DWORD, ctypes.c_size_t]
    user32.mouse_event.restype = None
    user32.keybd_event.argtypes = [wintypes.BYTE, wintypes.BYTE, wintypes.DWORD, ctypes.c_size_t]
    user32.keybd_event.restype = None
    user32.SendInput.argtypes = [wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int]
    user32.SendInput.restype = wintypes.UINT
    user32.MapVirtualKeyW.argtypes = [wintypes.UINT, wintypes.UINT]
    user32.MapVirtualKeyW.restype = wintypes.UINT
    user32.MessageBoxW.argtypes = [wintypes.HWND, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.UINT]
    user32.MessageBoxW.restype = ctypes.c_int
    gdi32.CreateSolidBrush.argtypes = [wintypes.COLORREF]
    gdi32.CreateSolidBrush.restype = HBRUSH
    gdi32.CreatePen.argtypes = [ctypes.c_int, ctypes.c_int, wintypes.COLORREF]
    gdi32.CreatePen.restype = HPEN
    gdi32.SelectObject.argtypes = [wintypes.HDC, HGDIOBJ]
    gdi32.SelectObject.restype = HGDIOBJ
    gdi32.DeleteObject.argtypes = [HGDIOBJ]
    gdi32.DeleteObject.restype = wintypes.BOOL
    gdi32.GetStockObject.argtypes = [ctypes.c_int]
    gdi32.GetStockObject.restype = HGDIOBJ
    gdi32.Rectangle.argtypes = [wintypes.HDC, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int]
    gdi32.Rectangle.restype = wintypes.BOOL
    gdi32.MoveToEx.argtypes = [wintypes.HDC, ctypes.c_int, ctypes.c_int, ctypes.POINTER(wintypes.POINT)]
    gdi32.MoveToEx.restype = wintypes.BOOL
    gdi32.LineTo.argtypes = [wintypes.HDC, ctypes.c_int, ctypes.c_int]
    gdi32.LineTo.restype = wintypes.BOOL
configure_win32_signatures()

def rgb(red: int, green: int, blue: int) -> int:
    return red | green << 8 | blue << 16
TRANSPARENT_KEY = rgb(1, 2, 3)

def app_dir() -> Path:
    if getattr(sys, 'frozen', False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent
BASE_DIR = app_dir()
CONFIG_PATH = BASE_DIR / 'config.json'

def show_error(text: str, title: str=APP_NAME) -> None:
    try:
        user32.MessageBoxW(None, text, title, MB_OK | MB_ICONERROR)
    except Exception:
        pass

def set_dpi_awareness() -> None:
    try:
        user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
    except Exception:
        try:
            ctypes.WinDLL('shcore').SetProcessDpiAwareness(2)
        except Exception:
            try:
                user32.SetProcessDPIAware()
            except Exception:
                pass
set_dpi_awareness()

def load_config() -> dict[str, Any]:
    if not CONFIG_PATH.exists():
        raise FileNotFoundError(f'File not found: {CONFIG_PATH}')
    with CONFIG_PATH.open('r', encoding='utf-8') as file:
        return json.load(file)
CFG = load_config()
LOG_PATH = BASE_DIR / CFG['files']['log']
logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s', handlers=[logging.FileHandler(LOG_PATH, encoding='utf-8'), logging.StreamHandler(sys.stdout)])
LOG = logging.getLogger(APP_NAME)

@dataclass(frozen=True)
class Action:
    side: str
    card_index: int
    card_name: str
    row: int
    col: int
    reason: str

@dataclass
class PendingPlacement:
    action: Action
    started_at: float
    was_occupied: bool
    cost: int

@dataclass
class State:
    running: bool
    side: str
    live_input: bool
    collect_sun: bool
    hud_visible: bool = True
    exit_requested: bool = False
    save_baseline_requested: bool = False
    save_debug_requested: bool = False
    game_hwnd: int | None = None
    game_pid: int | None = None
    game_process: str = ''
    game_found: bool = False
    game_focused: bool = False
    resolution: str = 'Detecting...'
    baseline: str = 'Checking...'
    hotkeys: str = 'Registering...'
    thought: str = 'Waiting for the first frame'
    reason: str = ''
    last_input: str = 'No input has been sent yet'
    sun_status: str = 'Resource auto-collection has not started yet'
    sun_estimate: int = -1
    space_press_count: int = 0
    operation_state: str = 'STARTING'
    economy_status: str = 'Sunflowers 0/3 | Graves 0/15'
    pending_status: str = 'No pending placements'
    threat_scores: list[float] = field(default_factory=lambda: [0.0] * 5)
    threat_levels: list[str] = field(default_factory=lambda: ['none'] * 5)
    card_ready: list[bool] = field(default_factory=lambda: [False] * 6)
    card_scores: list[float] = field(default_factory=lambda: [0.0] * 6)
    occupied: list[list[bool]] = field(default_factory=lambda: [[False] * 9 for _ in range(5)])
    scores: list[list[float]] = field(default_factory=lambda: [[0.0] * 9 for _ in range(5)])
    target: tuple[int, int] | None = None
    last_click_screen: tuple[int, int] | None = None
    last_click_time: float = 0.0
    analysis_fps: float = 0.0
    recent: deque[str] = field(default_factory=lambda: deque(maxlen=8))
    lock: threading.RLock = field(default_factory=threading.RLock)

    def add_event(self, text: str) -> None:
        self.recent.appendleft(f"{time.strftime('%H:%M:%S')}  {text}")

class Coordinates:

    def __init__(self, monitor: dict[str, int]) -> None:
        self.left = int(monitor['left'])
        self.top = int(monitor['top'])
        self.width = int(monitor['width'])
        self.height = int(monitor['height'])
        expected_width = int(CFG['display']['expected_width'])
        expected_height = int(CFG['display']['expected_height'])
        auto_scale = bool(CFG['display'].get('auto_scale_coordinates', True))
        self.scale_x = self.width / expected_width if auto_scale else 1.0
        self.scale_y = self.height / expected_height if auto_scale else 1.0

    def point_local(self, point: list[int] | tuple[int, int]) -> tuple[int, int]:
        return (round(point[0] * self.scale_x), round(point[1] * self.scale_y))

    def point_screen(self, point: list[int] | tuple[int, int]) -> tuple[int, int]:
        local_x, local_y = self.point_local(point)
        return (self.left + local_x, self.top + local_y)

    def rect_local(self, rect: list[int] | tuple[int, int, int, int]) -> tuple[int, int, int, int]:
        x, y, width, height = rect
        return (round(x * self.scale_x), round(y * self.scale_y), round(width * self.scale_x), round(height * self.scale_y))

    def local_to_screen(self, point: tuple[int, int]) -> tuple[int, int]:
        return (self.left + point[0], self.top + point[1])

    def screen_to_overlay(self, point: tuple[int, int]) -> tuple[int, int]:
        return (point[0] - self.left, point[1] - self.top)

def window_text(hwnd: int) -> str:
    length = user32.GetWindowTextLengthW(hwnd)
    if length <= 0:
        return ''
    buffer = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buffer, length + 1)
    return buffer.value

def hwnd_pid(hwnd: int | None) -> int | None:
    if not hwnd:
        return None
    pid = wintypes.DWORD(0)
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    return int(pid.value) if pid.value else None

def process_image_name(pid: int | None) -> str:
    if not pid:
        return ''
    handle = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
    if not handle:
        return ''
    try:
        size = wintypes.DWORD(32768)
        buffer = ctypes.create_unicode_buffer(size.value)
        if not kernel32.QueryFullProcessImageNameW(handle, 0, buffer, ctypes.byref(size)):
            return ''
        return buffer.value
    finally:
        kernel32.CloseHandle(handle)

def process_base_name(pid: int | None) -> str:
    path = process_image_name(pid)
    if not path:
        return ''
    return Path(path).name

def find_game_window() -> tuple[int | None, int | None, str]:
    expected_process = str(CFG['game'].get('process_name', 'Replanted.exe')).casefold()
    title_hint = str(CFG['game'].get('title_contains', 'Plants vs. Zombies')).casefold()
    process_matches: list[tuple[int, int, str]] = []
    title_matches: list[tuple[int, int, str]] = []

    @ENUMWINDOWSPROC
    def callback(hwnd: int, _lparam: int) -> bool:
        if not user32.IsWindowVisible(hwnd):
            return True
        pid = hwnd_pid(hwnd)
        process_name = process_base_name(pid)
        title = window_text(hwnd)
        if process_name and process_name.casefold() == expected_process:
            process_matches.append((hwnd, int(pid or 0), process_name))
        elif title and title_hint in title.casefold():
            title_matches.append((hwnd, int(pid or 0), process_name))
        return True
    user32.EnumWindows(callback, 0)
    matches = process_matches or title_matches
    if not matches:
        return (None, None, '')

    def window_area(item: tuple[int, int, str]) -> int:
        hwnd = item[0]
        rect = wintypes.RECT()
        if not user32.GetWindowRect(hwnd, ctypes.byref(rect)):
            return 0
        return max(0, rect.right - rect.left) * max(0, rect.bottom - rect.top)
    hwnd, pid, process_name = max(matches, key=window_area)
    return (hwnd, pid or None, process_name)

def foreground_process_id() -> int | None:
    foreground = user32.GetForegroundWindow()
    if not foreground:
        return None
    root = user32.GetAncestor(foreground, GA_ROOT)
    return hwnd_pid(root or foreground)

class Vision:

    def __init__(self, coordinates: Coordinates) -> None:
        self.coordinates = coordinates
        self.rows = int(CFG['game']['rows'])
        self.cols = int(CFG['game']['cols'])
        self.board_rect = coordinates.rect_local(CFG['game']['board_px'])
        self.sun_rect = coordinates.rect_local(CFG['game']['sun_region_px'])
        self.threshold = float(CFG['bot']['occupancy_threshold'])
        self.plant_col_max = int(CFG['game'].get('plant_col_max', 5))
        self.zombie_col_min = int(CFG['game'].get('zombie_col_min', 6))
        self.zombie_col_max = int(CFG['game'].get('zombie_col_max', 8))
        self.history: deque[np.ndarray] = deque(maxlen=max(1, int(CFG['bot'].get('confidence_frames', 2))))
        self.board_baseline_path = BASE_DIR / CFG['files']['empty_board']
        self.sun_baseline_path = BASE_DIR / CFG['files']['empty_sun_region']
        self.board_baseline_path.parent.mkdir(parents=True, exist_ok=True)
        self.board_baseline = self._read_image(self.board_baseline_path)
        self.sun_baseline = self._read_image(self.sun_baseline_path)
        self.sun_tracks: list[dict[str, float]] = []
        self.clicked_suns: deque[tuple[int, int, float]] = deque(maxlen=50)
        self.previous_board_gray: np.ndarray | None = None
        self.threat_ema = np.zeros(self.rows, dtype=np.float32)

    @staticmethod
    def _read_image(path: Path) -> np.ndarray | None:
        if not path.exists():
            return None
        return cv2.imread(str(path), cv2.IMREAD_COLOR)

    def save_baselines(self, frame: np.ndarray) -> bool:
        board_x, board_y, board_width, board_height = self.board_rect
        sun_x, sun_y, sun_width, sun_height = self.sun_rect
        board = frame[board_y:board_y + board_height, board_x:board_x + board_width]
        sun_region = frame[sun_y:sun_y + sun_height, sun_x:sun_x + sun_width]
        if board.size == 0 or sun_region.size == 0:
            return False
        board_ok = bool(cv2.imwrite(str(self.board_baseline_path), board))
        sun_ok = bool(cv2.imwrite(str(self.sun_baseline_path), sun_region))
        if board_ok and sun_ok:
            self.board_baseline = board.copy()
            self.sun_baseline = sun_region.copy()
            self.history.clear()
            self.sun_tracks.clear()
            self.clicked_suns.clear()
            self.previous_board_gray = None
            self.threat_ema.fill(0.0)
            return True
        return False

    def board_state(self, frame: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        x, y, width, height = self.board_rect
        board = frame[y:y + height, x:x + width]
        if board.size == 0:
            raise RuntimeError('The board region is outside the captured image.')
        if self.board_baseline is not None:
            baseline = cv2.resize(self.board_baseline, (width, height), interpolation=cv2.INTER_AREA)
            metric = cv2.cvtColor(cv2.absdiff(board, baseline), cv2.COLOR_BGR2GRAY)
        else:
            gray = cv2.cvtColor(board, cv2.COLOR_BGR2GRAY)
            metric = np.clip(np.abs(cv2.Laplacian(gray, cv2.CV_32F)), 0, 255).astype(np.uint8)
        scores = np.zeros((self.rows, self.cols), dtype=np.float32)
        raw_occupied = np.zeros((self.rows, self.cols), dtype=bool)
        for row in range(self.rows):
            for col in range(self.cols):
                x0 = round(col * width / self.cols)
                x1 = round((col + 1) * width / self.cols)
                y0 = round(row * height / self.rows)
                y1 = round((row + 1) * height / self.rows)
                pad_x = max(2, round((x1 - x0) * 0.19))
                pad_y = max(2, round((y1 - y0) * 0.19))
                crop = metric[y0 + pad_y:max(y0 + pad_y + 1, y1 - pad_y), x0 + pad_x:max(x0 + pad_x + 1, x1 - pad_x)]
                if crop.size:
                    mean = float(np.mean(crop))
                    percentile = float(np.percentile(crop, 90))
                    score = mean * 0.76 + percentile * 0.24
                else:
                    score = 0.0
                scores[row, col] = score
                raw_occupied[row, col] = score >= self.threshold
        self.history.append(raw_occupied)
        history_stack = np.stack(tuple(self.history), axis=0)
        required_votes = max(1, (len(self.history) + 1) // 2)
        occupied = np.sum(history_stack, axis=0) >= required_votes
        return (occupied, scores)

    def cell_center_local(self, row: int, col: int) -> tuple[int, int]:
        x, y, width, height = self.board_rect
        return (x + round((col + 0.5) * width / self.cols), y + round((row + 0.5) * height / self.rows))

    def detect_sun(self, frame: np.ndarray) -> tuple[list[tuple[int, int, int, int]], list[tuple[int, int]]]:
        """Detect persistent sun over the complete plant territory."""
        if self.sun_baseline is None:
            return ([], [])
        x, y, width, height = self.sun_rect
        region = frame[y:y + height, x:x + width]
        if region.size == 0:
            return ([], [])
        baseline = cv2.resize(self.sun_baseline, (width, height), interpolation=cv2.INTER_AREA)
        difference = cv2.cvtColor(cv2.absdiff(region, baseline), cv2.COLOR_BGR2GRAY)
        changed = cv2.threshold(difference, 19, 255, cv2.THRESH_BINARY)[1]
        changed = cv2.dilate(changed, np.ones((7, 7), np.uint8), iterations=1)
        hsv = cv2.cvtColor(region, cv2.COLOR_BGR2HSV)
        yellow = cv2.inRange(hsv, np.array([13, 90, 165]), np.array([48, 255, 255]))
        white_core = cv2.inRange(hsv, np.array([0, 0, 225]), np.array([179, 115, 255]))
        color_mask = cv2.bitwise_or(yellow, white_core)
        mask = cv2.bitwise_and(color_mask, changed)
        mask = cv2.medianBlur(mask, 5)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8), iterations=2)
        contours, _hierarchy = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        boxes: list[tuple[int, int, int, int]] = []
        centers: list[tuple[int, int]] = []
        scale = self.coordinates.scale_x * self.coordinates.scale_y
        for contour in contours:
            area = float(cv2.contourArea(contour))
            if not 170 * scale <= area <= 8200 * scale:
                continue
            box_x, box_y, box_width, box_height = cv2.boundingRect(contour)
            if box_width < 12 or box_height < 12:
                continue
            if box_width > 125 * self.coordinates.scale_x:
                continue
            if box_height > 125 * self.coordinates.scale_y:
                continue
            ratio = box_width / max(1, box_height)
            if not 0.48 <= ratio <= 1.85:
                continue
            perimeter = float(cv2.arcLength(contour, True))
            circularity = 4 * math.pi * area / (perimeter * perimeter) if perimeter else 0.0
            if circularity < 0.18:
                continue
            global_x = x + box_x
            global_y = y + box_y
            boxes.append((global_x, global_y, box_width, box_height))
            centers.append((global_x + box_width // 2, global_y + box_height // 2))
        now = time.monotonic()
        for track in self.sun_tracks:
            track['matched'] = 0.0
        for center_x, center_y in centers:
            best_track: dict[str, float] | None = None
            best_distance = 10000.0
            for track in self.sun_tracks:
                distance = math.hypot(center_x - track['x'], center_y - track['y'])
                if distance < 72.0 and distance < best_distance:
                    best_track = track
                    best_distance = distance
            if best_track is None:
                self.sun_tracks.append({'x': float(center_x), 'y': float(center_y), 'hits': 1.0, 'last_seen': now, 'matched': 1.0})
            else:
                best_track['x'] = best_track['x'] * 0.35 + center_x * 0.65
                best_track['y'] = best_track['y'] * 0.35 + center_y * 0.65
                best_track['hits'] = min(12.0, best_track['hits'] + 1.0)
                best_track['last_seen'] = now
                best_track['matched'] = 1.0
        self.sun_tracks = [track for track in self.sun_tracks if now - track['last_seen'] <= 1.35]
        while self.clicked_suns and now - self.clicked_suns[0][2] > 11.0:
            self.clicked_suns.popleft()
        confirmed: list[tuple[int, int]] = []
        for track in self.sun_tracks:
            if track['hits'] < 2.0:
                continue
            point = (round(track['x']), round(track['y']))
            already_clicked = any((math.hypot(point[0] - old_x, point[1] - old_y) <= 42 for old_x, old_y, _clicked_at in self.clicked_suns))
            if not already_clicked:
                confirmed.append(point)
        return (boxes, confirmed)

    def mark_sun_clicked(self, point: tuple[int, int]) -> None:
        self.clicked_suns.append((point[0], point[1], time.monotonic()))
        self.sun_tracks = [track for track in self.sun_tracks if math.hypot(point[0] - track['x'], point[1] - track['y']) > 48]

    def card_readiness(self, frame: np.ndarray, side: str) -> tuple[list[bool], list[float]]:
        """Estimate whether each card is coloured/bright enough to be clickable."""
        sample_width, sample_height = CFG['game'].get('card_sample_size_px', [76, 86])
        sample_width = round(sample_width * self.coordinates.scale_x)
        sample_height = round(sample_height * self.coordinates.scale_y)
        minimum_saturation = float(CFG['bot']['card_min_saturation'])
        minimum_brightness = float(CFG['bot']['card_min_brightness'])
        maximum_dark_ratio = float(CFG['bot']['card_max_dark_ratio'])
        readiness: list[bool] = []
        scores: list[float] = []
        for card in CFG[side]['cards']:
            center_x, center_y = self.coordinates.point_local(card['point_px'])
            x0 = max(0, center_x - sample_width // 2)
            x1 = min(frame.shape[1], center_x + sample_width // 2)
            y0 = max(0, center_y - sample_height // 2)
            y1 = min(frame.shape[0], center_y + sample_height // 2)
            crop = frame[y0:y1, x0:x1]
            if crop.size == 0:
                readiness.append(False)
                scores.append(0.0)
                continue
            hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
            saturation = hsv[:, :, 1].astype(np.float32)
            brightness = hsv[:, :, 2].astype(np.float32)
            mean_saturation = float(np.mean(saturation))
            mean_brightness = float(np.mean(brightness))
            dark_ratio = float(np.mean(brightness < 52))
            score = mean_saturation * 0.46 + mean_brightness * 0.54
            ready = mean_saturation >= minimum_saturation and mean_brightness >= minimum_brightness and (dark_ratio <= maximum_dark_ratio)
            readiness.append(ready)
            scores.append(round(score, 1))
        return (readiness, scores)

    def lane_threats(self, frame: np.ndarray) -> tuple[list[float], list[str]]:
        """Score movement/objects in the three rightmost zombie columns."""
        if self.board_baseline is None:
            return ([0.0] * self.rows, ['none'] * self.rows)
        x, y, width, height = self.board_rect
        board = frame[y:y + height, x:x + width]
        if board.size == 0:
            return ([0.0] * self.rows, ['none'] * self.rows)
        baseline = cv2.resize(self.board_baseline, (width, height), interpolation=cv2.INTER_AREA)
        current_gray = cv2.cvtColor(board, cv2.COLOR_BGR2GRAY)
        baseline_gray = cv2.cvtColor(baseline, cv2.COLOR_BGR2GRAY)
        static_diff = cv2.absdiff(current_gray, baseline_gray)
        if self.previous_board_gray is None:
            motion_diff = np.zeros_like(current_gray)
        else:
            motion_diff = cv2.absdiff(current_gray, self.previous_board_gray)
        self.previous_board_gray = current_gray.copy()
        threat_start_x = round(self.zombie_col_min * width / self.cols)
        alpha = float(CFG['bot']['threat']['ema_alpha'])
        motion_weight = float(CFG['bot']['threat']['motion_weight'])
        raw_scores: list[float] = []
        for row in range(self.rows):
            y0 = round(row * height / self.rows)
            y1 = round((row + 1) * height / self.rows)
            pad_y = max(2, round((y1 - y0) * 0.1))
            static_crop = static_diff[y0 + pad_y:max(y0 + pad_y + 1, y1 - pad_y), threat_start_x:width]
            motion_crop = motion_diff[y0 + pad_y:max(y0 + pad_y + 1, y1 - pad_y), threat_start_x:width]
            if static_crop.size:
                static_score = float(np.mean(static_crop)) * 0.68 + float(np.percentile(static_crop, 88)) * 0.32
                motion_score = float(np.mean(motion_crop)) * 0.72 + float(np.percentile(motion_crop, 90)) * 0.28
                score = static_score + motion_score * motion_weight
            else:
                score = 0.0
            raw_scores.append(score)
            self.threat_ema[row] = self.threat_ema[row] * (1.0 - alpha) + score * alpha
        weak = float(CFG['bot']['threat']['weak'])
        medium = float(CFG['bot']['threat']['medium'])
        strong = float(CFG['bot']['threat']['strong'])
        smooth_scores = [round(float(value), 1) for value in self.threat_ema]
        levels: list[str] = []
        for score in smooth_scores:
            if score >= strong:
                levels.append('strong')
            elif score >= medium:
                levels.append('medium')
            elif score >= weak:
                levels.append('weak')
            else:
                levels.append('none')
        return (smooth_scores, levels)

    def save_debug(self, frame: np.ndarray, state: State) -> Path:
        debug_dir = BASE_DIR / CFG['files']['debug_dir']
        debug_dir.mkdir(parents=True, exist_ok=True)
        image = frame.copy()
        x, y, width, height = self.board_rect
        with state.lock:
            occupied = [row[:] for row in state.occupied]
            scores = [row[:] for row in state.scores]
            target = state.target
        for row in range(self.rows):
            for col in range(self.cols):
                x0 = x + round(col * width / self.cols)
                x1 = x + round((col + 1) * width / self.cols)
                y0 = y + round(row * height / self.rows)
                y1 = y + round((row + 1) * height / self.rows)
                color = (0, 0, 255) if occupied[row][col] else (0, 210, 0)
                cv2.rectangle(image, (x0, y0), (x1, y1), color, 2)
                cv2.putText(image, f'{scores[row][col]:.0f}', (x0 + 4, y0 + 17), cv2.FONT_HERSHEY_SIMPLEX, 0.45, color, 1, cv2.LINE_AA)
        if target is not None:
            target_row, target_col = target
            x0 = x + round(target_col * width / self.cols)
            x1 = x + round((target_col + 1) * width / self.cols)
            y0 = y + round(target_row * height / self.rows)
            y1 = y + round((target_row + 1) * height / self.rows)
            cv2.rectangle(image, (x0 + 5, y0 + 5), (x1 - 5, y1 - 5), (0, 255, 255), 5)
        output_path = debug_dir / ('debug_' + time.strftime('%Y%m%d_%H%M%S') + '.png')
        cv2.imwrite(str(output_path), image)
        return output_path

class Strategy:

    def __init__(self) -> None:
        self.random = random.Random(42)
        self.zombie_order = [1, 1, 3, 1, 2, 4, 1, 5]
        self.zombie_index = 0
        self.plant_col_max = int(CFG['game'].get('plant_col_max', 5))
        self.zombie_col_min = int(CFG['game'].get('zombie_col_min', 6))
        self.zombie_col_max = int(CFG['game'].get('zombie_col_max', 8))
        strategy = CFG['bot']['strategy']
        self.minimum_sunflowers = int(strategy.get('minimum_sunflowers', 3))
        self.sunflower_rows = [int(row) for row in strategy.get('sunflower_priority_rows', [4, 0, 2, 3, 1])]
        self.defense_rows = [int(row) for row in strategy.get('base_defense_priority_rows', [4, 0, 3, 1, 2])]
        self.grave_columns = [int(col) for col in strategy.get('grave_priority_columns', [8, 7, 6])]
        self.grave_rows = [int(row) for row in strategy.get('grave_priority_rows', [4, 0, 2, 1, 3])]

    @staticmethod
    def _has_plant(plant_map: list[list[int]], row: int, card_index: int) -> bool:
        return card_index in plant_map[row]

    @staticmethod
    def _plant_count(plant_map: list[list[int]], card_index: int) -> int:
        return sum((1 for row in plant_map for planted_card in row if planted_card == card_index))

    @staticmethod
    def _first_free(occupied: np.ndarray, row: int, columns: list[int] | tuple[int, ...]) -> int | None:
        for col in columns:
            if not occupied[row, col]:
                return col
        return None

    def plant_candidates(self, occupied: np.ndarray, threat_scores: list[float], threat_levels: list[str], plant_map: list[list[int]]) -> list[Action]:
        """Emergency defence first, then at least three sunflowers and full-lane cover."""
        rows, _cols = occupied.shape
        candidates: list[Action] = []
        used_targets: set[tuple[int, int, int]] = set()

        def add(card_index: int, card_name: str, row: int, col: int | None, reason: str) -> None:
            if col is None:
                return
            if not 0 <= row < rows:
                return
            if not 0 <= col <= self.plant_col_max:
                return
            if occupied[row, col]:
                return
            key = (card_index, row, col)
            if key in used_targets:
                return
            used_targets.add(key)
            candidates.append(Action('plants', card_index, card_name, row, col, reason))
        threatened_rows = sorted(range(rows), key=lambda row: threat_scores[row], reverse=True)
        active_rows = [row for row in threatened_rows if threat_levels[row] != 'none']
        for row in active_rows:
            level = threat_levels[row]
            if not self._has_plant(plant_map, row, 1):
                shooter_col = self._first_free(occupied, row, [2, 3, 1])
                add(1, 'Peashooter', row, shooter_col, f'{level.capitalize()} threat in lane {row + 1}: ranged defense is mandatory')
            if level in ('medium', 'strong'):
                if not self._has_plant(plant_map, row, 3):
                    wall_col = self._first_free(occupied, row, [5, 4])
                    add(3, 'Wall-nut', row, wall_col, f'{level.capitalize()} threat in lane {row + 1}: place a blocker')
            if level == 'strong':
                special_col = self._first_free(occupied, row, [4, 3, 5])
                add(4, 'Jalapeno', row, special_col, 'Strong threat: clear the lane with Jalapeno')
                add(5, 'Squash', row, special_col, 'Strong threat: use a powerful close-range attack')
        sunflower_count = self._plant_count(plant_map, 0)
        missing_sunflowers = max(0, self.minimum_sunflowers - sunflower_count)
        if missing_sunflowers:
            for row in self.sunflower_rows:
                if row >= rows:
                    continue
                if self._has_plant(plant_map, row, 0):
                    continue
                sunflower_col = self._first_free(occupied, row, [0, 1])
                add(0, 'Sunflower', row, sunflower_col, f'Economy: Sunflower {sunflower_count + 1}/{self.minimum_sunflowers}; bottom, top, and middle lanes are mandatory')
                sunflower_count += 1
                missing_sunflowers -= 1
                if missing_sunflowers <= 0:
                    break
        for row in active_rows:
            level = threat_levels[row]
            if level == 'weak':
                mine_col = self._first_free(occupied, row, [5, 4])
                add(2, 'Potato Mine', row, mine_col, 'Weak threat: add a low-cost backup mine')
            elif level == 'medium':
                second_shooter_col = self._first_free(occupied, row, [3, 1, 4])
                add(1, 'Peashooter', row, second_shooter_col, 'Medium threat: add a second firing line')
                mine_col = self._first_free(occupied, row, [4, 5])
                add(2, 'Potato Mine', row, mine_col, 'Medium threat: mine the approach')
            elif level == 'strong':
                second_shooter_col = self._first_free(occupied, row, [3, 1, 4])
                add(1, 'Peashooter', row, second_shooter_col, 'Strong threat: add more ranged damage')
                mine_col = self._first_free(occupied, row, [4, 5])
                add(2, 'Potato Mine', row, mine_col, 'Strong threat: add a final defensive trap')
        for row in self.defense_rows:
            if row >= rows:
                continue
            if not self._has_plant(plant_map, row, 1):
                shooter_col = self._first_free(occupied, row, [2, 3, 1])
                add(1, 'Peashooter', row, shooter_col, f'Baseline defense for lane {row + 1}: every lane should receive a Peashooter')
        if not active_rows:
            for row in self.sunflower_rows:
                if row >= rows:
                    continue
                if self._has_plant(plant_map, row, 0):
                    continue
                sunflower_col = self._first_free(occupied, row, [0, 1])
                add(0, 'Sunflower', row, sunflower_col, 'Additional economy after baseline defense')
        return candidates

    def zombie_candidates(self, occupied: np.ndarray, grave_cells: set[tuple[int, int]]) -> list[Action]:
        """Graves first: complete column 9, then 8 and 7, then attack."""
        rows, _cols = occupied.shape
        candidates: list[Action] = []
        grave_target: tuple[int, int] | None = None
        for col in self.grave_columns:
            for row in self.grave_rows:
                if row >= rows:
                    continue
                if (row, col) in grave_cells:
                    continue
                if not occupied[row, col]:
                    grave_target = (row, col)
                    break
            if grave_target is not None:
                break
        if grave_target is not None:
            grave_row, grave_col = grave_target
            candidates.append(Action('zombies', 0, 'Grave', grave_row, grave_col, f'Zombie economy: fill column {grave_col + 1} with graves'))
        lane_scores: list[tuple[float, float, int, int]] = []
        for row in range(rows):
            free_columns = [col for col in self.grave_columns if not occupied[row, col]]
            if not free_columns:
                continue
            plant_count = int(np.sum(occupied[row, :self.zombie_col_min]))
            front_weight = sum(((col + 1) / max(1, self.zombie_col_min) for col in range(self.zombie_col_min) if occupied[row, col]))
            lane_scores.append((plant_count + front_weight * 0.35, self.random.random(), row, free_columns[0]))
        if not lane_scores:
            return candidates
        _score, _tie, attack_row, attack_col = min(lane_scores)
        for offset in range(len(self.zombie_order)):
            card_index = self.zombie_order[(self.zombie_index + offset) % len(self.zombie_order)]
            card_name = str(CFG['zombies']['cards'][card_index]['name'])
            candidates.append(Action('zombies', card_index, card_name, attack_row, attack_col, f'Attack after graves: lane {attack_row + 1}, column {attack_col + 1}'))
        self.zombie_index = (self.zombie_index + 1) % len(self.zombie_order)
        return candidates

class SmoothMouse:

    def __init__(self, coordinates: Coordinates, state: State) -> None:
        self.coordinates = coordinates
        self.state = state
        self.lock = threading.Lock()
        self.last_finished = 0.0
        self.mouse_config = CFG['bot']['mouse']

    @staticmethod
    def easing(value: float) -> float:
        if value < 0.5:
            return 4 * value * value * value
        return 1 - pow(-2 * value + 2, 3) / 2

    @staticmethod
    def cursor_position() -> tuple[int, int]:
        point = wintypes.POINT()
        if not user32.GetCursorPos(ctypes.byref(point)):
            return (0, 0)
        return (point.x, point.y)

    def move(self, target: tuple[int, int], duration: float) -> None:
        start_x, start_y = self.cursor_position()
        steps = max(10, round(duration * int(self.mouse_config['steps_per_second'])))
        started = time.perf_counter()
        for index in range(1, steps + 1):
            progress = index / steps
            eased = self.easing(progress)
            current_x = round(start_x + (target[0] - start_x) * eased)
            current_y = round(start_y + (target[1] - start_y) * eased)
            user32.SetCursorPos(current_x, current_y)
            expected_time = started + duration * progress
            delay = expected_time - time.perf_counter()
            if delay > 0:
                time.sleep(delay)
        user32.SetCursorPos(target[0], target[1])

    def click(self) -> None:
        user32.mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
        time.sleep(float(self.mouse_config['button_hold_seconds']))
        user32.mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)

    def wait_cooldown(self) -> None:
        cooldown = float(CFG['bot']['post_input_cooldown_seconds'])
        remaining = cooldown - (time.monotonic() - self.last_finished)
        if remaining > 0:
            time.sleep(remaining)

    def record(self, point: tuple[int, int], label: str) -> None:
        with self.state.lock:
            self.state.last_click_screen = point
            self.state.last_click_time = time.monotonic()
            self.state.last_input = f'{label}: X={point[0]}, Y={point[1]}'
            self.state.add_event(self.state.last_input)

    @staticmethod
    def _send_keyboard_input(virtual_key: int, scan_code: int, flags: int) -> tuple[bool, int]:
        keyboard_input = INPUT(type=INPUT_KEYBOARD, ki=KEYBDINPUT(wVk=virtual_key, wScan=scan_code, dwFlags=flags, time=0, dwExtraInfo=0))
        ctypes.set_last_error(0)
        sent = user32.SendInput(1, ctypes.byref(keyboard_input), ctypes.sizeof(INPUT))
        error_code = ctypes.get_last_error()
        return (sent == 1, error_code)

    @staticmethod
    def send_space_key(hold_seconds: float) -> str:
        """Send Space through full-size Win32 INPUT with a virtual-key fallback."""
        input_size = ctypes.sizeof(INPUT)
        expected_sizes = (28, 40)
        if input_size not in expected_sizes:
            raise RuntimeError(f'Invalid INPUT size: {input_size}; expected 28 or 40')
        scan_code = int(user32.MapVirtualKeyW(VK_SPACE, MAPVK_VK_TO_VSC)) or SPACE_SCANCODE
        down_ok, down_error = SmoothMouse._send_keyboard_input(virtual_key=0, scan_code=scan_code, flags=KEYEVENTF_SCANCODE)
        mode = 'scan-code'
        if not down_ok:
            down_ok, fallback_error = SmoothMouse._send_keyboard_input(virtual_key=VK_SPACE, scan_code=0, flags=0)
            if not down_ok:
                raise OSError(fallback_error or down_error, f'SendInput could not press Space: scan error={down_error}, vk error={fallback_error}')
            mode = 'virtual-key'
        time.sleep(max(0.04, hold_seconds))
        if mode == 'scan-code':
            up_ok, up_error = SmoothMouse._send_keyboard_input(virtual_key=0, scan_code=scan_code, flags=KEYEVENTF_SCANCODE | KEYEVENTF_KEYUP)
        else:
            up_ok, up_error = SmoothMouse._send_keyboard_input(virtual_key=VK_SPACE, scan_code=0, flags=KEYEVENTF_KEYUP)
        if not up_ok:
            raise OSError(up_error, f'SendInput could not release Space ({mode})')
        return mode

    def press_space(self, label: str='Auto-collector: Space') -> None:
        hold = float(CFG['bot']['sun_collection'].get('key_hold_seconds', 0.08))
        delivery_mode = self.send_space_key(hold)
        with self.state.lock:
            self.state.space_press_count += 1
            self.state.last_input = f'{label} [{delivery_mode}]; presses {self.state.space_press_count}'
            self.state.add_event(self.state.last_input)

    def press_space_burst(self, count: int, gap_seconds: float, label: str) -> None:
        for index in range(max(1, count)):
            self.press_space(f'{label} {index + 1}/{max(1, count)}')
            if index + 1 < count:
                time.sleep(max(0.04, gap_seconds))

    def place(self, action: Action, cell_local: tuple[int, int]) -> None:
        card_screen = self.coordinates.point_screen(CFG[action.side]['cards'][action.card_index]['point_px'])
        cell_screen = self.coordinates.local_to_screen(cell_local)
        with self.lock:
            self.wait_cooldown()
            self.move(card_screen, float(self.mouse_config['move_to_card_seconds']))
            self.click()
            self.record(card_screen, f'Selected card "{action.card_name}"')
            time.sleep(float(self.mouse_config['between_card_and_cell_seconds']))
            self.move(cell_screen, float(self.mouse_config['move_to_cell_seconds']))
            self.click()
            self.record(cell_screen, f'Clicked target: lane {action.row + 1}, cell {action.col + 1}')
            self.last_finished = time.monotonic()

class SpaceAutoCollector(threading.Thread):
    """Simple independent Space auto-clicker with a random 3–5 second interval."""

    def __init__(self, state: State, keyboard_sender: SmoothMouse) -> None:
        super().__init__(daemon=True, name='PvZSpaceAutoCollector')
        self.state = state
        self.keyboard_sender = keyboard_sender
        self.random_source = random.Random(time.time_ns() ^ os.getpid())
        self.next_press_at = time.monotonic() + self.random_interval()

    def random_interval(self) -> float:
        settings = CFG['bot']['sun_collection']
        minimum = float(settings.get('minimum_interval_seconds', 3.0))
        maximum = float(settings.get('maximum_interval_seconds', 5.0))
        if maximum < minimum:
            minimum, maximum = (maximum, minimum)
        return self.random_source.uniform(minimum, maximum)

    def schedule_next(self) -> None:
        self.next_press_at = time.monotonic() + self.random_interval()

    def is_allowed(self) -> bool:
        settings = CFG['bot']['sun_collection']
        with self.state.lock:
            running = self.state.running
            side = self.state.side
            live_input = self.state.live_input
            collect_sun = self.state.collect_sun
            game_focused = self.state.game_focused
        return collect_sun and (not bool(settings.get('only_when_running', True)) or running) and (not bool(settings.get('only_when_live_input', True)) or live_input) and (not bool(settings.get('only_when_game_focused', True)) or game_focused) and (not bool(settings.get('only_on_plant_side', True)) or side == 'plants')

    def run(self) -> None:
        with self.state.lock:
            self.state.sun_status = 'Space auto-collector ready for both sides: random 3–5 second interval'
            self.state.add_event('SendInput Space auto-collector started for plants and zombies')
        while True:
            with self.state.lock:
                if self.state.exit_requested:
                    return
            now = time.monotonic()
            allowed = self.is_allowed()
            if allowed and now >= self.next_press_at:
                try:
                    self.keyboard_sender.press_space('Both-side auto-collect 3–5 s: Space')
                    with self.state.lock:
                        self.state.operation_state = 'RESOURCE AUTO-COLLECT'
                        self.state.sun_status = f'Space sent through SendInput (total {self.state.space_press_count})'
                except Exception as error:
                    LOG.exception('SendInput auto-collector error: %s', error)
                    with self.state.lock:
                        self.state.sun_status = 'Space input error: ' + str(error)
                        self.state.add_event(self.state.sun_status)
                finally:
                    self.schedule_next()
            elif not allowed and now >= self.next_press_at:
                self.schedule_next()
            time.sleep(0.05)

class Worker(threading.Thread):

    def __init__(self, state: State) -> None:
        super().__init__(daemon=True, name='PvZBotWorker')
        self.state = state
        self.capture = mss.mss()
        monitor_index = int(CFG['display'].get('monitor', 1))
        monitor_index = max(1, min(monitor_index, len(self.capture.monitors) - 1))
        self.monitor = self.capture.monitors[monitor_index]
        self.coordinates = Coordinates(self.monitor)
        self.vision = Vision(self.coordinates)
        self.strategy = Strategy()
        self.mouse = SmoothMouse(self.coordinates, state)
        self.last_placement = 0.0
        self.last_successful_placement = time.monotonic()
        self.last_recovery = 0.0
        self.next_think = 0.0
        rows = int(CFG['game']['rows'])
        plant_cols = int(CFG['game']['plant_col_max']) + 1
        self.plant_map: list[list[int]] = [[-1] * plant_cols for _ in range(rows)]
        self.empty_streak: list[list[int]] = [[0] * plant_cols for _ in range(rows)]
        self.pending: PendingPlacement | None = None
        self.card_blocked_until: dict[tuple[str, int], float] = {}
        self.card_failures: dict[tuple[str, int], int] = {}
        self.card_stability: list[int] = [0] * 6
        self.grave_cells: set[tuple[int, int]] = set()
        self.grave_empty_streak: dict[tuple[int, int], int] = {}
        self.lane_threat_memory: list[float] = [0.0] * rows
        self.lane_threat_hold_until: list[float] = [0.0] * rows
        with self.state.lock:
            self.state.sun_estimate = -1
            self.state.operation_state = 'ANALYSIS'

    def grab(self) -> np.ndarray:
        image = np.asarray(self.capture.grab(self.monitor), dtype=np.uint8)
        return cv2.cvtColor(image, cv2.COLOR_BGRA2BGR)

    def update_game_window(self) -> None:
        hwnd, game_pid, process_name = find_game_window()
        foreground_pid = foreground_process_id()
        focused = game_pid is not None and foreground_pid is not None and (game_pid == foreground_pid)
        with self.state.lock:
            self.state.game_hwnd = hwnd
            self.state.game_pid = game_pid
            self.state.game_process = process_name
            self.state.game_found = hwnd is not None
            self.state.game_focused = focused

    @staticmethod
    def card_cost(side: str, card_index: int) -> int:
        return int(CFG[side]['cards'][card_index].get('cost', 0))

    def reset_match_tracking(self) -> None:
        rows = int(CFG['game']['rows'])
        plant_cols = int(CFG['game']['plant_col_max']) + 1
        self.plant_map = [[-1] * plant_cols for _ in range(rows)]
        self.empty_streak = [[0] * plant_cols for _ in range(rows)]
        self.pending = None
        self.card_blocked_until.clear()
        self.card_failures.clear()
        self.card_stability = [0] * 6
        self.grave_cells.clear()
        self.grave_empty_streak.clear()
        self.lane_threat_memory = [0.0] * rows
        self.lane_threat_hold_until = [0.0] * rows
        self.last_successful_placement = time.monotonic()
        with self.state.lock:
            self.state.sun_estimate = -1
            self.state.pending_status = 'No pending placements'
            self.state.operation_state = 'READY'

    def stable_card_readiness(self, raw_ready: list[bool]) -> list[bool]:
        ready_frames = max(1, int(CFG['bot'].get('card_ready_confirm_frames', 2)))
        not_ready_frames = max(1, int(CFG['bot'].get('card_not_ready_confirm_frames', 2)))
        stable: list[bool] = []
        for index, ready in enumerate(raw_ready):
            if ready:
                self.card_stability[index] = min(ready_frames, self.card_stability[index] + 1)
            else:
                self.card_stability[index] = max(-not_ready_frames, self.card_stability[index] - 1)
            stable.append(self.card_stability[index] >= ready_frames)
        return stable

    def sync_plant_map(self, occupied: np.ndarray) -> None:
        """Forget destroyed plants after several confirmed empty frames."""
        for row in range(len(self.plant_map)):
            for col in range(len(self.plant_map[row])):
                if self.plant_map[row][col] < 0:
                    self.empty_streak[row][col] = 0
                    continue
                if occupied[row, col]:
                    self.empty_streak[row][col] = 0
                else:
                    self.empty_streak[row][col] += 1
                    if self.empty_streak[row][col] >= 3:
                        old_card = self.plant_map[row][col]
                        self.plant_map[row][col] = -1
                        self.empty_streak[row][col] = 0
                        with self.state.lock:
                            self.state.add_event(f'Plant {old_card + 1} disappeared: lane {row + 1}, cell {col + 1}')

    def sync_grave_map(self, occupied: np.ndarray) -> None:
        """Forget bot-placed graves only after three confirmed empty frames."""
        for cell in list(self.grave_cells):
            row, col = cell
            if occupied[row, col]:
                self.grave_empty_streak[cell] = 0
            else:
                streak = self.grave_empty_streak.get(cell, 0) + 1
                self.grave_empty_streak[cell] = streak
                if streak >= 3:
                    self.grave_cells.discard(cell)
                    self.grave_empty_streak.pop(cell, None)
                    with self.state.lock:
                        self.state.add_event(f'Grave destroyed: lane {row + 1}, column {col + 1}')

    def reinforce_lane_threats(self, occupied: np.ndarray, threat_scores: list[float], threat_levels: list[str], current_time: float) -> tuple[list[float], list[str]]:
        """Never forget a detected zombie as it moves left out of the spawn sector."""
        weak = float(CFG['bot']['threat']['weak'])
        medium = float(CFG['bot']['threat']['medium'])
        strong = float(CFG['bot']['threat']['strong'])
        hold_seconds = float(CFG['bot']['strategy'].get('threat_hold_seconds', 13.0))
        result_scores = list(threat_scores)
        result_levels = list(threat_levels)
        for row in range(int(CFG['game']['rows'])):
            zombie_columns = [col for col in range(int(CFG['game']['zombie_col_min']), int(CFG['game']['zombie_col_max']) + 1) if occupied[row, col]]
            if zombie_columns:
                nearest_column = min(zombie_columns)
                object_count = len(zombie_columns)
                if nearest_column <= int(CFG['game']['zombie_col_min']):
                    occupancy_floor = strong + 5.0
                elif nearest_column == int(CFG['game']['zombie_col_min']) + 1:
                    occupancy_floor = medium + 4.0
                else:
                    occupancy_floor = weak + 4.0
                occupancy_floor += max(0, object_count - 1) * 4.0
                result_scores[row] = max(result_scores[row], occupancy_floor)
            if result_scores[row] >= weak:
                self.lane_threat_memory[row] = max(self.lane_threat_memory[row], result_scores[row])
                self.lane_threat_hold_until[row] = current_time + hold_seconds
            elif current_time < self.lane_threat_hold_until[row]:
                remaining = self.lane_threat_hold_until[row] - current_time
                remembered = self.lane_threat_memory[row]
                if remembered >= strong and remaining > hold_seconds * 0.4:
                    hold_floor = medium + 2.0
                else:
                    hold_floor = weak + 1.0
                result_scores[row] = max(result_scores[row], hold_floor)
                self.lane_threat_memory[row] *= 0.985
            else:
                self.lane_threat_memory[row] = 0.0
            if result_scores[row] >= strong:
                result_levels[row] = 'strong'
            elif result_scores[row] >= medium:
                result_levels[row] = 'medium'
            elif result_scores[row] >= weak:
                result_levels[row] = 'weak'
            else:
                result_levels[row] = 'none'
        return (result_scores, result_levels)

    def recovery_space_burst(self, current_time: float, game_focused: bool) -> None:
        """Clear card blocks; the independent collector continues pressing Space."""
        self.card_blocked_until.clear()
        self.last_recovery = current_time
        with self.state.lock:
            self.state.operation_state = 'RECOVERY'
            self.state.add_event('Temporary card blocks cleared')

    def resolve_pending(self, occupied: np.ndarray, current_time: float, live_input: bool, game_focused: bool) -> None:
        if self.pending is None:
            return
        action = self.pending.action
        target_now_occupied = bool(occupied[action.row, action.col])
        if target_now_occupied and (not self.pending.was_occupied):
            if action.side == 'plants' and action.col < len(self.plant_map[action.row]):
                self.plant_map[action.row][action.col] = action.card_index
            elif action.side == 'zombies' and action.card_index == 0:
                grave_cell = (action.row, action.col)
                self.grave_cells.add(grave_cell)
                self.grave_empty_streak[grave_cell] = 0
            key = (action.side, action.card_index)
            self.card_failures[key] = 0
            self.last_successful_placement = current_time
            with self.state.lock:
                self.state.pending_status = f'Success: {action.card_name}, lane {action.row + 1}, cell {action.col + 1}'
                self.state.operation_state = 'PLACEMENT CONFIRMED'
                self.state.add_event(self.state.pending_status)
            self.pending = None
            return
        timeout = float(CFG['bot']['placement_confirm_seconds'])
        if current_time - self.pending.started_at < timeout:
            return
        key = (action.side, action.card_index)
        failures = self.card_failures.get(key, 0) + 1
        self.card_failures[key] = failures
        base_block = float(CFG['bot']['failed_card_block_seconds'])
        self.card_blocked_until[key] = current_time + base_block * min(3, failures)
        with self.state.lock:
            self.state.pending_status = f'Not confirmed: {action.card_name}; card temporarily skipped'
            self.state.operation_state = 'ATTEMPT FAILED'
            self.state.add_event(self.state.pending_status)
        self.pending = None
        if action.side == 'plants' and live_input and game_focused:
            self.recovery_space_burst(current_time, game_focused)

    def select_ready_action(self, candidates: list[Action], card_ready: list[bool], card_scores: list[float], current_time: float) -> tuple[Action | None, str]:
        if not candidates:
            return (None, 'No free cell in the allowed territory')
        reasons: list[str] = []
        for action in candidates:
            blocked_until = self.card_blocked_until.get((action.side, action.card_index), 0.0)
            if current_time < blocked_until:
                reasons.append(f'{action.card_name}: blocked for {blocked_until - current_time:.1f} s')
                continue
            if not card_ready[action.card_index]:
                score = card_scores[action.card_index]
                reasons.append(f'{action.card_name}: card is not ready ({score:.0f})')
                continue
            return (action, '')
        return (None, '; '.join(reasons[:3]))

    def run(self) -> None:
        expected_width = int(CFG['display']['expected_width'])
        expected_height = int(CFG['display']['expected_height'])
        with self.state.lock:
            if self.coordinates.width == expected_width and self.coordinates.height == expected_height:
                self.state.resolution = f'{self.coordinates.width}×{self.coordinates.height} — exact'
            else:
                self.state.resolution = f'{self.coordinates.width}×{self.coordinates.height}; coordinates are scaled'
            self.state.baseline = 'Empty-board baseline loaded' if self.vision.board_baseline is not None else 'No baseline. Press Ctrl+Shift+F6'
            self.state.add_event('Engine started: resources are collected with Space')
        capture_interval = 1.0 / max(1, int(CFG['bot']['capture_fps']))
        frame_count = 0
        fps_started = time.monotonic()
        while True:
            loop_started = time.monotonic()
            with self.state.lock:
                if self.state.exit_requested:
                    return
                running = self.state.running
                side = self.state.side
                live_input = self.state.live_input
                collect_sun = self.state.collect_sun
                save_baseline = self.state.save_baseline_requested
                save_debug = self.state.save_debug_requested
                self.state.save_baseline_requested = False
                self.state.save_debug_requested = False
            try:
                self.update_game_window()
                frame = self.grab()
                if save_baseline:
                    saved = self.vision.save_baselines(frame)
                    if saved:
                        self.reset_match_tracking()
                    with self.state.lock:
                        self.state.baseline = 'Empty-board baseline saved' if saved else 'Could not save the baseline'
                        self.state.add_event(self.state.baseline)
                occupied, scores = self.vision.board_state(frame)
                threat_scores, threat_levels = self.vision.lane_threats(frame)
                raw_ready, card_scores = self.vision.card_readiness(frame, side)
                card_ready = self.stable_card_readiness(raw_ready)
                current_time = time.monotonic()
                threat_scores, threat_levels = self.reinforce_lane_threats(occupied, threat_scores, threat_levels, current_time)
                self.sync_plant_map(occupied)
                self.sync_grave_map(occupied)
                self.resolve_pending(occupied, current_time, live_input, self.state.game_focused)
                with self.state.lock:
                    self.state.occupied = occupied.tolist()
                    self.state.scores = scores.round(1).tolist()
                    self.state.threat_scores = threat_scores
                    self.state.threat_levels = threat_levels
                    self.state.card_ready = card_ready
                    self.state.card_scores = card_scores
                    self.state.sun_estimate = -1
                    sunflower_count = sum((1 for row_data in self.plant_map for planted_card in row_data if planted_card == 0))
                    self.state.economy_status = f"Sunflowers {sunflower_count}/{int(CFG['bot']['strategy']['minimum_sunflowers'])} | Graves {len(self.grave_cells)}/15"
                    game_focused = self.state.game_focused
                if save_debug:
                    path = self.vision.save_debug(frame, self.state)
                    with self.state.lock:
                        self.state.add_event('Screenshot saved: ' + path.name)
                if self.pending is not None:
                    with self.state.lock:
                        self.state.operation_state = 'VERIFYING PLACEMENT'
                    frame_count += 1
                    elapsed = current_time - fps_started
                    if elapsed >= 1.0:
                        with self.state.lock:
                            self.state.analysis_fps = frame_count / elapsed
                        frame_count = 0
                        fps_started = current_time
                    delay = capture_interval - (time.monotonic() - loop_started)
                    if delay > 0:
                        time.sleep(delay)
                    continue
                if not running:
                    with self.state.lock:
                        self.state.operation_state = 'PAUSED'
                elif live_input and (not game_focused):
                    with self.state.lock:
                        self.state.operation_state = 'WAITING FOR FOCUS'
                        self.state.thought = 'Waiting for the active Replanted.exe window'
                        self.state.reason = 'Input is blocked for safety'
                elif running and current_time >= self.next_think:
                    if side == 'plants':
                        candidates = self.strategy.plant_candidates(occupied, threat_scores, threat_levels, self.plant_map)
                    else:
                        candidates = self.strategy.zombie_candidates(occupied, self.grave_cells)
                    action, waiting_reason = self.select_ready_action(candidates, card_ready, card_scores, current_time)
                    if action is None:
                        with self.state.lock:
                            self.state.target = None
                            self.state.operation_state = 'WAITING FOR CARD'
                            self.state.thought = 'Collecting resources and waiting for a ready card' if side == 'plants' else 'Waiting for a ready zombie card'
                            self.state.reason = waiting_reason or 'No suitable action'
                        stuck_for = current_time - self.last_successful_placement
                        recovery_after = float(CFG['bot']['stuck_recovery_seconds'])
                        if side == 'plants' and live_input and game_focused and (stuck_for >= recovery_after) and (current_time - self.last_recovery >= recovery_after):
                            self.recovery_space_burst(current_time, game_focused)
                    else:
                        cell_local = self.vision.cell_center_local(action.row, action.col)
                        cost = self.card_cost(action.side, action.card_index)
                        with self.state.lock:
                            self.state.target = (action.row, action.col)
                            mode = 'CLICK' if live_input else 'TEST'
                            self.state.operation_state = 'ATTACK/DEFENSE' if max(threat_scores) >= float(CFG['bot']['threat']['weak']) else 'DEVELOPMENT'
                            self.state.thought = f'{mode}: {action.card_name} → lane {action.row + 1}, cell {action.col + 1}'
                            self.state.reason = action.reason
                        if current_time - self.last_placement >= float(CFG['bot']['placement_interval_seconds']):
                            if live_input and game_focused:
                                was_occupied = bool(occupied[action.row, action.col])
                                self.mouse.place(action, cell_local)
                                self.pending = PendingPlacement(action=action, started_at=time.monotonic(), was_occupied=was_occupied, cost=cost)
                                with self.state.lock:
                                    self.state.pending_status = f'Verifying placement: {action.card_name}'
                            elif not live_input:
                                test_screen = self.coordinates.local_to_screen(cell_local)
                                with self.state.lock:
                                    self.state.last_click_screen = test_screen
                                    self.state.last_click_time = current_time
                                    self.state.last_input = f'TEST target: X={test_screen[0]}, Y={test_screen[1]}'
                                    self.state.add_event(self.state.thought)
                            self.last_placement = current_time
                    self.next_think = current_time + float(CFG['bot']['think_interval_seconds'])
                frame_count += 1
                elapsed = current_time - fps_started
                if elapsed >= 1.0:
                    with self.state.lock:
                        self.state.analysis_fps = frame_count / elapsed
                    frame_count = 0
                    fps_started = current_time
            except Exception as error:
                LOG.exception('Worker-loop error: %s', error)
                with self.state.lock:
                    self.state.running = False
                    self.state.operation_state = 'ERROR'
                    self.state.add_event('ERROR: ' + str(error))
                time.sleep(0.8)
            delay = capture_interval - (time.monotonic() - loop_started)
            if delay > 0:
                time.sleep(delay)

class NativeHud:
    HOTKEYS: dict[int, tuple[int, int, str]] = {1: (MOD_CONTROL | MOD_SHIFT | MOD_NOREPEAT, VK_F6, 'Ctrl+Shift+F6'), 2: (MOD_CONTROL | MOD_SHIFT | MOD_NOREPEAT, VK_F7, 'Ctrl+Shift+F7'), 3: (MOD_CONTROL | MOD_SHIFT | MOD_NOREPEAT, VK_F8, 'Ctrl+Shift+F8'), 4: (MOD_CONTROL | MOD_SHIFT | MOD_NOREPEAT, VK_F9, 'Ctrl+Shift+F9'), 5: (MOD_CONTROL | MOD_SHIFT | MOD_NOREPEAT, VK_F10, 'Ctrl+Shift+F10'), 6: (MOD_CONTROL | MOD_SHIFT | MOD_NOREPEAT, VK_F11, 'Ctrl+Shift+F11'), 7: (MOD_CONTROL | MOD_SHIFT | MOD_NOREPEAT, ord('Q'), 'Ctrl+Shift+Q'), 8: (MOD_CONTROL | MOD_SHIFT | MOD_NOREPEAT, ord('S'), 'Ctrl+Shift+S')}

    def __init__(self, state: State, worker: Worker) -> None:
        self.state = state
        self.worker = worker
        self.coordinates = worker.coordinates
        self.class_name = 'PvZVSBotHud_' + str(os.getpid())
        self.instance = kernel32.GetModuleHandleW(None)
        self.hwnd: int | None = None
        self.timer_created = False
        self.registered_hotkeys: list[int] = []
        self.window_proc_callback = WNDPROC(self.window_proc)
        self.font = gdi32.GetStockObject(DEFAULT_GUI_FONT)

    def register_window(self) -> None:
        window_class = WNDCLASSW()
        window_class.style = 0
        window_class.lpfnWndProc = self.window_proc_callback
        window_class.cbClsExtra = 0
        window_class.cbWndExtra = 0
        window_class.hInstance = self.instance
        window_class.hIcon = None
        window_class.hCursor = None
        window_class.hbrBackground = None
        window_class.lpszMenuName = None
        window_class.lpszClassName = self.class_name
        atom = user32.RegisterClassW(ctypes.byref(window_class))
        if not atom:
            error_code = ctypes.get_last_error()
            raise OSError(error_code, 'RegisterClassW failed')
        extended_style = WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_TOPMOST | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE
        self.hwnd = user32.CreateWindowExW(extended_style, self.class_name, APP_NAME, WS_POPUP, self.coordinates.left, self.coordinates.top, self.coordinates.width, self.coordinates.height, None, None, self.instance, None)
        if not self.hwnd:
            error_code = ctypes.get_last_error()
            raise OSError(error_code, 'CreateWindowExW failed')
        if not user32.SetLayeredWindowAttributes(self.hwnd, TRANSPARENT_KEY, 0, LWA_COLORKEY):
            error_code = ctypes.get_last_error()
            raise OSError(error_code, 'Could not configure HUD transparency')
        user32.SetWindowDisplayAffinity(self.hwnd, WDA_EXCLUDEFROMCAPTURE)
        user32.ShowWindow(self.hwnd, SW_SHOWNOACTIVATE)
        user32.SetWindowPos(self.hwnd, HWND_TOPMOST, self.coordinates.left, self.coordinates.top, self.coordinates.width, self.coordinates.height, SWP_NOACTIVATE | SWP_SHOWWINDOW)
        timer_result = user32.SetTimer(self.hwnd, HUD_TIMER_ID, HUD_TIMER_MS, None)
        if not timer_result:
            error_code = ctypes.get_last_error()
            raise OSError(error_code, 'SetTimer failed')
        self.timer_created = True
        self.register_hotkeys()

    def register_hotkeys(self) -> None:
        failures: list[str] = []
        for hotkey_id, (modifiers, key_code, name) in self.HOTKEYS.items():
            registered = user32.RegisterHotKey(self.hwnd, hotkey_id, modifiers, key_code)
            if registered:
                self.registered_hotkeys.append(hotkey_id)
            else:
                failures.append(name)
        with self.state.lock:
            if failures:
                self.state.hotkeys = 'Unavailable hotkeys: ' + ', '.join(failures)
                self.state.add_event(self.state.hotkeys)
            else:
                self.state.hotkeys = 'Hotkeys active'
                self.state.add_event('Native HUD started')

    def cleanup(self) -> None:
        if self.hwnd:
            if self.timer_created:
                user32.KillTimer(self.hwnd, HUD_TIMER_ID)
                self.timer_created = False
            for hotkey_id in self.registered_hotkeys:
                user32.UnregisterHotKey(self.hwnd, hotkey_id)
            self.registered_hotkeys.clear()
        if self.instance:
            user32.UnregisterClassW(self.class_name, self.instance)

    def handle_hotkey(self, hotkey_id: int) -> None:
        with self.state.lock:
            if hotkey_id == 1:
                self.state.save_baseline_requested = True
                self.state.add_event('Capturing empty-board baseline')
            elif hotkey_id == 2:
                self.state.collect_sun = not self.state.collect_sun
                self.state.add_event('Resource auto-collection ' + ('enabled' if self.state.collect_sun else 'disabled'))
            elif hotkey_id == 3:
                self.state.running = not self.state.running
                self.state.add_event('Bot ' + ('running' if self.state.running else 'paused'))
            elif hotkey_id == 4:
                self.state.side = 'zombies' if self.state.side == 'plants' else 'plants'
                self.state.target = None
                self.state.add_event('Side: ' + ('plants' if self.state.side == 'plants' else 'zombies'))
            elif hotkey_id == 5:
                self.state.hud_visible = not self.state.hud_visible
            elif hotkey_id == 6:
                self.state.live_input = not self.state.live_input
                self.state.add_event('Mode: ' + ('live smooth input' if self.state.live_input else 'test mode'))
            elif hotkey_id == 7:
                self.state.exit_requested = True
                if self.hwnd:
                    user32.DestroyWindow(self.hwnd)
            elif hotkey_id == 8:
                self.state.save_debug_requested = True
                self.state.add_event('Saving diagnostic screenshot')

    @staticmethod
    def rect(left: int, top: int, right: int, bottom: int) -> wintypes.RECT:
        return wintypes.RECT(left, top, right, bottom)

    @staticmethod
    def fill_rectangle(hdc: int, bounds: wintypes.RECT, color: int) -> None:
        brush = gdi32.CreateSolidBrush(color)
        if not brush:
            return
        try:
            user32.FillRect(hdc, ctypes.byref(bounds), brush)
        finally:
            gdi32.DeleteObject(brush)

    @staticmethod
    def outline_rectangle(hdc: int, bounds: wintypes.RECT, color: int, thickness: int=1) -> None:
        pen = gdi32.CreatePen(PS_SOLID, thickness, color)
        if not pen:
            return
        old_pen = gdi32.SelectObject(hdc, pen)
        null_brush = gdi32.GetStockObject(NULL_BRUSH)
        old_brush = gdi32.SelectObject(hdc, null_brush)
        try:
            gdi32.Rectangle(hdc, bounds.left, bounds.top, bounds.right, bounds.bottom)
        finally:
            gdi32.SelectObject(hdc, old_pen)
            gdi32.SelectObject(hdc, old_brush)
            gdi32.DeleteObject(pen)

    def draw_text(self, hdc: int, text: str, bounds: wintypes.RECT, color: int, flags: int) -> None:
        gdi32.SetBkMode(hdc, TRANSPARENT)
        gdi32.SetTextColor(hdc, color)
        gdi32.SelectObject(hdc, self.font)
        user32.DrawTextW(hdc, text, -1, ctypes.byref(bounds), flags)

    def draw_grid(self, hdc: int, x: int, y: int, width: int, height: int, occupied: list[list[bool]], scores: list[list[float]], target: tuple[int, int] | None) -> None:
        rows = int(CFG['game']['rows'])
        cols = int(CFG['game']['cols'])
        for row in range(rows):
            for col in range(cols):
                left = x + round(col * width / cols)
                right = x + round((col + 1) * width / cols)
                top = y + round(row * height / rows)
                bottom = y + round((row + 1) * height / rows)
                plant_col_max = int(CFG['game'].get('plant_col_max', 5))
                if col <= plant_col_max:
                    fill_color = rgb(120, 35, 35) if occupied[row][col] else rgb(25, 95, 40)
                else:
                    fill_color = rgb(135, 60, 30) if occupied[row][col] else rgb(45, 45, 105)
                self.fill_rectangle(hdc, self.rect(left + 1, top + 1, right - 1, bottom - 1), fill_color)
                self.outline_rectangle(hdc, self.rect(left, top, right, bottom), rgb(105, 105, 105), 1)
                self.draw_text(hdc, f'{scores[row][col]:.0f}', self.rect(left + 3, top + 2, right - 2, bottom - 2), rgb(235, 235, 235), DT_LEFT | DT_TOP | DT_SINGLELINE)
                if target == (row, col):
                    self.outline_rectangle(hdc, self.rect(left + 2, top + 2, right - 2, bottom - 2), rgb(255, 225, 40), 3)
        divider_x = x + round((int(CFG['game'].get('plant_col_max', 5)) + 1) * width / cols)
        divider_pen = gdi32.CreatePen(PS_SOLID, 4, rgb(255, 205, 55))
        if divider_pen:
            old_pen = gdi32.SelectObject(hdc, divider_pen)
            try:
                gdi32.MoveToEx(hdc, divider_x, y, None)
                gdi32.LineTo(hdc, divider_x, y + height)
            finally:
                gdi32.SelectObject(hdc, old_pen)
                gdi32.DeleteObject(divider_pen)

    def draw_click_cross(self, hdc: int, screen_point: tuple[int, int]) -> None:
        point_x, point_y = self.coordinates.screen_to_overlay(screen_point)
        pen = gdi32.CreatePen(PS_SOLID, 4, rgb(255, 45, 45))
        if not pen:
            return
        old_pen = gdi32.SelectObject(hdc, pen)
        try:
            gdi32.MoveToEx(hdc, point_x - 16, point_y, None)
            gdi32.LineTo(hdc, point_x + 16, point_y)
            gdi32.MoveToEx(hdc, point_x, point_y - 16, None)
            gdi32.LineTo(hdc, point_x, point_y + 16)
        finally:
            gdi32.SelectObject(hdc, old_pen)
            gdi32.DeleteObject(pen)

    def paint(self) -> None:
        if not self.hwnd:
            return
        paint = PAINTSTRUCT()
        hdc = user32.BeginPaint(self.hwnd, ctypes.byref(paint))
        if not hdc:
            return
        try:
            self.fill_rectangle(hdc, self.rect(0, 0, self.coordinates.width, self.coordinates.height), TRANSPARENT_KEY)
            with self.state.lock:
                visible = self.state.hud_visible
                running = self.state.running
                side = self.state.side
                live_input = self.state.live_input
                collect_sun = self.state.collect_sun
                game_found = self.state.game_found
                game_focused = self.state.game_focused
                game_pid = self.state.game_pid
                game_process = self.state.game_process
                resolution = self.state.resolution
                baseline = self.state.baseline
                hotkeys = self.state.hotkeys
                thought = self.state.thought
                reason = self.state.reason
                last_input = self.state.last_input
                sun_status = self.state.sun_status
                sun_estimate = self.state.sun_estimate
                space_press_count = self.state.space_press_count
                operation_state = self.state.operation_state
                economy_status = self.state.economy_status
                pending_status = self.state.pending_status
                threat_scores = list(self.state.threat_scores)
                threat_levels = list(self.state.threat_levels)
                card_ready = list(self.state.card_ready)
                card_scores = list(self.state.card_scores)
                occupied = [row[:] for row in self.state.occupied]
                scores = [row[:] for row in self.state.scores]
                target = self.state.target
                recent = list(self.state.recent)
                analysis_fps = self.state.analysis_fps
                last_click = self.state.last_click_screen
                last_click_age = time.monotonic() - self.state.last_click_time
            if not visible:
                return
            hud_config = CFG['display']['hud']
            panel_x = round(int(hud_config['x']) * self.coordinates.scale_x)
            panel_y = round(int(hud_config['y']) * self.coordinates.scale_y)
            panel_width = int(hud_config['width'])
            panel_height = int(hud_config['height'])
            panel_bounds = self.rect(panel_x, panel_y, panel_x + panel_width, panel_y + panel_height)
            self.fill_rectangle(hdc, panel_bounds, rgb(18, 18, 20))
            self.outline_rectangle(hdc, panel_bounds, rgb(245, 190, 45), 3)
            self.draw_text(hdc, f'PVZ VS BOT {VERSION}', self.rect(panel_x + 14, panel_y + 12, panel_x + panel_width - 14, panel_y + 42), rgb(255, 205, 55), DT_LEFT | DT_TOP | DT_SINGLELINE)
            mode_text = 'LIVE INPUT' if live_input else 'TEST MODE'
            mode_color = rgb(235, 65, 65) if live_input else rgb(220, 145, 35)
            self.fill_rectangle(hdc, self.rect(panel_x + 12, panel_y + 46, panel_x + panel_width - 12, panel_y + 75), mode_color)
            self.draw_text(hdc, mode_text, self.rect(panel_x + 20, panel_y + 52, panel_x + panel_width - 20, panel_y + 72), rgb(255, 255, 255), DT_CENTER | DT_TOP | DT_SINGLELINE)
            side_text = 'PLANTS' if side == 'plants' else 'ZOMBIES'
            status_text = 'Bot: ' + ('RUNNING' if running else 'PAUSED') + '    Side: ' + side_text + '\n' + 'Game found: ' + ('YES' if game_found else 'NO') + '    Focused: ' + ('YES' if game_focused else 'NO') + '\nProcess: ' + (game_process if game_process else 'not found') + (f' (PID {game_pid})' if game_pid else '') + '\n' + 'Resource collection: ' + ('ON' if collect_sun else 'OFF') + '    Analysis: ' + f'{analysis_fps:.1f} FPS' + '\nDisplay: ' + resolution + '\nBaseline: ' + baseline + '\nState: ' + operation_state + '\nEconomy: ' + economy_status + '\n' + sun_status + f' | Space: {space_press_count}' + '\nLane threats: ' + ' / '.join((f'{score:.0f}:{level[:3]}' for score, level in zip(threat_scores, threat_levels))) + '\nCards: ' + ' '.join((f"{index + 1}{('+' if ready else '-')}" for index, ready in enumerate(card_ready))) + '    ' + pending_status + '\n' + hotkeys
            self.draw_text(hdc, status_text, self.rect(panel_x + 14, panel_y + 84, panel_x + panel_width - 14, panel_y + 330), rgb(235, 235, 235), DT_LEFT | DT_TOP | DT_WORDBREAK)
            grid_x = panel_x + 14
            grid_y = panel_y + 340
            grid_width = panel_width - 28
            grid_height = 194
            self.draw_grid(hdc, grid_x, grid_y, grid_width, grid_height, occupied, scores, target)
            self.draw_text(hdc, 'BOT DECISION:', self.rect(panel_x + 14, panel_y + 545, panel_x + panel_width - 14, panel_y + 568), rgb(255, 205, 55), DT_LEFT | DT_TOP | DT_SINGLELINE)
            self.draw_text(hdc, thought, self.rect(panel_x + 14, panel_y + 625, panel_x + panel_width - 14, panel_y + 623), rgb(255, 255, 255), DT_LEFT | DT_TOP | DT_WORDBREAK)
            self.draw_text(hdc, reason, self.rect(panel_x + 14, panel_y + 571, panel_x + panel_width - 14, panel_y + 668), rgb(190, 190, 190), DT_LEFT | DT_TOP | DT_WORDBREAK)
            self.draw_text(hdc, 'Last input: ' + last_input, self.rect(panel_x + 14, panel_y + 672, panel_x + panel_width - 14, panel_y + 713), rgb(220, 220, 220), DT_LEFT | DT_TOP | DT_WORDBREAK)
            keys_text = 'Ctrl+Shift+F6 — capture empty-board baseline\nCtrl+Shift+F7 — toggle resource auto-collection\nCtrl+Shift+F8 — start / pause\nCtrl+Shift+F9 — plants / zombies\nCtrl+Shift+F10 — hide / show HUD\nCtrl+Shift+F11 — test / live input\nCtrl+Shift+S — diagnostic screenshot\nCtrl+Shift+Q — exit'
            self.draw_text(hdc, keys_text, self.rect(panel_x + 14, panel_y + 718, panel_x + panel_width - 14, panel_y + 808), rgb(235, 235, 235), DT_LEFT | DT_TOP | DT_WORDBREAK)
            self.draw_text(hdc, '\n'.join(recent[:4]), self.rect(panel_x + 14, panel_y + 812, panel_x + panel_width - 14, panel_y + panel_height - 10), rgb(155, 205, 255), DT_LEFT | DT_TOP | DT_WORDBREAK)
            if last_click is not None and last_click_age < 0.65:
                self.draw_click_cross(hdc, last_click)
        finally:
            user32.EndPaint(self.hwnd, ctypes.byref(paint))

    def window_proc(self, hwnd: int, message: int, wparam: int, lparam: int) -> int:
        if message == WM_PAINT:
            self.paint()
            return 0
        if message == WM_ERASEBKGND:
            return 1
        if message == WM_NCHITTEST:
            return HTTRANSPARENT
        if message == WM_MOUSEACTIVATE:
            return MA_NOACTIVATEANDEAT
        if message == WM_TIMER:
            with self.state.lock:
                should_exit = self.state.exit_requested
            if should_exit:
                user32.DestroyWindow(hwnd)
                return 0
            user32.InvalidateRect(hwnd, None, False)
            user32.SetWindowPos(hwnd, HWND_TOPMOST, self.coordinates.left, self.coordinates.top, self.coordinates.width, self.coordinates.height, SWP_NOACTIVATE | SWP_SHOWWINDOW)
            return 0
        if message == WM_HOTKEY:
            self.handle_hotkey(int(wparam))
            user32.InvalidateRect(hwnd, None, False)
            return 0
        if message == WM_CLOSE:
            user32.DestroyWindow(hwnd)
            return 0
        if message == WM_DESTROY:
            self.cleanup()
            user32.PostQuitMessage(0)
            return 0
        return user32.DefWindowProcW(hwnd, message, wparam, lparam)

    def run(self) -> None:
        self.register_window()
        message = MSG()
        while True:
            result = user32.GetMessageW(ctypes.byref(message), None, 0, 0)
            if result == -1:
                error_code = ctypes.get_last_error()
                raise OSError(error_code, 'GetMessageW failed')
            if result == 0:
                break
            user32.TranslateMessage(ctypes.byref(message))
            user32.DispatchMessageW(ctypes.byref(message))

def validate_runtime() -> list[str]:
    checks: list[str] = []
    checks.append('Windows API user32 loaded')
    checks.append('Windows API gdi32 loaded')
    checks.append('Windows API kernel32 loaded')
    input_size = ctypes.sizeof(INPUT)
    if input_size not in (28, 40):
        raise RuntimeError(f'Invalid Win32 INPUT size: {input_size}')
    checks.append(f'Win32 INPUT size is valid: {input_size}')
    required_config_paths = [('display', 'expected_width'), ('display', 'expected_height'), ('game', 'board_px'), ('game', 'process_name'), ('game', 'plant_col_max'), ('game', 'zombie_col_min'), ('plants', 'cards'), ('zombies', 'cards'), ('bot', 'mouse'), ('bot', 'sun_collection'), ('bot', 'strategy')]
    for parent, child in required_config_paths:
        if parent not in CFG or child not in CFG[parent]:
            raise ValueError(f'Missing config.json field: {parent}.{child}')
    checks.append('config.json validation passed')
    if len(CFG['plants']['cards']) != 6:
        raise ValueError('Exactly 6 plant cards are required.')
    if len(CFG['zombies']['cards']) != 6:
        raise ValueError('Exactly 6 zombie cards are required.')
    checks.append('6 plant cards and 6 zombie cards configured')
    return checks

def run_diagnostics() -> int:
    report: list[str] = []

    def add(text: str) -> None:
        report.append(text)
        print(text)
    add(f'{APP_NAME} {VERSION} — diagnostics')
    add(f'Folder: {BASE_DIR}')
    add('Python: ' + sys.version.replace('\n', ' '))
    for check in validate_runtime():
        add('OK: ' + check)
    with mss.mss() as capture:
        add('Monitors: ' + str(len(capture.monitors) - 1))
        for index, monitor in enumerate(capture.monitors[1:], start=1):
            add(f'Monitor {index}: ' + str(monitor))
    hwnd, game_pid, process_name = find_game_window()
    add('Game window: ' + (window_text(hwnd) if hwnd else 'not found'))
    add('Game process: ' + (f'{process_name} (PID {game_pid})' if game_pid else 'not found'))
    add('Foreground-window PID: ' + str(foreground_process_id()))
    output = BASE_DIR / 'DIAGNOSTICS.txt'
    output.write_text('\n'.join(report), encoding='utf-8')
    add('Report: ' + str(output))
    input('\nPress Enter to exit...')
    return 0

def main() -> int:
    if '--diagnostics' in sys.argv:
        return run_diagnostics()
    checks = validate_runtime()
    try:
        winmm.timeBeginPeriod(1)
    except Exception:
        pass
    state = State(running=bool(CFG['bot'].get('start_running', True)), side=str(CFG['bot'].get('start_side', 'plants')), live_input=bool(CFG['bot'].get('start_live_input', False)), collect_sun=bool(CFG['bot'].get('collect_sun', True)))
    with state.lock:
        for check in checks:
            state.add_event('OK: ' + check)
    worker = Worker(state)
    space_collector = SpaceAutoCollector(state, worker.mouse)
    worker.start()
    space_collector.start()
    hud = NativeHud(state, worker)
    try:
        hud.run()
    finally:
        with state.lock:
            state.exit_requested = True
        worker.join(timeout=3.0)
        space_collector.join(timeout=2.0)
        try:
            winmm.timeEndPeriod(1)
        except Exception:
            pass
    return 0
if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except Exception as fatal_error:
        details = ''.join(traceback.format_exception(type(fatal_error), fatal_error, fatal_error.__traceback__))
        try:
            LOG.critical('Fatal startup error:\n%s', details)
        except Exception:
            pass
        show_error('The bot could not start.\n\n' + str(fatal_error) + '\n\nDetails were saved to PvZVSBot.log.\nRun PvZVSBot_Debug.exe.', APP_NAME + ' — error')
        raise
