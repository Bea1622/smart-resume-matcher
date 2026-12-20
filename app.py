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

# PROFESSIONAL DASHBOARD DESIGN

st.markdown("""
<style>
.block-container {
    max-width: 1450px;
    padding-top: 2rem;
}
.hero {
    background: linear-gradient(120deg, #10243d, #176b78);
    border-radius: 18px;
    padding: 36px;
    color: white;
    margin-bottom: 24px;
}
.hero h1 {
    color: white;
    font-size: 36px;
    margin: 0;
}
.hero p {
    color: #d9e7ef;
    margin-top: 8px;
}
[data-testid="stMetric"] {
    border: 1px solid #d6e0e8;
    border-top: 4px solid #0d9488;
    border-radius: 12px;
    padding: 18px;
}
.stButton > button {
    background: #087f8c;
    color: white;
    border: none;
    border-radius: 8px;
    width: 100%;
    font-weight: 600;
}
.stButton > button:hover {
    background: #075e68;
    color: white;
}
.score-inner {
    position: absolute;
    inset: 22px;
    background: white;
    color: #10243d;
    border-radius: 50%;
    display: flex;
    justify-content: center;
    align-items: center;
    flex-direction: column;
}
.category-track {
    height: 12px;
    background: #e2e8f0;
    border-radius: 10px;
    overflow: hidden;
    margin-bottom: 16px;
}
</style>

<div class="hero">
    <h1>Smart Resume Matcher</h1>
    <p>Career Intelligence &amp; Skills Gap Analysis</p>
    <p>Beatrice Marowa | MBA, Business Analytics</p>
    <p>Executive Edition · Version 4.0</p>
</div>
""", unsafe_allow_html=True)

# SKILL LIBRARY

