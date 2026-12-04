"""List sizes of .flac files in each subdirectory and pitch gaps."""

from pathlib import Path

DEGREE_PC = {
    "c": 0,
    "d": 2,
    "e": 4,
    "f": 5,
    "g": 7,
    "a": 9,
    "b": 11
}

def format_size(num_bytes: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if num_bytes < 1024 or unit == "GB":
            return f"{num_bytes:.1f} {unit}" if unit != "B" else f"{num_bytes} {unit}"
        num_bytes /= 1024
    return f"{num_bytes:.1f} GB"

def parse_note_name(name: str) -> int | None:
    """Parse `<octave><degree><accidental?>` into a MIDI note number."""
    i = 0
    if name.startswith("-"):
        i = 1
    digit_start = i
    while i < len(name) and name[i].isdigit():
        i += 1
    if i == digit_start:
        return None

    try:
        octave = int(name[:i])
    except ValueError:
        return None

    if i >= len(name):
        return None

    degree = name[i].lower()
    if degree not in DEGREE_PC:
        return None
    pc = DEGREE_PC[degree]
    i += 1

    if i < len(name):
        if name[i] == "#":
            pc += 1
            i += 1
        elif name[i] == "b":
            pc -= 1
            i += 1
        else:
            return None

    if i != len(name):
        return None

    midi = (octave+1)*12 + pc
    if 0 <= midi <= 127:
        return midi
    return None

def main() -> None:
    root = Path(__file__).resolve().parent
    directories = sorted(
        p for p in root.iterdir() if p.is_dir() and not p.name.startswith(".")
    )

    for directory in directories:
        entries = [(flac, parse_note_name(flac.stem)) for flac in directory.glob("*.flac")]
        entries.sort(key=lambda item: (item[1] is None, item[1] or 0, item[0].name))

        print(f"\n{directory.name}/ ({len(entries)} samples)")
        if not entries:
            print("  (no .flac samples found)")
            continue

        total = 0
        for i, (flac, midi) in enumerate(entries):
            size = flac.stat().st_size
            total += size
            if midi is None:
                gap = "inv"
            elif i > 0 and entries[i-1][1] is not None:
                gap = f"+{midi - entries[i-1][1]} st"
            else:
                gap = ""
            print(f"  {flac.name:15} {format_size(size):>10}  {gap:>8}")
        print(f"  {'TOTAL':15} {format_size(total):>10}")

if __name__ == "__main__":
    main()
