#!/usr/bin/env python3
"""Build a Bengali chapter-card video (silent by default, or with a narration track).

Why chapter cards: the documentary's own visuals are public-domain 1920s photographs
that live in the Drive folder. Wikimedia and drive.google.com are not reachable from
every environment, so the photos cannot always be fetched. This builder needs no
footage at all — it renders typographic cards, which makes it the one video that can
always be produced, and it doubles as a teaser or a chapter menu.

Usage:
    python3 build_video.py                        # 1920x1080, silent, 5s per card
    python3 build_video.py --seconds-per-card 4 --out cards.mp4
    python3 build_video.py --audio narration.mp3  # mux a voice track (re-encodes to AAC)
    python3 build_video.py --font path/to/Other.ttf

Requirements: ffmpeg with libass and libx264 (checked at start, with a clear message),
plus the bundled fonts in assets/fonts. No Python packages needed.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FONT_DIR = HERE / "assets" / "fonts"

# Colours echo the packaging in publishing_kit_v3.md: sand, ink, gold, and the
# same warm gold as the thumbnail's headline. The card ground is a radial
# gradient (warm centre, near-black edge) so it reads as a title sequence
# rather than a flat test pattern.
SAND_CENTRE = "0x2A231C"
SAND_EDGE = "0x0F0D0B"
GOLD = "&H0037B5E8"      # ASS is &HBBGGRR
WHITE = "&H00F2F2F2"

CARDS = [
    ("তুতানখামুন", "সমাধি আবিষ্কারের গল্প", "TUTANKHAMUN · 1922"),
    ("হুক", "রাজাদের উপত্যকা", "00:00"),
    ("কিশোর ফারাও", "তিন হাজার বছরের নীরবতা", "00:27"),
    ("লুট, চুরি ও বিস্মৃতি", "এক সমাধি কীভাবে টিকে গেল", "00:46"),
    ("কার্টারের জেদ", "বছরের পর বছর খোঁজ", "01:20"),
    ("চার নভেম্বর, ১৯২২", "পাথরের নিচে প্রথম ধাপ", "01:57"),
    ("মোমবাতির আলোয়", "«কিছু দেখছেন কি?»", "02:29"),
    ("সমাধিকক্ষ ও অভিশাপ", "গুজব বনাম প্রমাণ", "03:03"),
    ("আধুনিক গবেষণা", "ডিএনএ, সিটি স্ক্যান, প্রশ্ন", "03:48"),
    ("সমাপনী", "কত সমাধি এখনো অপেক্ষায়", "04:24"),
]


def find_tool(name: str) -> str | None:
    env = os.environ.get("FFMPEG_BIN") if name == "ffmpeg" else None
    if env and Path(env).exists():
        return env
    found = shutil.which(name)
    if found:
        return found
    try:  # imageio-ffmpeg ships a static build with libass
        import imageio_ffmpeg  # type: ignore

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def probe(ffmpeg: str) -> list[str]:
    """Return the problems that would stop this build, with what to do about each."""
    problems = []
    try:
        build = subprocess.run(
            [ffmpeg, "-hide_banner", "-version"], capture_output=True, text=True, timeout=30
        ).stdout
        filters = subprocess.run(
            [ffmpeg, "-hide_banner", "-filters"], capture_output=True, text=True, timeout=30
        ).stdout
        encoders = subprocess.run(
            [ffmpeg, "-hide_banner", "-encoders"], capture_output=True, text=True, timeout=30
        ).stdout
    except Exception as exc:  # noqa: BLE001 - report, never raise
        return [f"could not run ffmpeg ({exc})"]
    if " enable-libass" not in build and " ass " not in filters:
        problems.append("ffmpeg lacks libass — Bengali text cannot be rendered or shaped")
    if "libx264" not in encoders:
        problems.append("ffmpeg lacks libx264 — install a build with H.264 support")
    for weight in ("400", "700"):
        if not (FONT_DIR / f"NotoBengali-{weight}.ttf").exists():
            problems.append(f"missing font assets/fonts/NotoBengali-{weight}.ttf")
    return problems


def ass_colour(hex_rgb: str, alpha: str = "00") -> str:
    """#RRGGBB (or 0xRRGGBB) -> ASS &HAABBGGRR."""
    value = hex_rgb.replace("0x", "").replace("#", "")
    r, g, b = value[0:2], value[2:4], value[4:6]
    return f"&H{alpha}{b}{g}{r}".upper()


