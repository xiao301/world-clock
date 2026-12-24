# -*- coding: utf-8 -*-
"""
多时区世界时钟
北京 / 巴基斯坦(伊斯兰堡) / 以色列(耶路撒冷) / 迪拜 / 巴西(圣保罗)
"""

import sys
from datetime import datetime, timezone, timedelta

try:
    from zoneinfo import ZoneInfo
except Exception:  # pragma: no cover
    ZoneInfo = None

import tkinter as tk
from tkinter import font as tkfont

# ---------------------------------------------------------------- 配色
BG = "#0e1117"
CARD = "#171c26"
CARD_HOVER = "#1e2431"
TEXT = "#eef2f8"
SUBTEXT = "#8b97a9"
ACCENT_ON = "#8fd3ff"

CITIES = [
    # 中文名, 英文名, IANA 时区, 强调色, 备用 UTC 偏移
    ("北京", "Beijing", "Asia/Shanghai", "#ff6b6b", 8),
    ("巴基斯坦 · 伊斯兰堡", "Islamabad", "Asia/Karachi", "#4ecdc4", 5),
    ("以色列 · 耶路撒冷", "Jerusalem", "Asia/Jerusalem", "#63b3ff", 2),
    ("迪拜", "Dubai", "Asia/Dubai", "#ffc93c", 4),
    ("巴西 · 圣保罗", "Sao Paulo", "America/Sao_Paulo", "#b28dff", -3),
]

WEEKDAYS = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]


def enable_dpi_awareness():
    if sys.platform != "win32":
        return
    try:
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass


def get_zone(name, fallback_offset):
    """优先 zoneinfo（自动处理夏令时），失败则退回固定偏移。"""
    if ZoneInfo is not None:
        try:
            return ZoneInfo(name)
        except Exception:
            pass
    return timezone(timedelta(hours=fallback_offset))


def fmt_delta(diff_hours):
    if abs(diff_hours) < 0.01:
        return "基准"
    sign = "+" if diff_hours > 0 else "-"
    total_min = int(round(abs(diff_hours) * 60))
    h, m = total_min // 60, total_min % 60
    return "%s%dh%02d" % (sign, h, m) if m else "%s%dh" % (sign, h)


