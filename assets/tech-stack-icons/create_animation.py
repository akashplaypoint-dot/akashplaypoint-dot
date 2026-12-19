#!/usr/bin/env python3
"""Build a transparent, looping technology-icon GIF for the profile README."""
from __future__ import annotations

import io
import math
from pathlib import Path

import cairosvg
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "source"
OUTPUT = ROOT / "tech-stack.gif"
WIDTH, HEIGHT = 900, 340
FRAMES, FRAME_MS, SCALE = 60, 80, 2
TILE_W, TILE_H = 112, 110

# label, source SVG, face accent. Original brand marks retain their supplied colors.
ICONS = [
    ("JavaScript", SOURCE / "simple-icons/javascript.svg", "#F7DF1E"),
    ("TypeScript", SOURCE / "simple-icons/typescript.svg", "#3178C6"),
    ("Python", SOURCE / "simple-icons/python.svg", "#3776AB"),
    ("Java", SOURCE / "devicon/java.svg", "#F89820"),
    ("HTML5", SOURCE / "simple-icons/html5.svg", "#E34F26"),
    ("CSS3", SOURCE / "simple-icons/css3.svg", "#1572B6"),
    ("React", SOURCE / "simple-icons/react.svg", "#61DAFB"),
    ("Android", SOURCE / "simple-icons/android.svg", "#3DDC84"),
    ("Telegram", SOURCE / "simple-icons/telegram.svg", "#26A5E4"),
    ("SQLite", SOURCE / "simple-icons/sqlite.svg", "#4F91C6"),
    ("Firebase", SOURCE / "simple-icons/firebase.svg", "#FFCA28"),
    ("GitHub", SOURCE / "simple-icons/github.svg", "#D7E2ED"),
    ("Gradle", SOURCE / "simple-icons/gradle.svg", "#4BA3A8"),
]


def rgb(hex_color: str) -> tuple[int, int, int]:
    value = hex_color.lstrip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


def font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


def rasterize_icon(path: Path) -> Image.Image:
    png = cairosvg.svg2png(url=str(path), output_width=192, output_height=192)
    return Image.open(io.BytesIO(png)).convert("RGBA").resize((86, 86), Image.Resampling.LANCZOS)


