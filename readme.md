# GenRAI — Evidence-Grounded PADER-Style Safety Report Generation

> **Version 0 — Working Prototype**

GenRAI is an AI-assisted pharmacovigilance reporting prototype that transforms Individual Case Safety Report (ICSR) data into a structured PADER-style safety report.

The system is designed around a simple principle:

> **Use deterministic code for data analysis and use the LLM only for evidence-grounded narrative generation.**

The prototype was demonstrated using a Bisoprolol ICSR dataset containing **1,068 dataset rows representing 1,024 unique safety-report cases**.

GenRAI is a research/prototype system and **not a validated regulatory reporting system**. Generated reports require qualified human review before regulatory use.

---

# 1. What GenRAI Does

GenRAI converts raw ICSR data into:

```text
Raw ICSR Dataset
       │
       ▼
Deterministic Analysis
       │
       ├── Case Listing
       ├── Case-Level Summary
       ├── Seriousness Analysis
       ├── Patient Characteristics
       ├── Geographic Distribution
       ├── Reaction Analysis
       ├── Reaction-Level Outcomes
       └── Monthly Trends
       │
       ▼
Evidence Packet
       │
       ▼
Controlled Prompt Templates
       │
       ▼
Gemini
       │
       ▼
PADER-Style Markdown Report
       │
       ▼
PDF
       │
       ▼
Human Review
```

The generated report contains:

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

# 2. Project Architecture

The architecture separates **computation** from **language generation**.

```text
                         ┌──────────────────────┐
                         │     ICSR Dataset     │
                         │       CSV File       │
                         └──────────┬───────────┘
                                    │
                                    ▼
                         ┌──────────────────────┐
                         │ Deterministic Python │
                         │      Analysis        │
                         ├──────────────────────┤
                         │ Case analysis        │
                         │ Patient analysis     │
                         │ Reaction analysis    │
                         │ Outcome analysis     │
                         │ Monthly trends       │
                         └──────────┬───────────┘
                                    │
                                    ▼
                         ┌──────────────────────┐
                         │   Evidence Packet    │
                         │  evidence_packet.json│
                         └──────────┬───────────┘
                                    │
                                    ▼
                  ┌──────────────────────────────────┐
                  │       Prompt Templates            │
                  │      prompts/*.txt               │
                  │                                  │
                  │ {{EVIDENCE}} is replaced with   │
                  │ the approved evidence packet     │
                  └────────────────┬─────────────────┘
                                   │
                                   ▼
                         ┌──────────────────────┐
                         │      Gemini LLM      │
                         │ Narrative generation │
                         └──────────┬───────────┘
                                    │
                                    ▼
                         ┌──────────────────────┐
                         │   final_pader.md     │
                         └──────────┬───────────┘
                                    │
                                    ▼
                         ┌──────────────────────┐
                         │   PDF Generation     │
                         │  final_padder.pdf    │
                         └──────────┬───────────┘
                                    │
                                    ▼
                         ┌──────────────────────┐
                         │     Human Review     │
                         └──────────────────────┘

    
```


### Where does the data go?

The CSV dataset is loaded by the deterministic analysis layer.

The analysis layer produces structured outputs such as:

```text
output/
├── case_listing.csv
├── case_summary.csv
└── evidence_packet.json
```

The evidence packet is then supplied to the LLM through controlled prompts.

### Where is AI involved?

The Gemini API is used for **narrative generation**.

It generates report sections such as:

* Narrative Summary
* Summary Analysis
* Reaction Analysis
* Serious Cases / Alerts
* Trends
* History of Actions

### Where is AI NOT involved?

The LLM is not responsible for calculating the primary case statistics.

For example, the following are calculated by deterministic Python analysis:

* Unique case count
* Serious/non-serious counts
* Age distributions
* Sex distributions
* Country distributions
* Reaction frequencies
* Reaction-level outcomes
* Monthly case counts

This separation is intentional.

---

