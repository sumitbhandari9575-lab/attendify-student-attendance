import streamlit as st
import sqlite3
import pandas as pd
from datetime import date

DB_NAME = "attendance.db"

# ---------------- PAGE CONFIGURATION ----------------
st.set_page_config(
    page_title="Attendify | Student Attendance",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- MODERN UI STYLING ----------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}
.stApp {
    background: #f5f7fb;
    color: #172033;
}
[data-testid="stHeader"] {
    background: rgba(245,247,251,0.85);
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #111c3a 0%, #172b55 100%);
}
[data-testid="stSidebar"] * {
    color: #f5f7ff !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: 10px 12px;
    border-radius: 10px;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: rgba(255,255,255,0.12);
}
.hero {
    background: linear-gradient(115deg, #172b55 0%, #3159a8 58%, #4b7bec 100%);
    border-radius: 22px;
    padding: 28px 32px;
    color: white;
    margin-bottom: 24px;
    box-shadow: 0 12px 28px rgba(39,75,145,.16);
}
.hero h1 {
    color: white;
    font-size: 2rem;
    font-weight: 800;
    margin: 0 0 6px 0;
}
.hero p {
    color: #e3ebff;
    margin: 0;
    font-size: 1rem;
}
.section-heading {
    font-size: 1.35rem;
    font-weight: 800;
    color: #172033;
    margin: 12px 0 16px 0;
}
.metric-card {
    background: white;
    border: 1px solid #e8edf5;
    border-radius: 18px;
    padding: 20px 22px;
    box-shadow: 0 5px 18px rgba(20,39,75,.045);
    min-height: 122px;
}
.metric-label {
    color: #71809a;
    font-size: .88rem;
    font-weight: 600;
    margin-bottom: 8px;
}
.metric-value {
    color: #172b55;
    font-size: 2rem;
    font-weight: 800;
    line-height: 1.1;
}
.metric-note {
    color: #8290a8;
    font-size: .78rem;
    margin-top: 7px;
}
.info-panel {
    background: white;
    border: 1px solid #e8edf5;
    border-radius: 18px;
    padding: 22px;
    box-shadow: 0 5px 18px rgba(20,39,75,.04);
}
div.stButton > button, div.stFormSubmitButton > button {
    background: #3159a8;
    color: white;
    border: 0;
    border-radius: 10px;
    padding: .55rem 1.15rem;
    font-weight: 700;
}
div.stButton > button:hover, div.stFormSubmitButton > button:hover {
    background: #244889;
    color: white;
    border: 0;
}
.stTextInput input, .stDateInput input, .stSelectbox div[data-baseweb="select"] {
    border-radius: 10px;
}
[data-testid="stDataFrame"] {
    border: 1px solid #e8edf5;
    border-radius: 12px;
    overflow: hidden;
}
hr {
    border-color: #e6ebf3;
}
.small-muted {
    color: #77859d;
    font-size: .88rem;
}
</style>
""", unsafe_allow_html=True)

# ---------------- DATABASE CONNECTION ----------------
def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    """Create the required tables when the app starts on a new deployment."""
    conn = get_connection()
    try:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY AUTOINCREMENT,
                roll_number TEXT NOT NULL UNIQUE,
                student_name TEXT NOT NULL,
                class_name TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                session_id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_date TEXT NOT NULL,
                subject TEXT NOT NULL,
                class_name TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL,
                student_id INTEGER NOT NULL,
                status TEXT NOT NULL CHECK (status IN ('Present', 'Absent')),
                UNIQUE (session_id, student_id),
                FOREIGN KEY (session_id) REFERENCES sessions(session_id),
                FOREIGN KEY (student_id) REFERENCES students(student_id)
            )
        """)

        conn.commit()
    finally:
        conn.close()


# Initialize tables before any page tries to query them.
initialize_database()


def get_count(query, params=()):
    conn = get_connection()
    try:
        return int(pd.read_sql_query(query, conn, params=params).iloc[0, 0])
    finally:
        conn.close()

