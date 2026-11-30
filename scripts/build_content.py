#!/usr/bin/env python3
"""Build the December 2026 Daily Bread Club bank from official BSB text."""
from __future__ import annotations

import csv
import json
import re
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BSB_PATH = Path("/tmp/bsb/bsb.txt")
CONTENT = ROOT / "content"
SITE = ROOT / "site"

# One short verse (or tight range) per December morning, plus one original sentence.
# Verse text is never authored here: it is copied verbatim from official BSB.
ENTRIES = [
    ("Lamentations 3:22-23", "Before this day asks anything of you, mercy has already arrived."),
    ("Matthew 6:11", "You do not have to stockpile tomorrow's grace; ask for enough bread for this morning."),
    ("Psalm 5:3", "A quiet plea at daybreak is not a small thing—it is how a heart learns to wait."),
    ("Psalm 90:14", "Let the first gift of the day be His kindness, and let joy have somewhere to stand."),
    ("Psalm 143:8", "If the path ahead is unclear, begin by listening for the love that meets you at dawn."),
    ("Psalm 30:5", "The night may have been long, but it does not get the last word."),
    ("Matthew 6:34", "Today is the only morning you have been given; let tomorrow wait its turn."),
    ("Psalm 118:24", "This date on the calendar is not an accident. Receive it, and let gladness have a little room."),
    ("Isaiah 26:3", "Peace is not something you have to manufacture; it is kept for the mind that stays with Him."),
    ("Philippians 4:6-7", "Name what is heavy, give thanks for what is true, and let peace stand guard where worry used to."),
    ("1 Peter 5:7", "You were never asked to carry it all alone; He already cares, including this."),
    ("Isaiah 41:10", "The God who calls you His own is not watching from a distance—He is holding you up."),
    ("Psalm 16:8", "Keep Him in view, and even a shaky morning can find its footing."),
    ("Joshua 1:9", "Courage is not the absence of trembling; it is remembering who goes with you."),
    ("Psalm 55:22", "Set the weight down. The One who asks you to trust Him also offers to hold what you cannot."),
    ("Isaiah 40:31", "Waiting is not wasted when it is waiting on the Lord; strength is on its way."),
    ("Psalm 119:105", "You do not need the whole map this morning—only the next faithful step, lit by His word."),
    ("Matthew 4:4", "Fill more than the body today; let a single true word be part of your meal."),
    ("Hosea 6:3", "As surely as the sun came up, He is not far. Press on to know Him one hour at a time."),
    ("John 1:5", "Whatever feels dark this morning has not put out the Light, and it will not."),
    ("Isaiah 60:1", "Lift your face. The light you need is not something you have to kindle first; it is already rising."),
    ("Luke 1:78-79", "The Dawn has a name, and He comes not to scold the dark but to guide your feet toward peace."),
    ("Isaiah 7:14", "You are not walking through December alone; God with us is not a slogan, it is a promise."),
    ("Luke 2:10-11", "The first word of Christmas was not “hurry” or “prove it,” but “do not be afraid.”"),
    ("Isaiah 9:6", "The child in the manger is also Counselor, Mighty God, and Prince of Peace—given, not earned."),
    ("John 1:14", "The Word did not stay far off. He made His dwelling here, close enough for an ordinary morning."),
    ("John 8:12", "If the days feel dim, you do not have to find your own flame; follow the One who is the light."),
    ("Matthew 11:28", "Weariness is not a failure. It is an invitation to come, and rest is not withheld."),
    ("Numbers 6:24-26", "May this blessing settle on you today—kept, graced, and given peace that does not depend on the news."),
    ("Isaiah 43:19", "The year is almost spent, but God is not out of ways; look for the stream you did not expect."),
    ("Hebrews 13:8", "Everything else on this last morning of the year may shift; He does not."),
]


def load_bsb(path: Path) -> dict[str, str]:
    raw = path.read_bytes().decode("utf-8-sig")
    verses: dict[str, str] = {}
    for line in raw.splitlines()[3:]:
        if not line.strip() or "\t" not in line:
            continue
        ref, text = line.split("\t", 1)
        verses[ref.strip()] = text.strip()
    return verses


def expand_ref(ref: str) -> list[str]:
    m = re.match(r"^(.+?)\s+(\d+):(\d+)(?:-(\d+))?$", ref)
    if not m:
        raise ValueError(f"Cannot parse ref: {ref}")
    book, chap, start, end = m.group(1), m.group(2), int(m.group(3)), m.group(4)
    last = int(end) if end else start
    if last < start:
        raise ValueError(f"Bad range: {ref}")
    return [f"{book} {chap}:{n}" for n in range(start, last + 1)]


def verse_text(bsb: dict[str, str], ref: str) -> str:
    parts = []
    for r in expand_ref(ref):
        if r not in bsb:
            raise KeyError(f"Missing official BSB verse: {r}")
        parts.append(bsb[r])
    return " ".join(parts)


def main() -> None:
    bsb = load_bsb(BSB_PATH)
    assert len(ENTRIES) == 31, len(ENTRIES)
    days = []
    start = date(2026, 12, 1)
    for i, (ref, encouragement) in enumerate(ENTRIES):
        d = start + timedelta(days=i)
        text = verse_text(bsb, ref)
        # Guard: encouragement must not accidentally contain the verse.
        if text in encouragement:
            raise SystemExit(f"Encouragement repeats verse text for {ref}")
        days.append(
            {
                "date": d.isoformat(),
                "weekday": d.strftime("%A"),
                "ref": ref,
                "text": text,
                "encouragement": encouragement,
                "citation": "BSB",
            }
        )

    payload = {
        "month": "2026-12",
        "timezone": "America/Chicago",
        "translation": "Berean Standard Bible",
        "citation": "BSB",
        "source": "Official Berean Standard Bible text at https://bereanbible.com/bsb.txt, dedicated to the public domain. Wording in this bank was copied verbatim and verified against that file on November 29, 2026.",
        "note": "Each encouragement line is original to Daily Bread Club and is not Scripture.",
        "days": days,
    }

    CONTENT.mkdir(exist_ok=True)
    SITE.mkdir(exist_ok=True)
    json_path = CONTENT / "december-2026.json"
    csv_path = CONTENT / "december-2026.csv"
    js_path = SITE / "days.js"

    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    with csv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["date", "weekday", "ref", "text", "encouragement", "citation"],
        )
        w.writeheader()
        w.writerows(days)

    js = (
        "/* December 2026 Daily Bread Club bank.\n"
        "   Verse text is the Berean Standard Bible (BSB), public domain,\n"
        "   verified against https://bereanbible.com/bsb.txt on November 29, 2026.\n"
        "   Encouragement lines are original and are not Scripture. */\n"
        "window.DAYS = "
        + json.dumps(payload, ensure_ascii=False, indent=2)
        + ";\n"
    )
    js_path.write_text(js, encoding="utf-8")

    # Re-verify every stored text against official BSB.
    for day in days:
        expected = verse_text(bsb, day["ref"])
        if day["text"] != expected:
            raise SystemExit(f"Mismatch after write: {day['ref']}")

    print(f"Wrote {len(days)} days")
    for day in days:
        print(f"{day['date']}  {day['ref']:<24}  {len(day['text']):3d} chars")


if __name__ == "__main__":
    main()
