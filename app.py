import math
import random
import sys
import time
import tkinter as tk
import winsound
import wave
from pathlib import Path

from PIL import Image, ImageEnhance, ImageTk


SOURCE_DIR = Path(__file__).resolve().parent
ASSET_DIR = Path(getattr(sys, "_MEIPASS", SOURCE_DIR))
USER_DIR = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else SOURCE_DIR
AUDIO_DIR = USER_DIR / "audio"
POSE_IMAGES = {
    "idle": ASSET_DIR / "assets" / "pose_idle.png",
    "sing": ASSET_DIR / "assets" / "pose_sing.png",
    "shrug": ASSET_DIR / "assets" / "pose_shrug.png",
}
ACTIONS = (
    ("sing", "区区三万天", "01_区区三万天.wav"),
    ("shrug", "试试又能怎", "02_试试又能怎.wav"),
    ("sing", "如何呢，又能怎？", "03_如何呢又能怎_1.wav"),
    ("sing", "如何呢，又能怎？", "04_如何呢又能怎_2.wav"),
    ("shrug", "如何呢，又能怎？", "05_如何呢又能怎_3.wav"),
    ("sing", "如何呢，又能怎？", "06_如何呢又能怎_4.wav"),
)
WINDOW_W, WINDOW_H = 320, 410
TRANSPARENT = "#010203"


def hotspot_action_index(x, y, head_index=0):
    """Map an invisible body hotspot to one of the six audio actions."""
    if y < 165:
        return head_index
    if y < 285:
        return 2 if x < WINDOW_W / 2 else 3
    return 4 if x < WINDOW_W / 2 else 5


def audio_duration_ms(path):
    if not path.exists():
        return 2200
    try:
        with wave.open(str(path), "rb") as audio:
            return max(600, round(audio.getnframes() / audio.getframerate() * 1000))
    except (wave.Error, OSError):
        return 2200