# 3. Why Deterministic Analysis and AI Are Separated

A regulatory safety report contains many numerical values that must remain consistent with the source data.

Allowing an LLM to independently calculate these values introduces unnecessary risk.

Therefore GenRAI follows:

```text
DATA
 ↓
DETERMINISTIC COMPUTATION
 ↓
APPROVED EVIDENCE
 ↓
LLM NARRATIVE
```

Instead of:

```text
DATA
 ↓
LLM
 ↓
LLM calculates + interprets + writes
```

The first architecture makes the numerical evidence reproducible and allows the generated narrative to be compared against a known evidence packet.

The LLM is therefore primarily responsible for **language generation**, not primary statistical computation.

---

# 4. Running GenRAI

## Prerequisites

* Python 3.x
* A Gemini API key
* Git
* The supplied ICSR dataset

Clone the repository:

```bash
git clone https://github.com/kurapati-bhargavi/GenRAI-PADER-Safety-Reoprt.git
cd GenRAI-PADER-Safety-Reoprt
```

Create and activate a virtual environment:

### Windows PowerShell

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```text
GEMINI_API_KEY=YOUR_API_KEY
```

Do not commit `.env` to GitHub.

---

# 5. Regenerating the Deterministic Analysis

Run:

```powershell
python src/run_analysis.py
```

This loads the ICSR dataset and generates the evidence-related outputs.

Expected outputs include:

```text
output/
├── case_listing.csv
├── case_summary.csv
└── evidence_packet.json
```

The evidence packet is the structured input used by the narrative-generation stage.

---

# 6. Generating the PADER-Style Report

Run:

```powershell
python src/generate_report.py
```

The script:

1. Loads `evidence_packet.json`.
2. Loads the controlled prompt templates.
3. Inserts the evidence packet into each prompt.
4. Sends the prompt to Gemini.
5. Generates the individual report sections.
6. Combines the sections into `final_pader.md`.

The final Markdown report is generated at:

```text
output/final_pader.md
```

The PDF generation step then produces:

```text
output/final_padder.pdf
```

> Note: Gemini API quota/rate limits can prevent report regeneration even when the local code is correct. This is an external API limitation rather than an analysis failure.

---

# 7. What Prompts Does GenRAI Actually Use?

GenRAI does not use one generic prompt for the entire report.

It uses separate prompt templates:

```text
prompts/
├── narrative_summary.txt
├── case_summary.txt
├── reaction_analysis.txt
├── serious_cases.txt
├── trends.txt
└── history_actions.txt
```

Each template contains the evidence placeholder:

```text
{{EVIDENCE}}
```

The Python generation code performs:

```python
prompt = template.replace(
    "{{EVIDENCE}}",
    evidence_text
)
```

Therefore, conceptually, each request assembled by GenRAI is:

```text
[SECTION-SPECIFIC INSTRUCTIONS]

+

[APPROVED EVIDENCE PACKET]

+

[GROUNDING / SAFETY RULES]
```

For example, the History of Actions prompt explicitly states:

```text
You are generating the "History of Actions" section of a
PADER-style regulatory safety report.

Use ONLY the approved evidence packet.

The evidence packet states:

"No action information supplied"

Therefore:

Do NOT invent:
- labeling changes
- regulatory communications
- safety studies
- monitoring activities
- risk minimization actions

Clearly state that no history-of-actions information was supplied
for this exercise.

Return only the report section.

APPROVED EVIDENCE:

{{EVIDENCE}}
```

The Narrative Summary prompt similarly instructs the model to use only the evidence packet and prohibits unsupported calculations, causal relationships, safety conclusions, and invented information.

The Summary Analysis prompt explicitly states that:

```text
1,068 dataset rows represent 1,024 unique cases.
```

and that reaction outcomes are **reaction-level counts**, rather than case-level counts.

---

# 8. How Does GenRAI Stay Grounded?

Grounding is implemented through an evidence-first architecture.

The chain is:

