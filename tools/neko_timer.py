"""25分の作業と5分の休みを繰り返す、猫の小窓。"""

import math
import time
import tkinter as tk


WORK, REST = 25 * 60, 5 * 60
FULL, MINI = (260, 240), (222, 46)
INK, PAPER, FUR, WHITE = "#233653", "#fffdf5", "#f5a451", "#fff6e5"


class Timer:
    def __init__(self):
        self.reset()

    def reset(self):
        self.started = None
        self.saved = 0

    def elapsed(self, now):
        return self.saved if self.started is None else now - self.started

    def toggle(self, now):
        if self.started is None:
            self.started = now - self.saved
        else:
            self.saved = self.elapsed(now)
            self.started = None

    def phase(self, now):
        # 描画が遅れても、経過時間から現在の区間と区間内の秒数を求める。
        t = self.elapsed(now) % (WORK + REST)
        return (True, t - WORK, REST) if t >= WORK else (False, t, WORK)


def stretch(seconds):
    """休みの始めと、その後20秒ごとに、伸びて少し待ってから戻る。"""
    t = seconds % 20
    p = min(1, t / 1.8, max(0, (5.5 - t) / 2))
    return (1 - math.cos(math.pi * p)) / 2


def draw_cat(canvas, left, top, scale, p):
    """後ろ足を床につけたまま、腰を上げて前足と頭を前へ。"""
    def xy(*points):
        return [(left if i % 2 == 0 else top) + v * scale for i, v in enumerate(points)]

    def line(*points, color=INK, width=2):
        canvas.create_line(*xy(*points), fill=color, width=max(0.8, width * scale),
                           smooth=True, capstyle="round", joinstyle="round")

    def shape(color, *points, border=INK):
        canvas.create_polygon(*xy(*points), fill=color, outline=border, smooth=True,
                              width=max(0.8, 2 * scale), joinstyle="round")

    def oval(color, x, y, w, h):
        canvas.create_oval(*xy(x-w, y-h, x+w, y+h), fill=color, outline="")

    oval("#d8e2e6", 89 - 11*p, 74, 74 + 16*p, 5)
    # しっぽと背中
    hip = 31 - 19*p
    tail = (127, hip+26, 158, hip+29, 169, 35-17*p, 155, 31-20*p)
    line(*tail, width=16)
    line(*tail, color=FUR, width=12)
    line(155, 31-20*p, 160, 33-20*p, color=WHITE, width=12)
    x, y = 56 - 17*p, 40 + 9*p
    far_paw = 35 - 51*p
    shape(WHITE, x, 56, x+28, 64, x+14, 73, far_paw, 73,
          far_paw, 62-5*p, far_paw+11, 62-5*p)
    shape(FUR, x, y, 78, 23+25*p, 99, hip-2, 128, hip, 143, hip+11,
          139, 63, 137, 74, 110, 74, 87, 69-18*p, x+8, 74)
    line(103, hip+3, 105, hip+11, color="#cd7237", width=4)
    line(115, hip+3, 117, hip+10, color="#cd7237", width=4)
    # 後ろ足と手前の前足
    shape(WHITE, 122, 60, 138, 62, 139, 75, 108, 75, 108, 65, 118, 64)
    line(116, 71, 116, 74, width=1.4)
    paw = 57 - 65*p
    shape(WHITE, x+5, y+6, 94, 39+2*p, 98, 58-9*p, 85-9*p, 75,
          paw+2, 75, paw, 64, paw+12, 62, x+13, 59)
    line(paw+8, 71, paw+8, 74, width=1.4)
    line(paw+14, 71, paw+14, 74, width=1.4)
    # 耳、茶白の模様、顔
    face = (x-27, y-4, x-27, y-30, x-23, y-30, x-10, y-19,
            x, y-20, x+10, y-19, x+23, y-30, x+27, y-30, x+27, y-4,
            x+33, y+19, x, y+23, x-33, y+19)
    shape(WHITE, *face)
    for side in (-1, 1):
        def sx(d):
            return x + side*d
        shape(FUR, sx(26), y-6, sx(26), y-29, sx(23), y-29, sx(10), y-18,
              sx(3), y-18, sx(11), y-4, sx(26), y, border="")
        line(sx(20), y-13, sx(20), y-20, sx(15), y-15, width=1.6)
        if p > 0.35:
            line(sx(8), y+4, sx(12), y+9, sx(16), y+4)
        else:
            oval(INK, sx(12), y+4, 2.3, 3)
        oval("#ffb597", sx(18), y+10, 4, 2)
        line(x, y+10, sx(3), y+15, sx(7), y+12, width=1.7)
        line(sx(24), y+7, sx(34), y+5, width=1.5)
        line(sx(23), y+11, sx(33), y+14, width=1.5)
    oval(INK, x, y+9, 2.4, 1.7)
    if p > 0.15:
        for cx, cy, r in [(-4, 26, 7*p), (77, 8, 5*p), (5, 12, 3*p)]:
            line(cx-r, cy, cx+r, cy, color="#efa331", width=2.5)
            line(cx, cy-r, cx, cy+r, color="#efa331", width=2.5)