# ---------------- SIDEBAR ----------------
with st.sidebar:
    st.markdown("## 📘 Attendify")
    st.caption("STUDENT ATTENDANCE SYSTEM")
    st.divider()
    menu = st.radio(
        "WORKSPACE",
        [
            "Home Dashboard",
            "Add Student",
            "View Students",
            "Mark Attendance",
            "Attendance Reports"
        ],
        label_visibility="visible"
    )
    st.divider()
    st.caption("Built with Python · Streamlit · SQLite")
    st.caption("Academic Project")

# ---------------- COMMON PAGE HEADER ----------------
page_titles = {
    "Home Dashboard": ("Dashboard", "A clear overview of student attendance and class activity."),
    "Add Student": ("Register Student", "Add a student to your class records."),
    "View Students": ("Student Directory", "Browse and manage your registered student list."),
    "Mark Attendance": ("Attendance Management", "Create a class session and record attendance."),
    "Attendance Reports": ("Attendance Analytics", "Review attendance performance and export reports.")
}
title, subtitle = page_titles[menu]
st.markdown(
    f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>',
    unsafe_allow_html=True
)

# =====================================================
# HOME DASHBOARD
# =====================================================
if menu == "Home Dashboard":
    total_students = get_count("SELECT COUNT(*) FROM students")
    total_sessions = get_count("SELECT COUNT(*) FROM sessions")
    total_present = get_count("SELECT COUNT(*) FROM attendance WHERE status = 'Present'")
    total_absent = get_count("SELECT COUNT(*) FROM attendance WHERE status = 'Absent'")

    st.markdown('<div class="section-heading">Overview</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    metrics = [
        (c1, "👨‍🎓", "Total Students", total_students, "Registered students"),
        (c2, "🗓️", "Class Sessions", total_sessions, "Sessions created"),
        (c3, "✅", "Present Records", total_present, "Marked present"),
        (c4, "⛔", "Absent Records", total_absent, "Marked absent"),
    ]
    for col, emoji, label, value, note in metrics:
        with col:
            st.markdown(
                f'<div class="metric-card"><div class="metric-label">{emoji} &nbsp;{label}</div>'
                f'<div class="metric-value">{value:,}</div><div class="metric-note">{note}</div></div>',
                unsafe_allow_html=True
            )

    st.markdown("")
    left, right = st.columns([1.35, 1])
    with left:
        st.markdown('<div class="info-panel">', unsafe_allow_html=True)
        st.markdown("### Welcome to Attendify")
        st.write("Manage student records, create class sessions, take attendance, and generate reports from one place.")
        st.markdown("- Register and view students")
        st.markdown("- Record Present / Absent status")
        st.markdown("- Monitor attendance percentages")
        st.markdown("- Export reports as CSV")
        st.markdown('</div>', unsafe_allow_html=True)
    with right:
        st.markdown('<div class="info-panel">', unsafe_allow_html=True)
        st.markdown("### Quick actions")
        st.write("Use the navigation panel to open a module.")
        if st.button("➕  Register a student", use_container_width=True):
            st.session_state["quick_nav"] = "Add Student"
            st.rerun()
        if st.button("📝  Mark attendance", use_container_width=True):
            st.session_state["quick_nav"] = "Mark Attendance"
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

