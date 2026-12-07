
import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import io
from datetime import date

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Job Application Tracker",
    page_icon="💼",
    layout="wide"
)

DB_NAME = "job_applications.db"

# --------------------------------------------------
# DATABASE FUNCTIONS
# --------------------------------------------------

def init_db():

    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT NOT NULL,
            job_role TEXT NOT NULL,
            application_date TEXT NOT NULL,
            status TEXT NOT NULL,
            interview_date TEXT,
            notes TEXT
        )
    """)

    conn.commit()
    conn.close()


def add_application(company, job_role, application_date,
                    status, interview_date, notes):

    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        INSERT INTO applications
        (company, job_role, application_date,
         status, interview_date, notes)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        company, job_role, application_date,
        status, interview_date, notes
    ))

    conn.commit()
    conn.close()


def get_applications():

    conn = sqlite3.connect(DB_NAME)

    df = pd.read_sql_query(
        "SELECT * FROM applications ORDER BY id DESC",
        conn
    )

    conn.close()

    return df


def update_application(app_id, company, job_role,
                       application_date, status,
                       interview_date, notes):

    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        UPDATE applications
        SET company=?, job_role=?, application_date=?,
            status=?, interview_date=?, notes=?
        WHERE id=?
    """, (
        company, job_role, application_date,
        status, interview_date, notes, app_id
    ))

    conn.commit()
    conn.close()


def delete_application(app_id):

    conn = sqlite3.connect(DB_NAME)

    conn.execute(
        "DELETE FROM applications WHERE id=?",
        (app_id,)
    )

    conn.commit()
    conn.close()


init_db()

# --------------------------------------------------
# MAIN PAGE
# --------------------------------------------------

st.title("💼 Job Application Tracker")

st.write(
    "Track, manage and monitor all your job applications."
)

st.divider()

# --------------------------------------------------
# ADD APPLICATION
# --------------------------------------------------

st.subheader("➕ Add New Application")

with st.form("application_form"):

    company = st.text_input("Company Name")

    job_role = st.text_input("Job Role")

    application_date = st.date_input(
        "Application Date",
        value=date.today()
    )

    status = st.selectbox(
        "Application Status",
        [
            "Applied",
            "Assessment",
            "Interview Scheduled",
            "Offer Received",
            "Rejected"
        ]
    )

    interview_date = st.text_input(
        "Interview Date (Optional)",
        placeholder="YYYY-MM-DD"
    )

    notes = st.text_area("Notes")

    submit = st.form_submit_button(
        "Save Application",
        type="primary"
    )

    if submit:

        if not company.strip() or not job_role.strip():

            st.error("Please enter company name and job role.")

        else:

            add_application(
                company.strip(),
                job_role.strip(),
                str(application_date),
                status,
                interview_date.strip(),
                notes.strip()
            )

            st.success("Application saved successfully!")

            st.rerun()

# --------------------------------------------------
# APPLICATION DASHBOARD
# --------------------------------------------------

st.divider()

st.subheader("📊 Application Dashboard")

applications = get_applications()

if not applications.empty:

    total = len(applications)

    interviews = len(
        applications[
            applications["status"] == "Interview Scheduled"
        ]
    )

    offers = len(
        applications[
            applications["status"] == "Offer Received"
        ]
    )

    rejected = len(
        applications[
            applications["status"] == "Rejected"
        ]
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Applications", total)
    col2.metric("Interviews", interviews)
    col3.metric("Offers", offers)
    col4.metric("Rejected", rejected)

    status_counts = (
        applications["status"]
        .value_counts()
        .reset_index()
    )

    status_counts.columns = ["Status", "Count"]

    fig = px.bar(
        status_counts,
        x="Status",
        y="Count",
        color="Status",
        title="Applications by Status"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # EXCEL EXPORT

    st.subheader("📥 Export Applications")

    excel_buffer = io.BytesIO()

    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl"
    ) as writer:

        applications.to_excel(
            writer,
            index=False,
            sheet_name="Job Applications"
        )

    st.download_button(
        "📊 Download Excel",
        data=excel_buffer.getvalue(),
        file_name="job_applications.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

else:

    st.info("No applications added yet.")

# --------------------------------------------------
# SEARCH AND FILTER
# --------------------------------------------------

st.divider()

st.subheader("🔎 Search and Filter Applications")

applications = get_applications()

if not applications.empty:

    col1, col2 = st.columns(2)

    with col1:

        search_query = st.text_input(
            "Search Company or Job Role"
        )

    with col2:

        status_filter = st.selectbox(
            "Filter by Status",
            [
                "All Statuses",
                "Applied",
                "Assessment",
                "Interview Scheduled",
                "Offer Received",
                "Rejected"
            ]
        )

    filtered = applications.copy()

    if search_query.strip():

        mask = (
            filtered["company"].str.contains(
                search_query,
                case=False,
                na=False,
                regex=False
            )
            |
            filtered["job_role"].str.contains(
                search_query,
                case=False,
                na=False,
                regex=False
            )
        )

        filtered = filtered[mask]

    if status_filter != "All Statuses":

        filtered = filtered[
            filtered["status"] == status_filter
        ]

    st.write(
        f"Showing {len(filtered)} of {len(applications)} applications"
    )

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True
    )

    # --------------------------------------------------
    # EDIT AND DELETE
    # --------------------------------------------------

    if not filtered.empty:

        st.divider()

        st.subheader("✏️ Edit or Delete Application")

        selected_id = st.selectbox(
            "Select Application ID",
            filtered["id"].tolist()
        )

        selected = filtered[
            filtered["id"] == selected_id
        ].iloc[0]

        status_options = [
            "Applied",
            "Assessment",
            "Interview Scheduled",
            "Offer Received",
            "Rejected"
        ]

        with st.form("edit_application_form"):

            company_edit = st.text_input(
                "Company Name",
                value=selected["company"]
            )

            role_edit = st.text_input(
                "Job Role",
                value=selected["job_role"]
            )

            date_edit = st.text_input(
                "Application Date",
                value=selected["application_date"]
            )

            status_index = (
                status_options.index(selected["status"])
                if selected["status"] in status_options
                else 0
            )

            status_edit = st.selectbox(
                "Status",
                status_options,
                index=status_index
            )

            interview_edit = st.text_input(
                "Interview Date",
                value=selected["interview_date"] or ""
            )

            notes_edit = st.text_area(
                "Notes",
                value=selected["notes"] or ""
            )

            update_button = st.form_submit_button(
                "Update Application"
            )

            if update_button:

                if not company_edit.strip() or not role_edit.strip():

                    st.error("Company and role cannot be empty.")

                else:

                    update_application(
                        int(selected_id),
                        company_edit.strip(),
                        role_edit.strip(),
                        date_edit.strip(),
                        status_edit,
                        interview_edit.strip(),
                        notes_edit.strip()
                    )

                    st.success("Application updated!")

                    st.rerun()

        if st.button("🗑️ Delete Selected Application"):

            st.session_state["confirm_delete"] = True

        if st.session_state.get("confirm_delete", False):

            st.warning("Are you sure you want to delete this application?")

            col1, col2 = st.columns(2)

            with col1:

                if st.button("Yes, Delete"):

                    delete_application(int(selected_id))

                    st.session_state["confirm_delete"] = False

                    st.success("Application deleted!")

                    st.rerun()

            with col2:

                if st.button("Cancel"):

                    st.session_state["confirm_delete"] = False

                    st.rerun()

    else:

        st.info("No applications match your filters.")

else:

    st.info("Add your first application to get started.")

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Job Application Tracker | Python | Streamlit | SQLite"
)
