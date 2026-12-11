"""Generate a 60-second educational Arabic video for children (kids_video_60s.mp4)."""

from pathlib import Path

import arabic_reshaper
from bidi.algorithm import get_display
import numpy as np
from PIL import Image, ImageDraw, ImageFont

try:
    from moviepy import VideoClip, concatenate_videoclips
    MOVIEPY_V2 = True
except ImportError:
    from moviepy.editor import VideoClip, concatenate_videoclips
    MOVIEPY_V2 = False

# إعدادات الفيديو الأساسية
WIDTH, HEIGHT = 1280, 720
DURATION = 60  # 60 ثانية
FPS = 24
OUTPUT_PATH = Path(__file__).resolve().parent / "kids_video_60s.mp4"
FONT_PATH = Path(__file__).resolve().parent / "fonts" / "NotoSansArabic.ttf"

# مشاهد تعليمية بسيطة للأطفال (كل مشهد 12 ثانية = 60 ثانية إجمالاً)
SCENES = [
    {
        "start": 0,
        "end": 12,
        "bg": (255, 243, 176),
        "circle": (255, 138, 101),
        "star": (255, 202, 40),
        "title": "مرحباً يا أبطال!",
        "sub": "هيا نتعلم الألوان والأشكال",
    },
    {
        "start": 12,
        "end": 24,
        "bg": (198, 246, 213),
        "circle": (72, 187, 120),
        "star": (255, 202, 40),
        "title": "اللون الأخضر",
        "sub": "مثل أوراق الأشجار الجميلة",
    },
    {
        "start": 24,
        "end": 36,
        "bg": (190, 227, 248),
        "circle": (66, 153, 225),
        "star": (255, 202, 40),
        "title": "اللون الأزرق",
        "sub": "مثل السماء والبحر الواسع",
    },
    {
        "start": 36,
        "end": 48,
        "bg": (254, 215, 226),
        "circle": (237, 100, 166),
        "star": (255, 202, 40),
        "title": "النجمة السعيدة",
        "sub": "تلمع في السماء ليلاً",
    },
    {
        "start": 48,
        "end": 60,
        "bg": (233, 216, 253),
        "circle": (159, 122, 234),
        "star": (255, 202, 40),
        "title": "أحسنتُم جداً!",
        "sub": "نراكم في مغامرة جديدة",
    },
]


def shape_arabic(text: str) -> str:
    """Reshape Arabic letters and apply RTL bidirectional ordering for Pillow."""
    return get_display(arabic_reshaper.reshape(text))


def load_font(size: int, weight: int = 700) -> ImageFont.FreeTypeFont:
    """Load the bundled Arabic font with optional variable weight."""
    font = ImageFont.truetype(str(FONT_PATH), size)
    try:
        font.set_variation_by_axes([weight, 100])
    except Exception:
        pass
    return font


def draw_star(draw: ImageDraw.ImageDraw, cx: float, cy: float, r_outer: float, r_inner: float, fill: tuple, rotation: float = 0.0) -> None:
    """رسم نجمة لطيفة باستخدام Pillow."""
    points = []
    for i in range(10):
        angle = np.pi / 2 + rotation + i * np.pi / 5
        r = r_outer if i % 2 == 0 else r_inner
        x = cx + r * np.cos(angle)
        y = cy - r * np.sin(angle)
        points.append((x, y))
    draw.polygon(points, fill=fill, outline=(255, 255, 255), width=5)


def draw_cute_face(draw: ImageDraw.ImageDraw, cx: float, cy: float, eye_offset: int = 24, mouth_radius: int = 22) -> None:
    """Draw friendly eyes and a smile on a character shape."""
    eye_r = 7
    draw.ellipse((cx - eye_offset - eye_r, cy - 14 - eye_r, cx - eye_offset + eye_r, cy - 14 + eye_r), fill=(45, 55, 72))
    draw.ellipse((cx + eye_offset - eye_r, cy - 14 - eye_r, cx + eye_offset + eye_r, cy - 14 + eye_r), fill=(45, 55, 72))
    # Eye sparkles
    draw.ellipse((cx - eye_offset - 3, cy - 17, cx - eye_offset + 1, cy - 13), fill=(255, 255, 255))
    draw.ellipse((cx + eye_offset - 3, cy - 17, cx + eye_offset + 1, cy - 13), fill=(255, 255, 255))
    # Smile
    draw.arc((cx - mouth_radius, cy - 4, cx + mouth_radius, cy + mouth_radius + 8), start=15, end=165, fill=(45, 55, 72), width=5)


