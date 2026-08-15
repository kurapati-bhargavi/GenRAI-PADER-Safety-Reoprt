import os
import pandas as pd

from analysis import load_data


# -----------------------------
# Project root
# -----------------------------
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)


# -----------------------------
# Dataset
# -----------------------------
DATA_PATH = os.path.join(
    BASE_DIR,
    "data",
    "Bisoprolol_icsr_sample_1068rows.csv"
)


# -----------------------------
# Output
# -----------------------------
OUTPUT_DIR = os.path.join(
    BASE_DIR,
    "output"
)

OUTPUT_PATH = os.path.join(
    OUTPUT_DIR,
    "case_listing.csv"
)


def create_case_listing(df):

    # Work on a copy
    data = df.copy()

    # ----------------------------------
    # Helper function
    # ----------------------------------
    def get_column(name, default="Unknown"):
        if name in data.columns:
            return data[name].fillna(default).astype(str)
        return pd.Series(
            [default] * len(data),
            index=data.index
        )

    # ----------------------------------
    # Create listing
    # ----------------------------------

    listing = pd.DataFrame()

    # Case ID
    listing["Case ID"] = get_column(
        "safetyreportid"
    )

    # Reaction / Adverse Event
    listing["Reaction"] = get_column(
        "patient_reaction_reactionmeddrapt"
    )

    # Seriousness
    if "serious" in data.columns:
        listing["Seriousness"] = (
            data["serious"]
            .fillna("Unknown")
            .astype(str)
        )
    else:
        listing["Seriousness"] = "Unknown"

    # Reporting date
    listing["Reporting Date"] = get_column(
        "receivedate"
    )

    # Country
    listing["Country"] = get_column(
        "occurcountry"
    )

    # Outcome
    listing["Outcome"] = get_column(
        "patient_reaction_reactionoutcome"
    )

    # ----------------------------------
    # Save
    # ----------------------------------

    os.makedirs(
        OUTPUT_DIR,
        exist_ok=True
    )

    listing.to_csv(
        OUTPUT_PATH,
        index=False,
        encoding="utf-8"
    )

    return listing


if __name__ == "__main__":

    print("Loading dataset...")

    df = load_data(DATA_PATH)

    print(
        f"Rows loaded: {len(df)}"
    )

    print("Creating case listing...")

    listing = create_case_listing(df)

    print(
        f"Case listing rows: {len(listing)}"
    )

    print(
        f"Saved to: {OUTPUT_PATH}"
    )