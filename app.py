import io
import re

import pandas as pd
import streamlit as st
from pypdf import PdfReader

st.set_page_config(
    page_title="AI Resume Screening Dashboard",
    page_icon="🎯",
    layout="wide",
)

# Skill taxonomy reconstructed from the final Streamlit app in the supplied PDF.
SKILL_TAXONOMY = {
    "python": ["python", "python3", "py"],
    "javascript": ["javascript", "js", "ecmascript"],
    "typescript": ["typescript", "ts"],
    "java": ["java", "core java"],
    "sql": ["sql", "mysql", "postgresql", "sqlite"],
    "react": ["react", "react.js", "reactjs"],
    "node.js": ["node.js", "nodejs", "node"],
    "docker": ["docker", "containerization"],
    "aws": ["aws", "amazon web services", "ec2", "s3"],
    "spring": ["spring", "spring boot"],
}

KEYWORD_TO_SKILL = {}
for canonical, keywords in SKILL_TAXONOMY.items():
    for keyword in keywords:
        KEYWORD_TO_SKILL[keyword.lower()] = canonical


def extract_skills_from_text(text: str) -> list[str]:
    """Find known technical skills in resume text."""
    text_lower = " " + (text or "").lower() + " "
    found = set()

    for keyword, canonical in KEYWORD_TO_SKILL.items():
        pattern = r"(?:\b|_)" + re.escape(keyword) + r"(?:\b|_)"
        if re.search(pattern, text_lower):
            found.add(canonical)

    return sorted(found)


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract text from all readable pages in an uploaded PDF."""
    try:
        reader = PdfReader(io.BytesIO(file_bytes))
        pages_text = []

        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                pages_text.append(page_text)

        return "\n".join(pages_text).strip()
    except Exception as exc:
        st.warning(f"Could not read one PDF: {exc}")
        return ""


st.title("🎯 AI-Based Resume Screening & Student Shortlisting Dashboard")
st.write(
    "Upload candidate PDF resumes and compare their listed technical skills "
    "with the requirements for a role."
)

st.sidebar.header("📌 Job Description & Criteria")
jd_text = st.sidebar.text_area(
    "Enter Job Description",
    "Looking for a Full Stack Engineer with strong React, Node.js, "
    "TypeScript, SQL, Docker and AWS skills.",
    height=180,
)
required_skills_input = st.sidebar.text_input(
    "Required Skills (comma separated)",
    "react, node.js, typescript, sql, docker, aws",
)
required_skills = [
    skill.strip().lower()
    for skill in required_skills_input.split(",")
    if skill.strip()
]

st.subheader("📁 Upload Candidate Resumes")
uploaded_files = st.file_uploader(
    "Upload one or more PDF resumes",
    type=["pdf"],
    accept_multiple_files=True,
)

if uploaded_files:
    st.success(f"Successfully loaded {len(uploaded_files)} PDF resume(s).")

    if st.button("🚀 Run AI Screening", type="primary"):
        results = []

        with st.spinner("Extracting resume text and comparing skills..."):
            for uploaded_file in uploaded_files:
                raw_text = extract_text_from_pdf(uploaded_file.getvalue())
                candidate_skills = extract_skills_from_text(raw_text)

                matching = [
                    skill for skill in required_skills
                    if skill in candidate_skills
                ]
                missing = [
                    skill for skill in required_skills
                    if skill not in candidate_skills
                ]

                score = (
                    round((len(matching) / len(required_skills)) * 100, 1)
                    if required_skills else 100.0
                )

                # These labels reproduce the thresholds shown in the final
                # Streamlit code in the supplied notebook PDF.
                status = (
                    "Shortlisted" if score >= 60
                    else "Waitlist" if score >= 40
                    else "Rejected"
                )

                results.append({
                    "Candidate File": uploaded_file.name,
                    "Score (%)": score,
                    "Status": status,
                    "Matched Skills": ", ".join(matching) if matching else "None",
                    "Missing Skills": ", ".join(missing) if missing else "None",
                })

        if results:
            result_df = pd.DataFrame(results).sort_values(
                by="Score (%)", ascending=False
            )
            st.subheader("🏆 Shortlisting Leaderboard")
            st.dataframe(result_df, use_container_width=True, hide_index=True)

            csv_data = result_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                "Download results as CSV",
                data=csv_data,
                file_name="resume_screening_results.csv",
                mime="text/csv",
            )
else:
    st.info("Upload one or more PDF resumes to begin screening.")

with st.expander("How the score is calculated"):
    st.write(
        "Score = (number of required skills found in the resume ÷ "
        "number of required skills entered) × 100."
    )
    st.write(
        "Shortlisted: 60% or above · Waitlist: 40% to below 60% · "
        "Rejected: below 40%."
    )

st.warning(
    "This is a basic keyword-based screening aid reconstructed from the "
    "notebook's final Streamlit app. It does not verify skill proficiency "
    "and must not make hiring decisions. A human reviewer should inspect "
    "every resume and consider context, experience and fairness."
)
