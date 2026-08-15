import json
import os

from dotenv import load_dotenv
from google import genai


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

EVIDENCE_PATH = os.path.join(
    BASE_DIR,
    "output",
    "evidence_packet.json"
)

PROMPT_DIR = os.path.join(
    BASE_DIR,
    "prompts"
)

OUTPUT_DIR = os.path.join(
    BASE_DIR,
    "output"
)

FINAL_REPORT_PATH = os.path.join(
    OUTPUT_DIR,
    "final_pader.md"
)


# --------------------------------------------------
# LOAD ENVIRONMENT
# --------------------------------------------------

load_dotenv(
    os.path.join(BASE_DIR, ".env")
)


API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found in .env"
    )


client = genai.Client(
    api_key=API_KEY
)


# --------------------------------------------------
# LOAD EVIDENCE
# --------------------------------------------------

with open(
    EVIDENCE_PATH,
    "r",
    encoding="utf-8"
) as f:

    evidence = json.load(f)


evidence_text = json.dumps(
    evidence,
    indent=2,
    ensure_ascii=False
)


# --------------------------------------------------
# GENERATE ONE SECTION
# --------------------------------------------------

def generate_section(prompt_file):

    prompt_path = os.path.join(
        PROMPT_DIR,
        prompt_file
    )

    with open(
        prompt_path,
        "r",
        encoding="utf-8"
    ) as f:

        template = f.read()


    prompt = template.replace(
        "{{EVIDENCE}}",
        evidence_text
    )


    response = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=prompt
    )


    return response.text


# --------------------------------------------------
# GENERATE REPORT
# --------------------------------------------------

def generate_report():

    print("Generating PADER sections...")

    narrative = generate_section(
        "narrative_summary.txt"
    )

    print("✓ Narrative Summary")

    case_summary = generate_section(
        "case_summary.txt"
    )

    print("✓ Summary Analysis of Cases")

    reaction_analysis = generate_section(
        "reaction_analysis.txt"
    )

    print("✓ Reaction Analysis")

    serious_cases = generate_section(
        "serious_cases.txt"
    )

    print("✓ Serious Cases / Alerts")

    trends = generate_section(
        "trends.txt"
    )

    print("✓ Trends")

    history_actions = generate_section(
        "history_actions.txt"
    )

    print("✓ History of Actions")


    # --------------------------------------------------
    # CASE INDEX
    # --------------------------------------------------

    case_index = """
## 8. Case Index / Listing

The supplied dataset contains 1,024 unique safety report cases
represented by 1,068 rows. Individual case-level information can
be traced to the source dataset using the `safetyreportid` field.

The complete case listing is retained in the source dataset supplied
for this analysis.
"""


    # --------------------------------------------------
    # FINAL REPORT
    # --------------------------------------------------

    final_report = f"""
# Bisoprolol PADER-Style Safety Report

## 1. Reporting Period

**Product:** Bisoprolol

**Report Type:** PADER-style safety report

**Reporting Period:** 27 December 2024 – 26 December 2025

**Data Source:** Bisoprolol ICSR dataset

---

{narrative}

---

## 3. Summary Analysis of Cases

{case_summary}

---

## 4. Reaction / Adverse Event Analysis

{reaction_analysis}

---

## 5. Serious Cases / 15-Day Alerts

{serious_cases}

---

## 6. Trends and Important Observations

{trends}

---

## 7. History of Actions

{history_actions}

---

{case_index}

---

## 9. Human Review

This report is a generated draft and requires human review before
being treated as final.

The reviewer should verify:

- deterministic analysis results
- generated narrative sections
- case-level traceability
- regulatory wording
- interpretation of observed trends
- completeness of supplied data

No generated section should be considered final without appropriate
human review.
"""


    with open(
        FINAL_REPORT_PATH,
        "w",
        encoding="utf-8"
    ) as f:

        f.write(final_report)


    print()
    print("====================================")
    print("FINAL PADER GENERATED SUCCESSFULLY")
    print("====================================")
    print(FINAL_REPORT_PATH)


