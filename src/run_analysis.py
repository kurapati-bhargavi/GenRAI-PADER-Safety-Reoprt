import json
import os

from analysis import (
    load_data,
    build_evidence_packet
)


# Project root
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)


# Dataset
DATA_PATH = os.path.join(
    BASE_DIR,
    "data",
    "Bisoprolol_icsr_sample_1068rows.csv"
)


# Output folder
OUTPUT_DIR = os.path.join(
    BASE_DIR,
    "output"
)


# Evidence packet
OUTPUT_PATH = os.path.join(
    OUTPUT_DIR,
    "evidence_packet.json"
)


if __name__ == "__main__":

    print("Loading dataset...")

    df = load_data(DATA_PATH)

    print(
        f"Rows loaded: {len(df)}"
    )

    print("Running deterministic analysis...")

    evidence_packet = build_evidence_packet(df)

    os.makedirs(
        OUTPUT_DIR,
        exist_ok=True
    )

    with open(
        OUTPUT_PATH,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            evidence_packet,
            f,
            indent=2,
            ensure_ascii=False
        )

    print(
        "Evidence packet generated successfully!"
    )

    print(
        f"Saved to: {OUTPUT_PATH}"
    )