```text
Raw Dataset
     ↓
Deterministic Analysis
     ↓
Evidence Packet
     ↓
Prompt
     ↓
Gemini
     ↓
Generated Narrative
```

The LLM receives the evidence packet rather than being asked to independently inspect or calculate the raw dataset.

For example:

```text
evidence_packet.json

    unique_cases: 1024
    serious_cases: 1023
    non_serious_cases: 1
    ...
```

is inserted into the prompt through:

```text
{{EVIDENCE}}
```

The model is explicitly instructed:

* Use only the evidence packet.
* Do not calculate new numbers.
* Do not invent missing information.
* Do not infer SOC classifications.
* Do not determine expectedness without label/CCDS information.
* Do not invent safety actions.
* Do not infer causal relationships.
* Do not describe numerical trends as safety signals unless supported.

This provides **evidence-constrained generation**.

### Important limitation

V1/V0 does **not** contain a fully automated sentence-level fact checker.

Therefore grounding is enforced primarily through:

1. deterministic evidence generation,
2. controlled prompts,
3. restricted evidence context,
4. human review.

A future version could automatically extract claims from generated text and compare them against the evidence packet.

---

# 9. Demonstration Dataset

The prototype was demonstrated using a Bisoprolol ICSR dataset.

The analysis produced:

```text
Dataset rows:       1,068
Unique cases:       1,024
Serious cases:      1,023
Non-serious cases:  1
```

The dataset also contains reaction-level outcome information.

For example:

```text
Recovered/resolved:                         1,347
Unknown:                                    1,135
Not recovered/not resolved/ongoing:           569
Recovering/resolving:                         420
Fatal:                                        137
Recovered/resolved with sequelae:              34
```

These are explicitly treated as **reaction-level observations**, not unique case counts.

---

# 10. Example Generated Reactions

The deterministic reaction analysis identifies frequently reported Preferred Terms.

Examples from the demonstration dataset include:

```text
Acute kidney injury       22
Drug ineffective          12
Cerebral haemorrhage       7
Hyponatraemia              6
Cholestasis                6
Hypokalaemia               6
```

The system reports these as observed dataset frequencies.

It does not automatically conclude that these reactions are caused by Bisoprolol.

---

# 11. How Would GenRAI Be Evaluated at Scale?

A single successful report is not sufficient to demonstrate reliability.

For a larger evaluation, GenRAI should be tested across approximately **1,000 generated reports** using multiple datasets, repeated runs, and controlled test cases.

The evaluation should include at least the following dimensions.

## 11.1 Numerical Accuracy

Compare every deterministic value in the generated report against the evidence packet.

Examples:

```text
unique case count
serious case count
age-group counts
sex counts
country counts
reaction counts
outcome counts
monthly counts
```

Metric:

```text
Numerical Accuracy =
Correct numerical claims / Total numerical claims
```

The target should be close to 100% for claims that are explicitly present in the evidence packet.

---

## 11.2 Evidence-Grounding Accuracy

Extract factual claims from generated reports and determine whether each claim is supported by the evidence packet.

Possible metric:

```text
Grounded Claim Rate =
Evidence-supported claims / Total factual claims
```

Unsupported claims should be categorized separately.

---

## 11.3 Unsupported-Claim Rate

Measure how frequently the model introduces information that is absent from the evidence packet.

Examples:

* invented regulatory actions
* invented safety conclusions
* invented causal relationships
* unsupported medical interpretations
* unsupported expectedness conclusions

---

## 11.4 Section Completeness

Check whether each generated report contains all required sections:

```text
Reporting Period
Narrative Summary
Case Summary
Reaction Analysis
Serious Cases / Alerts
Trends
History of Actions
Case Listing
Human Review
```

---

## 11.5 Generation Reliability

Measure:

* API failures
* timeout rate
* malformed responses
* empty sections
* incomplete reports
* PDF generation failures

---

## 11.6 Reproducibility