def write_ass(path: Path, seconds: float, width: int, height: int) -> None:
    """Lay the three lines out by explicit position.

    Separate Dialogue events with the same alignment are drawn on top of one
    another, so every line gets its own \\pos rather than relying on alignment.
    """
    scale = height / 1080
    size_stamp, size_title, size_sub = int(34 * scale), int(104 * scale), int(46 * scale)

    def style(name: str, size: int, colour: str, bold: int, outline: int, shadow: int) -> str:
        return (
            f"Style: {name},Noto Sans Bengali,{size},{ass_colour(colour)},{ass_colour(colour)},"
            f"{ass_colour('#141110')},&H00000000,{bold},0,0,0,100,100,0,0,1,{outline},{shadow},5,0,0,0,1\n"
        )

    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
{style('Stamp', size_stamp, '#8A7A5F', 0, 0, 0)}{style('Title', size_title, '#F2E9D8', 1, 6, 3)}{style('Sub', size_sub, '#D8C7A6', 0, 4, 2)}
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    centre_x = width // 2
    # Vertical rhythm measured from the middle of the frame upwards.
    y_stamp = int(height * 0.385)
    y_title = int(height * 0.480)
    y_sub = int(height * 0.585)
    # Thin gold rule above the title, drawn as a wide, short vector line.
    rule = (
        f"{{\\an5\\pos({centre_x},{int(height * 0.425)})\\p1\\c{ass_colour('#C9A227')}\\bord0\\shad0}}"
        f"m 0 0 l {int(120 * scale)} 0 l {int(120 * scale)} {max(2, int(3 * scale))} l 0 {max(2, int(3 * scale))}"
    )

    lines = []
    for index, (title, subtitle, stamp) in enumerate(CARDS):
        start, end = index * seconds, (index + 1) * seconds
        fade = r"{\fad(450,320)}"
        # The rule is a vector drawing in its own event: \p1 must never share an
        # event with real text, or the text is parsed as a path and disappears.
        lines.append(
            f"Dialogue: 0,{ts(start)},{ts(end)},Stamp,,0,0,0,,{rule}{fade}\n"
            f"Dialogue: 1,{ts(start)},{ts(end)},Stamp,,0,0,0,,{{\\an5\\pos({centre_x},{y_stamp})}}{fade}{stamp}\n"
            f"Dialogue: 1,{ts(start)},{ts(end)},Title,,0,0,0,,{{\\an5\\pos({centre_x},{y_title})}}{fade}{title}\n"
            f"Dialogue: 1,{ts(start)},{ts(end)},Sub,,0,0,0,,{{\\an5\\pos({centre_x},{y_sub})}}{fade}{subtitle}\n"
        )
    path.write_text(header + "".join(lines), encoding="utf-8")


def ts(seconds: float) -> str:
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    return f"{int(hours)}:{int(minutes):02d}:{secs:05.2f}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default=str(HERE / "video" / "chapter_cards_bn.mp4"))
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    parser.add_argument("--seconds-per-card", type=float, default=5.0)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--audio", default=None, help="optional narration file to mux")
    parser.add_argument("--crf", type=int, default=20)
    args = parser.parse_args()

    ffmpeg = find_tool("ffmpeg")
    if not ffmpeg:
        print("No ffmpeg found. Install ffmpeg with libass, or set FFMPEG_BIN.")
        return 1
    problems = probe(ffmpeg)
    if problems:
        print("Cannot build the video:")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print(f"ffmpeg: {ffmpeg}")

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    total = len(CARDS) * args.seconds_per_card
    print(f"{len(CARDS)} cards x {args.seconds_per_card}s = {total:.0f}s at {args.width}x{args.height}")

    with tempfile.TemporaryDirectory() as tmp:
        ass = Path(tmp) / "cards.ass"
        write_ass(ass, args.seconds_per_card, args.width, args.height)

        # Radial gradient ground + a light vignette and grain: enough texture that
        # the H.264 encoder does not band the flat areas.
        # Radial centre is pinned to the middle: the filter defaults to a moving
        # line source, which put the glow off to one side. speed=0 stops drift.
        cx, cy = args.width // 2, int(args.height * 0.47)
        ground = (
            f"gradients=s={args.width}x{args.height}:c0={SAND_CENTRE}:c1={SAND_EDGE}"
            f":x0={cx}:y0={cy}:x1={cx}:y1={args.height}:type=radial:speed=0"
            f":r={args.fps}:d={total:.2f},"
            f"vignette=angle=PI/5,noise=alls=4:allf=t+u,format=yuv420p"
        )
        cmd = [
            ffmpeg, "-hide_banner", "-loglevel", "error", "-stats", "-y",
            "-f", "lavfi", "-i", ground,
        ]
        if args.audio:
            cmd += ["-i", args.audio]
        cmd += [
            "-vf", f"ass={ass}:fontsdir={FONT_DIR}",
            "-c:v", "libx264", "-preset", "medium", "-crf", str(args.crf),
            "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        ]
        if args.audio:
            cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
        else:
            cmd += ["-an"]
        cmd.append(str(out))
        print(" ".join(cmd))
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print("ffmpeg failed:")
            print(result.stderr.strip()[-2000:])
            return 1

    # Verify rather than assume: read the duration back out of the file.
    size = out.stat().st_size
    print(f"\nwrote {out} ({size / 1e6:.1f} MB)")
    if size < 10_000:
        print("file is suspiciously small — the render probably failed")
        return 1
    measured = measure_duration(ffmpeg, out)
    if measured is None:
        print("could not read the duration back — check the file by hand")
    else:
        drift = abs(measured - total)
        print(f"duration on disk: {measured:.2f}s (expected {total:.2f}s, drift {drift:+.2f}s)")
        if drift > 0.5:
            print("duration does not match the card count — inspect before publishing")
            return 1
    return 0


def measure_duration(ffmpeg: str, path: Path) -> float | None:
    """Duration in seconds, via ffprobe when present, else by parsing ffmpeg -i."""
    ffprobe = find_tool("ffprobe")
    if ffprobe:
        out = subprocess.run(
            [ffprobe, "-v", "error", "-show_entries", "format=duration",
             "-of", "default=nw=1:nk=1", str(path)],
            capture_output=True, text=True,
        ).stdout.strip()
        try:
            return float(out)
        except ValueError:
            pass
    text = subprocess.run(
        [ffmpeg, "-hide_banner", "-i", str(path)], capture_output=True, text=True
    ).stderr
    marker = "Duration: "
    if marker not in text:
        return None
    stamp = text.split(marker, 1)[1].split(",", 1)[0].strip()
    try:
        hours, minutes, seconds = stamp.split(":")
        return int(hours) * 3600 + int(minutes) * 60 + float(seconds)
    except ValueError:
        return None


if __name__ == "__main__":
    sys.exit(main())
