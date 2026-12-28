"""Unit tests for pvkit.  Run: python -m unittest discover -s tests -p 'test_*.py' -v"""
from __future__ import annotations

import csv
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import pvkit  # noqa: E402


class TimeAndLyricTests(unittest.TestCase):
    def test_timecode_and_char_units(self):
        self.assertEqual(pvkit.timecode(0), "00:00:00.000")
        self.assertEqual(pvkit.timecode(3661.234), "01:01:01.234")
        self.assertEqual(pvkit.visible_chars("あいう！？ABC 123"), 9)
        self.assertEqual(pvkit.visible_chars("……、。 ——"), 0)
        self.assertEqual(pvkit.parse_time_to_seconds("01:02.50"), 62.5)
        with self.assertRaises(ValueError):
            pvkit.parse_time_to_seconds("00:99.00")

    def test_lrc_parse_multiple_and_enhanced_tags(self):
        raw = """[ti:demo]
[ar:test]
[00:02.00][00:05.00]repeat me
[00:01.50]<00:01.50>あ<00:01.80>い
[00:03.25]
[00:04.00]last
"""
        rows = pvkit.parse_lrc(raw)
        self.assertEqual([r["time_s"] for r in rows], [1.5, 2.0, 4.0, 5.0])
        self.assertEqual(rows[0]["text"], "あい")
        self.assertEqual(rows[1]["text"], "repeat me")
        self.assertEqual(rows[3]["time_s"], 5.0)

    def test_lrc2csv_flags_tight_line(self):
        with tempfile.TemporaryDirectory() as td:
            src, out = Path(td) / "lyrics.lrc", Path(td) / "lyrics.csv"
            src.write_text("[00:00.00]あいうえおかきくけこ\n[00:00.80]next\n", encoding="utf-8")
            self.assertEqual(pvkit.main(["lrc2csv", "--input", str(src), "--out", str(out), "--max-cps", "7"]), 0)
            with out.open(encoding="utf-8-sig", newline="") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(rows[0]["visible_chars"], "10")
            self.assertEqual(rows[0]["read_status"], "TIGHT")
            self.assertEqual(rows[1]["read_status"], "LAST")


class BeatGridTests(unittest.TestCase):
    def test_grid_counts_bars_and_subdivision(self):
        rows = pvkit.build_grid(duration=10, bpm=120, offset=0, fps=24, beats_per_bar=4, subdivision=2)
        self.assertEqual(len(rows), 40)
        self.assertEqual(rows[0]["timecode"], "00:00:00.000")
        self.assertEqual(rows[0]["role"], "downbeat")
        self.assertEqual(rows[0]["downbeat"], "TRUE")
        self.assertEqual(rows[1]["role"], "eighth")
        self.assertEqual(rows[2]["beat_index"], 1)
        self.assertEqual(rows[2]["beat_in_bar"], 2)
        self.assertEqual(rows[4]["frame"], 24)
        self.assertEqual(rows[8]["bar"], 2)
        self.assertEqual(rows[8]["beat_in_bar"], 1)
        self.assertEqual(rows[-1]["time_s"], "9.750000")

    def test_negative_offset_starts_at_or_after_zero(self):
        rows = pvkit.build_grid(duration=2, bpm=120, offset=-0.1, fps=24, beats_per_bar=4, subdivision=1)
        self.assertEqual(rows[0]["time_s"], "0.400000")
        self.assertTrue(all(float(r["time_s"]) >= 0 for r in rows))
        self.assertEqual([r["beat_in_bar"] for r in rows[:4]], [2, 3, 4, 1])

    def test_bad_grid_args(self):
        with self.assertRaises(ValueError):
            pvkit.build_grid(10, 0, 0, 24, 4, 1)
        with self.assertRaises(ValueError):
            pvkit.build_grid(10, 120, 0, 24, 4, 3)

    def test_cli_writes_csv_and_json(self):
        with tempfile.TemporaryDirectory() as td:
            csv_path, json_path = Path(td) / "b.csv", Path(td) / "b.json"
            self.assertEqual(
                pvkit.main(["beatgrid", "--duration", "2", "--bpm", "120", "--subdivision", "2", "--out", str(csv_path)]),
                0,
            )
            self.assertEqual(
                pvkit.main(["beatgrid", "--duration", "2", "--bpm", "120", "--subdivision", "2", "--out", str(json_path)]),
                0,
            )
            payload = json.loads(json_path.read_text(encoding="utf-8"))
            self.assertEqual(len(payload["ticks"]), 8)
            self.assertEqual(len(csv_path.read_text(encoding="utf-8-sig").splitlines()), 9)