def make_frame_for_scene(scene: dict, scene_index: int):
    """توليد إطار متحرك لكل مشهد مع النصوص العربية والرسوم."""
    dur = scene["end"] - scene["start"]
    title_font = load_font(68, weight=700)
    sub_font = load_font(40, weight=500)
    badge_font = load_font(26, weight=700)

    title_text = shape_arabic(scene["title"])
    sub_text = shape_arabic(scene["sub"])
    badge_text = shape_arabic(f"المشهد {scene_index + 1} من {len(SCENES)}")

    def frame_func(t: float) -> np.ndarray:
        img = Image.new("RGB", (WIDTH, HEIGHT), scene["bg"])
        draw = ImageDraw.Draw(img, "RGBA")

        # Gentle decorative floating bubbles in the background
        for i, (bx, by, br) in enumerate([(140, 120, 32), (1140, 140, 26), (640, 630, 38), (420, 560, 22), (860, 570, 24)]):
            drift = int(12 * np.sin(2 * np.pi * t * 0.4 + i * 1.3))
            draw.ellipse(
                (bx - br, by - br + drift, bx + br, by + br + drift),
                fill=(255, 255, 255, 110),
            )

        # Soft white card behind the Arabic title & subtitle
        card_box = (270, 65, WIDTH - 270, 275)
        draw.rounded_rectangle(card_box, radius=36, fill=(255, 255, 255, 220), outline=(255, 255, 255, 255), width=4)

        # Title and subtitle
        draw.text((WIDTH // 2, 132), title_text, font=title_font, fill=(25, 42, 86), anchor="mm")
        draw.text((WIDTH // 2, 214), sub_text, font=sub_font, fill=(55, 65, 81), anchor="mm")

        # Scene badge & progress bar at the bottom
        draw.text((WIDTH // 2, HEIGHT - 58), badge_text, font=badge_font, fill=(75, 85, 99), anchor="mm")
        bar_w = 520
        bar_x0 = (WIDTH - bar_w) // 2
        bar_y0 = HEIGHT - 32
        draw.rounded_rectangle((bar_x0, bar_y0, bar_x0 + bar_w, bar_y0 + 10), radius=5, fill=(255, 255, 255, 180))
        progress = min(1.0, max(0.0, (scene["start"] + t) / DURATION))
        if progress > 0.01:
            draw.rounded_rectangle(
                (bar_x0, bar_y0, bar_x0 + int(bar_w * progress), bar_y0 + 10),
                radius=5,
                fill=scene["circle"],
            )

        # حركة دائرية/تذبذبية لطيفة تناسب الأطفال
        offset_y = int(22 * np.sin(2 * np.pi * t * 1.1))
        radius = int(98 + 12 * np.sin(2 * np.pi * t * 1.4))

        # رسم دائرة ملونة على اليسار مع وجه مبتسم
        circle_cx = 260
        circle_cy = HEIGHT // 2 + 75 + offset_y
        draw.ellipse(
            (circle_cx - radius, circle_cy - radius, circle_cx + radius, circle_cy + radius),
            fill=scene["circle"],
            outline=(255, 255, 255),
            width=7,
        )
        draw_cute_face(draw, circle_cx, circle_cy, eye_offset=26, mouth_radius=24)

        # رسم نجمة مبتسمة تدور بلطف على اليمين
        star_cx = WIDTH - 260
        star_cy = HEIGHT // 2 + 75 - offset_y
        star_scale = 1.0 + 0.08 * np.sin(2 * np.pi * t * 1.3)
        star_rot = 0.14 * np.sin(2 * np.pi * t * 0.8)
        draw_star(
            draw,
            cx=star_cx,
            cy=star_cy,
            r_outer=115 * star_scale,
            r_inner=54 * star_scale,
            fill=scene["star"],
            rotation=star_rot,
        )
        draw_cute_face(draw, star_cx, star_cy + 4, eye_offset=20, mouth_radius=16)

        # Smooth fade-in / fade-out at scene boundaries (0.5s)
        fade = 1.0
        if t < 0.5:
            fade = t / 0.5
        elif t > dur - 0.5:
            fade = max(0.0, (dur - t) / 0.5)

        arr = np.array(img, dtype=np.float32)
        if fade < 1.0:
            bg_arr = np.array(scene["bg"], dtype=np.float32)
            arr = bg_arr + (arr - bg_arr) * fade
        return np.clip(arr, 0, 255).astype(np.uint8)

    return frame_func


def build_video(output_path: Path = OUTPUT_PATH) -> Path:
    """Build and write the 60-second children's educational MP4 video."""
    clips = []
    for idx, sc in enumerate(SCENES):
        dur = sc["end"] - sc["start"]
        clip = VideoClip(make_frame_for_scene(sc, idx), duration=dur)
        clip = clip.with_fps(FPS) if MOVIEPY_V2 else clip.set_fps(FPS)
        clips.append(clip)

    final_video = concatenate_videoclips(clips, method="compose")
    final_video.write_videofile(str(output_path), fps=FPS, codec="libx264", audio=False)
    return output_path


if __name__ == "__main__":
    out = build_video()
    print(f"تم إنشاء الفيديو بنجاح: {out.name}")
