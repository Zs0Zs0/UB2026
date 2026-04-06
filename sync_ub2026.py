from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from pathlib import Path


DAY_ZERO = 24
TABLE_HEADER = "## Szakaszadatok"
GANTT_HEADER = "    section SZAKASZOK\n"
GANTT_FOOTER = "\n\n    section BRINGA KISERET"


@dataclass
class Stage:
    number: str
    distance_km: float
    departure: str
    arrival: str
    stage_name: str
    runner: str
    pace_minutes_per_km: float
    start_minutes: int

    @property
    def duration_minutes(self) -> int:
        return round(self.distance_km * self.pace_minutes_per_km)

    @property
    def end_minutes(self) -> int:
        return self.start_minutes + self.duration_minutes


def parse_clock(value: str) -> int:
    match = re.fullmatch(r"(?:D\+(\d+)\s+)?(\d{2}):(\d{2})", value.strip())
    if not match:
        raise ValueError(f"Invalid time value: {value!r}")
    day_offset = int(match.group(1) or 0)
    hours = int(match.group(2))
    minutes = int(match.group(3))
    return day_offset * 24 * 60 + hours * 60 + minutes


def format_clock(total_minutes: int) -> str:
    day_offset, remainder = divmod(total_minutes, 24 * 60)
    hours, minutes = divmod(remainder, 60)
    prefix = f"D+{day_offset} " if day_offset else ""
    return f"{prefix}{hours:02d}:{minutes:02d}"


def parse_duration(value: str) -> int:
    match = re.fullmatch(r"(\d+)h\s+(\d{2})m", value.strip())
    if not match:
        raise ValueError(f"Invalid duration value: {value!r}")
    return int(match.group(1)) * 60 + int(match.group(2))


def format_duration(total_minutes: int) -> str:
    hours, minutes = divmod(total_minutes, 60)
    return f"{hours}h {minutes:02d}m"


def parse_distance(value: str) -> float:
    return float(value.strip())


def format_distance(value: float) -> str:
    return f"{value:.1f}"


def parse_pace(value: str) -> float:
    stripped = value.strip()
    raw_number = stripped.removesuffix("/km")
    try:
        numeric = float(raw_number)
    except ValueError:
        numeric = None

    if numeric is not None:
        if ":" in stripped:
            minutes = int(numeric)
            seconds = round((numeric - minutes) * 60)
            return minutes + seconds / 60
        if numeric < 1:
            return numeric * 24 * 60
        return numeric

    match = re.fullmatch(r"(?:(\d+):)?(\d{1,2}):(\d{2})(?:/km)?", stripped)
    if match:
        hours = int(match.group(1) or 0)
        minutes = int(match.group(2))
        seconds = int(match.group(3))
        return hours * 60 + minutes + seconds / 60

    match = re.fullmatch(r"(\d{1,2}):(\d{2})(?:/km)?", stripped)
    if match:
        minutes = int(match.group(1))
        seconds = int(match.group(2))
        return minutes + seconds / 60

    raise ValueError(f"Invalid pace value: {value!r}")


def format_pace(value: float) -> str:
    total_seconds = round(value * 60)
    minutes, seconds = divmod(total_seconds, 60)
    return f"{minutes:02d}:{seconds:02d}/km"


def format_gantt_start(total_minutes: int) -> str:
    day_offset, remainder = divmod(total_minutes, 24 * 60)
    hours, minutes = divmod(remainder, 60)
    return f"{DAY_ZERO + day_offset} {hours:02d}:{minutes:02d}"


def parse_stage_table(content: str) -> tuple[list[Stage], int, int]:
    header_index = content.index(TABLE_HEADER)
    table_start = content.index("| Szakasz |", header_index)
    table_end = content.index("\n\n## Gantt nezet", table_start)
    table_block = content[table_start:table_end]

    stages: list[Stage] = []
    for line in table_block.splitlines()[2:]:
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        parts = [part.strip() for part in stripped.strip("|").split("|")]
        if len(parts) != 10:
            raise ValueError(f"Unexpected table row: {line}")
        number, distance_value, departure, arrival, stage_name, runner, pace_value, start_value, _end_value, _duration_value = parts
        stages.append(
            Stage(
                number=number,
                distance_km=parse_distance(distance_value),
                departure=departure,
                arrival=arrival,
                stage_name=stage_name,
                runner=runner,
                pace_minutes_per_km=parse_pace(pace_value),
                start_minutes=parse_clock(start_value),
            )
        )

    return stages, table_start, table_end


def normalize_stages(stages: list[Stage]) -> None:
    previous_end: int | None = None
    for stage in stages:
        if previous_end is not None and stage.start_minutes < previous_end:
            stage.start_minutes = previous_end
        previous_end = stage.end_minutes


def render_stage_table(stages: list[Stage]) -> str:
    lines = [
        "| Szakasz | Tav (km) | Indulas | Erkezes | Szakasz nev | Futo | Tempo | Kezdes | Vege | Idotartam |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for stage in stages:
        lines.append(
            "| {number} | {distance} | {departure} | {arrival} | {stage_name} | {runner} | {pace} | {start} | {end} | {duration} |".format(
                number=stage.number,
                distance=format_distance(stage.distance_km),
                departure=stage.departure,
                arrival=stage.arrival,
                stage_name=stage.stage_name,
                runner=stage.runner,
                pace=format_pace(stage.pace_minutes_per_km),
                start=format_clock(stage.start_minutes),
                end=format_clock(stage.end_minutes),
                duration=format_duration(stage.duration_minutes),
            )
        )
    return "\n".join(lines)


def render_gantt_stage_section(stages: list[Stage]) -> str:
    lines = ["    section SZAKASZOK"]
    for stage in stages:
        lines.append(
            f"    {stage.number:<28}:s{stage.number}, {format_gantt_start(stage.start_minutes)}, {stage.duration_minutes}m"
        )
    return "\n".join(lines)


def update_content(content: str) -> str:
    stages, table_start, table_end = parse_stage_table(content)
    normalize_stages(stages)

    new_table = render_stage_table(stages)
    updated = content[:table_start] + new_table + content[table_end:]

    gantt_start = updated.index(GANTT_HEADER)
    gantt_end = updated.index(GANTT_FOOTER, gantt_start)
    new_gantt_section = render_gantt_stage_section(stages)
    return updated[:gantt_start] + new_gantt_section + updated[gantt_end:]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Normalize UB2026 stage timings from the markdown table and sync the Mermaid Gantt section."
    )
    parser.add_argument(
        "file",
        nargs="?",
        default="UB2026.md",
        help="Path to the markdown source file. Defaults to UB2026.md in the current directory.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Only check whether the file is already normalized and synced.",
    )
    args = parser.parse_args()

    path = Path(args.file)
    original = path.read_text(encoding="utf-8")
    updated = update_content(original)

    if args.check:
        if original == updated:
            print("UB2026.md is already normalized.")
            return 0
        print("UB2026.md needs normalization.")
        return 1

    path.write_text(updated, encoding="utf-8")
    print(f"Normalized and synced: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())