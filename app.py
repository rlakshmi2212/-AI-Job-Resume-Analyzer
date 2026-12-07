
import streamlit as st
import pymupdf as fitz
from docx import Document
import io
import re
import plotly.express as px
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)


# --------------------------------------------------
# 2. MAIN APPLICATION INTERFACE
# --------------------------------------------------

st.title("🤖 AI-Powered Resume Analyzer")

st.markdown(
    """
    Analyze your resume against a job description.

    Identify matching skills, discover missing skills,
    calculate resume similarity, and get personalized
    recommendations to improve your career opportunities.
    """
)

st.divider()


# --------------------------------------------------
# 3. RESUME TEXT EXTRACTION
# --------------------------------------------------

def extract_resume_text(uploaded_file):

    file_name = uploaded_file.name.lower()

    try:

        if file_name.endswith(".pdf"):

            pdf = fitz.open(
                stream=uploaded_file.getvalue(),
                filetype="pdf"
            )

            text = "\n".join(
                page.get_text() for page in pdf
            )

            pdf.close()

            return text

        elif file_name.endswith(".docx"):

            document = Document(
                io.BytesIO(uploaded_file.getvalue())
            )

            paragraphs = [
                paragraph.text
                for paragraph in document.paragraphs
            ]

            for table in document.tables:
                for row in table.rows:
                    for cell in row.cells:
                        paragraphs.append(cell.text)

            return "\n".join(paragraphs)

    except Exception as error:

        st.error(f"Resume extraction error: {error}")
        return ""

    return ""


# --------------------------------------------------
# 4. SKILLS DATABASE
# --------------------------------------------------

SKILL_PATTERNS = {

    "python": [r"python"],
    "sql": [r"sql"],
    "java": [r"java"],
    "c++": [r"c\+\+"],

    "data analysis": [
        r"data analysis",
        r"data analytics",
        r"data analyst",
        r"analyzing data",
        r"analyze data"
    ],

    "data cleaning": [
        r"data cleaning",
        r"cleaning data",
        r"clean data"
    ],

    "data preprocessing": [
        r"data preprocessing",
        r"preprocessing data",
        r"data processing"
    ],

    "data visualization": [
        r"data visualization",
        r"data visualisation",
        r"data dashboards",
        r"interactive dashboards",
        r"dashboards"
    ],

    "data modeling": [
        r"data modeling",
        r"data modelling"
    ],

    "exploratory data analysis": [
        r"exploratory data analysis",
        r"\beda\b"
    ],

    "statistics": [
        r"statistics",
        r"statistical analysis"
    ],

    "reporting": [
        r"reporting",
        r"preparing reports",
        r"data reports"
    ],

    "data interpretation": [
        r"data interpretation",
        r"identifying patterns",
        r"identifying trends",
        r"data trends"
    ],

    "excel": [r"excel"],
    "advanced excel": [r"advanced excel"],
    "power bi": [r"power bi"],
    "tableau": [r"tableau"],
    "power query": [r"power query"],
    "dax": [r"dax"],

    "pandas": [r"pandas"],
    "numpy": [r"numpy"],
    "matplotlib": [r"matplotlib"],
    "seaborn": [r"seaborn"],
    "plotly": [r"plotly"],

    "machine learning": [r"machine learning"],
    "deep learning": [r"deep learning"],

    "scikit-learn": [
        r"scikit.learn",
        r"sklearn"
    ],

    "natural language processing": [
        r"natural language processing",
        r"\bnlp\b"
    ],

    "feature engineering": [r"feature engineering"],
    "regression": [r"regression"],
    "classification": [r"classification"],
    "clustering": [r"clustering"],

    "mysql": [r"mysql"],
    "postgresql": [r"postgresql", r"postgres"],
    "mongodb": [r"mongodb"],
    "etl": [r"\betl\b"],

    "django": [r"django"],
    "streamlit": [r"streamlit"],

    "communication": [r"communication"],
    "problem solving": [r"problem[\s-]+solving"],
    "critical thinking": [r"critical thinking"],
    "data storytelling": [r"data storytelling"],
    "presentation skills": [r"presentation skills"]
}


