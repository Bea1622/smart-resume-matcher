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
<p>Version 3.0</p>
</div>
""", unsafe_allow_html=True)

skill_library = {
    "Business Analysis": {
        "Business Analysis": ["business analyst"],
        "Requirements Gathering": ["requirements elicitation"],
        "Business Requirements": ["business requirement"],
        "Process Mapping": ["process maps"],
        "Gap Analysis": [],
        "Root Cause Analysis": ["RCA"],
        "Process Improvement": ["continuous improvement"],
        "Stakeholder Management": ["stakeholder engagement"],
        "Change Management": [],
        "Business Process Management": ["BPM"],
        "User Acceptance Testing": ["UAT"],
        "Strategic Planning": [],
        "Decision Making": []
    },
    "Data Analytics": {
        "Excel": ["Microsoft Excel", "MS Excel"],
        "Python": [],
        "SQL": ["structured query language"],
        "Power BI": ["PowerBI"],
        "Tableau": [],
        "Data Analysis": ["data analytics"],
        "Data Visualization": ["data visualisation"],
        "Power Query": [],
        "DAX": [],
        "Statistics": ["statistical analysis"],
        "Machine Learning": [],
        "Data Cleaning": ["data cleansing"],
        "ETL": ["extract transform load"],
        "Data Modeling": ["data modelling"],
        "Business Intelligence": ["BI"],
        "Reporting": [],
        "Forecasting": [],
        "Data Management": [],
        "Research": [],
        "KPI": ["key performance indicator",
                "key performance indicators", "KPIs"]
    },
    "Project Management": {
        "Project Management": [],
        "PMP": ["project management professional"],
        "Agile": [],
        "Scrum": [],
        "Kanban": [],
        "Risk Management": [],
        "Project Planning": [],
        "Project Scheduling": [],
        "WBS": ["work breakdown structure"],
        "Budget Management": [],
        "Project Coordination": [],
        "Time Management": []
    },
    "Operations and Supply Chain": {
        "Operations Management": [],
        "SOP": ["SOPs", "standard operating procedure",
                "standard operating procedures"],
        "Supply Chain": [],
        "Inventory Management": [],
        "Procurement": [],
        "Logistics": [],
        "Demand Planning": [],
        "Asset Management": [],
        "Quality Assurance": ["QA"],
        "Quality Control": ["QC"],
        "Lean Six Sigma": ["six sigma"],
        "Vendor Management": [],
        "Resource Planning": []
    },
    "Technology and Systems": {
        "CRM": ["customer relationship management"],
        "Salesforce": [],
        "Slate CRM": [],
        "SAP": [],
        "ERP": ["enterprise resource planning"],
        "System Integration": ["systems integration"],
        "System Implementation": ["systems implementation"],
        "Microsoft Office": ["MS Office"],
        "Microsoft Word": ["MS Word"],
        "PowerPoint": ["Microsoft PowerPoint"],
        "Automation": [],
        "Data Entry": []
    },
    "Finance": {
        "Financial Analysis": [],
        "Financial Modeling": ["financial modelling"],
        "Accounting": [],
        "Budgeting": [],
        "Financial Reporting": [],
        "Auditing": ["audit"],
        "Reconciliation": [],
        "Cost Analysis": [],
        "Financial Planning": []
    },
    "Marketing and Human Resources": {
        "Marketing": [],
        "Market Research": [],
        "Digital Marketing": [],
        "SEO": ["search engine optimization"],
        "Customer Service": [],
        "Recruitment": [],
        "Talent Acquisition": [],
        "Onboarding": [],
        "Human Resources": ["HR"],
        "Performance Management": []
    },
    "Professional Skills": {
        "Communication": [],
        "Leadership": [],
        "Problem Solving": [],
        "Teamwork": ["collaboration"],
        "Negotiation": [],
        "Critical Thinking": [],
        "Adaptability": [],
        "Presentation Skills": [],
        "Attention to Detail": []
    }
}

def normalize(text):
    text = text.casefold()
    text = re.sub(r"[-–—]", " ", text)
    return re.sub(r"\s+", " ", text)

def find_skills(text):
    text = normalize(text)
    found = {}

    for category, skills in skill_library.items():
        for skill, aliases in skills.items():
            terms = [skill] + aliases

            for term in terms:
                pattern = (
                    r"(?<!\w)"
                    + re.escape(normalize(term))
                    + r"(?!\w)"
                )

                if re.search(pattern, text):
                    found[skill] = category
                    break

    return found

def extract_pdf(uploaded_file, pasted_text):
    if uploaded_file is None:
        return pasted_text

    try:
        reader = PdfReader(uploaded_file)
        extracted = "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

        if extracted.strip():
            return extracted

        st.warning(
            "No readable PDF text found. Please paste the text."
        )

    except Exception:
        st.warning(
            "Unable to read PDF. Please paste the text instead."
        )

    return pasted_text

total_skills = sum(
    len(group) for group in skill_library.values()
)

st.sidebar.title("About This Project")
st.sidebar.write("Business Analytics Portfolio Project")
st.sidebar.metric("Supported skill concepts", total_skills)
st.sidebar.metric("Skill categories", len(skill_library))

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

st.info(
    "Upload a resume and a job description, or paste their text. "
    "A readable uploaded PDF takes priority over pasted text."
)

left, right = st.columns(2)

with left:
    st.subheader("Your Resume")

    resume_file = st.file_uploader(
        "Upload PDF resume",
        type=["pdf"],
        key="resume_pdf"
    )

    resume_text = st.text_area(
        "Or paste your resume",
        height=250
    )

with right:
    st.subheader("Job Description")

    job_file = st.file_uploader(
        "Upload PDF job description",
        type=["pdf"],
        key="job_pdf"
    )

    job_text = st.text_area(
        "Or paste the job description",
        height=250
    )

st.caption(
    "For privacy, remove sensitive personal information "
    "before submitting documents."
)

if st.button("Analyze Resume", type="primary"):
    st.session_state["analysis"] = None

    resume = extract_pdf(resume_file, resume_text)
    job = extract_pdf(job_file, job_text)

    if not resume.strip() or not job.strip():
        st.warning("Please provide both documents.")

    else:
        resume_skills = find_skills(resume)
        job_skills = find_skills(job)

        if not job_skills:
            st.warning(
                "No supported skill keywords were found "
                "in the job description."
            )

        else:
            matched = [
                skill for skill in job_skills
                if skill in resume_skills
            ]

            missing = [
                skill for skill in job_skills
                if skill not in resume_skills
            ]

            score = round(
                len(matched) / len(job_skills) * 100
            )

            st.session_state["analysis"] = {
                "job_skills": job_skills,
                "matched": matched,
                "missing": missing,
                "score": score
            }

result = st.session_state.get("analysis")

if result:
    job_skills = result["job_skills"]
    matched = result["matched"]
    missing = result["missing"]
    score = result["score"]

    st.divider()
    st.header("02 | Analytics Dashboard")

    st.caption(
        "Results reflect the last submitted analysis. "
        "Click Analyze Resume again after changing your documents."
    )

    a, b, c, d = st.columns(4)

    a.metric("Match Score", f"{score}%")
    b.metric("Detected Job Skills", len(job_skills))
    c.metric("Matching Skills", len(matched))
    d.metric("Skill Gaps", len(missing))

    st.progress(score / 100)

    chart, assessment = st.columns(2)

    with chart:
        st.subheader("Skills Distribution")

        st.bar_chart({
            "Status": ["Matched", "Missing"],
            "Skills": [len(matched), len(missing)]
        }, x="Status", y="Skills")

    with assessment:
        st.subheader("Match Assessment")

        if score >= 80:
            st.success("Strong keyword alignment")
        elif score >= 50:
            st.info("Moderate keyword alignment")
        else:
            st.warning("Limited keyword alignment")

        st.write(
            f"Your resume mentions {len(matched)} of "
            f"{len(job_skills)} recognized job skill concepts."
        )

    st.header("03 | Skills Gap Analysis")

    col1, col2 = st.columns(2)

    with col1:
        st.success("Matching Skills")

        for skill in matched:
            st.write(f"✅ {skill}")

        if not matched:
            st.write("No matching skills detected.")

    with col2:
        st.warning("Missing Keywords")

        for skill in missing:
            st.write(f"🔸 {skill}")

        if not missing:
            st.write("No recognized keyword gaps.")

    st.header("04 | Analysis by Skill Category")

    category_rows = []

    for category in skill_library:
        detected = [
            skill for skill in job_skills
            if job_skills[skill] == category
        ]

        if detected:
            count = sum(
                skill in matched for skill in detected
            )

            category_rows.append({
                "Category": category,
                "Detected": len(detected),
                "Matched": count,
                "Missing": len(detected) - count,
                "Match": f"{count / len(detected):.0%}"
            })

    st.dataframe(
        category_rows,
        hide_index=True,
        use_container_width=True
    )

    st.header("05 | Career Recommendations")

    for skill in missing:
        st.write(
            f"• Review {skill}. Develop this skill "
            "or highlight relevant experience if you already have it."
        )

    if not missing:
        st.success("All recognized job keywords are present.")

    st.info(
        "Only include skills that accurately represent "
        "your qualifications."
    )

    st.header("06 | Download Your Report")

    report = io.StringIO()
    writer = csv.writer(report)

    writer.writerow(["Smart Resume Matcher"])
    writer.writerow(["Match Score", f"{score}%"])
    writer.writerow(["Detected Job Skills", len(job_skills)])
    writer.writerow(["Matching Skills", len(matched)])
    writer.writerow(["Missing Keywords", len(missing)])
    writer.writerow([])
    writer.writerow(["Skill", "Category", "Status"])

    for skill, category in job_skills.items():
        status = "Matched" if skill in matched else "Missing"
        writer.writerow([skill, category, status])

    st.download_button(
        label="Download Analysis Report (CSV)",
        data=report.getvalue(),
        file_name="resume_analysis.csv",
        mime="text/csv"
    )

st.divider()

st.caption(
    "Developed by Beatrice Marowa | "
    "Business Analytics Portfolio Project | Version 3.0"
)

st.caption(
    "Educational keyword-matching tool. It does not verify "
    "proficiency, distinguish required from preferred skills, "
    "or predict hiring outcomes."
)