# --------------------------------------------------
# RUN
# --------------------------------------------------

if __name__ == "__main__":
    generate_report()
# import json
# import os

# from dotenv import load_dotenv
# from google import genai


# # ============================================================
# # PROJECT PATHS
# # ============================================================

# BASE_DIR = os.path.dirname(
#     os.path.dirname(os.path.abspath(__file__))
# )

# EVIDENCE_PATH = os.path.join(
#     BASE_DIR,
#     "output",
#     "evidence_packet.json"
# )

# OUTPUT_DIR = os.path.join(
#     BASE_DIR,
#     "output"
# )

# FINAL_REPORT_PATH = os.path.join(
#     OUTPUT_DIR,
#     "final_pader.md"
# )


# # ============================================================
# # LOAD ENVIRONMENT
# # ============================================================

# load_dotenv(
#     os.path.join(BASE_DIR, ".env")
# )

# API_KEY = os.getenv("GEMINI_API_KEY")

# if not API_KEY:
#     raise ValueError(
#         "GEMINI_API_KEY not found in .env"
#     )

# client = genai.Client(
#     api_key=API_KEY
# )


# # ============================================================
# # LOAD APPROVED EVIDENCE
# # ============================================================

# with open(
#     EVIDENCE_PATH,
#     "r",
#     encoding="utf-8"
# ) as f:

#     evidence = json.load(f)


# evidence_text = json.dumps(
#     evidence,
#     indent=2,
#     ensure_ascii=False
# )


# # ============================================================
# # MASTER PROMPT
# # ============================================================

# MASTER_PROMPT = r"""
# You are generating a PADER-style regulatory safety report from an
# APPROVED DETERMINISTIC EVIDENCE PACKET.

# The evidence packet below is the ONLY source of factual information.

# Your task is to generate the complete report in Markdown.

# ============================================================
# CRITICAL RULES
# ============================================================

# 1. USE ONLY INFORMATION PRESENT IN THE APPROVED EVIDENCE PACKET.

# 2. DO NOT invent:
#    - numbers
#    - cases
#    - reactions
#    - outcomes
#    - countries
#    - patient characteristics
#    - regulatory actions
#    - safety signals
#    - causal relationships
#    - expectedness
#    - SOC classifications
#    - medical conclusions

# 3. Do not perform new calculations.

# 4. Do not infer information that is not explicitly present.

# 5. Maintain a neutral, factual, regulatory-review tone.

# 6. Do not provide medical advice.

# 7. Do not make a safety conclusion.

# 8. Do not claim that a reaction is caused by Bisoprolol.

# 9. Do not classify any event as a safety signal.

# 10. SOC analysis MUST remain unavailable because SOC data was
#     not supplied.

# 11. Expectedness MUST remain unavailable because no product
#     label or CCDS was supplied.

# 12. Outcomes must be clearly identified as REACTION-LEVEL
#     outcomes when the evidence identifies them that way.

# 13. IMPORTANT:
#     1,068 dataset rows represent 1,024 unique cases.
#     Never describe 1,068 rows as 1,068 cases.

# 14. Use the supplied top_reactions and top_serious_reactions
#     values exactly.

# 15. Use the supplied monthly YYYY-MM case counts exactly.

# 16. Describe monthly patterns only as numerical observations.
#     Do not interpret them as safety signals.

# 17. For country analysis, use the country field identified in
#     the evidence packet.

# 18. Reactions must be reported at the Preferred Term (PT) level.

# 19. Do not add general medical knowledge about Bisoprolol.

# 20. Do not add information from the internet.

# ============================================================
# HISTORY OF ACTIONS RULE
# ============================================================

# The evidence packet states:

# "No action information supplied"

# Therefore DO NOT write statements such as:

# - No labeling changes occurred.
# - No regulatory communications occurred.
# - No safety studies occurred.
# - No monitoring occurred.
# - No risk minimization actions occurred.