class PlanValidationTests(unittest.TestCase):
    def test_both_sample_boards_pass(self):
        for name in ("fukakai-plan.json", "haname-plan.json"):
            shots, _meta = pvkit.load_plan(ROOT / "examples" / name)
            report = pvkit.validate_plan(shots, duration=12.0)
            self.assertTrue(report["ok"], report["errors"])
            self.assertEqual(report["metrics"]["shot_count"], 6)
            self.assertAlmostEqual(report["metrics"]["total_duration_s"], 12.0)
            self.assertLessEqual(report["metrics"]["max_cps_seen"], 7.0)
            self.assertGreaterEqual(report["metrics"]["breath_count"], 2)

    def test_rhythm_metrics_separate_short_cuts_from_no_lyric_breaths(self):
        base = {
            "act": "A", "picture": "p", "motion": "m", "transition": "t", "event": "e",
        }
        shots = [
            dict(base, id="s1", start_s=0, end_s=0.5, lyric="あ"),
            dict(base, id="s2", start_s=0.5, end_s=1.5, lyric=""),
            dict(base, id="s3", start_s=1.5, end_s=5.5, lyric="", intent="breath"),
            dict(base, id="s4", start_s=5.5, end_s=8.5, lyric="あい"),
        ]
        report = pvkit.validate_plan(shots, duration=8.5)
        self.assertTrue(report["ok"], report["errors"])
        m = report["metrics"]
        self.assertEqual(m["short_shot_count"], 2)
        self.assertAlmostEqual(m["short_shot_share"], 0.5)
        self.assertEqual(m["breath_count"], 2)
        self.assertAlmostEqual(m["breath_total_s"], 5.0)
        self.assertAlmostEqual(m["longest_no_lyric_s"], 4.0)
        self.assertAlmostEqual(m["median_shot_s"], 2.0)
        self.assertEqual(report["shots"][2]["intent"], "breath")

    def test_v2_short_cut_band_includes_sub_two_second_shots(self):
        base = {
            "act": "A", "picture": "p", "motion": "m", "transition": "t", "event": "e", "lyric": "",
        }
        shots = [
            dict(base, id="s1", start_s=0, end_s=1.9, intent="cut"),
            dict(base, id="s2", start_s=1.9, end_s=3.9, intent="breath"),
            dict(base, id="s3", start_s=3.9, end_s=8.0, intent="hold"),
        ]
        report = pvkit.validate_plan(shots, duration=8.0)
        self.assertTrue(report["ok"], report["errors"])
        self.assertEqual(report["metrics"]["short_shot_count"], 1)
        self.assertEqual(pvkit.SHORT_CUT_MAX_S, 1.9)

    def test_detects_overlap_gap_read_load_and_dead_air(self):
        base = {
            "id": "s1",
            "act": "A",
            "start_s": 0.5,
            "end_s": 2.0,
            "lyric": "あいうえおかきくけこさしすせそ",
            "picture": "p",
            "motion": "m",
            "transition": "t",
            "event": "e",
        }
        later = dict(base, id="s2", start_s=1.5, end_s=15.0, lyric="")
        report = pvkit.validate_plan([base, later], duration=20.0)
        text = "\n".join(report["errors"])
        self.assertFalse(report["ok"])
        self.assertIn("timeline starts", text)
        self.assertIn("lyric needs", text)
        self.assertIn("overlap", text)
        self.assertIn("tail", text)
        self.assertIn("exceeds", text)

    def test_long_shot_hold_is_warning_not_error(self):
        shot = {
            "id": "hold",
            "act": "break",
            "start_s": 0,
            "end_s": 13,
            "lyric": "",
            "picture": "one leaf",
            "motion": "falls for six frames",
            "transition": "cut",
            "event": "leaf lands",
            "intent": "hold",
        }
        report = pvkit.validate_plan([shot])
        self.assertTrue(report["ok"], report["errors"])
        self.assertTrue(any("intent=hold" in w for w in report["warnings"]))

    def test_missing_fields_duplicate_ids_and_gaps(self):
        shots = [
            {"id": "a", "act": "A", "start_s": 0, "end_s": 1, "lyric": "", "picture": "", "motion": "m", "transition": "t", "event": ""},
            {"id": "a", "act": "A", "start_s": 2, "end_s": 3, "lyric": "", "picture": "p", "motion": "m", "transition": "t", "event": "e"},
        ]
        report = pvkit.validate_plan(shots)
        text = "\n".join(report["errors"])
        self.assertIn("missing or empty 'picture'", text)
        self.assertIn("missing or empty 'event'", text)
        self.assertIn("duplicate shot id", text)
        self.assertIn("gap:", text)
        allowed = pvkit.validate_plan(shots, allow_gaps=True)
        self.assertFalse(any("gap:" in error for error in allowed["errors"]))
        self.assertTrue(any("gap:" in w for w in allowed["warnings"]))

    def test_csv_plan_and_cli_report(self):
        with tempfile.TemporaryDirectory() as td:
            path, report_path = Path(td) / "shots.csv", Path(td) / "report.json"
            lines = [
                "id,act,start_s,end_s,lyric,picture,motion,transition,event",
                "01,A,0,1,,图,动,转,事件",
                "02,B,1,2,短い,图,动,转,事件",
            ]
            path.write_text("\n".join(lines) + "\n", encoding="utf-8-sig")
            self.assertEqual(pvkit.main(["validate", "--plan", str(path), "--report", str(report_path)]), 0)
            report = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertTrue(report["ok"])
            self.assertEqual(report["metrics"]["shot_count"], 2)