# =====================================================
# ADD STUDENT
# =====================================================
elif menu == "Add Student":
    st.markdown('<div class="section-heading">Student information</div>', unsafe_allow_html=True)
    with st.container():
        with st.form("student_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                roll = st.text_input("Roll Number", placeholder="e.g. 108002240115")
                name = st.text_input("Student Name", placeholder="Enter full name")
            with col2:
                class_name = st.text_input("Class / Section", placeholder="e.g. B.Tech IT")
                st.info("Please enter a unique roll number for each student.")
            submitted = st.form_submit_button("➕ Add Student", use_container_width=True)

        if submitted:
            if roll.strip() and name.strip() and class_name.strip():
                conn = get_connection()
                cursor = conn.cursor()
                try:
                    cursor.execute(
                        """INSERT INTO students (roll_number, student_name, class_name)
                           VALUES (?, ?, ?)""",
                        (roll.strip(), name.strip(), class_name.strip())
                    )
                    conn.commit()
                    st.success("Student registered successfully!")
                except sqlite3.IntegrityError:
                    st.error("This roll number already exists. Please use a unique roll number.")
                finally:
                    conn.close()
            else:
                st.warning("Please fill in all fields before submitting.")

# =====================================================
# VIEW STUDENTS
# =====================================================
elif menu == "View Students":
    conn = get_connection()
    students = pd.read_sql_query(
        """SELECT student_id, roll_number, student_name, class_name
           FROM students ORDER BY roll_number""",
        conn
    )
    conn.close()

    a, b = st.columns([2, 1])
    with a:
        search = st.text_input("🔎 Search students", placeholder="Search by roll number, name or class")
    with b:
        st.markdown(f'<div class="metric-card"><div class="metric-label">REGISTERED STUDENTS</div>'
                    f'<div class="metric-value">{len(students)}</div></div>', unsafe_allow_html=True)

    if not students.empty:
        if search.strip():
            mask = students.astype(str).apply(
                lambda col: col.str.contains(search.strip(), case=False, na=False)
            ).any(axis=1)
            students = students[mask]
        st.dataframe(students, use_container_width=True, hide_index=True)
        st.caption(f"Showing {len(students)} student record(s).")
    else:
        st.info("No students registered yet. Open **Register Student** to add the first record.")

# =====================================================
# MARK ATTENDANCE
# =====================================================
elif menu == "Mark Attendance":
    st.markdown('<div class="section-heading">1. Create a class session</div>', unsafe_allow_html=True)
    with st.form("session_form", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            session_date = st.date_input("Class Date", value=date.today())
        with c2:
            subject = st.text_input("Subject Name", placeholder="e.g. DBMS")
        with c3:
            class_name = st.text_input("Class / Section", placeholder="e.g. B.Tech IT")
        create_button = st.form_submit_button("＋ Create Session")

    if create_button:
        if subject.strip() and class_name.strip():
            conn = get_connection()
            conn.execute(
                """INSERT INTO sessions (session_date, subject, class_name)
                   VALUES (?, ?, ?)""",
                (str(session_date), subject.strip(), class_name.strip())
            )
            conn.commit()
            conn.close()
            st.success("Class session created successfully!")
            st.rerun()
        else:
            st.warning("Please enter both subject and class.")

    conn = get_connection()
    sessions = pd.read_sql_query(
        """SELECT session_id, session_date, subject, class_name
           FROM sessions ORDER BY session_id DESC""", conn
    )
    students = pd.read_sql_query(
        """SELECT student_id, roll_number, student_name, class_name
           FROM students ORDER BY roll_number""", conn
    )
    conn.close()

    st.divider()
    st.markdown('<div class="section-heading">2. Mark student attendance</div>', unsafe_allow_html=True)

    if sessions.empty:
        st.info("Create a class session first.")
    elif students.empty:
        st.info("Register students before marking attendance.")
    else:
        session_options = {
            f"#{row.session_id} · {row.session_date} · {row.subject} · {row.class_name}": int(row.session_id)
            for row in sessions.itertuples()
        }
        selected_label = st.selectbox("Select class session", list(session_options.keys()))
        selected_session = session_options[selected_label]
        selected_session_row = sessions[sessions["session_id"] == selected_session].iloc[0]
        class_students = students[students["class_name"] == selected_session_row["class_name"]]

        if class_students.empty:
            st.warning("No students are registered in this session's class.")
        else:
            conn = get_connection()
            existing = pd.read_sql_query(
                "SELECT student_id, status FROM attendance WHERE session_id = ?",
                conn, params=(selected_session,)
            )
            conn.close()
            existing_status = {
                int(row.student_id): row.status for row in existing.itertuples()
            }

            st.caption(f"{len(class_students)} student(s) · {selected_session_row['class_name']}")
            with st.form("attendance_form"):
                attendance_data = {}
                for student in class_students.itertuples():
                    sid = int(student.student_id)
                    previous = existing_status.get(sid, "Present")
                    x1, x2 = st.columns([3, 1])
                    with x1:
                        st.write(f"**{student.roll_number}** — {student.student_name}")
                    with x2:
                        attendance_data[sid] = st.selectbox(
                            "Status",
                            ["Present", "Absent"],
                            index=["Present", "Absent"].index(previous),
                            key=f"attendance_{selected_session}_{sid}",
                            label_visibility="collapsed"
                        )
                save_button = st.form_submit_button("💾 Save Attendance", use_container_width=True)

            if save_button:
                conn = get_connection()
                cursor = conn.cursor()
                for student_id, status in attendance_data.items():
                    cursor.execute(
                        """INSERT INTO attendance (session_id, student_id, status)
                           VALUES (?, ?, ?)
                           ON CONFLICT(session_id, student_id)
                           DO UPDATE SET status = excluded.status""",
                        (selected_session, student_id, status)
                    )
                conn.commit()
                conn.close()
                st.success("Attendance saved successfully!")

# =====================================================
# ATTENDANCE REPORTS
# =====================================================
elif menu == "Attendance Reports":
    conn = get_connection()
    report = pd.read_sql_query(
        """SELECT
               s.student_id,
               s.roll_number,
               s.student_name,
               s.class_name,
               (SELECT COUNT(*) FROM sessions se
                WHERE se.class_name = s.class_name) AS total_classes,
               (SELECT COUNT(*) FROM attendance a
                JOIN sessions se ON a.session_id = se.session_id
                WHERE a.student_id = s.student_id
                  AND a.status = 'Present'
                  AND se.class_name = s.class_name) AS classes_attended
           FROM students s
           ORDER BY s.roll_number""",
        conn
    )
    conn.close()

    if report.empty:
        st.info("No student records available. Register students to generate a report.")
    else:
        report["attendance_percentage"] = (
            report["classes_attended"] /
            report["total_classes"].replace(0, pd.NA)
        ) * 100
        report["attendance_percentage"] = report["attendance_percentage"].fillna(0).round(2)
        report["attendance_status"] = report["attendance_percentage"].apply(
            lambda x: "Below 75%" if x < 75 else "Satisfactory"
        )

        total_students = len(report)
        below_75 = int((report["attendance_percentage"] < 75).sum())
        average = round(float(report["attendance_percentage"].mean()), 2) if total_students else 0

        st.markdown('<div class="section-heading">Performance summary</div>', unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        for col, label, value, note in [
            (c1, "Students", total_students, "Total registered"),
            (c2, "Average Attendance", f"{average}%", "Across listed students"),
            (c3, "Below 75%", below_75, "Students needing attention"),
        ]:
            with col:
                st.markdown(
                    f'<div class="metric-card"><div class="metric-label">{label}</div>'
                    f'<div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>',
                    unsafe_allow_html=True
                )

        st.markdown('<div class="section-heading">Student attendance details</div>', unsafe_allow_html=True)
        display_report = report.rename(columns={
            "roll_number": "Roll Number",
            "student_name": "Student Name",
            "class_name": "Class",
            "total_classes": "Total Classes",
            "classes_attended": "Classes Attended",
            "attendance_percentage": "Attendance %",
            "attendance_status": "Status"
        })
        st.dataframe(
            display_report[["Roll Number", "Student Name", "Class", "Total Classes",
                            "Classes Attended", "Attendance %", "Status"]],
            use_container_width=True,
            hide_index=True
        )

        chart_data = report[["student_name", "attendance_percentage"]].set_index("student_name")
        st.markdown("### Attendance percentage chart")
        st.bar_chart(chart_data, use_container_width=True)

        csv = report.to_csv(index=False).encode("utf-8")
        st.download_button(
            "⬇️ Download Attendance Report (CSV)",
            data=csv,
            file_name="attendance_report.csv",
            mime="text/csv"
        )

# ---------------- FOOTER ----------------
st.divider()
st.markdown(
    '<p class="small-muted" style="text-align:center;">Attendify · Student Attendance Management System</p>',
    unsafe_allow_html=True
)
