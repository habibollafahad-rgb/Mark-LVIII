#!/usr/bin/env python3
"""Check chapter marks against a subtitle cue sheet and against YouTube's rules.

Usage:
    python3 check_chapters.py
    python3 check_chapters.py --srt source/tutankhamun_bn.srt --json chapters.json --lang bn
    python3 check_chapters.py --propose --srt source/tutankhamun_bn.srt

With --propose it ignores chapters.json and prints every cue start that falls on a
sentence boundary, so you can pick chapter marks after re-editing the video.

Exit code 0 means every rule passed, 1 means at least one check failed.
No third-party dependencies.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

TIMING = re.compile(
    r"^(\d+):(\d+):(\d+),(\d+)\s*-->\s*(\d+):(\d+):(\d+),(\d+)$"
)
ASCII_TIME = re.compile(r"^\d{2}:\d{2}$")
# A mark may sit up to this far into a cue and still count as "on the start of
# the sentence". YouTube rounds a timestamp down to whole seconds, so the safest
# mark is ceil(cue_start) — 0.0-1.0s into the cue.
ON_START_TOLERANCE = 1.5


def parse_srt(path: Path) -> list[dict]:
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        print(f"  ! {path.name} starts with a UTF-8 BOM — some tools choke on this")
    text = raw.decode("utf-8-sig")
    cues = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.strip().split("\n")
        if len(lines) < 2:
            continue
        m = TIMING.match(lines[1].strip())
        if not m:
            print(f"  ! cue {lines[0]!r}: malformed timing line {lines[1]!r}")
            continue
        h1, m1, s1, ms1, h2, m2, s2, ms2 = map(int, m.groups())
        start = h1 * 3600 + m1 * 60 + s1 + ms1 / 1000
        end = h2 * 3600 + m2 * 60 + s2 + ms2 / 1000
        cues.append(
            {
                "n": int(lines[0]),
                "start": start,
                "end": end,
                "text": " ".join(lines[2:]).strip(),
            }
        )
    return cues


def check_srt_integrity(cues: list[dict]) -> list[str]:
    problems = []
    prev_end = -1.0
    for i, cue in enumerate(cues, start=1):
        if cue["n"] != i:
            problems.append(f"cue numbering jumps at {cue['n']} (expected {i})")
        if cue["end"] <= cue["start"]:
            problems.append(f"cue {cue['n']}: end is not after start")
        if cue["start"] < prev_end - 1e-6:
            problems.append(f"cue {cue['n']}: overlaps the previous cue")
        prev_end = cue["end"]
    return problems


def check_chapters(chapters: list[dict], cues: list[dict], duration: float | None) -> list[str]:
    problems = []
    if not chapters:
        return ["no chapters to check"]
    if chapters[0]["seconds"] != 0:
        problems.append(
            f"first timestamp is {chapters[0]['start']}, YouTube requires 00:00"
        )
    if len(chapters) < 3:
        problems.append(f"only {len(chapters)} timestamps; YouTube needs at least 3")
    for a, b in zip(chapters, chapters[1:]):
        if b["seconds"] <= a["seconds"]:
            problems.append(f"{b['start']} is not after {a['start']}")
        if b["seconds"] - a["seconds"] < 10:
            problems.append(
                f"{a['start']} is only {b['seconds'] - a['seconds']}s long; minimum is 10s"
            )
    if duration and chapters[-1]["seconds"] >= duration:
        problems.append(f"last timestamp {chapters[-1]['start']} is past the video end")
    if duration and duration - chapters[-1]["seconds"] < 10:
        problems.append("final chapter runs less than 10s")
    for chapter in chapters:
        if not ASCII_TIME.match(chapter["start"]):
            problems.append(
                f"{chapter['start']!r} must be plain ASCII MM:SS — Bengali or full-width "
                f"digits are not recognised by YouTube"
            )
    # Does the mark land where the narration actually starts a new idea?
    # A mark is good when the cue that is playing began <= ON_START_TOLERANCE ago.
    for chapter in chapters:
        sec = chapter["seconds"]
        if sec < chapters[1]["seconds"]:
            continue  # 00:00 is a label for the lead-in, nothing to align it to
        active = [c for c in cues if c["start"] <= sec < c["end"]]
        if not active:
            nxt = next((c for c in cues if c["start"] > sec), None)
            where = f"next cue starts {nxt['start']:.2f}s" if nxt else "no later cue"
            problems.append(
                f"{chapter['start']} falls in a silence ({where}) — move it onto a cue start"
            )
            continue
        cue = active[0]
        into = sec - cue["start"]
        if into <= ON_START_TOLERANCE:
            continue
        suggestions = sorted(
            {
                f"{int(-(-c['start'] // 1) // 60):02d}:{int(-(-c['start'] // 1) % 60):02d}"
                for c in cues
                if c["n"] >= cue["n"] and sec - c["start"] <= 12
            }
        )
        hint = f"; nearest cue starts: {', '.join(suggestions[:3])}" if suggestions else ""
        problems.append(
            f"{chapter['start']} lands {into:.1f}s into cue {cue['n']} "
            f"(\"{cue['text'][:40]}…\") — mid-sentence, not a boundary{hint}"
        )
    return problems


def propose(cues: list[dict]) -> None:
    print("\n  Cue starts (use these as chapter marks):\n")
    for cue in cues:
        minutes, seconds = divmod(cue["end"], 60)
        print(
            f"  {int(cue['start'] // 60):02d}:{int(cue['start'] % 60):02d}  "
            f"({cue['end'] - cue['start']:5.1f}s)  {cue['text'][:64]}"
        )


def main() -> int:
    here = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--srt", type=Path, default=here / "source" / "tutankhamun_bn.srt")
    parser.add_argument("--json", type=Path, default=here / "chapters.json")
    parser.add_argument("--lang", default="bn", choices=["bn", "en"])
    parser.add_argument("--propose", action="store_true")
    parser.add_argument("--duration", type=float, default=None)
    args = parser.parse_args()

    if not args.srt.exists():
        print(f"subtitle file not found: {args.srt}")
        return 1
    cues = parse_srt(args.srt)
    print(f"{args.srt.name}: {len(cues)} cues")

    integrity = check_srt_integrity(cues)
    for problem in integrity:
        print(f"  ! {problem}")
    if integrity:
        print("  subtitle integrity: FAILED")
    else:
        print("  subtitle integrity: ok (numbering, ordering, no overlaps)")

    if args.propose:
        propose(cues)
        return 0 if not integrity else 1

    data = json.loads(args.json.read_text(encoding="utf-8"))
    block = data[args.lang]
    duration = args.duration or block.get("duration_seconds")
    print(f"  chapters: {len(block['chapters'])} marks from {args.json.name} [{args.lang}]")
    problems = check_chapters(block["chapters"], cues, duration)
    if problems:
        for problem in problems:
            print(f"  ! {problem}")
        print("  chapters: FAILED")
        return 1
    print("  chapters: ok — on cue boundaries, YouTube rules met")
    return 0 if not integrity else 1


if __name__ == "__main__":
    sys.exit(main())
