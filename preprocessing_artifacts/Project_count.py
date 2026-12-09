import json
import os
import time
from typing import Any, Union

DATA_DIR = r"C:\Users\super\Desktop\CS498DMC_Scratch\EVData"
FILE_NAMES = [f"Eurovision{i}.json" for i in range(3, 11)]


def is_valid_tweet_record(record: Any) -> bool:
    """Match the tweet validity check used in the ingestion script."""
    return isinstance(record, dict) and "id" in record and bool(record.get("user"))


def count_file_records(file_path: str) -> dict[str, Union[int, float, bool]]:
    t0 = time.perf_counter()
    lines_read = 0
    valid_records = 0
    skipped_records = 0

    with open(file_path, "r", encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line:
                continue
            lines_read += 1

            try:
                payload = json.loads(line)
            except json.JSONDecodeError:
                skipped_records += 1
                continue

            if is_valid_tweet_record(payload):
                valid_records += 1
            else:
                skipped_records += 1

    return {
        "exists": True,
        "lines": lines_read,
        "valid": valid_records,
        "skipped": skipped_records,
        "elapsed": time.perf_counter() - t0,
    }


def main() -> None:
    t_start = time.perf_counter()
    total_lines = 0
    total_valid = 0
    total_skipped = 0
    missing_files = []

    print(f"{'File':<18} {'Status':<10} {'Valid Tweets':>13} {'Skipped':>10} {'Lines':>10} {'Time (s)':>9}")
    print("-" * 76)

    for name in FILE_NAMES:
        path = os.path.join(DATA_DIR, name)
        if not os.path.isfile(path):
            missing_files.append(path)
            print(f"{name:<18} {'MISSING':<10} {'-':>13} {'-':>10} {'-':>10} {'-':>9}")
            continue

        stats = count_file_records(path)
        total_lines += int(stats["lines"])
        total_valid += int(stats["valid"])
        total_skipped += int(stats["skipped"])

        print(
            f"{name:<18} {'OK':<10} {int(stats['valid']):>13,} "
            f"{int(stats['skipped']):>10,} {int(stats['lines']):>10,} {float(stats['elapsed']):>9.2f}"
        )

    total_elapsed = time.perf_counter() - t_start
    print("-" * 76)
    print(
        f"{'TOTAL':<18} {'':<10} {total_valid:>13,} "
        f"{total_skipped:>10,} {total_lines:>10,} {total_elapsed:>9.2f}"
    )

    if missing_files:
        print("\n⚠️ Missing files:")
        for missing in missing_files:
            print(f"  - {missing}")


if __name__ == "__main__":
    main()