class Window:
    def __init__(self, root):
        self.root = root
        self.timer = Timer()
        self.mini = False
        self.pinned = True
        self.job = self.drag = self.pressed = None
        root.withdraw()
        root.title("ねこのタイマー")
        root.overrideredirect(True)
        root.attributes("-topmost", True)
        self.aqua = root.tk.call("tk", "windowingsystem") == "aqua"
        background = PAPER
        if self.aqua:
            root.attributes("-transparent", True)
            background = "systemTransparent"
        root.configure(bg=background)
        self.canvas = tk.Canvas(root, bg=background, width=1, height=1,
                                highlightthickness=0, borderwidth=0)
        self.canvas.pack(fill="both", expand=True)
        self.position(root.winfo_screenwidth() - FULL[0] - 36, 60)
        self.canvas.bind("<ButtonPress-1>", self.press)
        self.canvas.bind("<B1-Motion>", self.move)
        self.canvas.bind("<ButtonRelease-1>", self.release)
        self.canvas.bind("<Motion>", self.hover)
        root.bind("<space>", lambda e: self.toggle())
        root.bind("<Escape>", lambda e: self.fold())
        if self.aqua:
            root.createcommand("tk::mac::Quit", root.destroy)
        root.deiconify()
        self.redraw()

    def position(self, x, y):
        w, h = MINI if self.mini else FULL
        x = max(0, min(x, self.root.winfo_screenwidth() - w))
        y = max(28 if self.aqua else 0, min(y, self.root.winfo_screenheight() - h))
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def fold(self):
        right = self.root.winfo_x() + self.root.winfo_width()
        self.mini = not self.mini
        self.position(right - (MINI if self.mini else FULL)[0], self.root.winfo_y())
        self.redraw()

    def pin(self):
        self.pinned = not self.pinned
        self.root.attributes("-topmost", self.pinned)
        self.redraw()

    def toggle(self):
        self.timer.toggle(time.monotonic())
        self.redraw()

    def reset(self):
        self.timer.reset()
        self.redraw()

    def hit(self, event):
        for (x1, y1, x2, y2), action in self.buttons:
            if x1 <= event.x < x2 and y1 <= event.y < y2:
                return action

    def hover(self, event):
        self.canvas.configure(cursor="hand2" if self.hit(event) else "arrow")

    def press(self, event):
        self.pressed = self.hit(event)
        if not self.pressed:
            self.drag = event.x_root - self.root.winfo_x(), event.y_root - self.root.winfo_y()

    def move(self, event):
        if self.drag:
            self.position(event.x_root - self.drag[0], event.y_root - self.drag[1])

    def release(self, event):
        action = self.pressed
        self.drag = self.pressed = None
        if action and action == self.hit(event):
            action()

    def box(self, x, y, w, h, r, fill, border=""):
        self.canvas.create_polygon(
            x+r,y, x+w-r,y, x+w,y, x+w,y+r, x+w,y+h-r, x+w,y+h,
            x+w-r,y+h, x+r,y+h, x,y+h, x,y+h-r, x,y+r, x,y,
            smooth=True, fill=fill, outline=border, width=1.5)

    def text(self, x, y, value, size, color=INK, numbers=False):
        family = "Helvetica Neue" if numbers else "Hiragino Maru Gothic ProN"
        self.canvas.create_text(x, y, text=value, font=(family, -size, "bold"), fill=color)

    def stroke(self, *coords, color=INK, width=2):
        self.canvas.create_line(*coords, fill=color, width=width, capstyle="round", joinstyle="round")

    def play_icon(self, x, y, color):
        if self.timer.started is None:
            self.canvas.create_polygon(x-4,y-6, x+6,y, x-4,y+6, fill=color)
        else:
            for dx in (-3, 3):
                self.stroke(x+dx, y-5, x+dx, y+5, color=color, width=3)

    def redraw(self):
        if self.job is not None:
            self.root.after_cancel(self.job)
            self.job = None
        rest, elapsed, duration = self.timer.phase(time.monotonic())
        remaining = math.ceil(duration - elapsed)
        digits = f"{remaining // 60:02}:{remaining % 60:02}"
        label = "休み" if rest else "作業"
        accent, tint = ("#236c60", "#d6eee2") if rest else ("#385e8b", "#daeafa")
        p = stretch(elapsed) if rest else 0
        w, h = MINI if self.mini else FULL
        self.canvas.delete("all")
        self.box(1, 1, w-2, h-2, 18, "#f5fff7" if rest else PAPER, "#8197ad")
        self.buttons = []
        if self.mini:
            draw_cat(self.canvas, 10, 11, 0.26, p)
            self.text(71, 23, label, 12, accent)
            self.text(115, 23, digits, 19, numbers=True)
            self.play_icon(153, 23, accent)
            self.buttons.append(((141, 5, 166, 41), self.toggle))
        else:
            self.box(16, 12, 59, 26, 13, tint)
            self.text(45, 25, label, 14, accent)
            self.box(127, 18, 14, 14, 4, accent if self.pinned else PAPER, accent)
            if self.pinned:
                self.stroke(130, 25, 133, 28, 138, 22, color="white")
            self.text(161, 25, "手前", 13, accent)
            self.buttons.append(((120, 6, 183, 44), self.pin))
            draw_cat(self.canvas, 40, 40, 1, p)
            self.text(130, 142, digits, 50, numbers=True)
            self.stroke(22, 175, 238, 175, color="#e3e8e8", width=6)
            self.stroke(22, 175, 22+216*(1-elapsed/duration), 175,
                        color="#61b09b" if rest else "#f5b641", width=6)
            self.box(18, 190, 136, 35, 12, accent)
            self.play_icon(49, 207, "white")
            title = "一時停止" if self.timer.started is not None else ("再開" if self.timer.saved else "はじめる")
            self.text(98, 207, title, 15, "white")
            self.box(162, 190, 80, 35, 12, tint)
            self.text(202, 207, "リセット", 13, accent)
            self.buttons.extend([((18, 190, 154, 225), self.toggle),
                                 ((162, 190, 242, 225), self.reset)])
        x, y = (178, 23) if self.mini else (199, 25)
        direction = 1 if self.mini else -1
        self.stroke(x-6, y-3*direction, x, y+3*direction, x+6, y-3*direction)
        close = 203 if self.mini else 236
        self.stroke(close-5, y-5, close+5, y+5)
        self.stroke(close-5, y+5, close+5, y-5)
        radius = 12 if self.mini else 15
        self.buttons.extend([((x-radius, 5, x+radius, 42), self.fold),
                             ((close-radius, 5, close+radius, 42), self.root.destroy)])
        if self.timer.started is not None:
            delay = math.ceil(1000 * (1 - elapsed % 1))
            if rest and elapsed % 20 < 5.5:
                delay = min(delay, 40)
            self.job = self.root.after(delay, self.redraw)


if __name__ == "__main__":
    window = Window(tk.Tk())
    window.root.mainloop()
