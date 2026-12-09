import json
import os
import time

DATA_DIR = r"C:\Users\super\Desktop\CS498DMC_Scratch\EVData"
OUTPUT_TXT_PATH = os.path.join(DATA_DIR, "country_code_map.txt")
FILE_INDICES = range(3, 11)  # Eurovision3.json through Eurovision10.json


def record_place(place, country_map, conflicts):
    if not isinstance(place, dict):
        return
    code = place.get("country_code")
    country = place.get("country")
    if not code or not country:
        return

    code = str(code).strip().upper()
    country = str(country).strip()
    if not code or not country:
        return

    if code not in country_map:
        country_map[code] = country
    elif country_map[code] != country:
        conflicts.setdefault(code, set()).update([country_map[code], country])


def main():
    t0 = time.perf_counter()
    country_map = {}
    conflicts = {}
    files_scanned = 0
    lines_scanned = 0
    skipped_lines = 0

    for idx in FILE_INDICES:
        file_path = os.path.join(DATA_DIR, f"Eurovision{idx}.json")
        if not os.path.exists(file_path):
            print(f"⚠️  Missing file, skipping: {file_path}")
            continue

        files_scanned += 1
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                lines_scanned += 1
                try:
                    tweet = json.loads(line)
                except json.JSONDecodeError:
                    skipped_lines += 1
                    continue

                if not isinstance(tweet, dict):
                    skipped_lines += 1
                    continue

                # Top-level place (matches your extract_tweet logic)
                record_place(tweet.get("place"), country_map, conflicts)

                # Optional fallback if place only appears on retweeted_status
                rt = tweet.get("retweeted_status")
                if isinstance(rt, dict):
                    record_place(rt.get("place"), country_map, conflicts)

    sorted_map = dict(sorted(country_map.items()))

    with open(OUTPUT_TXT_PATH, "w", encoding="utf-8") as out:
        json.dump(sorted_map, out, ensure_ascii=False, indent=2)

    elapsed = time.perf_counter() - t0
    print(f"Scanned {files_scanned} files ({lines_scanned} lines, {skipped_lines} malformed skipped) in {elapsed:.2f}s.")
    print(f"Found {len(sorted_map)} unique country codes -> saved to: {OUTPUT_TXT_PATH}")

    if conflicts:
        print("\n⚠️  Conflicting country names found for the same code (kept first seen):")
        for code, names in sorted(conflicts.items()):
            print(f"  {code}: {sorted(names)} (kept '{country_map[code]}')")


if __name__ == "__main__":
    main()