# --------------------------------------------------
# 5. LEARNING RECOMMENDATIONS
# --------------------------------------------------

LEARNING_GUIDE = {

    "python": (
        "High",
        "Practice Python programming, functions, loops and problem-solving."
    ),

    "sql": (
        "High",
        "Learn SELECT, WHERE, JOIN, GROUP BY and subqueries."
    ),

    "excel": (
        "High",
        "Practice PivotTables, lookup functions, formulas and charts."
    ),

    "advanced excel": (
        "High",
        "Learn advanced formulas, PivotTables, Power Query and dashboards."
    ),

    "power bi": (
        "High",
        "Learn Power BI dashboards, DAX and data modeling."
    ),

    "tableau": (
        "Medium",
        "Practice building interactive Tableau dashboards."
    ),

    "pandas": (
        "High",
        "Learn data manipulation and analysis using Pandas."
    ),

    "numpy": (
        "Medium",
        "Practice numerical operations using NumPy."
    ),

    "machine learning": (
        "High",
        "Study supervised and unsupervised machine learning."
    ),

    "statistics": (
        "High",
        "Learn probability, distributions and hypothesis testing."
    ),

    "data cleaning": (
        "High",
        "Practice handling missing values, duplicates and incorrect data."
    ),

    "data visualization": (
        "Medium",
        "Learn to create meaningful charts and dashboards."
    ),

    "django": (
        "Medium",
        "Build web applications using Django."
    ),

    "streamlit": (
        "Medium",
        "Create interactive Python applications using Streamlit."
    ),

    "scikit-learn": (
        "High",
        "Practice machine learning models using Scikit-learn."
    ),

    "power query": (
        "Medium",
        "Learn data transformation using Power Query."
    ),

    "dax": (
        "Medium",
        "Practice DAX measures and calculated columns."
    ),

    "mysql": (
        "High",
        "Practice database queries using MySQL."
    ),

    "postgresql": (
        "Medium",
        "Learn PostgreSQL queries and database management."
    ),

    "communication": (
        "Medium",
        "Improve professional communication and presentation skills."
    )
}


# --------------------------------------------------
# 6. SKILL DETECTION
# --------------------------------------------------

def find_skills(text):

    text = text.lower()
    detected_skills = []

    for skill, patterns in SKILL_PATTERNS.items():

        for pattern in patterns:

            regex = r"(?<!\w)" + pattern + r"(?!\w)"

            if re.search(regex, text):

                detected_skills.append(skill)
                break

    if "advanced excel" in detected_skills:
        detected_skills.remove("excel")

    return detected_skills


# --------------------------------------------------
# 7. NLP TEXT SIMILARITY
# --------------------------------------------------

def calculate_text_similarity(resume_text, job_description):

    try:

        documents = [
            resume_text,
            job_description
        ]

        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2)
        )

        tfidf_matrix = vectorizer.fit_transform(documents)

        similarity = cosine_similarity(
            tfidf_matrix[0:1],
            tfidf_matrix[1:2]
        )[0][0]

        return similarity * 100

    except ValueError:

        return 0.0


# --------------------------------------------------
# 8. RESUME UPLOAD AND JOB DESCRIPTION
# --------------------------------------------------

col1, col2 = st.columns(2)

with col1:

    st.subheader("📄 Upload Your Resume")

    resume_file = st.file_uploader(
        "Upload your resume",
        type=["pdf", "docx"],
        help="Supported formats: PDF and DOCX"
    )

with col2:

    st.subheader("💼 Job Description")

    job_description = st.text_area(
        "Paste the job description here",
        height=200,
        placeholder="Paste the complete job description..."
    )


st.divider()


# --------------------------------------------------
# 9. ANALYZE RESUME
# --------------------------------------------------