def make_tile(mark: Image.Image, accent_hex: str, frame: int, phase: float) -> Image.Image:
    s = SCALE
    tile = Image.new("RGBA", (TILE_W * s, TILE_H * s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(tile)
    accent = rgb(accent_hex)

    # Offset lower/right shell creates the extruded edge.
    draw.rounded_rectangle((11*s, 10*s, 107*s, 106*s), radius=20*s,
                           fill=(4, 11, 20, 255), outline=(31, 59, 79, 255), width=2*s)
    draw.rounded_rectangle((7*s, 4*s, 101*s, 97*s), radius=18*s,
                           fill=(11, 22, 36, 255), outline=(45, 72, 94, 255), width=2*s)

    face_mask = Image.new("L", tile.size, 0)
    ImageDraw.Draw(face_mask).rounded_rectangle((8*s, 5*s, 100*s, 96*s), radius=17*s, fill=255)
    tint = Image.new("RGBA", tile.size, (0, 0, 0, 0))
    ImageDraw.Draw(tint).ellipse((20*s, 12*s, 90*s, 83*s), fill=(*accent, 50))
    tint = tint.filter(ImageFilter.GaussianBlur(15*s))
    tint.putalpha(ImageChops.multiply(tint.getchannel("A"), face_mask))
    tile.alpha_composite(tint)

    draw = ImageDraw.Draw(tile)
    draw.line((22*s, 7*s, 84*s, 7*s), fill=(*accent, 170), width=2*s)
    draw.rounded_rectangle((9*s, 6*s, 99*s, 95*s), radius=16*s,
                           outline=(*accent, 85), width=1*s)

    # A neutral enamel inset keeps both dark and light brand marks legible.
    draw.rounded_rectangle((29*s, 24*s, 83*s, 78*s), radius=13*s,
                           fill=(5, 12, 20, 210), outline=(0, 0, 0, 70), width=2*s)
    draw.rounded_rectangle((27*s, 21*s, 81*s, 75*s), radius=13*s,
                           fill=(231, 239, 246, 255), outline=(255, 255, 255, 255), width=2*s)
    tile.alpha_composite(mark, (31*s, 23*s))

    # Moving diagonal specular sweep, clipped to the rounded face.
    progress = (frame / FRAMES + phase / (2 * math.pi)) % 1.0
    x = (8 + progress * 118) * s - 20*s
    shine = Image.new("RGBA", tile.size, (0, 0, 0, 0))
    ImageDraw.Draw(shine).polygon(
        [(x, 8*s), (x + 9*s, 8*s), (x + 36*s, 93*s), (x + 27*s, 93*s)],
        fill=(240, 250, 255, 42),
    )
    shine.putalpha(ImageChops.multiply(shine.getchannel("A"), face_mask))
    tile.alpha_composite(shine)
    return tile


def make_global_palette(samples: list[Image.Image]) -> Image.Image:
    # Sample several motion states against a temporary key color, not a large black field.
    strip = Image.new("RGB", (WIDTH * len(samples), HEIGHT), (255, 0, 255))
    for i, sample in enumerate(samples):
        bg = Image.new("RGBA", sample.size, (255, 0, 255, 255))
        bg.alpha_composite(sample)
        strip.paste(bg.convert("RGB"), (i * WIDTH, 0))
    return strip.quantize(colors=255, method=Image.Quantize.MEDIANCUT)


def to_gif_frame(frame: Image.Image, palette: Image.Image) -> Image.Image:
    rgba = frame.convert("RGBA")
    visible = rgba.getchannel("A").point(lambda value: 255 if value >= 80 else 0)
    indexed = rgba.convert("RGB").quantize(palette=palette, dither=Image.Dither.NONE)
    indexed.paste(255, mask=ImageChops.invert(visible))
    colors = palette.getpalette() or [0] * 768
    colors[255 * 3 : 255 * 3 + 3] = [0, 0, 0]
    indexed.putpalette(colors)
    indexed.info["transparency"] = 255
    return indexed


def main() -> None:
    marks = [(label, rasterize_icon(path), accent) for label, path, accent in ICONS]
    frames: list[Image.Image] = []
    row_specs = [(7, 18, 12), (6, 178, 14)]

    for frame_number in range(FRAMES):
        canvas = Image.new("RGBA", (WIDTH * SCALE, HEIGHT * SCALE), (0, 0, 0, 0))
        label_positions: list[tuple[int, int, str]] = []
        index = 0
        for count, y, gap in row_specs:
            total = count * TILE_W + (count - 1) * gap
            start_x = (WIDTH - total) // 2
            for slot in range(count):
                label, mark, accent = marks[index]
                phase = 2 * math.pi * index / len(marks)
                theta = 2 * math.pi * frame_number / FRAMES + phase
                tile = make_tile(mark, accent, frame_number, phase)
                tile = tile.resize((round(TILE_W * SCALE * (0.965 + 0.035 * (0.5 + 0.5 * math.cos(theta)))), TILE_H * SCALE), Image.Resampling.LANCZOS)
                tile = tile.rotate(1.8 * math.sin(theta), resample=Image.Resampling.BICUBIC, expand=True)
                center_x = start_x + slot * (TILE_W + gap) + TILE_W // 2
                top = y + round(2.5 * math.sin(theta))
                canvas.alpha_composite(tile, (center_x * SCALE - tile.width // 2, top * SCALE - (tile.height - TILE_H * SCALE) // 2))
                label_positions.append((center_x, y + TILE_H + 13, label))
                index += 1

        # Text is rendered after the moving tiles, so it stays crisp and horizontal.
        text_draw = ImageDraw.Draw(canvas)
        label_font = font(13 * SCALE)
        for center_x, baseline, label in label_positions:
            text_draw.text((center_x * SCALE, baseline * SCALE), label, font=label_font,
                           fill=(232, 241, 249, 255), anchor="mm", stroke_width=1 * SCALE,
                           stroke_fill=(5, 13, 23, 220))
        frames.append(canvas.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS))

    palette = make_global_palette([frames[i] for i in (0, 15, 30, 45)])
    indexed_frames = [to_gif_frame(frame, palette) for frame in frames]
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    indexed_frames[0].save(
        OUTPUT,
        format="GIF",
        save_all=True,
        append_images=indexed_frames[1:],
        duration=FRAME_MS,
        loop=0,
        disposal=2,
        transparency=255,
        optimize=True,
    )
    print(f"Wrote {OUTPUT} ({WIDTH}x{HEIGHT}, {FRAMES} frames, {FRAME_MS} ms/frame)")


if __name__ == "__main__":
    main()