class SheetTests(unittest.TestCase):
    def test_wrap_keeps_closing_punctuation_and_marks_truncation(self):
        try:
            from PIL import Image, ImageDraw
        except ImportError:
            self.skipTest("Pillow not installed")
        draw = ImageDraw.Draw(Image.new("RGB", (8, 8)))
        font = pvkit._load_font(18)
        closing = "，。；：、！？）】》」』…,.!?;:)"
        probe = "甲乙丙"
        width = int(draw.textlength(probe, font=font)) + 1
        lines = pvkit._wrap_text(draw, "甲乙丙。丁", font, width, max_lines=2)
        self.assertEqual("".join(lines), "甲乙丙。丁")
        self.assertFalse(any(line and line[0] in closing for line in lines))
        long_lines = pvkit._wrap_text(draw, "甲乙丙丁戊己庚辛壬癸子丑寅卯", font, max(40, width), max_lines=2)
        self.assertEqual(len(long_lines), 2)
        self.assertTrue(long_lines[-1].endswith("…"))
        self.assertLessEqual(draw.textlength(long_lines[-1], font=font), max(40, width) + 1)

    def test_render_sheet_with_placeholders_and_image(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow not installed")
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            shots, meta = pvkit.load_plan(ROOT / "examples" / "fukakai-plan.json")
            out = td_path / "board.png"
            w, h = pvkit.render_sheet(shots[:3], meta, out, cols=3, card_w=320)
            self.assertEqual(w, 3 * 320 + 2 * 16 + 2 * 36)
            self.assertGreater(h, 400)
            with Image.open(out) as im:
                self.assertEqual(im.size, (w, h))
                self.assertEqual(im.mode, "RGB")
            # Add an existing asset for shot id F01 and ensure rendering still succeeds.
            assets = td_path / "assets"
            assets.mkdir()
            Image.new("RGB", (640, 360), (183, 54, 63)).save(assets / "F01.png")
            out2 = td_path / "board2.jpg"
            pvkit.render_sheet(shots[:2], meta, out2, assets_dir=assets, cols=2, card_w=320)
            self.assertTrue(out2.is_file() and out2.stat().st_size > 3000)

    def test_sheet_rejects_bad_shape(self):
        with self.assertRaises(ValueError):
            pvkit.render_sheet([], {}, "x.jpg")
        with self.assertRaises(ValueError):
            pvkit.render_sheet([{"id": "a", "start_s": 0, "end_s": 1}], {}, "x.jpg", cols=9)


class AfterEffectsLintTests(unittest.TestCase):
    def test_comments_and_strings_do_not_trigger(self):
        source = """
// old code: app.quit();
/* taskkill /IM AfterFX.exe /F */
var note = "app.quit() and taskkill AfterFX.exe";
app.project.saveAs(new File("x.aep"));
"""
        self.assertEqual(pvkit.lint_ae_source(source), [])

    def test_real_quit_and_kill_trigger_with_lines(self):
        source = """
app.project.save(File("x.aep"));
app.quit();
system.callSystem("taskkill /IM AfterFX.exe /F");
"""
        findings = pvkit.lint_ae_source(source)
        self.assertEqual([f["rule"] for f in findings], ["auto-quit", "kill-afterfx"])
        self.assertEqual([f["line"] for f in findings], [3, 4])

    def test_cli_fails_on_bad_and_passes_on_clean(self):
        with tempfile.TemporaryDirectory() as td:
            bad, good = Path(td) / "bad.jsx", Path(td) / "good.jsx"
            bad.write_text("app.quit();\n", encoding="utf-8")
            good.write_text("app.project.saveAs(new File('x.aep'));\n", encoding="utf-8")
            self.assertEqual(pvkit.main(["ae-lint", str(bad)]), 1)
            self.assertEqual(pvkit.main(["ae-lint", str(good)]), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