if st.button("🔍 Analyze Resume", type="primary"):

    if resume_file is None:

        st.warning("Please upload your resume first.")

    elif not job_description.strip():

        st.warning("Please enter a job description.")

    else:

        resume_text = extract_resume_text(resume_file)

        if not resume_text.strip():

            st.error(
                "No readable text found in your resume. "
                "If this is a scanned PDF, OCR may be required."
            )

        else:

            resume_skills = find_skills(resume_text)

            required_skills = find_skills(job_description)

            text_similarity_score = calculate_text_similarity(
                resume_text,
                job_description
            )

            st.success("Resume analysis completed!")

            # --------------------------------------
            # SKILL DETECTION
            # --------------------------------------

            st.subheader("🔍 Skill Detection")

            col1, col2 = st.columns(2)

            with col1:

                st.write("**Skills detected in your resume:**")

                if resume_skills:

                    for skill in resume_skills:
                        st.write(f"✅ {skill.title()}")

                else:

                    st.warning("No skills detected.")

            with col2:

                st.write("**Skills detected in job description:**")

                if required_skills:

                    for skill in required_skills:
                        st.write(f"📌 {skill.title()}")

                else:

                    st.warning("No skills detected.")

            st.divider()

            # --------------------------------------
            # SKILL MATCHING
            # --------------------------------------

            matched_skills = [
                skill for skill in required_skills
                if skill in resume_skills
            ]

            missing_skills = [
                skill for skill in required_skills
                if skill not in resume_skills
            ]

            if required_skills:

                match_score = (
                    len(matched_skills) / len(required_skills)
                ) * 100

            else:

                match_score = 0

            # --------------------------------------
            # MATCH SCORE
            # --------------------------------------

            st.subheader("📊 Resume Match Score")

            col1, col2 = st.columns(2)

            col1.metric(
                "Skill Match",
                f"{match_score:.1f}%"
            )

            col2.metric(
                "NLP Text Similarity",
                f"{text_similarity_score:.1f}%"
            )

            st.progress(int(match_score))

            st.caption(
                f"{len(matched_skills)} matching skills "
                f"out of {len(required_skills)} detected job skills."
            )

            st.info(
                "Skill Match measures detected keyword overlap. "
                "NLP Text Similarity measures text similarity. "
                "Neither score guarantees job suitability."
            )

            st.divider()

            # --------------------------------------
            # PIE CHART
            # --------------------------------------

            if required_skills:

                chart_data = {
                    "Category": [
                        "Matched Skills",
                        "Missing Skills"
                    ],

                    "Count": [
                        len(matched_skills),
                        len(missing_skills)
                    ]
                }

                fig = px.pie(
                    chart_data,
                    names="Category",
                    values="Count",
                    title="Resume Skill Match Distribution",
                    hole=0.4
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            # --------------------------------------
            # SKILL COMPARISON
            # --------------------------------------

            st.subheader("📋 Skill Comparison")

            col1, col2 = st.columns(2)

            with col1:

                st.subheader("✅ Matching Skills")

                if matched_skills:

                    for skill in matched_skills:
                        st.write(f"✔️ {skill.title()}")

                else:

                    st.write("No matching skills found.")

            with col2:

                st.subheader("❌ Skills to Improve")

                if missing_skills:

                    for skill in missing_skills:
                        st.write(f"• {skill.title()}")

                else:

                    st.success("No missing skills detected!")

            st.divider()

            # --------------------------------------
            # LEARNING RECOMMENDATIONS
            # --------------------------------------

            st.subheader(
                "🎯 Personalized Learning Recommendations"
            )

            if missing_skills:

                for skill in missing_skills:

                    priority, recommendation = LEARNING_GUIDE.get(
                        skill,
                        (
                            "Medium",
                            f"Study and practice {skill.title()}."
                        )
                    )

                    st.write(
                        f"**{skill.title()} — {priority} Priority**"
                    )

                    st.write(recommendation)

                    st.divider()

            else:

                st.success(
                    "Your resume covers all detected required skills!"
                )

            # --------------------------------------
            # RESUME SKILLS SUMMARY
            # --------------------------------------

            st.subheader("📚 Skills Found in Your Resume")

            st.write(
                ", ".join(
                    skill.title() for skill in resume_skills
                )
                if resume_skills
                else "No skills detected."
            )


# --------------------------------------------------
# 10. FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "AI-Powered Resume Analyzer | Built using Python, "
    "Streamlit, NLP, Scikit-learn and Plotly."
)
