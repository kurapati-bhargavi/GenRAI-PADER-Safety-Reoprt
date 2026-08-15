import pandas as pd


# ============================================================
# 1. LOAD DATA
# ============================================================

def load_data(path):
    df = pd.read_csv(path)
    return df


# ============================================================
# 2. PREPARE / CLEAN DATA
# ============================================================

def prepare_data(df):

    df = df.copy()

    # ----------------------------
    # Reporting date
    # ----------------------------
    df["receivedate"] = pd.to_datetime(
        df["receivedate"].astype(str),
        format="%Y%m%d",
        errors="coerce"
    )

    # ----------------------------
    # Seriousness
    # ----------------------------
    df["serious"] = (
        df["serious"]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    # ----------------------------
    # Sex
    # ----------------------------
    df["patient_patientsex"] = (
        df["patient_patientsex"]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    df["patient_patientsex"] = df["patient_patientsex"].replace(
        {
            "": "Unknown",
            "nan": "Unknown"
        }
    )

    # ----------------------------
    # Country
    # ----------------------------
    df["occurcountry"] = (
        df["occurcountry"]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    df["occurcountry"] = df["occurcountry"].replace(
        {
            "": "Unknown",
            "nan": "Unknown"
        }
    )

    # ----------------------------
    # Age
    # ----------------------------
    df["patient_patientonsetage"] = pd.to_numeric(
        df["patient_patientonsetage"],
        errors="coerce"
    )

    # ----------------------------
    # Age groups
    # ----------------------------
    def age_group(age):

        if pd.isna(age):
            return "Unknown"

        if age < 18:
            return "<18"

        if age < 30:
            return "18-29"

        if age < 45:
            return "30-44"

        if age < 60:
            return "45-59"

        if age < 75:
            return "60-74"

        return "75+"

    df["age_group"] = df["patient_patientonsetage"].apply(age_group)

    # ----------------------------
    # Reaction
    # ----------------------------
    df["patient_reaction_reactionmeddrapt"] = (
        df["patient_reaction_reactionmeddrapt"]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
    )

    # ----------------------------
    # Outcome
    # ----------------------------
    df["patient_reaction_reactionoutcome"] = (
        df["patient_reaction_reactionoutcome"]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
    )

    # ----------------------------
    # Expedite / Alert criteria
    # ----------------------------
    df["fulfillexpeditecriteria"] = (
        df["fulfillexpeditecriteria"]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    return df


# ============================================================
# 3. CASE-LEVEL DATA
# ============================================================

def create_case_df(df):

    # One safetyreportid = one case.
    #
    # Some cases have multiple reaction rows.
    # Therefore we use drop_duplicates() for case-level counts.

    case_df = df.drop_duplicates(
        subset=["safetyreportid"]
    ).copy()

    return case_df


# ============================================================
# 4. CASE COUNTS
# ============================================================

def analyze_case_counts(case_df):

    total_cases = len(case_df)

    serious_cases = (
        case_df["serious"]
        .eq("serious")
        .sum()
    )

    non_serious_cases = (
        case_df["serious"]
        .eq("not serious")
        .sum()
    )

    unknown_seriousness = (
        total_cases
        - serious_cases
        - non_serious_cases
    )

    serious_percentage = (
        serious_cases / total_cases * 100
        if total_cases > 0
        else 0
    )

    non_serious_percentage = (
        non_serious_cases / total_cases * 100
        if total_cases > 0
        else 0
    )

    return {
        "total_cases": int(total_cases),

        "serious_cases": int(serious_cases),

        "non_serious_cases": int(non_serious_cases),

        "unknown_seriousness_cases": int(
            unknown_seriousness
        ),

        "serious_percentage": round(
            serious_percentage,
            1
        ),

        "non_serious_percentage": round(
            non_serious_percentage,
            1
        )
    }


# ============================================================
# 5. EXPEDITED / ALERT CASES
# ============================================================

def analyze_alert_cases(case_df):

    alert_cases = (
        case_df["fulfillexpeditecriteria"]
        .eq("yes")
        .sum()
    )

    non_alert_cases = (
        case_df["fulfillexpeditecriteria"]
        .eq("no")
        .sum()
    )

    return {
        "expedited_alert_cases": int(alert_cases),

        "non_expedited_cases": int(
            non_alert_cases
        )
    }


# ============================================================
# 6. AGE ANALYSIS
# ============================================================

def analyze_age(case_df):

    age_distribution = (
        case_df["age_group"]
        .value_counts()
        .to_dict()
    )

    age_statistics = (
        case_df["patient_patientonsetage"]
        .describe()
        .to_dict()
    )

    # Convert numpy values into normal Python values
    age_statistics = {
        str(k): (
            float(v)
            if pd.notna(v)
            else None
        )
        for k, v in age_statistics.items()
    }

    return {
        "age_distribution": {
            str(k): int(v)
            for k, v in age_distribution.items()
        },

        "age_statistics": age_statistics
    }


# ============================================================
# 7. SEX ANALYSIS
# ============================================================

def analyze_sex(case_df):

    sex_counts = (
        case_df["patient_patientsex"]
        .value_counts()
        .to_dict()
    )

    return {
        str(k): int(v)
        for k, v in sex_counts.items()
    }


# ============================================================
# 8. COUNTRY ANALYSIS
# ============================================================

def analyze_country(case_df):

    country_counts = (
        case_df["occurcountry"]
        .value_counts()
        .to_dict()
    )

    return {
        str(k): int(v)
        for k, v in country_counts.items()
    }


# ============================================================
# 9. REACTION ANALYSIS
# ============================================================

def analyze_reactions(df):

    reaction_col = (
        "patient_reaction_reactionmeddrapt"
    )

    # ----------------------------------------
    # All reported reactions
    # ----------------------------------------

    top_reactions = (
        df[reaction_col]
        .value_counts()
        .head(20)
        .to_dict()
    )

    # ----------------------------------------
    # Serious reactions
    #
    # IMPORTANT:
    # Reaction rows belonging to serious cases
    # are selected using the serious field.
    # ----------------------------------------

    serious_df = df[
        df["serious"] == "serious"
    ]

    top_serious_reactions = (
        serious_df[reaction_col]
        .value_counts()
        .head(20)
        .to_dict()
    )

    return {

        "top_reactions": {
            str(k): int(v)
            for k, v in top_reactions.items()
        },

        "top_serious_reactions": {
            str(k): int(v)
            for k, v in top_serious_reactions.items()
        }
    }


# ============================================================
# 10. OUTCOME ANALYSIS
# ============================================================

def analyze_outcomes(df):

    outcome_col = (
        "patient_reaction_reactionoutcome"
    )

    # A reaction row can contain multiple
    # comma-separated outcome values.
    #
    # We split them so that:
    #
    # recovered/resolved,recovered/resolved
    #
    # is not treated as a completely new outcome.

    outcomes = (
        df[outcome_col]
        .fillna("Unknown")
        .astype(str)
        .str.split(",")
        .explode()
        .str.strip()
    )

    outcomes = outcomes.replace(
        "",
        "Unknown"
    )

    outcome_counts = (
        outcomes
        .value_counts()
        .to_dict()
    )

    return {
        str(k): int(v)
        for k, v in outcome_counts.items()
    }


# ============================================================
# 11. REPORTING PERIOD
# ============================================================

def analyze_reporting_period(case_df):

    valid_dates = case_df[
        "receivedate"
    ].dropna()

    if len(valid_dates) == 0:

        return {
            "start": None,
            "end": None
        }

    start_date = valid_dates.min()

    end_date = valid_dates.max()

    return {
        "start": start_date.strftime(
            "%Y-%m-%d"
        ),

        "end": end_date.strftime(
            "%Y-%m-%d"
        )
    }


# ============================================================
# 12. MONTHLY TREND
# ============================================================

def analyze_monthly_trend(case_df):

    valid_df = case_df[
        case_df["receivedate"].notna()
    ].copy()

    monthly_counts = (
        valid_df
        .set_index("receivedate")
        .resample("ME")
        .size()
    )

    # Convert:
    #
    # 2025-01-31
    #
    # into:
    #
    # 2025-01

    monthly_counts.index = (
        monthly_counts.index
        .strftime("%Y-%m")
    )

    return {
        str(k): int(v)
        for k, v in monthly_counts.items()
    }


# ============================================================
# 13. BUILD COMPLETE EVIDENCE PACKET
# ============================================================

def build_evidence_packet(df):

    # Prepare data
    df = prepare_data(df)

    # Create case-level dataframe
    case_df = create_case_df(df)

    # ----------------------------
    # Reporting period
    # ----------------------------

    reporting_period = (
        analyze_reporting_period(case_df)
    )

    # ----------------------------
    # Case counts
    # ----------------------------

    case_counts = (
        analyze_case_counts(case_df)
    )

    # ----------------------------
    # Alert cases
    # ----------------------------

    alert_analysis = (
        analyze_alert_cases(case_df)
    )

    # ----------------------------
    # Patient characteristics
    # ----------------------------

    age_analysis = (
        analyze_age(case_df)
    )

    sex_analysis = (
        analyze_sex(case_df)
    )

    country_analysis = (
        analyze_country(case_df)
    )

    # ----------------------------
    # Reactions
    # ----------------------------

    reaction_analysis = (
        analyze_reactions(df)
    )

    # ----------------------------
    # Outcomes
    # ----------------------------

    outcome_analysis = (
        analyze_outcomes(df)
    )

    # ----------------------------
    # Trends
    # ----------------------------

    monthly_trend = (
        analyze_monthly_trend(case_df)
    )

    # ----------------------------
    # Final packet
    # ----------------------------

    evidence_packet = {

        "dataset": {
            "rows": int(len(df)),
            "unique_cases": int(
                case_df["safetyreportid"].nunique()
            )
        },

        "reporting_period": reporting_period,

        "case_analysis": case_counts,

        "alert_analysis": alert_analysis,

        "patient_characteristics": {

            "age": age_analysis,

            "sex": sex_analysis,

            "country": country_analysis
        },

        "reaction_analysis": reaction_analysis,

        "outcome_analysis": outcome_analysis,

        "trend_analysis": {
            "monthly_case_counts": monthly_trend
        },

        # Important limitation from the
        # challenge dataset:
        "history_of_actions": {
            "status": "No action information supplied"
        },

        "expectedness": {
            "status": "Not available - no product label/CCDS supplied"
        },

        "system_organ_class": {
            "status": "Unavailable - SOC field not supplied"
        },

        "country_field_used": "occurcountry"
    }

    return evidence_packet