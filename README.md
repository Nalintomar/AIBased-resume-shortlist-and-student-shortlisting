# AI-Based Resume Screening & Student Shortlisting System

This project folder contains a runnable reconstruction of the **final Streamlit
resume-screening app** shown in the PDF notebook shared by the user.

## Source and attribution

The supplied notebook PDF identifies **Nirmit Singh** as its author. This
reconstruction is based on the code visible in that PDF and should be used
only with the author's permission. Keep appropriate attribution and describe
your own changes honestly when publishing it.

The PDF is an export, not the original `.ipynb` notebook. Several code lines
are visibly cut off, and the notebook overwrites `app.py` multiple times.
Therefore, this folder reconstructs the final Streamlit version and repairs
the truncated UI/default strings so it can run. It is not a byte-for-byte copy
of the original notebook.

## Features

- Upload multiple PDF resumes.
- Extract text from PDF files using `pypdf`.
- Detect technical skills using a keyword taxonomy.
- Compare detected skills with skills entered by the reviewer.
- Calculate a skill-match percentage.
- Display a ranked results table with matched and missing skills.
- Download the results as CSV.

## Requirements

- Python 3.10 or later recommended
- pip

## Run locally

Open a terminal in this project folder and run:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install packages:

```bash
pip install -r requirements.txt
```

Start the app:

```bash
python -m streamlit run app.py
```

Open the local URL printed in the terminal (usually `http://localhost:8501`).

## Important implementation notes

The final Streamlit code visible in the PDF uses skill-keyword matching and
the thresholds 60% / 40%. The notebook also contains separate experiments
with TF-IDF and Logistic Regression, plus a Flask code snippet that imports
a missing `screener.py`. Those notebook sections are not integrated into the
final `app.py` shown in the PDF, so this folder does not claim to provide a
working trained classifier or Flask API.

The small synthetic dataset and the reported 100% classifier score in the
notebook are not sufficient evidence of real-world performance. Do not
describe this app as a validated hiring model. Use its score only as a
preliminary review aid, keep a human in control, and do not automatically
reject candidates.
