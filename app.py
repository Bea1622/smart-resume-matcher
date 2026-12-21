import csv
import io
import re
from html import escape

import streamlit as st
from pypdf import PdfReader

# SKILL LIBRARY

GROUPS = {
    "Business Analysis": [
        "Business Analysis|business analyst",
        "Requirements Gathering|requirements elicitation",
        "Business Requirements|business requirement",
        "Process Mapping|process maps",
        "Gap Analysis",
        "Root Cause Analysis|RCA|root causes",
        "Process Improvement|continuous improvement",
        "Stakeholder Management|stakeholder engagement",
        "Change Management",
        "Business Process Management|BPM",
        "User Acceptance Testing|UAT",
        "Strategic Planning",
        "Decision Making"
    ],
    "Data Analytics": [
        "Excel|Microsoft Excel|MS Excel",
        "Python",
        "SQL|structured query language",
        "Power BI|PowerBI",
        "Tableau",
        "Data Analysis|data analytics",
        "Data Visualization|data visualisation",
        "Power Query",
        "DAX",
        "Statistics|statistical analysis",
        "Machine Learning",
        "Data Cleaning|data cleansing",
        "ETL|extract transform load",
        "Data Modeling|data modelling",
        "Business Intelligence|BI",
        "Reporting",
        "Forecasting",
        "Data Management",
        "Research",
        "KPI|key performance indicator|key performance indicators|KPIs"
    ],
    "Project Management": [
        "Project Management",
        "PMP|project management professional",
        "Agile",
        "Scrum",
        "Kanban",
        "Risk Management",
        "Project Planning",
        "Project Scheduling",
        "WBS|work breakdown structure",
        "Budget Management",
        "Project Coordination",
        "Time Management"
    ],
    "Operations and Supply Chain": [
        "Operations Management",
        "SOP|SOPs|standard operating procedure|standard operating procedures",
        "Supply Chain",
        "Inventory Management",
        "Procurement",
        "Logistics",
        "Demand Planning",
        "Asset Management",
        "Quality Assurance|QA",
        "Quality Control|QC",
        "Lean Six Sigma|six sigma",
        "Vendor Management",
        "Resource Planning"
    ],
    "Technology and Systems": [
        "CRM|customer relationship management",
        "Salesforce",
        "Slate CRM",
        "SAP",
        "ERP|enterprise resource planning",
        "System Integration|systems integration",
        "System Implementation|systems implementation",
        "Microsoft Office|MS Office",
        "Microsoft Word|MS Word",
        "PowerPoint|Microsoft PowerPoint",
        "Automation",
        "Data Entry"
    ],
    "Finance": [
        "Financial Analysis",
        "Financial Modeling|financial modelling",
        "Accounting",
        "Budgeting",
        "Financial Reporting",
        "Auditing|audit",
        "Reconciliation",
        "Cost Analysis",
        "Financial Planning"
    ],
    "Marketing and Human Resources": [
        "Marketing",
        "Market Research",
        "Digital Marketing",
        "SEO|search engine optimization",
        "Customer Service",
        "Recruitment",
        "Talent Acquisition",
        "Onboarding",
        "Human Resources|HR",
        "Performance Management"
    ],
    "Professional Skills": [
        "Communication",
        "Leadership",
        "Problem Solving",
        "Teamwork|collaboration",
        "Negotiation",
        "Critical Thinking",
        "Adaptability",
        "Presentation Skills",
        "Attention to Detail"
    ]
}

# FICTIONAL DEMONSTRATION DATA

DEMO_RESUME = """
Skills: Excel, Python, SQL, Power BI, Data Analysis,
Reporting, CRM, Project Management, Communication,
Budgeting.
"""

DEMO_JOB = """
Skills: Excel, Python, SQL, Power BI, Data Analysis,
Reporting, CRM, Project Management, Communication,
Budgeting, Tableau, Salesforce, Risk Management,
Process Mapping, UAT.
"""

# KEYWORD MATCHING ENGINE

def normalize(text):
    return re.sub(
        r"\s+", " ",
        re.sub(r"[-–—]", " ", text.casefold())
    )

