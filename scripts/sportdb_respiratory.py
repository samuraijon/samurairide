#!/usr/bin/env python3
"""Breathing-rate response in Sport DB 2.0 cycling sessions (H4).

Reads the 12 cycling (CYC) sessions from the held Sport DB 2.0 archive
(DS-029; SRC-052; CC BY 4.0) and writes one row per participant. Each row
holds the median breathing rate (breaths/min) in the resting, exercise and
recovery phases marked in TrNote.txt, after trimming 60 seconds from both
ends of each phase and dropping values outside 3-80 breaths/min.

The BioHarness 3.0 BR channel is sampled at 1 Hz. Age and the binary source
sex code are read from each session's Dem.txt and kept as participant context;
the source subject codes S1-S12 are kept as anonymous session labels. Phase
medians are stored to 2 decimal places; rise and ratio are computed from the
unrounded medians before rounding. No value is imputed and no statistical
model is fitted: the table is a complete descriptive summary of the deposit's
12 CYC sessions.

Input  data/raw/sportdb/SportDB2.zip        (DS-029, sha256 b12b8a2a...)
Output data/derived/sportdb-respiratory.csv (DT-112)
       data/derived/sportdb-respiratory.meta.json

Run: python3 scripts/sportdb_respiratory.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import struct
import zipfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/sportdb/SportDB2.zip"
OUT = ROOT / "data/derived/sportdb-respiratory.csv"
META = ROOT / "data/derived/sportdb-respiratory.meta.json"
EXPECTED_SHA = "b12b8a2a94dd9f0c6bba89cdb9fdf9211f4cf0923ab09a319b6bf5be384c6b36"
TRIM_SECONDS = 60
BR_MIN = 3.0
BR_MAX = 80.0
COLUMNS = [
    "subject",
    "age_years",
    "sex_code",
    "rest_bpm",
    "exercise_bpm",
    "recovery_bpm",
    "rise_bpm",
    "exercise_ratio",
    "recovery_above_rest",
    "recovery_above_exercise",
    "rest_minutes",
    "exercise_minutes",
    "recovery_minutes",
    "rest_samples",
    "exercise_samples",
    "recovery_samples",
]

# Minimal MATLAB v5 MAT-file reader for the uncompressed matrix elements used
# by Sport DB 2.0. Numeric arrays, structs and char arrays are enough here.
_FMTS = {1: ("b", 1), 2: ("B", 1), 3: ("h", 2), 4: ("H", 2), 5: ("i", 4), 6: ("I", 4),
         7: ("f", 4), 9: ("d", 8), 12: ("q", 8), 13: ("Q", 8)}


def _elem(buf: bytes, pos: int):
    tag, size = struct.unpack_from("<II", buf, pos)
    if tag >> 16:
        return tag & 0xFFFF, buf[pos + 4:pos + 4 + (tag >> 16)], pos + 8
    return tag, buf[pos + 8:pos + 8 + size], pos + 8 + ((size + 7) // 8) * 8


def _value(tag: int, data: bytes):
    if tag == 14:
        return _matrix(data)
    return None


def _matrix(data: bytes):
    pos = 0
    tag, flags_b, pos = _elem(data, pos)
    flags = struct.unpack_from("<I", flags_b, 0)[0]
    cls = flags & 0xFF
    tag, dims_b, pos = _elem(data, pos)
    dims = struct.unpack("<" + "i" * (len(dims_b) // 4), dims_b)
    tag, name_b, pos = _elem(data, pos)
    name = name_b.rstrip(b"\x00").decode("latin1")
    if cls == 2:  # struct
        _, _, pos = _elem(data, pos)  # field-name length
        _, fn_b, pos = _elem(data, pos)
        fields = [x.decode("latin1") for x in fn_b.split(b"\x00") if x]
        obj = {}
        for field in fields:
            t, el, pos = _elem(data, pos)
            obj[field] = _value(t, el)
        return obj
    if cls == 4:  # char
        _, el, pos = _elem(data, pos)
        return el.decode("utf-16-le" if tag == 16 else "latin1", errors="replace")
    if cls in range(6, 16):  # numeric classes
        t, el, pos = _elem(data, pos)
        fmt, width = _FMTS.get(t, ("B", 1))
        arr = struct.unpack("<" + fmt * (len(el) // width), el[: (len(el) // width) * width])
        return arr[0] if len(arr) == 1 else list(arr)
    return None


def load_session(archive: zipfile.ZipFile, subject: str) -> list[float]:
    path = f"SportDB2/CYC/{subject}/CRD1/Data.mat"
    blob = archive.read(path)
    tag, size = struct.unpack_from("<II", blob, 128)
    if tag == 15:  # miCOMPRESSED
        raw = zlib.decompress(blob[136:136 + size])
        tag, inner, _ = _elem(raw, 0)
    else:
        inner = blob[128:]
    data = _matrix(inner)
    if not isinstance(data, dict) or "BR" not in data:
        raise SystemExit(f"{path}: no BR series")
    br = data["BR"]
    if not isinstance(br, list):
        br = [br]
    return br


def load_demographics(archive: zipfile.ZipFile, subject: str) -> tuple[int, int]:
    path = f"SportDB2/CYC/{subject}/CRD1/Dem.txt"
    text = archive.read(path).decode("utf-8-sig")
    record = next(csv.DictReader(text.splitlines(), delimiter="\t"))
    try:
        age = int(record["Age"].strip())
        sex_code = int(record["Sex"].strip())
    except (KeyError, TypeError, ValueError) as exc:
        raise SystemExit(f"{path}: missing or non-numeric Age/Sex ({exc})") from exc
    return age, sex_code


def parse_phases(note: str) -> dict[str, tuple[int, int]]:
    phases: dict[str, tuple[int, int]] = {}
    pattern = re.compile(
        r"(\w+)\s*:\s*from\s+(\d+):(\d+):(\d+)\s+to\s+(\d+):(\d+):(\d+)"
    )
    for line in note.splitlines():
        m = pattern.search(line)
        if not m:
            continue
        a = int(m.group(2)) * 3600 + int(m.group(3)) * 60 + int(m.group(4))
        b = int(m.group(5)) * 3600 + int(m.group(6)) * 60 + int(m.group(7))
        phases[m.group(1)] = (a, b)
    return phases


def quantile(values: list[float], p: float) -> float:
    """Linear interpolation between order statistics (R type 7)."""
    pos = (len(values) - 1) * p
    lo = math.floor(pos)
    hi = math.ceil(pos)
    if lo == hi:
        return values[lo]
    return values[lo] + (values[hi] - values[lo]) * (pos - lo)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    if not RAW.exists():
        raise SystemExit(f"missing {RAW.relative_to(ROOT)} (DS-029)")
    digest = sha256(RAW)
    if digest != EXPECTED_SHA:
        raise SystemExit(f"SportDB2.zip sha256 {digest} != registered {EXPECTED_SHA}")

    archive = zipfile.ZipFile(RAW)
    folders = sorted(
        {
            m.split("/")[2]
            for m in archive.namelist()
            if m.startswith("SportDB2/CYC/") and "/CRD1/Data.mat" in m
        },
        key=lambda s: int(s[1:]),
    )
    if folders != [f"S{i}" for i in range(1, 13)]:
        raise SystemExit(f"CYC sessions are {folders}, expected S1-S12")

    rows: list[dict] = []
    raw_samples = 0
    out_of_range_total = 0
    out_of_range_window = 0
    clipped_phase_ends = 0
    phase_order = (("Resting", "rest"), ("Exercise", "exercise"), ("Recovery", "recovery"))

    for subject in folders:
        br = load_session(archive, subject)
        raw_samples += len(br)
        for value in br:
            if not (math.isfinite(value) and BR_MIN <= value <= BR_MAX):
                out_of_range_total += 1
        note = archive.read(f"SportDB2/CYC/{subject}/CRD1/TrNote.txt").decode("utf-8-sig")
        phases = parse_phases(note)
        age, sex_code = load_demographics(archive, subject)
        row: dict[str, object] = {"subject": subject, "age_years": age, "sex_code": sex_code}
        medians: dict[str, float] = {}
        for phase_name, key in phase_order:
            if phase_name not in phases:
                raise SystemExit(f"{subject}: TrNote.txt has no {phase_name} phase")
            start, end = phases[phase_name]
            if end > len(br):
                clipped_phase_ends += 1
                end = len(br)
            a = start + TRIM_SECONDS
            b = end - TRIM_SECONDS
            if b - a < 120:
                raise SystemExit(f"{subject} {phase_name}: only {b - a} s remain after trimming")
            segment = br[a:b]
            valid = [
                x for x in segment
                if isinstance(x, (int, float)) and math.isfinite(x) and BR_MIN <= x <= BR_MAX
            ]
            dropped = len(segment) - len(valid)
            out_of_range_window += dropped
            values = sorted(float(x) for x in valid)
            medians[key] = quantile(values, 0.5)
            row[f"{key}_bpm"] = round(medians[key], 2)
            row[f"{key}_minutes"] = round((b - a) / 60, 1)
            row[f"{key}_samples"] = len(valid)
        row["rise_bpm"] = round(medians["exercise"] - medians["rest"], 2)
        row["exercise_ratio"] = round(medians["exercise"] / medians["rest"], 3)
        row["recovery_above_rest"] = int(medians["recovery"] > medians["rest"])
        row["recovery_above_exercise"] = int(medians["recovery"] > medians["exercise"])
        rows.append(row)

    # Boundary samples are raw samples outside the analysis windows that are
    # not counted as out-of-range because they are excluded before the filter.
    window_samples = sum(int(r[f"{k}_samples"]) for r in rows for _, k in phase_order)
    window_dropped = out_of_range_window
    boundary_excluded = raw_samples - window_samples - window_dropped

    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    output_sha = hashlib.sha256(OUT.read_bytes()).hexdigest()

    meta = {
        "id": "DT-112",
        "path": "data/derived/sportdb-respiratory.csv",
        "recipe": "scripts/sportdb_respiratory.py",
        "inputs": [
            {"id": "SRC-052", "path": "https://data.mendeley.com/datasets/kzkjkt7mx2/2"},
            {"id": "DS-029", "path": "data/raw/sportdb/SportDB2.zip"},
        ],
        "output_sha256": output_sha,
        "rows": len(rows),
        "licence": "CC BY 4.0 (Sport DB 2.0)",
        "generated": "2026-12-18",
        "rules": [
            "all 12 CYC subjects in Sport DB 2.0, one CRD1 session per subject",
            "breathing rate BR at 1 Hz, in breaths/min, from the BioHarness 3.0 series in Data.BR",
            "phase bounds parsed from TrNote.txt (Resting, Exercise, Recovery); a phase end beyond the series is clamped to the last sample (1 session)",
            "60 seconds are trimmed from both ends of each phase to avoid transitions",
            "values outside 3-80 breaths/min are treated as sensor artefacts and dropped; no value is imputed",
            "each row holds the participant's age and binary sex code from Dem.txt, phase median, exercise minus rest, exercise/rest ratio, recovery flags, analysed minutes and valid sample counts",
            "phase medians are stored to 2 decimal places; rise_bpm and exercise_ratio are computed from the unrounded medians and then rounded to 2 and 3 decimal places",
            "Dem.txt Sex is kept as the source's numeric code (0 or 1); the archive does not give a label mapping; S1-S12 are the source's anonymous subject codes",
            "descriptive census of the deposit's 12 cycling sessions; no model is fitted and no subgroup comparison is made",
        ],
        "coverage": {
            "sessions": len(rows),
            "participants": len(rows),
            "trim_seconds": TRIM_SECONDS,
            "raw_samples": raw_samples,
            "boundary_excluded_samples": boundary_excluded,
            "out_of_range_total": out_of_range_total,
            "out_of_range_in_window": out_of_range_window,
            "analysed_samples": window_samples,
            "clipped_phase_ends": clipped_phase_ends,
            "rest_samples": sum(int(r["rest_samples"]) for r in rows),
            "exercise_samples": sum(int(r["exercise_samples"]) for r in rows),
            "recovery_samples": sum(int(r["recovery_samples"]) for r in rows),
            "exercise_above_rest": sum(1 for r in rows if float(r["exercise_bpm"]) > float(r["rest_bpm"])),
            "recovery_above_rest": sum(int(r["recovery_above_rest"]) for r in rows),
            "recovery_above_exercise": sum(int(r["recovery_above_exercise"]) for r in rows),
            "age_min": min(int(r["age_years"]) for r in rows),
            "age_max": max(int(r["age_years"]) for r in rows),
            "sex_code_0": sum(1 for r in rows if int(r["sex_code"]) == 0),
            "sex_code_1": sum(1 for r in rows if int(r["sex_code"]) == 1),
            "sha256": {"SportDB2.zip": digest},
        },
    }
    META.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"sessions {len(rows)}; raw samples {raw_samples}; analysed {window_samples}; boundary excluded {boundary_excluded}")
    print(f"out-of-range dropped {out_of_range_total} raw / {out_of_range_window} in window; clipped phase ends {clipped_phase_ends}")
    for r in rows:
        print(
            f"  {r['subject']:>3s} age={r['age_years']:>2} sex_code={r['sex_code']} "
            f"rest={r['rest_bpm']:5.2f} exercise={r['exercise_bpm']:5.2f} "
            f"recovery={r['recovery_bpm']:5.2f} rise={r['rise_bpm']:5.2f} ratio={r['exercise_ratio']:.3f}"
        )
    print(f"wrote {len(rows)} rows to {OUT.relative_to(ROOT)}; sha256 {output_sha}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
