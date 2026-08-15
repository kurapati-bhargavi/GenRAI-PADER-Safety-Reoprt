# GenRAI — AI-Assisted PADER-Style Safety Report Generation

## Overview

**GenRAI** is an AI-assisted pharmacovigilance reporting system designed to analyze Individual Case Safety Report (ICSR) data and generate a structured **PADER-style safety report**.

The system combines **deterministic data analysis** with **evidence-grounded Large Language Model (LLM) generation**. Numerical analysis is performed programmatically, while the LLM is used to transform the approved analytical evidence into structured regulatory-style narrative sections.

The generated report is intended as a **draft for human review** and is not intended to replace regulatory or medical review.

---

## Problem Statement

Pharmacovigilance datasets can contain a large number of individual safety-report records. Converting these records into a structured safety report requires several analytical steps, including:

* Identifying unique cases
* Analyzing case seriousness
* Summarizing patient age and sex
* Analyzing geographic distribution
* Identifying frequently reported reactions
* Summarizing reaction-level outcomes
* Analyzing monthly reporting trends
* Preparing structured regulatory-style narratives

GenRAI automates this workflow while maintaining a separation between **data analysis** and **AI-generated narrative content**.

---

## Key Objective

The primary objective of GenRAI is to build a controlled pipeline that:

1. Loads ICSR safety data.
2. Performs deterministic case-level and reaction-level analysis.
3. Generates an evidence packet containing approved analytical results.
4. Uses controlled prompts to generate individual report sections.
5. Combines the generated sections into a PADER-style Markdown report.
6. Converts the report into a PDF.
7. Preserves human review as the final step.

---

## System Architecture

```text
                 ICSR Dataset
                      |
                      v
              Deterministic Analysis
                      |
          +-----------+-----------+
          |           |           |
          v           v           v
     Case Listing  Case Summary  Reaction Analysis
          |           |           |
          +-----------+-----------+
                      |
                      v
             Evidence Packet
             evidence_packet.json
                      |
                      v
              Controlled Prompts
                      |
                      v
                  Gemini LLM
                      |
                      v
             Generated Sections
                      |
                      v
             final_pader.md
                      |
                      v
             PDF Generation
                      |
                      v
             final_padder.pdf
                      |
                      v
                Human Review
```

---
![alt text](image.png)

## Project Structure

```text
GenRAI/
│
├── data/
│   └── Bisoprolol_icsr_sample_1068rows.csv
│
├── src/
│   ├── analysis.py
│   ├── run_analysis.py
│   ├── generate_report.py
│   └── generate_pdf.py
│
├── prompts/
│   ├── narrative_summary.txt
│   ├── case_summary.txt
│   ├── reaction_analysis.txt
│   ├── serious_cases.txt
│   ├── trends.txt
│   └── history_actions.txt
│
├── output/
│   ├── case_listing.csv
│   ├── case_summary.csv
│   ├── evidence_packet.json
│   ├── final_pader.md
│   └── final_padder.pdf
│
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

---

## Workflow

### 1. Load ICSR Dataset

The system loads the supplied Bisoprolol ICSR dataset.

For the demonstration dataset:

* **Total rows:** 1,068
* **Unique cases:** 1,024

The system distinguishes between dataset rows and unique safety-report cases.

---

### 2. Deterministic Analysis

The analysis pipeline produces structured information including:

* Case-level summary
* Case seriousness
* Expedited/alert status supplied by the dataset
* Patient age distribution
* Patient sex distribution
* Geographic distribution
* Preferred Term (PT)-level reactions
* Serious reactions
* Reaction-level outcomes
* Monthly case counts

The numerical results are generated programmatically rather than being calculated by the LLM.

---

### 3. Evidence Packet

The deterministic analysis results are stored in:

```text
output/evidence_packet.json
```

This evidence packet acts as the controlled information source for the report-generation stage.

The LLM receives the approved evidence rather than being asked to independently calculate statistics from the raw dataset.

---

### 4. Controlled LLM Generation

Separate prompts are used for individual report sections:

```text
narrative_summary.txt
case_summary.txt
reaction_analysis.txt
serious_cases.txt
trends.txt
history_actions.txt
```

The prompts instruct the model to:

* Use only the supplied evidence
* Avoid inventing numerical values
* Avoid unsupported medical conclusions
* Avoid unsupported regulatory conclusions
* Avoid inferring System Organ Class when SOC data is unavailable
* Avoid determining expectedness when product label/CCDS information is unavailable
* Avoid inventing safety actions
* Report numerical trends as observations rather than unsupported safety signals

---

## Generated Report Sections

The final report contains:

1. Reporting Period
2. Narrative Summary and Analysis
3. Summary Analysis of Cases
4. Reaction / Adverse Event Analysis
5. Serious Cases / 15-Day Alerts
6. Trends and Important Observations
7. History of Actions
8. Case Index / Listing
9. Human Review

---

## Demonstration Results

Using the supplied Bisoprolol ICSR sample dataset, GenRAI generated the following analytical results:

| Metric                                      | Result |
| ------------------------------------------- | -----: |
| Dataset rows                                |  1,068 |
| Unique cases                                |  1,024 |
| Serious cases                               |  1,023 |
| Non-serious cases                           |      1 |
| Expedited/alert cases identified by dataset |  1,023 |
| Non-expedited cases                         |      1 |

### Frequently Reported Reactions

The leading Preferred Term-level reactions in the generated analysis include:

* Acute kidney injury — 22
* Drug ineffective — 12
* Cerebral haemorrhage — 7
* Cholestasis — 6
* Hypokalaemia — 6
* Hyponatraemia — 6
* Drug interaction — 5
* Hepatic cytolysis — 5
* Joint swelling — 5

### Monthly Reporting Volume

The highest monthly case volume in the reporting period was:

* **July 2025 — 109 cases**

A secondary peak occurred in:

* **October 2025 — 102 cases**

The lowest full-month volume was:

* **August 2025 — 64 cases**

December 2024 represents a partial reporting month beginning on December 27, 2024.

---

## Output Files

### `case_listing.csv`

Contains the case listing generated from the supplied dataset.

### `case_summary.csv`

Contains the case-level summary, including the identification of 1,024 unique cases.

### `evidence_packet.json`

Contains the deterministic analytical evidence used as the input to the LLM generation stage.

### `final_pader.md`

Contains the generated PADER-style safety report in Markdown format.

### `final_padder.pdf`

Contains the generated PDF version of the safety report.

---

## Technology Stack

* **Python**
* **Pandas**
* **JSON**
* **Google Gemini API**
* **python-dotenv**
* **Markdown**
* **PDF generation tools**
* **Git / GitHub**

---

## Running the Project

### 1. Clone the Repository

```bash
git clone https://github.com/kurapati-bhargavi/GenRAI-PADER-Safety-Reoprt.git
cd GenRAI-PADER-Safety-Reoprt
```

### 2. Create a Virtual Environment

Windows:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.venv\Scripts\activate
```