class DesktopPet:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("依纯桌宠")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-transparentcolor", TRANSPARENT)
        self.root.configure(bg=TRANSPARENT)

        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        self.x, self.y = sw - WINDOW_W - 36, sh - WINDOW_H - 64
        self.vx = self.vy = 0.0
        self.mode = "跟随鼠标"
        self.dragging = False
        self.dragged = False
        self.drag_dx = self.drag_dy = 0
        self.press_origin = (0, 0)
        self.last_pointer = (0, 0)
        self.last_move = time.time()
        self.next_chat = time.time() + random.randint(12, 20)
        self.phase = 0.0
        self.facing = 1

        # Interaction state: one action owns pose, lyric, audio and timer.
        self.action_index = 0
        self.head_index = 0
        self.current_action_index = 0
        self.action_pose = "idle"
        self.action_until = 0.0
        self.action_token = 0
        self.last_click_at = 0.0
        self.bubble_job = None

        self.canvas = tk.Canvas(
            self.root, width=WINDOW_W, height=WINDOW_H,
            bg=TRANSPARENT, highlightthickness=0, bd=0
        )
        self.canvas.pack()

        self.frames = {}
        self._load_frames()
        self.pet_item = self.canvas.create_image(
            WINDOW_W // 2, WINDOW_H - 5, anchor="s",
            image=self.frames[("idle", 1, 0)]
        )

        # A compact lyric card stays readable on both light and dark desktops.
        self.bubble_shadow = self.canvas.create_rectangle(
            54, 5, WINDOW_W - 50, 47, fill="#3d1f2c",
            outline="", state="hidden"
        )
        self.bubble_bg = self.canvas.create_rectangle(
            50, 1, WINDOW_W - 54, 43, fill="#fff6f9",
            outline="#c56b8a", width=2, state="hidden"
        )
        self.bubble = self.canvas.create_text(
            WINDOW_W // 2 - 2, 22, text="", fill="#68283f",
            font=("Microsoft YaHei UI", 11, "bold"), justify="center",
            state="hidden"
        )
        self.progress_bg = self.canvas.create_rectangle(
            62, 39, WINDOW_W - 66, 42, fill="#ead4dc",
            outline="", state="hidden"
        )
        self.progress = self.canvas.create_rectangle(
            62, 39, 62, 42, fill="#a83f67",
            outline="", state="hidden"
        )

        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.canvas.bind("<Button-3>", self.show_menu)
        self.root.bind("<Escape>", lambda _e: self.close())

        self.menu = tk.Menu(self.root, tearoff=False, font=("Microsoft YaHei UI", 10))
        for mode in ("跟随鼠标", "自由散步", "原地陪伴"):
            self.menu.add_command(label=mode, command=lambda m=mode: self.set_mode(m))
        self.menu.add_separator()
        self.menu.add_command(label="播放下一句", command=self.react)
        self.menu.add_command(label="从“区区三万天”重新开始", command=self.reset_playlist)
        self.menu.add_command(label="回到右下角", command=self.go_home)
        self.menu.add_separator()
        self.menu.add_command(label="退出桌宠", command=self.close)

        has_audio = any((AUDIO_DIR / action[2]).exists() for action in ACTIONS)
        welcome = "点不同身体部位，会有不同互动 ♪" if has_audio else "点不同身体部位，会有不同字幕互动 ♪"
        self.show_message(welcome, 3200)
        self.tick()

    def _load_frames(self):
        for pose, path in POSE_IMAGES.items():
            raw = Image.open(path).convert("RGBA")
            raw = raw.crop(raw.getbbox())
            raw.thumbnail((290, 350), Image.Resampling.LANCZOS)
            for facing in (-1, 1):
                source = raw if facing == 1 else raw.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                for frame_no, scale_y in enumerate((1.0, 0.988, 1.01, 0.994)):
                    height = max(1, int(source.height * scale_y))
                    frame = source.resize((source.width, height), Image.Resampling.LANCZOS)
                    if frame_no == 2:
                        frame = ImageEnhance.Brightness(frame).enhance(1.02)
                    self.frames[(pose, facing, frame_no)] = ImageTk.PhotoImage(frame)

    def show_message(self, text, duration=2200, with_progress=False):
        if self.bubble_job is not None:
            self.root.after_cancel(self.bubble_job)
            self.bubble_job = None
        for item in (self.bubble_shadow, self.bubble_bg, self.bubble):
            self.canvas.itemconfigure(item, state="normal")
        self.canvas.itemconfigure(self.bubble, text=text)
        progress_state = "normal" if with_progress else "hidden"
        self.canvas.itemconfigure(self.progress_bg, state=progress_state)
        self.canvas.itemconfigure(self.progress, state=progress_state)
        if not with_progress:
            self.bubble_job = self.root.after(duration, self.hide_message)

    def hide_message(self):
        self.bubble_job = None
        for item in (
            self.bubble_shadow, self.bubble_bg, self.bubble,
            self.progress_bg, self.progress
        ):
            self.canvas.itemconfigure(item, state="hidden")

    def emit_particles(self):
        for _ in range(9):
            symbol = random.choice(("♥", "♪", "✦"))
            item = self.canvas.create_text(
                random.randint(65, 250), random.randint(105, 230),
                text=symbol, fill=random.choice(("#ff6699", "#cb79ff", "#ffd166")),
                font=("Segoe UI Symbol", random.randint(12, 21), "bold")
            )
            self.float_particle(item, 0)

    def float_particle(self, item, step):
        if step > 25:
            self.canvas.delete(item)
            return
        self.canvas.move(item, math.sin(step / 3) * 1.4, -3)
        self.root.after(34, self.float_particle, item, step + 1)

    def react(self):
        self.play_action(self.action_index)
        self.action_index = (self.action_index + 1) % len(ACTIONS)

    def react_at(self, x, y):
        # Invisible body hotspots: face, hands, and lower dress/feet.
        action_index = hotspot_action_index(x, y, self.head_index)
        if y < 165:
            self.head_index = 1 - self.head_index
        self.play_action(action_index)

    def play_action(self, action_index):
        now = time.time()
        if now - self.last_click_at < 0.35:
            return
        self.last_click_at = now

        pose, lyric, filename = ACTIONS[action_index]
        self.current_action_index = action_index
        audio_path = AUDIO_DIR / filename
        duration_ms = audio_duration_ms(audio_path)
        self.action_pose = pose
        self.action_until = now + duration_ms / 1000
        self.action_token += 1
        token = self.action_token

        winsound.PlaySound(None, winsound.SND_PURGE)
        if audio_path.exists():
            winsound.PlaySound(
                str(audio_path),
                winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT
            )

        self.show_message(lyric, duration_ms, with_progress=True)
        self.emit_particles()
        self.root.after(duration_ms, lambda: self.finish_action(token))

    def finish_action(self, token):
        if token != self.action_token:
            return
        self.action_pose = "idle"
        self.action_until = 0.0
        self.hide_message()

    def reset_playlist(self):
        self.action_index = 0
        self.head_index = 0
        self.action_token += 1
        self.action_pose = "idle"
        self.action_until = 0.0
        winsound.PlaySound(None, winsound.SND_PURGE)
        self.show_message("已回到第一句：区区三万天", 1800)

    def set_mode(self, mode):
        self.mode = mode
        self.vx = self.vy = 0
        self.show_message(f"已切换：{mode}", 1600)

    def go_home(self):
        self.x = self.root.winfo_screenwidth() - WINDOW_W - 36
        self.y = self.root.winfo_screenheight() - WINDOW_H - 64
        self.place_window(True)

    def place_window(self, with_size=False):
        size = f"{WINDOW_W}x{WINDOW_H}" if with_size else ""
        self.root.geometry(f"{size}{int(self.x):+d}{int(self.y):+d}")

    def show_menu(self, event):
        self.menu.tk_popup(event.x_root, event.y_root)

    def on_press(self, event):
        self.dragging = True
        self.dragged = False
        self.drag_dx, self.drag_dy = event.x, event.y
        self.press_origin = (event.x_root, event.y_root)
        self.vx = self.vy = 0

    def on_drag(self, event):
        distance = math.hypot(
            event.x_root - self.press_origin[0],
            event.y_root - self.press_origin[1]
        )
        if distance >= 8:
            self.dragged = True
        nx, ny = event.x_root - self.drag_dx, event.y_root - self.drag_dy
        self.vx, self.vy = nx - self.x, ny - self.y
        self.x, self.y = nx, ny
        self.place_window()

    def on_release(self, event):
        self.dragging = False
        self.vx = max(-16, min(16, self.vx * 0.65))
        self.vy = max(-12, min(12, self.vy * 0.65))
        if self.dragged:
            self.show_message("带我去这里吗？", 1200)
        else:
            self.react_at(event.x, event.y)

    def tick(self):
        self.phase += 0.16
        now = time.time()
        pointer = (self.root.winfo_pointerx(), self.root.winfo_pointery())
        if pointer != self.last_pointer:
            self.last_move = now
            self.last_pointer = pointer

        if not self.dragging:
            if abs(self.vx) > 0.25 or abs(self.vy) > 0.25:
                self.x += self.vx
                self.y += self.vy
                self.vx *= 0.9
                self.vy *= 0.9
            elif self.mode == "跟随鼠标":
                tx = pointer[0] - WINDOW_W / 2
                ty = pointer[1] - WINDOW_H / 2
                dx, dy = tx - self.x, ty - self.y
                distance = math.hypot(dx, dy)
                if distance > 165:
                    speed = min(6.8, 1.2 + distance / 150)
                    self.x += dx / distance * speed
                    self.y += dy / distance * speed
                    self.facing = 1 if dx >= 0 else -1
            elif self.mode == "自由散步":
                if random.random() < 0.012:
                    self.vx = random.uniform(-3.2, 3.2)
                    self.facing = 1 if self.vx >= 0 else -1
                self.x += self.vx
                self.vx *= 0.995

            sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
            self.x = max(-35, min(sw - WINDOW_W + 35, self.x))
            self.y = max(-45, min(sh - WINDOW_H + 35, self.y))
            self.place_window(True)

        frame_no = int(self.phase) % 4
        pose = self.action_pose if now < self.action_until else "idle"
        self.canvas.itemconfigure(
            self.pet_item, image=self.frames[(pose, self.facing, frame_no)]
        )
        sleepy = now - self.last_move > 25 and self.mode != "跟随鼠标"
        bob = math.sin(self.phase) * (1 if sleepy else 3)
        self.canvas.coords(self.pet_item, WINDOW_W // 2, WINDOW_H - 5 + bob)

        if now < self.action_until:
            action = ACTIONS[self.current_action_index]
            duration = audio_duration_ms(AUDIO_DIR / action[2]) / 1000
            remaining = max(0, self.action_until - now)
            fraction = 1 - remaining / duration
            self.canvas.coords(self.progress, 62, 39, 62 + 192 * fraction, 42)
        elif now > self.next_chat and self.bubble_job is None:
            self.show_message(
                "Z z z …" if sleepy else random.choice(
                    ("我在陪你呀", "休息一下眼睛吧", "今天进展怎么样？")
                ),
                2200
            )
            self.next_chat = now + random.randint(15, 28)

        self.root.after(33, self.tick)

    def close(self):
        winsound.PlaySound(None, winsound.SND_PURGE)
        self.root.destroy()

    def run(self):
        self.place_window(True)
        self.root.mainloop()


if __name__ == "__main__":
    DesktopPet().run()
