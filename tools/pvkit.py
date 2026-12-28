#!/usr/bin/env python3
"""pvkit — small, inspectable utilities for a hand-drawn lyric PV production.

No network, no telemetry, no model calls.  Standard library only, except the
optional ``sheet`` command, which uses Pillow to render an animatic board.

Examples
--------
  python tools/pvkit.py beatgrid --duration 302 --bpm 128 --fps 24 --out beats.csv
  python tools/pvkit.py lrc2csv --input lyrics.lrc --out lyrics.csv
  python tools/pvkit.py validate --plan examples/showcase-plan.json --duration 12
  python tools/pvkit.py sheet --plan examples/showcase-plan.json --out board.jpg
  python tools/pvkit.py ae-lint path/to/build.jsx
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
import statistics
import sys
import unicodedata
from collections import OrderedDict
from pathlib import Path
from typing import Any, Iterable

VERSION = "0.2.0"
REQUIRED_TEXT_FIELDS = ("id", "act", "picture", "motion", "transition", "event")
SAMPLE_RATE_HINT = "use the actual audio and a measured BPM; do not trust a guessed tempo"
SHORT_CUT_MAX_S = 1.9  # the fast-cut band in the v2 direction: <=1.9s; 2.1–3.0s breath, 3.1s+ hold


def configure_stdout() -> None:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def fail(message: str, code: int = 2) -> int:
    print(f"pvkit: {message}", file=sys.stderr)
    return code


def read_text(path: str | Path) -> str:
    data = Path(path).read_bytes()
    for encoding in ("utf-8-sig", "utf-8", "gb18030"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


def write_text(path: str | Path, text: str) -> None:
    Path(path).write_text(text, encoding="utf-8", newline="\n")


def timecode(seconds: float, fps: float = 24.0) -> str:
    """HH:MM:SS.mmm, rounded to milliseconds (human-readable logs)."""
    ms = max(0, int(round(seconds * 1000)))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"


def frame_number(seconds: float, fps: float) -> int:
    return max(0, int(round(seconds * fps)))


def visible_chars(text: str) -> int:
    """Count letters/numbers only.  Spaces, kana punctuation and symbols do not cost a read."""
    return sum(1 for ch in text if unicodedata.category(ch)[0] in ("L", "N"))


def parse_time_to_seconds(stamp: str) -> float:
    raw = stamp.strip().replace("：", ":")
    match = re.fullmatch(r"(?:(\d+):)?(\d{1,3}):(\d{1,2}(?:[.:]\d+)?)", raw)
    if not match:
        raise ValueError(f"invalid LRC timestamp: {stamp!r}")
    hours = int(match.group(1) or 0)
    minutes = int(match.group(2))
    seconds = float(match.group(3).replace(":", "."))
    if seconds >= 60 or minutes >= 60:
        raise ValueError(f"invalid LRC timestamp: {stamp!r}")
    return hours * 3600 + minutes * 60 + seconds


def palette_colors(raw: list[str] | None) -> list[tuple[int, int, int]]:
    result: list[tuple[int, int, int]] = []
    for item in raw or []:
        value = item.strip().lstrip("#")
        if len(value) == 3:
            value = "".join(ch * 2 for ch in value)
        if len(value) != 6 or any(ch not in "0123456789abcdefABCDEF" for ch in value):
            continue
        result.append(tuple(int(value[i : i + 2], 16) for i in (0, 2, 4)))  # type: ignore[arg-type]
    return result


# ──────────────────────────────────────────────────────────────────────────────
# beatgrid
# ──────────────────────────────────────────────────────────────────────────────


def build_grid(
    duration: float,
    bpm: float,
    offset: float,
    fps: float,
    beats_per_bar: int,
    subdivision: int,
) -> list[dict[str, Any]]:
    if duration <= 0 or bpm <= 0 or fps <= 0 or beats_per_bar <= 0:
        raise ValueError("duration, bpm, fps and beats-per-bar must be positive")
    if subdivision not in (1, 2, 4):
        raise ValueError("subdivision must be 1, 2 or 4")
    beat_period = 60.0 / bpm
    tick_period = beat_period / subdivision
    # First tick at or after 0 s.  Fractional beat offsets are useful when the
    # first downbeat is half a beat into the supplied excerpt.
    first_i = math.ceil((0.0 - offset) / tick_period - 1e-9)
    rows: list[dict[str, Any]] = []
    i = first_i
    while True:
        seconds = offset + i * tick_period
        if seconds >= duration - 1e-9:
            break
        if seconds < -1e-9:
            i += 1
            continue
        seconds = max(0.0, seconds)
        beat_index, sub = divmod(i, subdivision)
        bar_index, beat_in_bar0 = divmod(beat_index, beats_per_bar)
        main = sub == 0
        downbeat = main and beat_in_bar0 == 0
        if downbeat:
            role, strength = "downbeat", 1.0
        elif main:
            role, strength = "beat", 0.72
        else:
            role = "eighth" if subdivision == 2 or sub % 2 == 0 else "sixteenth"
            strength = 0.36 if role == "eighth" else 0.22
        rows.append(
            {
                "tick": len(rows),
                "beat_index": beat_index,
                "subdivision": sub,
                "bar": bar_index + 1,
                "beat_in_bar": beat_in_bar0 + 1,
                "time_s": f"{seconds:.6f}",
                "timecode": timecode(seconds),
                "frame": frame_number(seconds, fps),
                "role": role,
                "strength": f"{strength:.2f}",
                "downbeat": "TRUE" if downbeat else "FALSE",
            }
        )
        i += 1
        if len(rows) > 1_000_000:
            raise ValueError("grid would exceed one million ticks; check bpm/duration")
    return rows


def cmd_beatgrid(args: argparse.Namespace) -> int:
    try:
        rows = build_grid(
            args.duration, args.bpm, args.offset, args.fps, args.beats_per_bar, args.subdivision
        )
    except ValueError as exc:
        return fail(str(exc))
    if not rows:
        return fail("no grid ticks fell inside the requested duration")
    if args.out.lower().endswith(".json"):
        write_text(
            args.out,
            json.dumps(
                {
                    "bpm": args.bpm,
                    "offset": args.offset,
                    "fps": args.fps,
                    "beats_per_bar": args.beats_per_bar,
                    "subdivision": args.subdivision,
                    "note": SAMPLE_RATE_HINT,
                    "ticks": rows,
                },
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
        )
    else:
        with open(args.out, "w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
    print(f"wrote {args.out} — {len(rows)} ticks, {rows[-1]['bar']} bars at {args.bpm:g} BPM")
    print(f"note: {SAMPLE_RATE_HINT}")
    return 0


# ──────────────────────────────────────────────────────────────────────────────
# lrc2csv
# ──────────────────────────────────────────────────────────────────────────────


def parse_lrc(text: str) -> list[dict[str, Any]]:
    stamp = re.compile(r"\[(\d{1,2}:\d{1,2}(?:[.:]\d{1,3})?)\]")
    rows: list[dict[str, Any]] = []
    order = 0
    for raw_line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        matches = list(stamp.finditer(raw_line))
        if not matches:
            continue
        lyric = raw_line[matches[-1].end() :].strip()
        # Strip enhanced-LRC word offsets such as <00:12.34>.
        lyric = re.sub(r"<\d{1,2}:\d{1,2}(?:[.:]\d{1,3})?>", "", lyric).strip()
        if not lyric:
            continue
        for match in matches:
            try:
                seconds = parse_time_to_seconds(match.group(1))
            except ValueError:
                continue
            rows.append({"time_s": seconds, "text": lyric, "order": order})
            order += 1
    rows.sort(key=lambda row: (row["time_s"], row["order"]))
    return rows


def cmd_lrc2csv(args: argparse.Namespace) -> int:
    try:
        raw = read_text(args.input)
    except OSError as exc:
        return fail(str(exc))
    rows = parse_lrc(raw)
    if not rows:
        return fail("no timed lyric lines found")
    output_rows: list[dict[str, Any]] = []
    for index, row in enumerate(rows):
        chars = visible_chars(row["text"])
        minimum = chars / args.max_cps
        if index + 1 < len(rows):
            available = max(0.0, rows[index + 1]["time_s"] - row["time_s"])
            status = "OK" if available + 1e-9 >= minimum else "TIGHT"
            available_text = f"{available:.3f}"
        else:
            available_text, status = "", "LAST"
        output_rows.append(
            {
                "index": index + 1,
                "time_s": f"{row['time_s']:.3f}",
                "timecode": timecode(row["time_s"]),
                "text": row["text"],
                "visible_chars": chars,
                "min_read_s": f"{minimum:.3f}",
                "available_s": available_text,
                "read_status": status,
            }
        )
    with open(args.out, "w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(output_rows[0].keys()))
        writer.writeheader()
        writer.writerows(output_rows)
    tight = sum(1 for row in output_rows if row["read_status"] == "TIGHT")
    print(f"wrote {args.out} — {len(output_rows)} lines, {tight} tight at {args.max_cps:g} chars/s")
    return 0


# ──────────────────────────────────────────────────────────────────────────────
# validate
# ──────────────────────────────────────────────────────────────────────────────


def _as_list(payload: Any) -> tuple[list[Any], dict[str, Any]]:
    if isinstance(payload, list):
        return payload, {}
    if isinstance(payload, dict) and isinstance(payload.get("shots"), list):
        meta = {key: value for key, value in payload.items() if key != "shots"}
        return payload["shots"], meta
    raise ValueError("plan must be a JSON list, a JSON object with 'shots', or a CSV with a header")


def load_plan(path: str | Path) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    file_path = Path(path)
    raw = read_text(file_path)
    if file_path.suffix.lower() == ".csv":
        rows: list[Any] = list(csv.DictReader(raw.splitlines()))
        return _as_list(rows)
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: invalid JSON ({exc})") from exc
    return _as_list(payload)


def validate_plan(
    shots: list[dict[str, Any]],
    duration: float | None = None,
    max_cps: float = 7.0,
    max_shot: float = 12.0,
    allow_gaps: bool = False,
    tolerance: float = 0.001,
) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    normalized: list[dict[str, Any]] = []
    if not shots:
        errors.append("plan has no shots")

    for index, raw in enumerate(shots):
        label = f"shot[{index}]"
        if not isinstance(raw, dict):
            errors.append(f"{label}: expected an object/row")
            continue
        shot = dict(raw)
        sid = str(shot.get("id", "")).strip()
        if sid:
            label = sid
        else:
            errors.append(f"{label}: missing id")
        for field in REQUIRED_TEXT_FIELDS:
            if not str(shot.get(field, "")).strip():
                errors.append(f"{label}: missing or empty '{field}'")
        try:
            start = float(shot.get("start_s", shot.get("start", "")))
            end = float(shot.get("end_s", shot.get("end", "")))
        except (TypeError, ValueError):
            errors.append(f"{label}: start_s/end_s must be numbers")
            continue
        if not (math.isfinite(start) and math.isfinite(end)):
            errors.append(f"{label}: start_s/end_s must be finite")
            continue
        if start < 0:
            errors.append(f"{label}: starts before zero ({start:.3f}s)")
        length = end - start
        if length <= 0:
            errors.append(f"{label}: duration must be positive (end_s <= start_s)")
            continue
        lyric = str(shot.get("lyric", "")).strip()
        chars = visible_chars(lyric)
        cps = chars / length if chars else None
        if chars and length + 1e-9 < chars / max_cps:
            errors.append(
                f"{label}: lyric needs {chars / max_cps:.2f}s at {max_cps:g} cps, "
                f"but shot is {length:.2f}s ({chars} visible chars)"
            )
        intent = str(shot.get("intent", "")).strip().lower()
        if length > max_shot + 1e-9:
            message = f"{label}: {length:.2f}s exceeds the {max_shot:g}s shot limit; add a cut or motion event"
            if intent in {"hold", "breath", "ambient"}:
                warnings.append(message + f" (allowed by intent={intent})")
            else:
                errors.append(message)
        try:
            entry = start if "start_s" in shot else shot.get("start")
            exit_ = end if "end_s" in shot else shot.get("end")
            normalized.append(
                {
                    "id": sid or f"shot-{index + 1:02d}",
                    "act": str(shot.get("act", "")).strip(),
                    "start_s": start,
                    "end_s": end,
                    "duration_s": length,
                    "lyric": lyric,
                    "visible_chars": chars,
                    "cps": cps,
                    "intent": intent,
                    "picture": str(shot.get("picture", "")).strip(),
                    "event": str(shot.get("event", "")).strip(),
                    "motion": str(shot.get("motion", "")).strip(),
                    "transition": str(shot.get("transition", "")).strip(),
                    "start": entry,
                    "end": exit_,
                }
            )
        except Exception:
            # The validation messages above already explain malformed timing.
            continue

    ids: dict[str, int] = {}
    for shot in normalized:
        ids[shot["id"]] = ids.get(shot["id"], 0) + 1
    for sid, count in ids.items():
        if count > 1:
            errors.append(f"duplicate shot id: {sid} ({count} times)")

    normalized.sort(key=lambda item: (item["start_s"], item["end_s"]))
    if normalized:
        if normalized[0]["start_s"] > tolerance and not allow_gaps:
            errors.append(f"timeline starts at {normalized[0]['start_s']:.3f}s instead of 0")
        for previous, current in zip(normalized, normalized[1:]):
            if current["start_s"] < previous["end_s"] - tolerance:
                errors.append(
                    f"overlap: {previous['id']} ends {previous['end_s']:.3f}s, "
                    f"{current['id']} starts {current['start_s']:.3f}s"
                )
            elif current["start_s"] > previous["end_s"] + tolerance:
                message = (
                    f"gap: {previous['end_s']:.3f}s → {current['start_s']:.3f}s "
                    f"({current['start_s'] - previous['end_s']:.3f}s) before {current['id']}"
                )
                (warnings if allow_gaps else errors).append(message)
        if duration is not None:
            if duration <= 0:
                errors.append("--duration must be positive")
            else:
                tail = duration - normalized[-1]["end_s"]
                if abs(tail) > 0.05:
                    message = f"timeline covers {normalized[-1]['end_s']:.3f}s of the {duration:.3f}s audio ({tail:+.3f}s tail)"
                    (warnings if allow_gaps else errors).append(message)

    acts: "OrderedDict[str, dict[str, Any]]" = OrderedDict()
    for shot in normalized:
        act = shot["act"] or "(unassigned)"
        bucket = acts.setdefault(act, {"shots": 0, "duration_s": 0.0})
        bucket["shots"] += 1
        bucket["duration_s"] += shot["duration_s"]
    for bucket in acts.values():
        bucket["duration_s"] = round(bucket["duration_s"], 3)
    lengths = [shot["duration_s"] for shot in normalized]
    read_shots = [shot for shot in normalized if shot["cps"] is not None]
    short_shots = [shot for shot in normalized if shot["duration_s"] <= SHORT_CUT_MAX_S + 1e-9]
    breath_shots = [shot for shot in normalized if shot["cps"] is None and shot["duration_s"] >= 0.6 - 1e-9]
    metrics = {
        "shot_count": len(normalized),
        "total_duration_s": round(max((s["end_s"] for s in normalized), default=0.0) - min((s["start_s"] for s in normalized), default=0.0), 3),
        "avg_shot_s": round(sum(lengths) / len(lengths), 3) if lengths else 0.0,
        "min_shot_s": round(min(lengths), 3) if lengths else 0.0,
        "max_shot_s": round(max(lengths), 3) if lengths else 0.0,
        "max_cps_seen": round(max((s["cps"] for s in read_shots), default=0.0), 3),
        "avg_cps": round(sum(s["cps"] for s in read_shots) / len(read_shots), 3) if read_shots else 0.0,
        "median_shot_s": round(statistics.median(lengths), 3) if lengths else 0.0,
        "short_shot_count": len(short_shots),
        "short_shot_share": round(len(short_shots) / len(normalized), 3) if normalized else 0.0,
        "breath_count": len(breath_shots),
        "breath_total_s": round(sum(shot["duration_s"] for shot in breath_shots), 3),
        "longest_no_lyric_s": round(max((shot["duration_s"] for shot in normalized if shot["cps"] is None), default=0.0), 3),
        "acts": acts,
    }
    return {
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "metrics": metrics,
        "shots": normalized,
    }


def cmd_validate(args: argparse.Namespace) -> int:
    try:
        shots, _meta = load_plan(args.plan)
        report = validate_plan(
            shots,
            duration=args.duration,
            max_cps=args.max_cps,
            max_shot=args.max_shot_s,
            allow_gaps=args.allow_gaps,
        )
    except (OSError, ValueError) as exc:
        return fail(str(exc))
    if args.report:
        write_text(args.report, json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    m = report["metrics"]
    print(
        f"{'PASS' if report['ok'] else 'FAIL'}  {m['shot_count']} shots · "
        f"{m['total_duration_s']:.2f}s · avg {m['avg_shot_s']:.2f}s · "
        f"range {m['min_shot_s']:.2f}–{m['max_shot_s']:.2f}s · "
        f"max read {m['max_cps_seen']:.2f} chars/s"
    )
    print(
        f"  rhythm: median {m['median_shot_s']:.2f}s · "
        f"{m['short_shot_count']} short cuts ({m['short_shot_share']:.0%}) · "
        f"{m['breath_count']} no-lyric breaths totalling {m['breath_total_s']:.2f}s"
    )
    for act, stats in m["acts"].items():
        print(f"  {act}: {stats['shots']} shots, {stats['duration_s']:.2f}s")
    for warning in report["warnings"]:
        print(f"  WARN  {warning}")
    for error in report["errors"]:
        print(f"  ERROR {error}")
    if args.report:
        print(f"report → {args.report}")
    return 0 if report["ok"] else 1


# ──────────────────────────────────────────────────────────────────────────────
# sheet
# ──────────────────────────────────────────────────────────────────────────────


def _load_font(size: int, bold: bool = False, mono: bool = False) -> Any:
    from PIL import ImageFont

    if mono:
        candidates = ["C:/Windows/Fonts/consolab.ttf" if bold else "C:/Windows/Fonts/consola.ttf"]
    else:
        candidates = [
            "C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc",
            "C:/Windows/Fonts/simhei.ttf",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc" if bold else "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
            "/System/Library/Fonts/PingFang.ttc",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size=size)
        except OSError:
            continue
    return ImageFont.load_default()


def _fit_text(draw: Any, text: str, font: Any, max_width: int) -> str:
    if draw.textlength(text, font=font) <= max_width:
        return text
    ellipsis = "…"
    out = ""
    for ch in text:
        if draw.textlength(out + ch + ellipsis, font=font) > max_width:
            break
        out += ch
    return (out.rstrip() or text[:1]) + ellipsis


def _wrap_text(draw: Any, text: str, font: Any, max_width: int, max_lines: int = 2) -> list[str]:
    lines: list[str] = []
    current = ""
    closing = "，。；：、！？）】》」』…,.!?;:)"
    truncated = False
    for ch in str(text).replace("\n", " "):
        if draw.textlength(current + ch, font=font) <= max_width:
            current += ch
            continue
        if not current:
            continue
        # Keep closing punctuation attached to its preceding glyph even when it
        # exceeds the measure by a few pixels. Starting a line with "。" looks
        # much worse than a slightly soft right edge.
        if ch in closing:
            current += ch
            continue
        lines.append(current.rstrip())
        current = ch.lstrip()
        if len(lines) >= max_lines:
            truncated = True
            break
    if current and len(lines) < max_lines:
        lines.append(current.rstrip())
    if not lines:
        return [""]
    if truncated and lines:
        # If characters were cut, replace the tail of the final line with one ellipsis.
        tail = lines[-1]
        while tail and draw.textlength(tail + "…", font=font) > max_width:
            tail = tail[:-1]
        lines[-1] = tail.rstrip() + "…"
    return lines


def _gradient(size: tuple[int, int], left: tuple[int, int, int], right: tuple[int, int, int]) -> Any:
    from PIL import Image

    width, height = size
    base = Image.new("RGB", size, left)
    pixels = base.load()
    for y in range(height):
        t = y / max(1, height - 1)
        row = tuple(int(left[i] * (1 - t) + right[i] * t) for i in range(3))
        for x in range(width):
            pixels[x, y] = row
    return base


def _cover_image(source: Path, target: tuple[int, int]) -> Any:
    from PIL import Image, ImageOps

    image = Image.open(source).convert("RGB")
    return ImageOps.fit(image, target, method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))


def _placeholder(size: tuple[int, int], shot: dict[str, Any], colors: list[tuple[int, int, int]], index: int) -> Any:
    from PIL import Image, ImageDraw

    width, height = size
    if len(colors) >= 2:
        left, right = colors[index % len(colors)], colors[(index + 1) % len(colors)]
    else:
        palette = [(32, 36, 60), (65, 47, 78), (121, 67, 88), (156, 92, 79), (36, 65, 76), (84, 101, 91)]
        left, right = palette[index % len(palette)], palette[(index + 2) % len(palette)]
    image = _gradient(size, left, right)
    draw = ImageDraw.Draw(image, "RGBA")
    for j in range(6):
        x = int(width * (0.10 + 0.15 * j) + index * 23) % (width + 180) - 90
        draw.line([(x, height), (x + int(width * 0.32), 0)], fill=(255, 255, 255, 22), width=max(2, width // 170))
    watermark_font = _load_font(max(72, int(width * 0.24)), bold=True, mono=True)
    label_font = _load_font(max(14, int(width * 0.032)), bold=True, mono=True)
    label = f"ART PLACEHOLDER  /  {shot.get('id', ''):>4}"
    draw.text((int(width * 0.06), int(height * 0.86)), label, font=label_font, fill=(255, 255, 255, 190))
    draw.text(
        (width // 2, height // 2),
        str(shot.get("id", "—")),
        font=watermark_font,
        fill=(255, 255, 255, 55),
        anchor="mm",
    )
    return image


def render_sheet(
    shots: list[dict[str, Any]],
    meta: dict[str, Any],
    out: str | Path,
    assets_dir: str | Path | None = None,
    cols: int = 3,
    card_w: int = 560,
    fps: float = 24.0,
    title: str | None = None,
    subtitle: str | None = None,
) -> tuple[int, int]:
    try:
        from PIL import Image, ImageDraw
    except ImportError as exc:  # pragma: no cover - depends on local Pillow
        raise RuntimeError("the 'sheet' command needs Pillow: python -m pip install Pillow") from exc
    if not shots:
        raise ValueError("cannot render an empty plan")
    if cols < 1 or cols > 6:
        raise ValueError("cols must be between 1 and 6")
    if card_w < 260 or card_w > 1200:
        raise ValueError("card-w must be between 260 and 1200")
    try:
        normalized_shots = []
        for index, raw in enumerate(shots):
            shot = dict(raw)
            shot["start_s"] = float(shot.get("start_s", shot.get("start", 0)))
            shot["end_s"] = float(shot.get("end_s", shot.get("end", 0)))
            shot.setdefault("id", f"{index + 1:02d}")
            normalized_shots.append(shot)
        normalized_shots.sort(key=lambda s: (s["start_s"], s["end_s"]))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"invalid shot data: {exc}") from exc

    k = card_w / 560.0
    gap = int(28 * k)
    margin = int(64 * k)
    img_h = int(round(card_w * 9 / 16))
    caption_h = int(138 * k)
    row_step = img_h + caption_h + int(20 * k)
    rows = math.ceil(len(normalized_shots) / cols)
    header_h = int(222 * k)
    footer_h = int(86 * k)
    width = margin * 2 + cols * card_w + (cols - 1) * gap
    height = header_h + rows * row_step - int(20 * k) + footer_h

    bg = (14, 15, 24)
    ink = (242, 236, 224)
    muted = (151, 154, 170)
    accent = (255, 198, 88)
    cyan = (102, 226, 224)
    pink = (242, 112, 150)
    board = Image.new("RGB", (width, height), bg)
    draw = ImageDraw.Draw(board, "RGBA")

    # Header
    draw.rectangle((margin, int(38 * k), margin + int(42 * k), int(44 * k)), fill=cyan)
    kicker = str(meta.get("kicker") or "KAF / HAND-DRAWN PV  ·  ANIMATIC CONTACT SHEET")
    draw.text((margin + int(58 * k), int(30 * k)), kicker, font=_load_font(int(17 * k), mono=True), fill=cyan)
    title_text = title or str(meta.get("title") or "手书分镜 · ANIMATIC BOARD")
    draw.text((margin, int(58 * k)), title_text, font=_load_font(int(54 * k), bold=True), fill=ink)
    subtitle_text = subtitle or str(meta.get("subtitle") or "先看节奏，再谈画力。每一格都要有动作、有事件、有停顿。")
    draw.text((margin, int(134 * k)), subtitle_text, font=_load_font(int(21 * k)), fill=(214, 209, 201))
    total_s = max((s["end_s"] for s in normalized_shots), default=0.0) - min((s["start_s"] for s in normalized_shots), default=0.0)
    stats = f"{len(normalized_shots)} SHOTS   /   {total_s:.2f} SEC   /   {fps:g} FPS"
    stats_font = _load_font(int(17 * k), bold=True, mono=True)
    draw.text((width - margin, int(48 * k)), stats, font=stats_font, fill=muted, anchor="ra")
    draw.line((margin, int(183 * k), width - margin, int(183 * k)), fill=(58, 61, 82), width=max(1, int(k)))

    all_colors = palette_colors([str(c) for c in meta.get("palette", [])])
    asset_root = Path(assets_dir) if assets_dir else None
    for index, shot in enumerate(normalized_shots):
        col, row = index % cols, index // cols
        x = margin + col * (card_w + gap)
        y = header_h + row * row_step

        image = None
        candidates: list[Path] = []
        if str(shot.get("image", "")).strip():
            explicit = Path(str(shot["image"]))
            candidates.append(explicit if explicit.is_absolute() else (asset_root or Path(".")) / explicit)
        if asset_root:
            for suffix in (".jpg", ".jpeg", ".png", ".webp"):
                candidates.append(asset_root / f"{shot['id']}{suffix}")
        for candidate in candidates:
            if candidate.is_file():
                image = _cover_image(candidate, (card_w, img_h))
                break
        if image is None:
            shot_colors = palette_colors([str(c) for c in shot.get("palette", [])]) or all_colors
            image = _placeholder((card_w, img_h), shot, shot_colors, index)

        board.paste(image, (x, y))
        overlay = Image.new("RGBA", (card_w, img_h), (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay, "RGBA")
        # Soft lower gradient so the timecode stays legible on any still.
        for j in range(int(84 * k)):
            alpha = int(145 * (j / max(1, int(84 * k))) ** 1.5)
            od.line((0, img_h - int(84 * k) + j, card_w, img_h - int(84 * k) + j), fill=(8, 10, 17, alpha))
        board.paste(Image.alpha_composite(board.crop((x, y, x + card_w, y + img_h)).convert("RGBA"), overlay).convert("RGB"), (x, y))
        draw = ImageDraw.Draw(board, "RGBA")
        # The pill uses a Latin monospace face; keep it to ASCII so localized
        # act titles never render as tofu boxes. The lyric just below carries
        # the language-specific content.
        intent = str(shot.get("intent", "")).strip().lower()
        pill = f"{index + 1:02d}  {shot.get('id', '—')}"
        if intent:
            pill += f"  ·  {intent.upper()}"
        pill_font = _load_font(int(17 * k), bold=True, mono=True)
        pill_w = int(draw.textlength(pill, font=pill_font)) + int(24 * k)
        draw.rounded_rectangle((x + int(18 * k), y + int(16 * k), x + int(18 * k) + pill_w, y + int(50 * k)), radius=int(17 * k), fill=(10, 12, 20, 205))
        draw.text((x + int(30 * k), y + int(21 * k)), pill, font=pill_font, fill=accent)
        stamp = f"{shot['start_s']:.2f} – {shot['end_s']:.2f}s"
        stamp_font = _load_font(int(17 * k), bold=True, mono=True)
        stamp_w = int(draw.textlength(stamp, font=stamp_font)) + int(24 * k)
        draw.rounded_rectangle((x + card_w - int(18 * k) - stamp_w, y + int(16 * k), x + card_w - int(18 * k), y + int(50 * k)), radius=int(17 * k), fill=(10, 12, 20, 205))
        draw.text((x + card_w - int(30 * k), y + int(21 * k)), stamp, font=stamp_font, fill=ink, anchor="ra")

        cy = y + img_h + int(12 * k)
        lyric = str(shot.get("lyric", "")).strip() or "—  无歌词 / 呼吸拍  —"
        lyric_font = _load_font(int(26 * k), bold=True)
        draw.text((x, cy), _fit_text(draw, lyric, lyric_font, card_w), font=lyric_font, fill=ink)
        info_font = _load_font(int(17 * k))
        info = f"动：{shot.get('motion', '—')}    转：{shot.get('transition', '—')}"
        lines = _wrap_text(draw, info, info_font, card_w, max_lines=2)
        for line_no, line in enumerate(lines):
            draw.text((x, cy + int(40 * k) + line_no * int(24 * k)), line, font=info_font, fill=muted)
        # accent tick under each card
        draw.rectangle((x, cy + caption_h - int(4 * k), x + int(72 * k), cy + caption_h - int(1 * k)), fill=[pink, accent, cyan][index % 3])

    # Footer
    fy = height - footer_h + int(12 * k)
    draw.line((margin, fy, width - margin, fy), fill=(58, 61, 82), width=max(1, int(k)))
    foot_left = "ROUGH BOARD FIRST  ·  native AE comes after the cut reads"
    draw.text((margin, fy + int(20 * k)), foot_left, font=_load_font(int(16 * k), mono=True), fill=muted)
    foot_right = "pvkit.py  /  KAF HAND-DRAWN PV"
    draw.text((width - margin, fy + int(20 * k)), foot_right, font=_load_font(int(16 * k), mono=True), fill=cyan, anchor="ra")
    output = Path(out)
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.suffix.lower() in (".jpg", ".jpeg"):
        board.save(output, quality=92, subsampling=0)
    else:
        board.save(output)
    return width, height


def cmd_sheet(args: argparse.Namespace) -> int:
    try:
        shots, meta = load_plan(args.plan)
        width, height = render_sheet(
            shots,
            meta,
            args.out,
            assets_dir=args.assets,
            cols=args.cols,
            card_w=args.card_w,
            fps=args.fps,
            title=args.title,
            subtitle=args.subtitle,
        )
    except (OSError, ValueError, RuntimeError) as exc:
        return fail(str(exc))
    print(f"wrote {args.out} — {width}×{height}, {len(shots)} cards")
    return 0


# ──────────────────────────────────────────────────────────────────────────────
# ae-lint
# ──────────────────────────────────────────────────────────────────────────────


def strip_js_strings_comments(source: str) -> str:
    """Blank comments/string literals while retaining newlines and offsets."""
    out = list(source)
    i, n = 0, len(source)
    state = "code"
    quote = ""
    while i < n:
        ch = source[i]
        nxt = source[i + 1] if i + 1 < n else ""
        if state == "code":
            if ch == "/" and nxt == "/":
                out[i] = out[i + 1] = " "
                state, i = "line_comment", i + 2
                continue
            if ch == "/" and nxt == "*":
                out[i] = out[i + 1] = " "
                state, i = "block_comment", i + 2
                continue
            if ch in ("'", '"', "`"):
                quote, state = ch, "string"
                out[i] = " "
                i += 1
                continue
            i += 1
            continue
        if state == "line_comment":
            if ch in "\r\n":
                state = "code"
            else:
                out[i] = " "
            i += 1
            continue
        if state == "block_comment":
            if ch == "*" and nxt == "/":
                out[i] = out[i + 1] = " "
                state, i = "code", i + 2
                continue
            if ch not in "\r\n":
                out[i] = " "
            i += 1
            continue
        if state == "string":
            if ch == "\\":
                if ch not in "\r\n":
                    out[i] = " "
                if i + 1 < n:
                    out[i + 1] = " " if nxt not in "\r\n" else nxt
                i += 2
                continue
            if ch == quote:
                state = "code"
            if ch not in "\r\n":
                out[i] = " "
            i += 1
            continue
    return "".join(out)


AE_BANNED_PATTERNS = (
    ("auto-quit", re.compile(r"\bapp\s*\.\s*(?:quit|exitAfterLaunch|exit)\s*\(")),
)
KILL_AFTERFX_RE = re.compile(
    r"\b(?:taskkill(?:\.exe)?|Stop-Process|pkill|killall)\b[^\r\n\"']*(?:AfterFX|afterfx)",
    re.IGNORECASE,
)


def strip_js_comments_only(source: str) -> str:
    """Blank JS comments only; string literals remain so shell commands can be inspected."""
    out = list(source)
    i, n = 0, len(source)
    state = "code"
    quote = ""
    while i < n:
        ch = source[i]
        nxt = source[i + 1] if i + 1 < n else ""
        if state == "code":
            if ch == "/" and nxt == "/":
                out[i] = out[i + 1] = " "
                state, i = "line_comment", i + 2
                continue
            if ch == "/" and nxt == "*":
                out[i] = out[i + 1] = " "
                state, i = "block_comment", i + 2
                continue
            if ch in ("'", '"', "`"):
                quote, state = ch, "string"
            i += 1
            continue
        if state == "line_comment":
            if ch in "\r\n":
                state = "code"
            else:
                out[i] = " "
            i += 1
            continue
        if state == "block_comment":
            if ch == "*" and nxt == "/":
                out[i] = out[i + 1] = " "
                state, i = "code", i + 2
                continue
            if ch not in "\r\n":
                out[i] = " "
            i += 1
            continue
        if state == "string":
            if ch == "\\":
                i += 2
                continue
            if ch == quote:
                state = "code"
            i += 1
            continue
    return "".join(out)


def lint_ae_source(source: str, name: str = "<string>") -> list[dict[str, Any]]:
    stripped = strip_js_strings_comments(source)
    findings: list[dict[str, Any]] = []
    for rule, pattern in AE_BANNED_PATTERNS:
        for match in pattern.finditer(stripped):
            line = stripped.count("\n", 0, match.start()) + 1
            raw_line = source.splitlines()[line - 1].strip() if source.splitlines() else ""
            findings.append({"file": name, "line": line, "rule": rule, "text": raw_line})
    # Process-kill commands live inside a string passed to callSystem().  Keep
    # strings for this pass, and only inspect callSystem-bearing lines to
    # avoid flagging an ordinary note that happens to mention taskkill.
    comment_free = strip_js_comments_only(source)
    for line_number, line in enumerate(comment_free.splitlines(), start=1):
        if "callSystem" in line and KILL_AFTERFX_RE.search(line):
            raw_line = source.splitlines()[line_number - 1].strip() if source.splitlines() else ""
            findings.append({"file": name, "line": line_number, "rule": "kill-afterfx", "text": raw_line})
    findings.sort(key=lambda item: (item["line"], item["rule"]))
    return findings


def cmd_ae_lint(args: argparse.Namespace) -> int:
    files: list[Path] = []
    missing: list[str] = []
    for raw in args.paths:
        path = Path(raw)
        if path.is_dir():
            files.extend(sorted(p for p in path.rglob("*.jsx") if p.is_file()))
        elif path.is_file():
            files.append(path)
        else:
            missing.append(raw)
    all_findings: list[dict[str, Any]] = []
    for file_path in files:
        try:
            findings = lint_ae_source(read_text(file_path), str(file_path))
        except OSError as exc:
            print(f"ERROR {file_path}: {exc}", file=sys.stderr)
            return 2
        all_findings.extend(findings)
    for missing_path in missing:
        print(f"missing: {missing_path}", file=sys.stderr)
    if missing:
        return 2
    if not files:
        print("no .jsx files found")
        return 0
    for finding in all_findings:
        print(f"{finding['file']}:{finding['line']}  [{finding['rule']}]  {finding['text']}")
    if all_findings:
        print(
            f"FAIL — {len(all_findings)} AE-keepalive violation(s). Remove automatic quit/kill code; "
            "save the project, return, and leave the After Effects session open."
        )
        return 1
    print(f"OK — {len(files)} script(s) contain no automatic After Effects quit/kill call")
    return 0


# ──────────────────────────────────────────────────────────────────────────────
# CLI
# ──────────────────────────────────────────────────────────────────────────────


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pvkit",
        description="花譜手书 PV 制作小工具：节拍网格、LRC 阅读负荷、分镜校验、动态分镜板和 AE 保活检查。",
    )
    parser.add_argument("--version", action="version", version=f"pvkit {VERSION}")
    sub = parser.add_subparsers(dest="command", required=True)

    grid = sub.add_parser("beatgrid", help="按实测 BPM 生成节拍/小节/帧号 CSV 或 JSON")
    grid.add_argument("--duration", type=float, required=True, help="音频时长（秒）")
    grid.add_argument("--bpm", type=float, required=True, help="测量得到的 BPM，不要猜")
    grid.add_argument("--offset", type=float, default=0.0, help="第一拍所在时间（秒，可为负）")
    grid.add_argument("--fps", type=float, default=24.0)
    grid.add_argument("--beats-per-bar", type=int, default=4)
    grid.add_argument("--subdivision", type=int, choices=(1, 2, 4), default=1, help="每拍细分：1、2 或 4")
    grid.add_argument("--out", required=True, help="输出 .csv 或 .json")
    grid.set_defaults(func=cmd_beatgrid)

    lrc = sub.add_parser("lrc2csv", help="读取 LRC 并标记每句歌词的阅读时间是否过紧")
    lrc.add_argument("--input", required=True)
    lrc.add_argument("--out", required=True)
    lrc.add_argument("--max-cps", type=float, default=7.0, help="每秒可读字符上限，默认 7")
    lrc.set_defaults(func=cmd_lrc2csv)

    val = sub.add_parser("validate", help="校验分镜 JSON/CSV：连续性、阅读速度、长镜头、动作事件")
    val.add_argument("--plan", required=True)
    val.add_argument("--duration", type=float, default=None, help="整首歌或片段时长（秒）")
    val.add_argument("--max-cps", type=float, default=7.0)
    val.add_argument("--max-shot-s", type=float, default=12.0)
    val.add_argument("--allow-gaps", action="store_true", help="允许有意留白，只报 warning")
    val.add_argument("--report", help="可选 JSON 报告路径")
    val.set_defaults(func=cmd_validate)

    sheet = sub.add_parser("sheet", help="用 Pillow 生成 16:9 分镜缩略图联系表（无图时画占位卡）")
    sheet.add_argument("--plan", required=True)
    sheet.add_argument("--out", required=True, help="输出 .jpg/.jpeg/.png")
    sheet.add_argument("--assets", help="按镜头 id 查找 id.jpg/.png/.webp 的目录")
    sheet.add_argument("--cols", type=int, default=3)
    sheet.add_argument("--card-w", type=int, default=560)
    sheet.add_argument("--fps", type=float, default=24.0)
    sheet.add_argument("--title")
    sheet.add_argument("--subtitle")
    sheet.set_defaults(func=cmd_sheet)

    lint = sub.add_parser("ae-lint", help="扫描 JSX 中的 app.quit / taskkill AfterFX 等自动退出写法")
    lint.add_argument("paths", nargs="+", help=".jsx 文件或目录")
    lint.set_defaults(func=cmd_ae_lint)
    return parser


def main(argv: Iterable[str] | None = None) -> int:
    configure_stdout()
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