### 3. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure Gemini API Key

Create a `.env` file in the project root:

```text
GEMINI_API_KEY=your_api_key_here
```

Do **not** commit the `.env` file to GitHub.

The repository contains `.env.example` as a template.

### 5. Run Deterministic Analysis

```powershell
python src/run_analysis.py
```

This generates the analytical outputs including:

```text
output/case_listing.csv
output/case_summary.csv
output/evidence_packet.json
```

### 6. Generate the PADER-Style Report

```powershell
python src/generate_report.py
```

This generates:

```text
output/final_pader.md
```

### 7. Generate the PDF

```powershell
python src/generate_pdf.py
```

This generates:

```text
output/final_padder.pdf
```

---

## AI Safety and Grounding Approach

GenRAI follows an **evidence-first architecture**.

Instead of allowing the LLM to independently calculate statistics or make regulatory interpretations, the system first performs deterministic analysis and creates an evidence packet.

The LLM then uses this evidence to generate narrative content.

```text
Raw Data
   ↓
Deterministic Computation
   ↓
Approved Evidence
   ↓
LLM Narrative Generation
   ↓
Human Review
```

This separation helps reduce unsupported numerical claims and keeps the generated report grounded in the available dataset.

---

## Data Limitations

The demonstration dataset does not supply all information that may normally be available in a complete pharmacovigilance reporting workflow.

In particular:

* System Organ Class (SOC) information was not supplied.
* Product label/CCDS information was not supplied, so expectedness was not determined.
* History-of-actions information was not supplied.
* Outcome information is represented at the reaction level rather than the individual case level.
* The generated report does not independently establish causal relationships.
* The generated report does not independently establish legal 15-day alert status.
* The generated report requires human review.

---

## Human Review

GenRAI is an **AI-assisted reporting system**, not an autonomous regulatory decision-making system.

The generated report should be reviewed by an appropriately qualified human reviewer before being considered for any regulatory or medical use.

The reviewer should verify:

* Deterministic analysis results
* Generated narrative sections
* Case-level traceability
* Regulatory wording
* Interpretation of numerical trends
* Completeness of the supplied data
* Appropriate handling of missing information

---

## Disclaimer

This project is a demonstration/prototype of an AI-assisted pharmacovigilance reporting workflow.

The generated PADER-style report is a draft and should not be considered a final regulatory submission or a substitute for qualified pharmacovigilance, medical, statistical, or regulatory review.

---

## Future Improvements

Potential future extensions include:

* Automated MedDRA SOC mapping
* Product label/CCDS integration for expectedness assessment
* More comprehensive case-level outcome analysis
* Interactive safety dashboards
* Automated report validation
* Human review interface
* Multi-product support
* Additional ICSR data formats
* Automated quality-control checks
* Audit logging and version tracking
* Improved PDF formatting and report templates

---

## Author

**Kurapati Bhargavi**

B.Tech — Data Science

GenRAI — AI-Assisted PADER-Style Safety Report Generation