skill_library = {
    "Business Analysis": {
        "Business Analysis": ["business analyst"],
        "Requirements Gathering": ["requirements elicitation"],
        "Business Requirements": ["business requirement"],
        "Process Mapping": ["process maps"],
        "Gap Analysis": [],
        "Root Cause Analysis": ["RCA", "root causes"],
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

# TEXT ANALYSIS

def normalize(text):
    text = text.casefold()
    text = re.sub(r"[-–—]", " ", text)
    return re.sub(r"\s+", " ", text)

def find_skills(text):
    text = normalize(text)
    found = {}

    for category, skills in skill_library.items():
        for skill, aliases in skills.items():
            for term in [skill] + aliases:
                pattern = (
                    r"(?<!\w)"
                    + re.escape(normalize(term))
                    + r"(?!\w)"
                )

                if re.search(pattern, text):
                    found[skill] = category
                    break

    return found

# PDF READING

def extract_pdf(uploaded_file, pasted_text):

    if uploaded_file is None:
        return pasted_text

    try:
        reader = PdfReader(uploaded_file)

        text = "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

        if text.strip():
            return text

        st.warning(
            "No readable PDF text found. Paste the text instead."
        )

    except Exception:
        st.warning(
            "Unable to read PDF. Please paste the text."
        )

    return pasted_text

# PROFESSIONAL PDF REPORT

def create_pdf(result, category_rows):

    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer,
        Table, TableStyle
    )

    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        leftMargin=40,
        rightMargin=40,
        topMargin=40,
        bottomMargin=40,
        title="Smart Resume Matcher Analysis",
        author="Beatrice Marowa"
    )

    styles = getSampleStyleSheet()
    styles["Title"].textColor = colors.HexColor("#10243d")
    styles["Heading2"].textColor = colors.HexColor("#176b78")

    elements = []
    score = result["score"]
    matched = result["matched"]
    missing = result["missing"]
    job_skills = result["job_skills"]

    elements.append(
        Paragraph("Smart Resume Matcher", styles["Title"])
    )

    elements.append(
        Paragraph(
            "Career Intelligence &amp; Skills Gap Report",
            styles["Heading2"]
        )
    )

    elements.append(
        Paragraph(
            "Developed by Beatrice Marowa | MBA, Business Analytics",
            styles["Normal"]
        )
    )

    elements.append(Spacer(1, 20))

    summary = [
        ["Match Score", "Detected", "Matched", "Missing"],
        [
            f"{score}%",
            str(len(job_skills)),
            str(len(matched)),
            str(len(missing))
        ]
    ]

    summary_table = Table(
        summary,
        colWidths=[125, 125, 125, 125]
    )

    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#10243d")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("BACKGROUND", (0, 1), (-1, 1),
         colors.HexColor("#e8f4f3")),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12)
    ]))

    elements.append(summary_table)
    elements.append(Spacer(1, 18))

    elements.append(
        Paragraph("Executive Summary", styles["Heading2"])
    )

    elements.append(
        Paragraph(
            f"The resume contains {len(matched)} of "
            f"{len(job_skills)} recognized job skill concepts.",
            styles["Normal"]
        )
    )

    if len(job_skills) < 5:
        elements.append(
            Paragraph(
                "Limited analysis: fewer than five "
                "recognized job skill concepts were detected.",
                styles["Normal"]
            )
        )

    elements.append(
        Paragraph("Skill Category Analysis", styles["Heading2"])
    )

    category_data = [
        ["Category", "Detected", "Matched", "Missing", "Match"]
    ]

    for row in category_rows:
        category_data.append([
            row["Category"],
            row["Detected"],
            row["Matched"],
            row["Missing"],
            row["Match"]
        ])

    table = Table(
        category_data,
        colWidths=[220, 70, 70, 70, 70],
        repeatRows=1
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#176b78")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#eef4f7")]),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9)
    ]))

    elements.append(table)

    elements.append(
        Paragraph("Matching Skills", styles["Heading2"])
    )

    elements.append(
        Paragraph(
            ", ".join(matched) if matched else "None detected.",
            styles["Normal"]
        )
    )

    elements.append(
        Paragraph("Missing Keywords", styles["Heading2"])
    )

    elements.append(
        Paragraph(
            ", ".join(missing) if missing else "None detected.",
            styles["Normal"]
        )
    )

    elements.append(
        Paragraph("Career Recommendations", styles["Heading2"])
    )

    for skill in missing:
        elements.append(
            Paragraph(
                f"Review {skill}. Develop the skill or highlight "
                "relevant experience if applicable.",
                styles["Normal"]
            )
        )
        elements.append(Spacer(1, 5))

    if not missing:
        elements.append(
            Paragraph(
                "All recognized job skill concepts are mentioned.",
                styles["Normal"]
            )
        )

    elements.append(Spacer(1, 15))

    elements.append(
        Paragraph(
            "This educational tool uses predefined keyword matching. "
            "It does not verify proficiency, measure all qualifications "
            "or predict hiring outcomes. Only include skills that "
            "accurately represent your experience.",
            styles["Normal"]
        )
    )

    doc.build(elements)
    return buffer.getvalue()

# SIDEBAR

total_skills = sum(
    len(group) for group in skill_library.values()
)

st.sidebar.title("Project Overview")

st.sidebar.metric("Skill Concepts", total_skills)
st.sidebar.metric("Skill Categories", len(skill_library))

st.sidebar.subheader("Technology Stack")
st.sidebar.write("Python")
st.sidebar.write("Streamlit")
st.sidebar.write("PyPDF")
st.sidebar.write("ReportLab")
st.sidebar.write("Regular Expressions")

st.sidebar.subheader("Developer")
st.sidebar.write("Beatrice Marowa")
st.sidebar.write("MBA | Business Analytics")
st.sidebar.write("Clarkson University")

st.sidebar.caption("Version 4.0 | Executive Edition")

# DOCUMENT INPUT

st.header("Enter Your Documents")

st.info(
    "Upload PDF documents or paste their text below. "
    "A readable uploaded PDF takes priority."
)

left, right = st.columns(2)

with left:
    st.subheader("Your Resume")

    resume_file = st.file_uploader(
        "Upload resume PDF",
        type=["pdf"],
        key="resume_pdf"
    )

    resume_text = st.text_area(
        "Or paste your resume",
        height=240
    )

with right:
    st.subheader("Job Description")

    job_file = st.file_uploader(
        "Upload job description PDF",
        type=["pdf"],
        key="job_pdf"
    )

    job_text = st.text_area(
        "Or paste the complete job description",
        height=240
    )

st.caption(
    "Remove sensitive personal information before submitting."
)

# ANALYSIS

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
                "No supported skill keywords were detected. "
                "Please review the job description."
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

