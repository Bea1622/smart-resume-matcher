import streamlit as st
import re
import csv
import io
from pypdf import PdfReader

st.set_page_config(
    page_title="Smart Resume Matcher",
    page_icon="📊",
    layout="wide"
)

st.markdown("""
<style>
.hero {
    background: linear-gradient(120deg, #10243d, #176b78);
    padding: 35px;
    border-radius: 15px;
    color: white;
    margin-bottom: 25px;
}
.hero h1 {
    color: white;
    margin: 0;
}
[data-testid="stMetric"] {
    border: 1px solid #94a3b8;
    padding: 20px;
    border-radius: 12px;
}
.stButton > button {
    background-color: #087f8c;
    color: white;
    border-radius: 8px;
    width: 100%;
}
</style>

<div class="hero">
<h1>Smart Resume Matcher</h1>
<p>Career Intelligence & Skills Gap Analysis</p>
<p>Developed by Beatrice Marowa | MBA, Business Analytics</p>
</div>
""", unsafe_allow_html=True)

st.write(
    "Compare your resume with a job description, "
    "identify skill gaps and make informed career decisions."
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
    "Supply Chain", "Agile", "Scrum",
    "Risk Management", "Strategic Planning",
    "Customer Service", "Research", "Statistics",
    "Data Cleaning", "Machine Learning",
    "SAP", "Salesforce", "Power Query",
    "Data Modeling", "Teamwork", "Negotiation",
    "Marketing", "Inventory Management",
    "Business Intelligence", "Data Management",
    "Change Management", "Quality Assurance",
    "Time Management", "Decision Making",
    "Microsoft Word", "PowerPoint", "Data Entry",
    "Financial Reporting", "Accounting"
]

def find_skills(text):
    return [
        skill for skill in skills
        if re.search(
            r"(?<!\w)" + re.escape(skill) + r"(?!\w)",
            text,
            re.IGNORECASE
        )
    ]

st.sidebar.title("About This Project")
st.sidebar.write(
    "A business analytics portfolio project "
    "designed to support career development."
)
st.sidebar.markdown("### Technologies")
st.sidebar.write("Python")
st.sidebar.write("Streamlit")
st.sidebar.write("PyPDF")
st.sidebar.write("Regular Expressions")
st.sidebar.markdown("### Developer")
st.sidebar.write("Beatrice Marowa")
st.sidebar.write("MBA - Business Analytics")
st.sidebar.write("Clarkson University")

st.header("01 | Enter Your Documents")

left, right = st.columns(2)

with left:
    st.subheader("Your Resume")

    uploaded_file = st.file_uploader(
        "Upload a PDF resume",
        type=["pdf"]
    )

    resume_text = st.text_area(
        "Or paste your resume",
        height=250
    )

    if uploaded_file is not None:
        try:
            reader = PdfReader(uploaded_file)
            extracted = "\n".join(
                page.extract_text() or ""
                for page in reader.pages
            )
            if extracted.strip():
                resume_text = extracted
                st.success("PDF successfully processed.")
            else:
                st.warning(
                    "No readable text found. "
                    "Please paste your resume instead."
                )
        except Exception:
            st.error("Unable to read this PDF.")

with right:
    st.subheader("Job Description")
    job_text = st.text_area(
        "Paste the job description",
        height=350
    )

st.caption(
    "Avoid uploading confidential or sensitive personal information."
)

if st.button("Analyze Resume", type="primary"):

    if not resume_text.strip() or not job_text.strip():
        st.warning("Please provide both documents.")

    else:
        resume_skills = find_skills(resume_text)
        job_skills = find_skills(job_text)

        matched = [
            skill for skill in job_skills
            if skill in resume_skills
        ]

        missing = [
            skill for skill in job_skills
            if skill not in resume_skills
        ]

        if not job_skills:
            st.warning(
                "No supported skill keywords were found "
                "in the job description."
            )

        else:
            score = round(
                len(matched) / len(job_skills) * 100
            )

            st.divider()
            st.header("02 | Analytics Dashboard")

            a, b, c, d = st.columns(4)

            a.metric("Match Score", f"{score}%")
            b.metric("Required Skills", len(job_skills))
            c.metric("Matching Skills", len(matched))
            d.metric("Skill Gaps", len(missing))

            st.progress(score / 100)

            chart, details = st.columns(2)

            with chart:
                st.subheader("Skills Distribution")

                st.bar_chart({
                    "Status": ["Matched", "Missing"],
                    "Skills": [len(matched), len(missing)]
                }, x="Status", y="Skills")

            with details:
                st.subheader("Match Assessment")

                if score >= 80:
                    st.success("Strong keyword alignment")
                elif score >= 50:
                    st.info("Moderate keyword alignment")
                else:
                    st.warning("Limited keyword alignment")

                st.write(
                    f"Your resume contains {len(matched)} "
                    f"of {len(job_skills)} recognized "
                    "job skill keywords."
                )

            st.header("03 | Skills Gap Analysis")

            col1, col2 = st.columns(2)

            with col1:
                st.success("Matching Skills")
                for skill in matched:
                    st.write(f"✅ {skill}")

                if not matched:
                    st.write("No matching skills found.")

            with col2:
                st.warning("Missing Skills")
                for skill in missing:
                    st.write(f"🔸 {skill}")

                if not missing:
                    st.write("No recognized skill gaps.")

            st.header("04 | Career Recommendations")

            for skill in missing:
                st.write(
                    f"• Develop your {skill} skills or "
                    "highlight relevant experience if "
                    "you already have this skill."
                )

            if not missing:
                st.success(
                    "Your resume contains all recognized "
                    "job skill keywords."
                )

            st.write(
                "Only include skills that accurately "
                "represent your qualifications."
            )

            st.header("05 | Download Your Report")

            report = io.StringIO()
            writer = csv.writer(report)

            writer.writerow(["Smart Resume Matcher"])
            writer.writerow(["Match Score", f"{score}%"])
            writer.writerow(["Required Skills", len(job_skills)])
            writer.writerow(["Matching Skills", len(matched)])
            writer.writerow(["Missing Skills", len(missing)])
            writer.writerow([])
            writer.writerow(["Skill", "Status"])

            for skill in matched:
                writer.writerow([skill, "Matched"])

            for skill in missing:
                writer.writerow([skill, "Missing"])

            st.download_button(
                label="Download Analysis Report (CSV)",
                data=report.getvalue(),
                file_name="resume_analysis.csv",
                mime="text/csv"
            )

st.divider()

st.caption(
    "Developed by Beatrice Marowa | "
    "Business Analytics Portfolio Project | 2026"
)

st.caption(
    "Educational tool based on predefined skill keywords. "
    "Not an official ATS assessment or hiring prediction."
)
