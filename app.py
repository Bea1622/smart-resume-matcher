import streamlit as st
import re
import csv
import io
from html import escape
from pypdf import PdfReader

# APPLICATION SETTINGS

st.set_page_config(
    page_title="Smart Resume Matcher",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# EXECUTIVE DASHBOARD STYLING

st.markdown("""
<style>
.stApp {
    background: #f2f5f9;
    color: #162437;
}

.block-container {
    max-width: 1700px;
    padding: 4rem 2rem 2rem;
}

[data-testid="stSidebar"] {
    background: #14283c;
    min-width: 235px;
}

[data-testid="stSidebar"] * {
    color: #e9f1fa;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: 10px 12px;
    border-radius: 8px;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
    background: #254f83;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: #203c59;
}

.stApp h1, .stApp h2, .stApp h3 {
    color: #162437;
}

.brand {
    font-size: 23px;
    font-weight: 750;
    color: #ffffff;
    margin-bottom: 5px;
}

.brand-sub {
    font-size: 11px;
    letter-spacing: 1.2px;
    color: #b2c9e1;
    margin-bottom: 28px;
}

.kpi {
    background: white;
    border: 1px solid #dfe6ef;
    border-radius: 12px;
    padding: 20px;
    min-height: 130px;
    box-shadow: 0 2px 6px #17283a09;
}

.kpi-label {
    font-size: 13px;
    color: #56687d;
    font-weight: 600;
}

.kpi-value {
    font-size: 34px;
    font-weight: 750;
    color: #162437;
    margin: 10px 0;
}

.kpi-note {
    font-size: 11px;
    color: #62748a;
}

.panel {
    background: white;
    border: 1px solid #dfe6ef;
    border-radius: 12px;
    padding: 20px;
    min-height: 310px;
    box-shadow: 0 2px 6px #17283a09;
}

.panel-title {
    font-size: 16px;
    font-weight: 700;
    color: #162437;
    margin-bottom: 20px;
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
    margin-bottom: 16px;
}

.category-label {
    display: flex;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 7px;
    font-size: 12px;
    color: #34485d;
}

.legend {
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    color: #34485d;
    margin-top: 12px;
}

.gap-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    border-bottom: 1px solid #edf1f5;
    padding: 13px 0;
    font-size: 13px;
    color: #162437;
}

.pill {
    background: #fff2dc;
    color: #9a5a00;
    font-size: 11px;
    border-radius: 20px;
    padding: 4px 9px;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    border-color: #dfe6ef;
    border-radius: 12px;
    background: white;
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

# DEMONSTRATION DATA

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

# TEXT MATCHING

def normalize(text):

    return re.sub(
        r"\s+",
        " ",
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
        skill for skill in desired
        if skill in actual
    ]

    missing = [
        skill for skill in desired
        if skill not in actual
    ]

    rows = []

    for category in GROUPS:

        skills = [
            skill for skill in desired
            if desired[skill] == category
        ]

        if skills:

            count = sum(
                skill in actual for skill in skills
            )

            rows.append({
                "Category": category,
                "Detected": len(skills),
                "Matched": count,
                "Missing": len(skills) - count,
                "Match": round(
                    100 * count / len(skills)
                )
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

# PDF DOCUMENT READING

def read_document(file, pasted):

    if file is None:

        return pasted

    if file.size > 10 * 1024 * 1024:

        st.warning(
            "PDF exceeds 10 MB. Please paste text instead."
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
            "No readable text found. Please paste the text."
        )

    except Exception:

        st.warning(
            "Unable to read PDF. Please paste text instead."
        )

    return pasted

# CSV REPORT GENERATOR

def csv_report(result, demo):

    output = io.StringIO()

    writer = csv.writer(output)

    writer.writerow([
        "Smart Resume Matcher",
        "Fictional demonstration"
        if demo else "Resume analysis"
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

    writer.writerow([
        "Skill",
        "Category",
        "Status"
    ])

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

    styles["Title"].textColor = colors.HexColor(
        "#14283c"
    )

    styles["Heading2"].textColor = colors.HexColor(
        "#176b78"
    )

    items = [

        Paragraph(
            "Smart Resume Matcher",
            styles["Title"]
        ),

        Paragraph(
            "Fictional Demonstration Report"
            if demo else "Career Intelligence Report",
            styles["Heading2"]
        ),

        Paragraph(
            "Beatrice Marowa | MBA, Business Analytics",
            styles["Normal"]
        ),

        Spacer(1, 18)
    ]

    def make_table(headers, rows, widths):

        table = Table(
            [headers] + rows,
            colWidths=widths,
            repeatRows=1
        )

        table.setStyle(TableStyle([

            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#14283c")
            ),

            (
                "TEXTCOLOR",
                (0, 0),
                (-1, 0),
                colors.white
            ),

            (
                "FONTNAME",
                (0, 0),
                (-1, 0),
                "Helvetica-Bold"
            ),

            (
                "FONTSIZE",
                (0, 0),
                (-1, -1),
                9
            ),

            (
                "ROWBACKGROUNDS",
                (0, 1),
                (-1, -1),
                [
                    colors.HexColor("#edf4fa"),
                    colors.white
                ]
            ),

            (
                "TOPPADDING",
                (0, 0),
                (-1, -1),
                7
            ),

            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, -1),
                7
            )

        ]))

        return table

    items.append(

        make_table(

            [
                "Match Score",
                "Detected",
                "Matched",
                "Missing"
            ],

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

    items.append(
        Paragraph(
            "Executive Summary",
            styles["Heading2"]
        )
    )

    items.append(
        Paragraph(
            f"The resume contains {len(result['matched'])} "
            f"of {len(result['job'])} recognized job keywords.",
            styles["Normal"]
        )
    )

    if len(result["job"]) < 5:

        items.append(
            Paragraph(
                "Warning: Limited keyword evidence.",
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

        make_table(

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
        Paragraph(
            "Matching Keywords",
            styles["Heading2"]
        )
    )

    items.append(
        Paragraph(
            ", ".join(result["matched"])
            or "None detected.",
            styles["Normal"]
        )
    )

    items.append(
        Paragraph(
            "Missing Keywords",
            styles["Heading2"]
        )
    )

    items.append(
        Paragraph(
            ", ".join(result["missing"])
            or "None detected.",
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
                f"Review {skill}. Develop this skill "
                "or document relevant experience if applicable.",
                styles["Normal"]
            )
        )

    if not result["missing"]:

        items.append(
            Paragraph(
                "Review requirements outside the supported skill library.",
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

# CORRECTED HTML PANEL FUNCTION

def panel(title, contents):

    clean_html = " ".join(contents.split())

    html = (
        '<div class="panel">'
        f'<div class="panel-title">{escape(title)}</div>'
        f'{clean_html}'
        '</div>'
    )

    st.markdown(
        html,
        unsafe_allow_html=True
    )

# KPI CARD FUNCTION

def kpi(label, value, note, accent):

    html = (
        f'<div class="kpi" style="border-top:4px solid {accent}">'
        f'<div class="kpi-label">{escape(label)}</div>'
        f'<div class="kpi-value">{escape(str(value))}</div>'
        f'<div class="kpi-note">{escape(note)}</div>'
        '</div>'
    )

    st.markdown(
        html,
        unsafe_allow_html=True
    )

# DARK NAVIGATION SIDEBAR

with st.sidebar:

    st.markdown(
        '<div class="brand">◈ Smart Resume</div>'
        '<div class="brand-sub">CAREER ANALYTICS</div>',
        unsafe_allow_html=True
    )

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

    st.caption("SKILL LIBRARY")

    st.write(
        f"**{sum(map(len, GROUPS.values()))} Skill Concepts**"
    )

    st.write(
        f"**{len(GROUPS)} Professional Categories**"
    )

    st.divider()

    st.write("**Beatrice Marowa**")

    st.caption("MBA · Business Analytics")

    st.caption("Clarkson University")

    st.caption("Version 5.1 · Executive Edition")

# SESSION DATA

if "result" not in st.session_state:

    st.session_state.result = analyze(
        DEMO_RESUME,
        DEMO_JOB
    )

    st.session_state.demo = True

result = st.session_state.result

demo = st.session_state.demo

# DOWNLOAD CONTROLS

def report_controls():

    if demo:

        st.caption(
            "Reports contain fictional demonstration results."
        )

    if result["score"] is None:

        st.warning(
            "Run an analysis with recognized job skills first."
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
                "PDF unavailable. Check ReportLab installation."
            )

    with b:

        st.download_button(

            "Download CSV Report",

            csv_report(result, demo),

            "resume_analysis.csv",

            mime="text/csv",

            use_container_width=True
        )

# PAGE 1: EXECUTIVE DASHBOARD

if page == "Overview":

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
            "Demo data — fictional resume and job description. "
            "Select New Analysis to compare your own documents."
        )

    if len(result["job"]) < 5:

        st.warning(
            "Limited keyword evidence. Fewer than five "
            "recognized concepts were detected."
        )

    score = result["score"]

    detected = len(result["job"])

    matched = len(result["matched"])

    missing = len(result["missing"])

    # TOP KPI CARDS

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
            detected,
            "Recognized from job description",
            "#8b5cf6"
        )

    with c:

        kpi(
            "Matching Keywords",
            matched,
            "Present in the resume",
            "#0d9488"
        )

    with d:

        kpi(
            "Missing Keywords",
            missing,
            "Opportunities for review",
            "#d97706"
        )

    st.write("")

    # MIDDLE DASHBOARD PANELS

    left, middle, right = st.columns(
        [1.45, 1, 1.15]
    )

    # CATEGORY BAR CHART

    with left:

        sections = []

        for row in result["rows"]:

            percent = row["Match"]

            section = (

                '<div class="category">'

                '<div class="category-label">'

                f'<span>{escape(row["Category"])}</span>'

                f'<b>{row["Matched"]}/{row["Detected"]}</b>'

                '</div>'

                '<div class="track">'

                f'<div class="bar" style="width:{percent}%;'
                'background:#2563eb;"></div>'

                '</div>'

                '</div>'
            )

            sections.append(section)

        panel(

            "Category Alignment",

            "".join(sections)

            or '<p class="panel-sub">No recognized categories.</p>'
        )

    # CIRCULAR CHART

    with middle:

        if score is not None:

            ring = (

                '<div style="position:relative;'
                'width:175px;height:175px;'
                'margin:12px auto;'
                'border-radius:50%;'

                f'background:conic-gradient('
                f'#0d9488 0% {score}%,'
                f'#e7b36a {score}% 100%);">'

                '<div style="position:absolute;'
                'inset:23px;background:white;'
                'border-radius:50%;'
                'display:flex;'
                'align-items:center;'
                'justify-content:center;'
                'flex-direction:column;">'

                f'<strong style="font-size:32px;'
                f'color:#14283c;">{score}%</strong>'

                '<span style="font-size:11px;'
                'color:#64748b;">Keyword Match</span>'

                '</div></div>'
            )

        else:

            ring = (
                '<p class="panel-sub">'
                'No score available.'
                '</p>'
            )

        legend = (

            '<div class="legend">'

            '<span style="color:#0d9488;">● Matched</span>'

            f'<b>{matched}</b>'

            '</div>'

            '<div class="legend">'

            '<span style="color:#b47722;">● Missing</span>'

            f'<b>{missing}</b>'

            '</div>'
        )

        panel(
            "Skills Distribution",
            ring + legend
        )

    # PRIORITY SKILLS PANEL

    with right:

        lines = []

        for skill in result["missing"][:5]:

            lines.append(

                '<div class="gap-row">'

                f'<span>{escape(skill)}</span>'

                '<span class="pill">Review</span>'

                '</div>'
            )

        panel(

            "Priority Review",

            "".join(lines)

            or '<p class="panel-sub">No recognized keyword gaps.</p>'
        )

    st.write("")

    # LOWER DASHBOARD PANELS

    bottom1, bottom2 = st.columns(
        [1.45, 1]
    )

    with bottom1:

        with st.container(border=True):

            st.subheader("Category Details")

            if result["rows"]:

                st.dataframe(

                    [
                        dict(
                            row,
                            Match=f"{row['Match']}%"
                        )

                        for row in result["rows"]
                    ],

                    hide_index=True,

                    use_container_width=True
                )

            else:

                st.write(
                    "No recognized skill categories."
                )

    with bottom2:

        with st.container(border=True):

            st.subheader("Career Next Steps")

            if result["missing"]:

                st.write(
                    "Review the following skill opportunities:"
                )

                for skill in result["missing"][:3]:

                    st.write(

                        f"**{skill}** — Develop this skill "
                        "or document relevant experience "
                        "if you already have it."
                    )

            else:

                st.success(
                    "All recognized job keywords are present."
                )

            st.caption(
                "Only include accurate qualifications."
            )

    st.divider()

    st.subheader("Export Analysis")

    report_controls()

# PAGE 2: NEW ANALYSIS

elif page == "New Analysis":

    st.title("New Analysis")

    st.write(
        "Compare your resume against a job description."
    )

    st.caption(
        "Remove sensitive personal information. "
        "Readable uploaded PDFs take priority over pasted text."
    )

    with st.form("analysis_form"):

        a, b = st.columns(2)

        with a:

            st.subheader("Your Resume")

            resume_file = st.file_uploader(

                "Upload PDF Resume (up to 10 MB)",

                type=["pdf"],

                key="resume_file"
            )

            resume_text = st.text_area(

                "Or paste your resume",

                height=280,

                key="resume_text"
            )

        with b:

            st.subheader("Job Description")

            job_file = st.file_uploader(

                "Upload PDF Job Description (up to 10 MB)",

                type=["pdf"],

                key="job_file"
            )

            job_text = st.text_area(

                "Or paste the complete job description",

                height=280,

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
                "Please provide both documents."
            )

        else:

            st.session_state.result = analyze(
                resume,
                job
            )

            st.session_state.demo = False

            st.success(
                "Analysis completed successfully! "
                "Click Overview in the sidebar to see your results."
            )

            if st.session_state.result["score"] is None:

                st.warning(
                    "No recognized skills were found "
                    "in the job description."
                )

# PAGE 3: SKILLS EXPLORER

elif page == "Skills Explorer":

    st.title("Skills Explorer")

    if demo:

        st.caption(
            "Showing fictional demonstration results."
        )

    query = st.text_input(

        "Search Skills",

        placeholder="Search Excel, Python, Agile..."
    )

    status_filter = st.selectbox(

        "Filter results",

        ["All Skills", "Matched", "Not detected"]
    )

    rows = []

    for skill, category in result["job"].items():

        status = (

            "Matched"

            if skill in result["matched"]

            else "Not detected"
        )

        search_match = (

            query.casefold()

            in (skill + " " + category).casefold()
        )

        status_match = (

            status_filter == "All Skills"

            or status_filter == status
        )

        if search_match and status_match:

            rows.append({

                "Skill": skill,

                "Category": category,

                "Status": status
            })

    if rows:

        st.dataframe(

            rows,

            hide_index=True,

            use_container_width=True
        )

    else:

        st.info(
            "No matching skills found."
        )

# PAGE 4: REPORTS

elif page == "Reports":

    st.title("Analysis Reports")

    st.write(
        "Download your professional analysis report."
    )

    report_controls()

# PAGE 5: ABOUT

else:

    st.title("About Smart Resume Matcher")

    st.subheader("Developer")

    st.write("**Beatrice Marowa**")

    st.write("MBA | Business Analytics")

    st.write("Clarkson University")

    st.subheader("Project Purpose")

    st.write(
        "Smart Resume Matcher is a Business Analytics "
        "portfolio project designed to help job seekers "
        "compare their resumes with job descriptions."
    )

    st.subheader("Technology Stack")

    st.write("Python")

    st.write("Streamlit")

    st.write("PyPDF")

    st.write("ReportLab")

    st.write("Regular Expressions")

    st.subheader("Limitations")

    st.write(
        "This educational application compares keywords "
        "using a predefined skill library. It does not "
        "verify qualifications, distinguish required from "
        "preferred skills, or predict hiring outcomes."
    )

    st.write(
        "Documents are processed in the app session. "
        "Exported reports contain detected skill concepts, "
        "not the full documents."
    )

    st.caption(
        "Avoid submitting sensitive personal information."
    )

st.divider()

st.caption(
    "Smart Resume Matcher | Beatrice Marowa | "
    "Version 5.1 | Business Analytics Portfolio"
)

st.caption(
    "Educational keyword analysis — Not an official ATS assessment."
)
