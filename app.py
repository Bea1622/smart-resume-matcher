import streamlit as st
import re
from pypdf import PdfReader

st.set_page_config(
    page_title="Smart Resume Matcher",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Smart Resume Matcher")
st.subheader("Resume and Job Description Analysis")
st.caption("Developed by Beatrice Marowa")

st.write(
    "Discover matching skills and identify "
    "opportunities to improve your resume."
)

skills = [
    "Excel", "Python", "SQL", "Power BI",
    "Tableau", "Data Analysis", "Project Management",
    "Communication", "Leadership", "Reporting",
    "Business Analysis", "Data Visualization",
    "Budgeting", "Forecasting", "CRM",
    "Stakeholder Management", "Problem Solving",
    "Operations Management", "Microsoft Office",
    "Process Improvement", "Financial Analysis",
    "Supply Chain", "Agile", "Scrum"
]

col1, col2 = st.columns(2)

with col1:
    st.header("Your Resume")
    uploaded_file = st.file_uploader(
        "Upload your PDF resume",
        type=["pdf"]
    )

    resume_text = st.text_area(
        "Or paste your resume here",
        height=250
    )

    if uploaded_file is not None:
        try:
            reader = PdfReader(uploaded_file)
            resume_text = " ".join(
                page.extract_text() or ""
                for page in reader.pages
            )
        except Exception:
            st.error("Unable to read PDF. Paste your resume instead.")
            resume_text = ""

with col2:
    st.header("Job Description")
    job_text = st.text_area(
        "Paste the job description here",
        height=320
    )

def contains_skill(text, skill):
    pattern = r"\b" + re.escape(skill) + r"\b"
    return bool(re.search(pattern, text, re.IGNORECASE))

if st.button("Analyze Resume", type="primary"):

    if not resume_text.strip() or not job_text.strip():
        st.warning("Please provide both documents.")

    else:
        required_skills = [
            skill for skill in skills
            if contains_skill(job_text, skill)
        ]

        matching_skills = [
            skill for skill in required_skills
            if contains_skill(resume_text, skill)
        ]

        missing_skills = [
            skill for skill in required_skills
            if skill not in matching_skills
        ]

        if required_skills:
            score = round(
                len(matching_skills)
                / len(required_skills) * 100
            )

            st.divider()
            st.header("Analysis Results")

            a, b, c = st.columns(3)

            a.metric("Match Score", f"{score}%")
            b.metric("Matching Skills", len(matching_skills))
            c.metric("Missing Skills", len(missing_skills))

            st.progress(score / 100)

            left, right = st.columns(2)

            with left:
                st.success("Matching Skills")
                for skill in matching_skills:
                    st.write("✅", skill)

            with right:
                st.warning("Missing Keywords")
                for skill in missing_skills:
                    st.write("🔸", skill)

            st.subheader("Recommendations")

            if missing_skills:
                st.write(
                    "Consider developing these skills or "
                    "highlighting them if you already have them."
                )
            else:
                st.success("All detected job skills are mentioned!")

        else:
            st.info(
                "No skills from our current skill list "
                "were detected in the job description."
            )

st.divider()
st.caption(
    "Educational portfolio project. Results are based on "
    "keyword matching, not an official ATS assessment."
)