# Those facts are NOT supported by the evidence.

# Instead write only that:

# "No history-of-actions information was supplied for this
# exercise. Therefore, no assessment of safety-related actions
# can be made from the supplied dataset."

# ============================================================
# CASE LISTING RULE
# ============================================================

# A generated file named:

# case_listing.csv

# contains the case-level listing.

# The report should state that the case listing is available in
# case_listing.csv and that cases can be traced using the
# safetyreportid field when supported by the evidence.

# ============================================================
# REPORT STRUCTURE
# ============================================================

# Generate EXACTLY the following sections:

# # Bisoprolol PADER-Style Safety Report

# ## 1. Reporting Period

# Include:
# - Product
# - Report Type
# - Reporting Period
# - Data Source

# ---

# ## 2. Narrative Summary and Analysis

# Include these subsections:

# ### Reporting Period and Case Volume

# ### Patient Characteristics

# ### Geographic Distribution

# ### Major Reported Reactions

# ### Outcomes

# ### Trends and Important Observations

# Do not provide an overall safety conclusion.

# ---

# ## 3. Summary Analysis of Cases

# Include:

# ### Case Seriousness and Alert Status

# ### Patient Characteristics

# ### Age Distribution

# ### Sex Distribution

# ### Geographic Distribution

# ### Temporal Distribution (Monthly Case Counts)

# ### Reaction-Level Outcome Information

# ### Additional Information

# Clearly state unavailable information where supported by
# the evidence packet.

# ---

# ## 4. Reaction / Adverse Event Analysis

# Include:

# ### Overview of Case Dataset

# ### System Organ Class (SOC) Analysis

# ### Expectedness and Causality Assessment

# ### Most Frequently Reported Reactions (Preferred Term Level)

# ### Most Frequently Reported Serious Reactions (Preferred Term Level)

# ### Reaction-Level Outcomes

# Do not infer causality or safety signals.

# ---

# ## 5. Serious Cases / 15-Day Alerts

# Include:

# ### Overview of Case Seriousness

# ### Expedited Alert Analysis

# ### Adverse Reaction Profile

# ### Data Limitations

# IMPORTANT:

# If the evidence says that cases were identified by an
# "expedite criteria" field, describe this as dataset-based
# identification only.

# Do NOT state that these cases legally constitute 15-day
# alerts.

# Use wording similar to:

# "The identification of these cases in the supplied dataset
# as fulfilling the expedited reporting criterion does not
# independently establish that a case constitutes a legal
# 15-day Alert report."

# ---

# ## 6. Trends and Important Observations

# Report the supplied monthly case counts.

# Clearly identify December 2024 and December 2025 as partial
# reporting months where the evidence supports that.

# Describe peaks and decreases only as numerical observations.

# ---

# ## 7. History of Actions

# State only that no history-of-actions information was supplied.

# Do not claim that specific actions did or did not occur.

# ---

# ## 8. Case Index / Listing

# State:

# - 1,024 unique cases
# - 1,068 dataset rows
# - case traceability through safetyreportid where supplied
# - generated case listing available as case_listing.csv

# ---

# ## 9. Human Review

# Include:

# This report is a generated draft and requires human review
# before being treated as final.

# The reviewer should verify:

# - deterministic analysis results
# - generated narrative sections
# - case-level traceability
# - regulatory wording
# - interpretation of observed trends
# - completeness of supplied data

# No generated section should be considered final without
# appropriate human review.

# ============================================================
# FORMATTING RULES
# ============================================================

# - Return Markdown only.
# - Do not put the report inside a ```markdown code block.
# - Do not add explanations before or after the report.
# - Do not repeat section headings unnecessarily.
# - Do not create duplicate headings.
# - Keep numerical precision reasonable and consistent with the
#   evidence packet.
# - Preserve the meaning of the evidence packet.
# - Do not calculate new percentages or totals.