def find_skills(text):

    normalized = normalize(text)
    found = {}

    for category, entries in GROUPS.items():

        for entry in entries:

            terms = entry.split("|")

            for term in terms:

                search_text = normalized

                if term == "BI":
                    search_text = re.sub(
                        r"(?<!\w)power\s*bi(?!\w)",
                        "",
                        search_text
                    )

                pattern = (
                    r"(?<!\w)"
                    + re.escape(normalize(term))
                    + r"(?!\w)"
                )

                if re.search(pattern, search_text):
                    found[terms[0]] = category
                    break

    return found

def analyze(resume, job):

    desired = find_skills(job)
    actual = find_skills(resume)

    matched = [
        s for s in desired if s in actual
    ]

    missing = [
        s for s in desired if s not in actual
    ]

    rows = []

    for category in GROUPS:

        skills = [
            s for s in desired
            if desired[s] == category
        ]

        if skills:

            count = sum(s in actual for s in skills)

            rows.append({
                "Category": category,
                "Detected": len(skills),
                "Matched": count,
                "Missing": len(skills) - count,
                "Match": round(100 * count / len(skills))
            })

    return {
        "job": desired,
        "matched": matched,
        "missing": missing,
        "rows": rows,
        "score": round(
            100 * len(matched) / len(desired)
        ) if desired else None
    }

# CSV REPORT

def csv_report(result, demo):

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Smart Resume Matcher",
        "Fictional demonstration" if demo else "Resume analysis"
    ])

    writer.writerow([
        "Keyword Match",
        f"{result['score']}%"
        if result["score"] is not None else "N/A"
    ])

    writer.writerow([
        "Detected Job Skills",
        len(result["job"])
    ])

    writer.writerow([
        "Matched Keywords",
        len(result["matched"])
    ])

    writer.writerow([
        "Missing Keywords",
        len(result["missing"])
    ])

    writer.writerow([])
    writer.writerow(["Skill", "Category", "Status"])

    for skill, category in result["job"].items():

        writer.writerow([
            skill,
            category,
            "Matched"
            if skill in result["matched"]
            else "Not detected"
        ])

    return output.getvalue()

# PDF REPORT GENERATOR

def pdf_report(result, demo):

    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle
    )

    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        leftMargin=40,
        rightMargin=40,
        topMargin=40,
        bottomMargin=40,
        title="Smart Resume Matcher",
        author="Beatrice Marowa"
    )

    styles = getSampleStyleSheet()

    styles["Title"].textColor = colors.HexColor("#142438")

    styles["Heading2"].textColor = colors.HexColor("#176b78")

    items = [
        Paragraph(
            "Smart Resume Matcher",
            styles["Title"]
        ),
        Paragraph(
            "Fictional demonstration report"
            if demo else "Career Intelligence Report",
            styles["Heading2"]
        ),
        Paragraph(
            "Beatrice Marowa | MBA, Business Analytics",
            styles["Normal"]
        ),
        Spacer(1, 14)
    ]

    def table(headers, rows, widths):

        t = Table(
            [headers] + rows,
            colWidths=widths,
            repeatRows=1
        )

        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#142438")),

            ("TEXTCOLOR", (0, 0), (-1, 0),
             colors.white),

            ("FONTNAME", (0, 0), (-1, 0),
             "Helvetica-Bold"),

            ("FONTSIZE", (0, 0), (-1, -1), 9),

            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.HexColor("#edf4fa"), colors.white]),

            ("TOPPADDING", (0, 0), (-1, -1), 7),

            ("BOTTOMPADDING", (0, 0), (-1, -1), 7)
        ]))

        return t

    items.append(
        table(
            ["Keyword Match", "Detected", "Matched", "Missing"],
            [[
                f"{result['score']}%"
                if result["score"] is not None else "N/A",

                len(result["job"]),

                len(result["matched"]),

                len(result["missing"])
            ]],
            [125] * 4
        )
    )

    if len(result["job"]) < 5:

        items.append(Spacer(1, 8))

        items.append(
            Paragraph(
                "Limited keyword evidence: fewer than five "
                "recognized concepts were detected.",
                styles["Normal"]
            )
        )

    items.append(
        Paragraph(
            "Category Breakdown",
            styles["Heading2"]
        )
    )

    items.append(
        table(
            [
                "Category",
                "Detected",
                "Matched",
                "Missing",
                "Match"
            ],
            [
                [
                    r["Category"],
                    r["Detected"],
                    r["Matched"],
                    r["Missing"],
                    f"{r['Match']}%"
                ]
                for r in result["rows"]
            ],
            [220, 70, 70, 70, 70]
        )
    )

    items.append(
        Paragraph("Matching Keywords", styles["Heading2"])
    )

    items.append(
        Paragraph(
            ", ".join(result["matched"]) or "None detected.",
            styles["Normal"]
        )
    )

    items.append(
        Paragraph("Missing Keywords", styles["Heading2"])
    )

    items.append(
        Paragraph(
            ", ".join(result["missing"]) or "None detected.",
            styles["Normal"]
        )
    )

    items.append(
        Paragraph(
            "Career Recommendations",
            styles["Heading2"]
        )
    )

    for skill in result["missing"]:

        items.append(
            Paragraph(
                f"Review {skill}. Develop the skill or "
                "document relevant experience if applicable.",
                styles["Normal"]
            )
        )

    if not result["missing"]:

        items.append(
            Paragraph(
                "Review the original job description for "
                "requirements outside the skill library.",
                styles["Normal"]
            )
        )

    items.append(Spacer(1, 12))

    items.append(
        Paragraph(
            "Educational keyword comparison only. "
            "This report does not verify qualifications, "
            "distinguish required from preferred skills, "
            "or predict hiring outcomes.",
            styles["Normal"]
        )
    )

    doc.build(items)

    return buffer.getvalue()

