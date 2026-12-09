import json
import os

DATA_DIR = r"C:\Users\super\Desktop\CS498DMC_Scratch\EVData"
MAP_TXT_PATH = os.path.join(DATA_DIR, "country_code_map.txt")
OVERRIDES_TXT_PATH = os.path.join(DATA_DIR, "country_english_overrides.txt")


def load_overrides(path: str) -> dict[str, str]:
    overrides: dict[str, str] = {}
    with open(path, "r", encoding="utf-8") as f:
        for line_no, raw_line in enumerate(f, start=1):
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            if ":" not in line:
                raise ValueError(f"Invalid line {line_no} in {path}: {raw_line!r}")
            code, name = line.split(":", 1)
            code = code.strip().upper()
            name = name.strip()
            if not code or not name:
                raise ValueError(f"Empty code or name on line {line_no} in {path}: {raw_line!r}")
            overrides[code] = name
    return overrides


def main() -> None:
    with open(MAP_TXT_PATH, "r", encoding="utf-8") as f:
        country_map: dict[str, str] = json.load(f)

    overrides = load_overrides(OVERRIDES_TXT_PATH)

    updated_count = 0
    added_count = 0
    for code, english_name in overrides.items():
        if code in country_map:
            if country_map[code] != english_name:
                country_map[code] = english_name
                updated_count += 1
        else:
            country_map[code] = english_name
            added_count += 1

    sorted_map = dict(sorted(country_map.items()))

    with open(MAP_TXT_PATH, "w", encoding="utf-8") as f:
        json.dump(sorted_map, f, ensure_ascii=False, indent=2)

    print(
        f"Updated {MAP_TXT_PATH}: {updated_count} replaced, "
        f"{added_count} added, {len(sorted_map)} total entries."
    )


if __name__ == "__main__":
    main()