# ============================================================
# APPROVED EVIDENCE PACKET
# ============================================================

# """ + evidence_text


# # ============================================================
# # GENERATE COMPLETE REPORT — ONE API CALL
# # ============================================================

# def generate_report():

#     print("Loading approved evidence packet...")

#     print(
#         f"Evidence file: {EVIDENCE_PATH}"
#     )

#     print()
#     print("Generating complete PADER report...")
#     print("Using ONE Gemini API request...")

#     try:

#         response = client.models.generate_content(
#             model="gemini-3.5-flash",
#             contents=MASTER_PROMPT
#         )

#     except Exception as e:

#         print()
#         print("====================================")
#         print("GEMINI API ERROR")
#         print("====================================")
#         print(e)
#         print()
#         print(
#             "The report was NOT overwritten."
#         )
#         return


#     if not response.text:

#         print()
#         print("ERROR: Gemini returned an empty response.")
#         return


#     final_report = response.text.strip()


#     # --------------------------------------------------------
#     # REMOVE ACCIDENTAL MARKDOWN CODE FENCES
#     # --------------------------------------------------------

#     if final_report.startswith(
#         "```markdown"
#     ):

#         final_report = final_report[
#             len("```markdown"):
#         ].strip()


#     if final_report.endswith(
#         "```"
#     ):

#         final_report = final_report[
#             :-3
#         ].strip()


#     # --------------------------------------------------------
#     # CREATE OUTPUT DIRECTORY
#     # --------------------------------------------------------

#     os.makedirs(
#         OUTPUT_DIR,
#         exist_ok=True
#     )


#     # --------------------------------------------------------
#     # SAVE FINAL MARKDOWN
#     # --------------------------------------------------------

#     with open(
#         FINAL_REPORT_PATH,
#         "w",
#         encoding="utf-8"
#     ) as f:

#         f.write(final_report)


#     # --------------------------------------------------------
#     # VALIDATION
#     # --------------------------------------------------------

#     file_size = os.path.getsize(
#         FINAL_REPORT_PATH
#     )

#     print()
#     print("====================================")
#     print("FINAL PADER GENERATED SUCCESSFULLY")
#     print("====================================")

#     print()
#     print(
#         f"Saved to:\n{FINAL_REPORT_PATH}"
#     )

#     print()
#     print(
#         f"Markdown characters: {len(final_report)}"
#     )

#     print(
#         f"File size: {file_size} bytes"
#     )

#     print()

#     # Basic structural checks

#     required_sections = [
#         "## 1. Reporting Period",
#         "## 2. Narrative Summary and Analysis",
#         "## 3. Summary Analysis of Cases",
#         "## 4. Reaction / Adverse Event Analysis",
#         "## 5. Serious Cases / 15-Day Alerts",
#         "## 6. Trends and Important Observations",
#         "## 7. History of Actions",
#         "## 8. Case Index / Listing",
#         "## 9. Human Review"
#     ]

#     print("Checking report sections...")

#     missing_sections = []

#     for section in required_sections:

#         if section not in final_report:

#             missing_sections.append(
#                 section
#             )


#     if missing_sections:

#         print()
#         print(
#             "WARNING: Some sections are missing:"
#         )

#         for section in missing_sections:

#             print(
#                 f"  - {section}"
#             )

#     else:

#         print(
#             "✓ All required sections present"
#         )


#     # Check important safety wording

#     if (
#         "case_listing.csv"
#         in final_report
#     ):

#         print(
#             "✓ Case listing referenced"
#         )

#     else:

#         print(
#             "⚠ case_listing.csv not referenced"
#         )


#     if (
#         "No history-of-actions information"
#         in final_report
#     ):

#         print(
#             "✓ History-of-actions limitation present"
#         )

#     else:

#         print(
#             "⚠ Check History of Actions wording"
#         )


# # ============================================================
# # RUN
# # ============================================================

# if __name__ == "__main__":

#     generate_report()