# EXECUTIVE DASHBOARD

if result:

    job_skills = result["job_skills"]
    matched = result["matched"]
    missing = result["missing"]
    score = result["score"]

    st.divider()
    st.header("Executive Analytics Dashboard")

    st.caption(
        "Results reflect the last submitted analysis. "
        "Analyze again after changing the documents."
    )

    if len(job_skills) < 5:
        st.warning(
            "Limited analysis: fewer than five recognized skills "
            "were detected. Provide a more complete job description. "
            "The match score may be misleading."
        )

    a, b, c, d = st.columns(4)

    a.metric("Keyword Match", f"{score}%")
    b.metric("Detected Job Skills", len(job_skills))
    c.metric("Matching Skills", len(matched))
    d.metric("Missing Keywords", len(missing))

    chart, categories = st.columns([1, 2])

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

            category_score = round(
                count / len(detected) * 100
            )

            category_rows.append({
                "Category": category,
                "Detected": len(detected),
                "Matched": count,
                "Missing": len(detected) - count,
                "Match": f"{category_score}%"
            })

    with chart:

        st.subheader("Overall Match")

        st.markdown(f"""
        <div style="
            position: relative;
            width: 200px;
            height: 200px;
            margin: 20px auto;
            border-radius: 50%;
            background: conic-gradient(
                #0d9488 0% {score}%,
                #e6b65d {score}% 100%
            );">
            <div class="score-inner">
                <strong style="font-size: 40px;">{score}%</strong>
                <span>Keyword Match</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if len(job_skills) < 5:
            st.warning("Limited keyword evidence")
        elif score >= 80:
            st.success("Strong keyword alignment")
        elif score >= 50:
            st.info("Moderate keyword alignment")
        else:
            st.warning("Limited keyword alignment")

    with categories:

        st.subheader("Category Performance")

        for row in category_rows:

            percent = int(row["Match"].replace("%", ""))

            st.write(
                f"**{row['Category']} — {percent}%**"
            )

            st.markdown(f"""
            <div class="category-track">
                <div style="
                    width: {percent}%;
                    height: 100%;
                    background: #0d9488;
                    border-radius: 10px;">
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.subheader("Detailed Category Breakdown")

    st.dataframe(
        category_rows,
        hide_index=True,
        use_container_width=True
    )

    st.divider()
    st.header("Skills Gap Analysis")

    left, right = st.columns(2)

    with left:

        st.success("Matching Skills")

        for skill in matched:
            st.write(f"✅ {skill}")

        if not matched:
            st.write("No matching keywords detected.")

    with right:

        st.warning("Missing Keywords")

        for skill in missing:
            st.write(f"🔸 {skill}")

        if not missing:
            st.write("No recognized keyword gaps.")

    st.header("Career Recommendations")

    for skill in missing:

        st.markdown(
            f"**{skill}** — Review this skill. "
            "Develop it or highlight relevant experience "
            "if you already have it."
        )

    if not missing:
        st.success(
            "All recognized job skill keywords are present."
        )

    st.info(
        "Only include skills that accurately represent "
        "your qualifications."
    )

    # REPORT DOWNLOADS

    st.divider()
    st.header("Download Your Analysis")

    csv_report = io.StringIO()
    writer = csv.writer(csv_report)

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

    pdf_col, csv_col = st.columns(2)

    with pdf_col:

        try:

            pdf_data = create_pdf(result, category_rows)

            st.download_button(
                "Download Professional PDF Report",
                data=pdf_data,
                file_name="resume_analysis_report.pdf",
                mime="application/pdf"
            )

        except Exception:
            st.warning(
                "PDF report unavailable. "
                "Check the ReportLab installation."
            )

    with csv_col:

        st.download_button(
            "Download Excel-Compatible CSV Report",
            data=csv_report.getvalue(),
            file_name="resume_analysis.csv",
            mime="text/csv"
        )

st.divider()

st.caption(
    "Beatrice Marowa | MBA, Business Analytics | "
    "Smart Resume Matcher 4.0"
)

st.caption(
    "Educational keyword-matching tool. "
    "Not an official ATS assessment or hiring prediction. "
    "It does not verify proficiency or distinguish required "
    "from preferred skills."
)