class ClockApp:
    def __init__(self, root):
        self.root = root
        self.use_24h = True
        self.topmost = False
        self._last_key = None

        self.f_title = tkfont.Font(family="Microsoft YaHei UI", size=14, weight="bold")
        self.f_city = tkfont.Font(family="Microsoft YaHei UI", size=12, weight="bold")
        self.f_sub = tkfont.Font(family="Microsoft YaHei UI", size=9)
        self.f_hint = tkfont.Font(family="Microsoft YaHei UI", size=9)
        self.f_time = tkfont.Font(family="Consolas", size=28, weight="bold")
        self.f_time_12 = tkfont.Font(family="Consolas", size=25, weight="bold")

        root.title("多时区世界时钟")
        root.configure(bg=BG)
        root.geometry("500x660")
        root.minsize(480, 600)

        # ---------------- 顶部
        header = tk.Frame(root, bg=BG, height=54)
        header.pack(fill="x", padx=18, pady=(14, 4))
        header.pack_propagate(False)
        tk.Label(header, text="世界时钟", font=self.f_title, fg=TEXT, bg=BG).pack(side="left")
        self.lbl_local = tk.Label(header, text="", font=self.f_hint, fg=SUBTEXT, bg=BG)
        self.lbl_local.pack(side="right", pady=(4, 0))

        # ---------------- 城市卡片
        self.rows = []
        for cn, en, zone, accent, off in CITIES:
            self.rows.append(self._build_card(root, cn, en, zone, accent, off))

        # ---------------- 底部
        footer = tk.Frame(root, bg=BG, height=42)
        footer.pack(fill="x", padx=18, pady=(2, 14), side="bottom")
        footer.pack_propagate(False)
        self.btn_24 = self._build_button(footer, "24 小时制", self.toggle_format)
        self.btn_24.pack(side="left")
        self.btn_top = self._build_button(footer, "窗口置顶", self.toggle_topmost)
        self.btn_top.pack(side="left", padx=(8, 0))
        tk.Label(footer, text="自动跟随夏令时", font=self.f_hint,
                 fg=SUBTEXT, bg=BG).pack(side="right", pady=(6, 0))

        self.tick()

    # ------------------------------------------------------------ 组件
    def _build_card(self, parent, cn, en, zone, accent, off):
        card = tk.Frame(parent, bg=CARD, height=94)
        card.pack(fill="x", padx=18, pady=5)
        card.pack_propagate(False)

        bar = tk.Frame(card, bg=accent, width=4)
        bar.pack(side="left", fill="y")

        left = tk.Frame(card, bg=CARD)
        left.place(x=20, rely=0.5, anchor="w")
        name_lbl = tk.Label(left, text=cn, font=self.f_city, fg=TEXT, bg=CARD, anchor="w")
        name_lbl.pack(anchor="w")
        sub_lbl = tk.Label(left, text="", font=self.f_sub, fg=SUBTEXT, bg=CARD, anchor="w")
        sub_lbl.pack(anchor="w", pady=(5, 0))

        time_lbl = tk.Label(card, text="--:--:--", font=self.f_time, fg=TEXT, bg=CARD)
        time_lbl.place(relx=1.0, x=-18, rely=0.5, anchor="e")

        targets = [card, left, name_lbl, sub_lbl, time_lbl]
        for w in targets:
            w.bind("<Enter>", lambda e: self._paint(targets, CARD_HOVER))
            w.bind("<Leave>", lambda e: self._paint(targets, CARD))

        return {
            "time": time_lbl, "sub": sub_lbl, "en": en,
            "tz": get_zone(zone, off), "zone_name": zone,
        }

    @staticmethod
    def _paint(widgets, color):
        for w in widgets:
            try:
                w.configure(bg=color)
            except Exception:
                pass

    def _build_button(self, parent, text, command):
        btn = tk.Label(parent, text=text, font=self.f_hint, fg=SUBTEXT, bg=CARD,
                       padx=13, pady=7, cursor="hand2")
        btn.bind("<Button-1>", lambda e: command())
        btn.bind("<Enter>", lambda e: btn.configure(fg=TEXT, bg=CARD_HOVER))
        btn.bind("<Leave>", lambda e: btn.configure(
            fg=ACCENT_ON if self._btn_on(btn) else SUBTEXT, bg=CARD))
        btn._on = False
        return btn

    def _btn_on(self, btn):
        return getattr(btn, "_on", False)

    # ------------------------------------------------------------ 交互
    def toggle_format(self):
        self.use_24h = not self.use_24h
        self.btn_24._on = not self.use_24h
        self.btn_24.configure(text="24 小时制" if self.use_24h else "12 小时制",
                              fg=SUBTEXT if self.use_24h else ACCENT_ON)
        self._last_key = None
        for row in self.rows:
            row["time"].configure(font=self.f_time if self.use_24h else self.f_time_12)
        self.tick()

    def toggle_topmost(self):
        self.topmost = not self.topmost
        self.root.attributes("-topmost", self.topmost)
        self.btn_top._on = self.topmost
        self.btn_top.configure(text="取消置顶" if self.topmost else "窗口置顶",
                               fg=ACCENT_ON if self.topmost else SUBTEXT)

    # ------------------------------------------------------------ 刷新
    def tick(self):
        now = datetime.now(timezone.utc)
        beijing = now.astimezone(get_zone("Asia/Shanghai", 8))
        key = now.replace(microsecond=0)

        if key != self._last_key:
            self._last_key = key
            off_bj = beijing.utcoffset() or timedelta(0)
            for row in self.rows:
                self._render(row, now, off_bj)
            self.lbl_local.configure(text="本地时间 " + beijing.strftime("%Y-%m-%d %H:%M:%S"))

        self.root.after(200, self.tick)

    def _render(self, row, now_utc, off_bj):
        local = now_utc.astimezone(row["tz"])
        text = local.strftime("%H:%M:%S") if self.use_24h else local.strftime("%I:%M:%S %p")
        row["time"].configure(text=text)

        diff = ((local.utcoffset() or timedelta(0)) - off_bj).total_seconds() / 3600.0
        row["sub"].configure(text="%s · %d/%d %s · %s" % (
            row["en"], local.month, local.day,
            WEEKDAYS[local.weekday()], fmt_delta(diff)))


def run_diag():
    """--diag 自检：确认时区数据库是否被正确加载，结果写入临时文件。"""
    import os
    import tempfile
    lines = []
    for cn, en, zone, accent, off in CITIES:
        tz = get_zone(zone, off)
        now = datetime.now(timezone.utc).astimezone(tz)
        lines.append("%s | %s | %s | %s | %s" % (
            cn, zone, getattr(tz, "key", "FALLBACK-FIXED"),
            now.strftime("%Y-%m-%d %H:%M:%S"), now.utcoffset()))
    out = os.path.join(tempfile.gettempdir(), "world_clock_diag.txt")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("\n".join(lines))


def main():
    if "--diag" in sys.argv:
        run_diag()
        return
    enable_dpi_awareness()
    root = tk.Tk()
    ClockApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
