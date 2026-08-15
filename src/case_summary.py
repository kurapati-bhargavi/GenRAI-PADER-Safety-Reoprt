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
    "case_summary.csv"
)


def create_case_summary(df):

    data = df.copy()

    # Make sure case ID exists
    if "safetyreportid" not in data.columns:
        raise ValueError(
            "safetyreportid column not found in dataset"
        )

    # Convert dates
    if "receivedate" in data.columns:
        data["receivedate"] = pd.to_datetime(
            data["receivedate"],
            errors="coerce"
        )

    # -----------------------------------------
    # Case-level summary
    # -----------------------------------------

    rows = []

    for case_id, group in data.groupby(
        "safetyreportid",
        dropna=False
    ):

        # -----------------------------
        # Reactions
        # -----------------------------
        if "patient_reaction_reactionmeddrapt" in group.columns:

            reactions = (
                group[
                    "patient_reaction_reactionmeddrapt"
                ]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )

            reaction_text = "; ".join(
                reactions
            )

        else:
            reaction_text = "Unknown"

        # -----------------------------
        # Country
        # -----------------------------
        if "occurcountry" in group.columns:

            countries = (
                group["occurcountry"]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )

            country = "; ".join(
                countries
            ) if countries else "Unknown"

        else:
            country = "Unknown"

        # -----------------------------
        # Outcome
        # -----------------------------
        if "patient_reaction_reactionoutcome" in group.columns:

            outcomes = (
                group[
                    "patient_reaction_reactionoutcome"
                ]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )

            outcome = "; ".join(
                outcomes
            ) if outcomes else "Unknown"

        else:
            outcome = "Unknown"

        # -----------------------------
        # Seriousness
        # -----------------------------
        if "serious" in group.columns:

            serious_values = (
                group["serious"]
                .dropna()
                .astype(str)
                .str.lower()
                .tolist()
            )

            if "serious" in serious_values:
                seriousness = "serious"
            elif "not serious" in serious_values:
                seriousness = "not serious"
            else:
                seriousness = "Unknown"

        else:
            seriousness = "Unknown"

        # -----------------------------
        # Alert / expedited
        # -----------------------------
        if "fulfillexpeditecriteria" in group.columns:

            alert_values = (
                group[
                    "fulfillexpeditecriteria"
                ]
                .dropna()
                .astype(str)
                .str.lower()
                .tolist()
            )

            if "yes" in alert_values:
                alert = "Yes"
            elif "no" in alert_values:
                alert = "No"
            else:
                alert = "Unknown"

        else:
            alert = "Unknown"

        # -----------------------------
        # Reporting date
        # -----------------------------
        if "receivedate" in group.columns:

            dates = group["receivedate"].dropna()

            if len(dates) > 0:
                reporting_date = dates.min().strftime(
                    "%Y-%m-%d"
                )
            else:
                reporting_date = "Unknown"

        else:
            reporting_date = "Unknown"

        # -----------------------------
        # Create one case
        # -----------------------------
        rows.append(
            {
                "Case ID": case_id,
                "Reaction(s)": reaction_text,
                "Seriousness": seriousness,
                "Alert / Expedited": alert,
                "Reporting Date": reporting_date,
                "Country": country,
                "Outcome(s)": outcome
            }
        )

    # -----------------------------------------
    # Create DataFrame
    # -----------------------------------------

    summary = pd.DataFrame(rows)

    # Sort by reporting date
    summary = summary.sort_values(
        by="Reporting Date"
    )

    # -----------------------------------------
    # Save
    # -----------------------------------------

    os.makedirs(
        OUTPUT_DIR,
        exist_ok=True
    )

    summary.to_csv(
        OUTPUT_PATH,
        index=False,
        encoding="utf-8"
    )

    return summary


if __name__ == "__main__":

    print("Loading dataset...")

    df = load_data(DATA_PATH)

    print(
        f"Rows loaded: {len(df)}"
    )

    print("Creating case-level summary...")

    summary = create_case_summary(df)

    print(
        f"Unique cases: {len(summary)}"
    )

    print(
        f"Saved to: {OUTPUT_PATH}"
    )