# DOCUMENT PROCESSING

def read_document(file, pasted):

    if file is None:
        return pasted

    if file.size > 10 * 1024 * 1024:

        st.warning(
            "PDF exceeds 10 MB. Use a smaller PDF or paste text."
        )

        return pasted

    try:

        reader = PdfReader(file)

        if len(reader.pages) > 50:

            st.warning(
                "PDF exceeds 50 pages. Paste relevant text instead."
            )

            return pasted

        text = "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

        if text.strip():
            return text

        st.warning(
            "This PDF has no readable text. Paste text instead."
        )

    except Exception:

        st.warning(
            "Unable to read that PDF. Paste text instead."
        )

    return pasted

# APPLICATION SETTINGS

st.set_page_config(
    page_title="Smart Resume Matcher",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# EXECUTIVE DASHBOARD DESIGN

st.markdown("""
<style>

.stApp {
    background: #f2f5f9;
    color: #162437;
}

.block-container {
    max-width: 1700px;
    padding: 2.2rem 2rem 2rem;
}

[data-testid="stSidebar"] {
    background: #14283c;
    min-width: 235px;
}

[data-testid="stSidebar"] * {
    color: #e9f1fa;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: 7px 10px;
    border-radius: 8px;
}

[data-testid="stSidebar"]
[data-testid="stRadio"] label:has(input:checked) {
    background: #254f83;
}

[data-testid="stSidebar"]
[data-testid="stRadio"] label:hover {
    background: #203c59;
}

[data-testid="stSidebar"]
[data-testid="stMarkdownContainer"] p {
    color: #c3d3e6;
}

.stApp h1, .stApp h2, .stApp h3 {
    color: #162437;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #f4f8ff;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    border-color: #e3e9f1;
    border-radius: 14px;
    background: white;
}

.brand {
    font-size: 21px;
    font-weight: 750;
    letter-spacing: -.6px;
    color: #f5f9ff;
    margin: 8px 0 2px;
}

.brand-sub {
    font-size: 11px;
    letter-spacing: 1.1px;
    color: #b2c9e1;
    margin-bottom: 26px;
}

.kpi {
    background: white;
    border: 1px solid #dfe6ef;
    border-radius: 13px;
    padding: 17px;
    min-height: 116px;
    box-shadow: 0 2px 5px #17283a09;
}

.kpi-label {
    font-size: 12px;
    color: #56687d;
    font-weight: 600;
}

.kpi-value {
    font-size: 31px;
    font-weight: 760;
    color: #162437;
    margin: 8px 0;
    line-height: 1.1;
}

.kpi-note {
    font-size: 11px;
    color: #62748a;
}

.panel {
    background: white;
    border: 1px solid #dfe6ef;
    border-radius: 13px;
    padding: 20px;
    box-shadow: 0 2px 5px #17283a09;
    margin-bottom: 4px;
}

.panel-title {
    font-size: 16px;
    font-weight: 700;
    color: #162437;
    margin-bottom: 19px;
}

.panel-sub {
    font-size: 12px;
    color: #60748b;
}

.track {
    height: 10px;
    border-radius: 8px;
    background: #e8eef5;
    overflow: hidden;
}

.bar {
    height: 100%;
    border-radius: 8px;
}

.category {
    margin: 0 0 15px;
}

.category-label {
    display: flex;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 6px;
    font-size: 12px;
    color: #34485d;
}

.legend {
    display: flex;
    justify-content: space-between;
    gap: 6px;
    font-size: 12px;
    color: #34485d;
    margin-top: 9px;
}

.gap-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    border-bottom: 1px solid #edf1f5;
    padding: 11px 0;
    font-size: 13px;
    color: #162437;
}

.pill {
    background: #fff2dc;
    color: #9a5a00;
    font-size: 10px;
    border-radius: 20px;
    padding: 4px 8px;
    white-space: nowrap;
}

.stButton button {
    border-radius: 8px;
    font-weight: 650;
}

div[data-testid="stDownloadButton"] button {
    border-radius: 8px;
}

</style>
""", unsafe_allow_html=True)

# DARK NAVIGATION SIDEBAR

with st.sidebar:

    st.markdown("""
    <div class="brand">◈ Smart Resume</div>
    <div class="brand-sub">CAREER ANALYTICS</div>
    """, unsafe_allow_html=True)

    page = st.radio(
        "Navigation",
        [
            "Overview",
            "New Analysis",
            "Skills Explorer",
            "Reports",
            "About"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.caption("Skill Library")

    st.write(
        f"**{sum(map(len, GROUPS.values()))} concepts "
        f"· {len(GROUPS)} categories**"
    )

    st.divider()

    st.write("**Beatrice Marowa**")

    st.caption("MBA · Business Analytics")

    st.caption("Clarkson University")

# STORE ANALYSIS RESULTS

if "result" not in st.session_state:

    st.session_state.result = analyze(
        DEMO_RESUME,
        DEMO_JOB
    )

    st.session_state.demo = True

result = st.session_state.result

demo = st.session_state.demo

# DASHBOARD COMPONENTS

def panel(title, contents):

    st.markdown(
        f"""
        <div class="panel">
            <div class="panel-title">
                {escape(title)}
            </div>
            {contents}
        </div>
        """,
        unsafe_allow_html=True
    )

def kpi(label, value, note, accent):

    st.markdown(
        f"""
        <div class="kpi"
             style="border-top:3px solid {accent}">
            <div class="kpi-label">
                {escape(label)}
            </div>
            <div class="kpi-value">
                {escape(str(value))}
            </div>
            <div class="kpi-note">
                {escape(note)}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

def report_controls():

    if demo:

        st.info(
            "These downloads contain fictional "
            "demonstration results."
        )

    if result["score"] is None:

        st.warning(
            "Run an analysis with recognized job skills "
            "before downloading a report."
        )

        return

    a, b = st.columns(2)

    with a:

        try:

            st.download_button(
                "Download PDF Report",
                pdf_report(result, demo),
                "resume_analysis_report.pdf",
                mime="application/pdf",
                use_container_width=True
            )

        except Exception:

            st.warning(
                "PDF export unavailable. Check ReportLab "
                "in requirements.txt."
            )

    with b:

        st.download_button(
            "Download CSV Report",
            csv_report(result, demo),
            "resume_analysis.csv",
            mime="text/csv",
            use_container_width=True
        )

# PAGE: NEW ANALYSIS

if page == "New Analysis":

    st.title("New Analysis")

    st.write(
        "Compare your resume against a complete job description."
    )

    st.caption(
        "Remove sensitive personal information. "
        "A readable PDF takes priority over pasted text."
    )

    with st.form("analysis_form"):

        a, b = st.columns(2)

        with a:

            st.subheader("Your Resume")

            resume_file = st.file_uploader(
                "PDF resume (up to 10 MB)",
                type=["pdf"],
                key="resume_file"
            )

            resume_text = st.text_area(
                "Or paste resume text",
                height=250,
                key="resume_text"
            )

        with b:

            st.subheader("Job Description")

            job_file = st.file_uploader(
                "PDF job description (up to 10 MB)",
                type=["pdf"],
                key="job_file"
            )

            job_text = st.text_area(
                "Or paste the complete job description",
                height=250,
                key="job_text"
            )

        submitted = st.form_submit_button(
            "Analyze Documents",
            type="primary",
            use_container_width=True
        )

    if submitted:

        resume = read_document(
            resume_file,
            resume_text
        )

        job = read_document(
            job_file,
            job_text
        )

        if not resume.strip() or not job.strip():

            st.error(
                "Provide both documents before analyzing."
            )

        else:

            st.session_state.result = analyze(
                resume,
                job
            )

            st.session_state.demo = False

            st.success(
                "Analysis complete. Select Overview "
                "in the sidebar to view your dashboard."
            )

            if st.session_state.result["score"] is None:

                st.warning(
                    "No recognized job skills were detected. "
                    "Try the complete job description."
                )

# PAGE: EXECUTIVE OVERVIEW

elif page == "Overview":

    top, action = st.columns([4, 1])

    with top:

        st.title("Career Intelligence Dashboard")

        st.caption(
            "Resume alignment and skills gap overview"
        )

    with action:

        if st.button(
            "Load Sample Data",
            use_container_width=True
        ):

            st.session_state.result = analyze(
                DEMO_RESUME,
                DEMO_JOB
            )

            st.session_state.demo = True

            st.rerun()

    if demo:

        st.info(
            "Demo data · Fictional resume and job description. "
            "Select New Analysis to compare your documents."
        )

    if len(result["job"]) < 5:

        st.warning(
            "Limited keyword evidence. Fewer than five "
            "recognized concepts were detected."
        )

    score = result["score"]

    n = len(result["job"])

    m = len(result["matched"])

    gaps = len(result["missing"])

    # KPI CARDS

    a, b, c, d = st.columns(4)

    with a:

        kpi(
            "Keyword Alignment",
            f"{score}%" if score is not None else "N/A",
            "Recognized concepts only",
            "#2563eb"
        )

    with b:

        kpi(
            "Detected Job Skills",
            n,
            "From submitted job text",
            "#64748b"
        )

    with c:

        kpi(
            "Matched Keywords",
            m,
            "Present in the resume",
            "#0d9488"
        )

    with d:

        kpi(
            "Missing Keywords",
            gaps,
            "Review for development",
            "#d97706"
        )

    st.write("")

    # MAIN CHART PANELS

    left, middle, right = st.columns(
        [1.55, 1, 1.13]
    )

    with left:

        sections = []

        for r in result["rows"]:

            p = r["Match"]

            sections.append(f"""
                <div class="category">

                    <div class="category-label">

                        <span>
                        {escape(r["Category"])}
                        </span>

                        <b>
                        {r["Matched"]}/{r["Detected"]}
                        </b>

                    </div>

                    <div class="track">

                        <div class="bar" style="
                            width:{p}%;
                            background:#2563eb">
                        </div>

                    </div>

                </div>
            """)

        panel(
            "Category Alignment",
            "".join(sections)
            or '<p class="panel-sub">No recognized categories.</p>'
        )

    with middle:

        if score is not None:

            ring = f"""
            <div style="
                width:150px;
                height:150px;
                border-radius:50%;
                margin:8px auto 15px;
                background:conic-gradient(
                    #0d9488 0 {score}%,
                    #e7b36a {score}% 100%
                );
                display:grid;
                place-items:center;">

                <div style="
                    width:112px;
                    height:112px;
                    background:white;
                    border-radius:50%;
                    display:grid;
                    place-content:center;
                    text-align:center;">

                    <b style="
                        font-size:30px;
                        color:#14283c;">
                        {score}%
                    </b>

                    <span style="
                        font-size:11px;
                        color:#64748b;">
                        Keyword Match
                    </span>

                </div>

            </div>
            """

        else:

            ring = """
            <p class="panel-sub">
            No score available.
            </p>
            """

        panel(
            "Skills Distribution",
            ring + f"""
                <div class="legend">
                    <span style="color:#0d9488">
                    ● Matched
                    </span>
                    <b>{m}</b>
                </div>

                <div class="legend">
                    <span style="color:#b47722">
                    ● Not detected
                    </span>
                    <b>{gaps}</b>
                </div>
            """
        )

    with right:

        lines = "".join(
            f"""
            <div class="gap-row">

                <span>{escape(skill)}</span>

                <span class="pill">Review</span>

            </div>
            """
            for skill in result["missing"][:5]
        )

        panel(
            "Priority Review",
            lines or
            '<p class="panel-sub">No recognized keyword gaps.</p>'
        )

    st.write("")

    # LOWER DASHBOARD PANELS

    bottom1, bottom2 = st.columns([1.55, 1])

    with bottom1:

        with st.container(border=True):

            st.subheader("Category Details")

            if result["rows"]:

                st.dataframe(
                    [
                        dict(
                            r,
                            Match=f"{r['Match']}%"
                        )
                        for r in result["rows"]
                    ],
                    hide_index=True,
                    use_container_width=True
                )

            else:

                st.write("No detected categories.")

    with bottom2:

        with st.container(border=True):

            st.subheader("Career Next Steps")

            if result["missing"]:

                st.write(
                    "Review these keywords against your experience:"
                )

                for skill in result["missing"][:3]:

                    st.write(
                        f"**{skill}** — develop this skill "
                        "or document relevant experience."
                    )

            else:

                st.write(
                    "Review other job requirements "
                    "outside the supported keyword library."
                )

            st.caption(
                "Only include accurate qualifications. "
                "A keyword match is not a hiring probability."
            )

    st.divider()

    report_controls()

# PAGE: SKILLS EXPLORER

elif page == "Skills Explorer":

    st.title("Skills Explorer")

    if demo:

        st.caption(
            "Showing fictional demonstration results."
        )

    query = st.text_input(
        "Search detected skills",
        placeholder="Search SQL, Python, Agile..."
    )

    rows = [
        {
            "Skill": skill,
            "Category": category,
            "Status": "Matched"
            if skill in result["matched"]
            else "Not detected"
        }
        for skill, category in result["job"].items()
        if query.casefold()
        in (skill + " " + category).casefold()
    ]

    if rows:

        st.dataframe(
            rows,
            hide_index=True,
            use_container_width=True
        )

    else:

        st.info(
            "No detected skills match your search."
        )

# PAGE: REPORTS

elif page == "Reports":

    st.title("Analysis Reports")

    st.write(
        "Export the current analysis for review."
    )

    report_controls()

# PAGE: ABOUT

else:

    st.title("About Smart Resume Matcher")

    st.write(
        "An educational Business Analytics "
        "portfolio project by Beatrice Marowa."
    )

    st.subheader("Technology Stack")

    st.write("Python")
    st.write("Streamlit")
    st.write("PyPDF")
    st.write("ReportLab")
    st.write("Regular Expressions")

    st.subheader("Project Purpose")

    st.write(
        "This tool compares recognized skill keywords "
        "between resumes and job descriptions."
    )

    st.write(
        "It cannot verify qualifications, distinguish "
        "required from preferred skills, or predict hiring outcomes."
    )

    st.write(
        "Uploaded documents are processed in the app session. "
        "Exported reports contain detected skill concepts, "
        "not the full documents."
    )

    st.caption(
        "Avoid submitting sensitive personal information."
    )

    st.caption(
        "Executive Dashboard Edition · Version 5.0"
    )

st.caption(
    "Smart Resume Matcher · Beatrice Marowa · "
    "Educational keyword analysis · Not an official ATS score"
)