Run the same evidence packet multiple times and compare:

* numerical values
* required sections
* unsupported claims
* structural completeness

The deterministic analysis should remain reproducible even when the generated language varies.

---

# 12. Known Limitations

GenRAI is intentionally presented as a prototype.

### No Interactive Dashboard

The current implementation is primarily a Python/command-line workflow.

An interactive dashboard/UI has **not been implemented**.

A future version could provide:

```text
Dataset Upload
      ↓
Analysis Dashboard
      ↓
Charts / Tables
      ↓
Report Preview
      ↓
Human Review
      ↓
PDF Export
```

---

### No Automated MedDRA SOC Mapping

SOC information is not supplied in the demonstration dataset.

GenRAI therefore does not infer or fabricate SOC classifications.

---

### No Automated Expectedness Assessment

No product label or CCDS was supplied for the demonstration.

Expectedness is therefore not determined.

---

### No Automated Causality Assessment

GenRAI does not infer causal relationships between Bisoprolol and reported reactions.

---

### No Automated Regulatory Submission

The generated PDF is a draft report.

GenRAI does not submit reports to regulatory authorities.

---

### Human Review Is Required

The final report must be reviewed by an appropriate human reviewer before regulatory use.

The reviewer should verify:

* deterministic analysis
* narrative accuracy
* case-level traceability
* regulatory wording
* trend interpretation
* completeness of the supplied dataset

---

### LLM API Dependency

Narrative generation depends on the Gemini API.

API quota, rate limits, authentication problems, network failures, or service availability can prevent report generation.

---

### No Automated Sentence-Level Verification

The current prototype does not automatically verify every generated sentence against the evidence packet.

This is a major area for future improvement.

---

# 13. Current Output Structure

A successful analysis produces:

```text
output/
├── case_listing.csv
├── case_summary.csv
├── evidence_packet.json
├── final_pader.md
└── final_padder.pdf
```

The generated files allow the report to be traced back through the analysis pipeline.

---

# 14. Reproducibility

The system is designed so that the deterministic analysis can be reproduced from the same source dataset.

The intended workflow is:

```text
Same Dataset
     ↓
Same Analysis Code
     ↓
Same Evidence Packet
```

The narrative generation may vary because LLM generation is probabilistic, but the underlying deterministic numerical evidence should remain consistent.

---

# 15. V0 Scope

Version 0 focuses on proving the core reporting pipeline:

```text
ICSR Data
   ↓
Deterministic Analysis
   ↓
Evidence Packet
   ↓
Evidence-Grounded LLM Generation
   ↓
PADER-Style Report
   ↓
PDF
```

The purpose of V0 is not to provide a production-ready regulatory platform.

It establishes the foundation for future development.

---

# 16. Future Work

Future versions can extend GenRAI with:

* Interactive dashboard
* Dataset upload interface
* Report preview/editor
* Automated claim-to-evidence verification
* Automated quality-control checks
* MedDRA terminology integration
* Product label/CCDS integration
* Audit trail
* Report versioning
* Batch processing
* Large-scale evaluation
* Human-review workflow
* Production database
* Authentication and role-based access

---

# 17. Project Status

**Project:** GenRAI

**Version:** 0 — Working Prototype

**Primary capability:** Evidence-grounded AI-assisted PADER-style safety report generation

**Deterministic analysis:** Implemented

**Evidence packet:** Implemented

**LLM narrative generation:** Implemented

**PADER-style Markdown report:** Implemented

**PDF generation:** Implemented

**Interactive dashboard:** Not implemented

**Automated regulatory submission:** Not implemented

**Human review:** Required

---

# 18. Important Disclaimer

GenRAI is an academic/research prototype intended to demonstrate an evidence-grounded approach to AI-assisted pharmacovigilance reporting.

It should not be interpreted as a validated pharmacovigilance system or as a replacement for qualified regulatory, medical, or safety review.

All generated reports require appropriate human verification before being used for regulatory purposes.
