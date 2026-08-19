"""
Student Performance Analyzer
-----------------------------
A Streamlit web app for analyzing student academic performance.

"""


import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# --------------------------------------------------------------------------------
# Page configuration
# --------------------------------------------------------------------------------
st.set_page_config(
    page_title="Student Performance Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

DEFAULT_SUBJECTS = ["Math", "Science", "English", "Social", "Computer"]
PASS_MARK = 35  # marks (out of 100) needed to pass a single subject


# --------------------------------------------------------------------------------
# Helper / core logic functions
# --------------------------------------------------------------------------------
def assign_grade(percentage: float) -> str:
    """Return a letter grade for a given percentage."""
    if percentage >= 90:
        return "A+"
    elif percentage >= 80:
        return "A"
    elif percentage >= 70:
        return "B"
    elif percentage >= 60:
        return "C"
    elif percentage >= 50:
        return "D"
    elif percentage >= 35:
        return "E"
    else:
        return "F"


def compute_status(row: pd.Series, subject_cols: list) -> str:
    """A student passes only if they score >= PASS_MARK in every subject."""
    if (row[subject_cols] < PASS_MARK).any():
        return "Fail"
    return "Pass"


def analyze_dataframe(df: pd.DataFrame, subject_cols: list) -> pd.DataFrame:
    """Add Total, Average, Percentage, Grade and Status columns."""
    df = df.copy()

    # Make sure marks are numeric
    for col in subject_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    df["Total"] = df[subject_cols].sum(axis=1)
    df["Average"] = df[subject_cols].mean(axis=1).round(2)
    df["Percentage"] = (df["Total"] / (len(subject_cols) * 100) * 100).round(2)
    df["Grade"] = df["Percentage"].apply(assign_grade)
    df["Status"] = df.apply(lambda r: compute_status(r, subject_cols), axis=1)

    # Rank students by total marks (1 = highest)
    df["Rank"] = df["Total"].rank(method="min", ascending=False).astype(int)
    df = df.sort_values("Rank").reset_index(drop=True)
    return df


def get_sample_dataframe() -> pd.DataFrame:
    """Small built-in dataset so the app works instantly without uploading data."""
    data = {
        "Name": [
            "Aarav Sharma", "Priya Nair", "Rohan Verma", "Sneha Iyer",
            "Karan Mehta", "Divya Reddy", "Arjun Singh", "Ananya Gupta",
            "Vikram Rao", "Ishita Joshi",
        ],
        "Math": [88, 45, 62, 91, 30, 76, 55, 99, 40, 68],
        "Science": [92, 50, 58, 85, 28, 81, 60, 95, 38, 72],
        "English": [79, 60, 65, 88, 45, 70, 48, 90, 42, 75],
        "Social": [85, 55, 70, 80, 33, 66, 52, 93, 36, 60],
        "Computer": [95, 48, 75, 94, 25, 88, 58, 97, 30, 80],
    }
    return pd.DataFrame(data)


def to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")


# --------------------------------------------------------------------------------
# Sidebar — data input
# --------------------------------------------------------------------------------
st.sidebar.title("📥 Data Input")

data_source = st.sidebar.radio(
    "Choose data source",
    ["Use sample data", "Upload CSV", "Enter manually"],
)

subject_cols: list = []
df_raw: pd.DataFrame

if data_source == "Upload CSV":
    uploaded_file = st.sidebar.file_uploader("Upload a CSV file", type=["csv"])
    st.sidebar.caption(
        "CSV must have a **Name** column plus one column per subject "
        "(marks out of 100)."
    )
    if uploaded_file is not None:
        df_raw = pd.read_csv(uploaded_file)
        subject_cols = [c for c in df_raw.columns if c != "Name"]
    else:
        st.info("👈 Upload a CSV file from the sidebar to get started, "
                "or switch to 'Use sample data' / 'Enter manually'.")
        st.stop()

elif data_source == "Enter manually":
    st.sidebar.markdown("**Step 1: Define subjects**")
    subjects_text = st.sidebar.text_input(
        "Subjects (comma separated)", value=", ".join(DEFAULT_SUBJECTS)
    )
    subject_cols = [s.strip() for s in subjects_text.split(",") if s.strip()]

    st.sidebar.markdown("**Step 2: Number of students**")
    n_students = st.sidebar.number_input(
        "How many students?", min_value=1, max_value=100, value=5, step=1
    )

    if "manual_df" not in st.session_state:
        st.session_state.manual_df = None

    st.subheader("✍️ Enter Student Marks")
    st.caption("Fill in the table below (marks out of 100), then click **Analyze**.")

    template = pd.DataFrame(
        {"Name": [f"Student {i+1}" for i in range(n_students)]}
        | {s: [0] * n_students for s in subject_cols}
    )
    edited_df = st.data_editor(
        template, num_rows="dynamic", use_container_width=True, key="editor"
    )

    if st.button("✅ Analyze", type="primary"):
        st.session_state.manual_df = edited_df

    if st.session_state.manual_df is None:
        st.stop()
    df_raw = st.session_state.manual_df

else:  # Use sample data
    df_raw = get_sample_dataframe()
    subject_cols = [c for c in df_raw.columns if c != "Name"]

if not subject_cols:
    st.error("No subject columns detected. Please check your data.")
    st.stop()

# --------------------------------------------------------------------------------
# Analysis
# --------------------------------------------------------------------------------
df = analyze_dataframe(df_raw, subject_cols)

# --------------------------------------------------------------------------------
# Header
# --------------------------------------------------------------------------------
st.title("📊 Student Performance Analyzer")
st.caption(
    "Upload or enter student marks to instantly get grades, pass/fail status, "
    "rankings and interactive performance charts."
)

# --------------------------------------------------------------------------------
# Sidebar — filters
# --------------------------------------------------------------------------------
st.sidebar.markdown("---")
st.sidebar.title("🔍 Filters")

status_filter = st.sidebar.multiselect(
    "Status", options=["Pass", "Fail"], default=["Pass", "Fail"]
)
grade_filter = st.sidebar.multiselect(
    "Grade", options=sorted(df["Grade"].unique()), default=sorted(df["Grade"].unique())
)
min_pct, max_pct = st.sidebar.slider(
    "Percentage range", 0, 100, (0, 100)
)

filtered_df = df[
    df["Status"].isin(status_filter)
    & df["Grade"].isin(grade_filter)
    & df["Percentage"].between(min_pct, max_pct)
]

# --------------------------------------------------------------------------------
# Top-level summary metrics
# --------------------------------------------------------------------------------
col1, col2, col3, col4, col5 = st.columns(5)

class_avg = round(df["Percentage"].mean(), 2) if len(df) else 0
pass_count = int((df["Status"] == "Pass").sum())
fail_count = int((df["Status"] == "Fail").sum())
top_student = df.iloc[0]["Name"] if len(df) else "-"
pass_rate = round(pass_count / len(df) * 100, 1) if len(df) else 0

col1.metric("👥 Total Students", len(df))
col2.metric("📈 Class Average %", f"{class_avg}%")
col3.metric("✅ Pass", pass_count)
col4.metric("❌ Fail", fail_count)
col5.metric("🏆 Top Student", top_student)

st.progress(pass_rate / 100, text=f"Pass rate: {pass_rate}%")

st.markdown("---")

# --------------------------------------------------------------------------------
# Tabs
# --------------------------------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs(
    ["📋 Student Table", "📊 Charts", "📚 Subject-wise", "🏅 Highlights"]
)

# --- Tab 1: Table -----------------------------------------------------------
with tab1:
    st.subheader("Student Results (filtered)")
    st.dataframe(
        filtered_df[
            ["Rank", "Name", *subject_cols, "Total", "Average", "Percentage", "Grade", "Status"]
        ],
        use_container_width=True,
        hide_index=True,
    )

    csv_bytes = to_csv_bytes(filtered_df)
    st.download_button(
        "⬇️ Download results as CSV",
        data=csv_bytes,
        file_name="student_performance_results.csv",
        mime="text/csv",
    )

# --- Tab 2: Charts -----------------------------------------------------------
with tab2:
    st.subheader("Performance Visualizations")

    c1, c2 = st.columns(2)

    with c1:
        fig_bar = px.bar(
            df.sort_values("Total", ascending=False),
            x="Name",
            y="Total",
            color="Status",
            color_discrete_map={"Pass": "#2ecc71", "Fail": "#e74c3c"},
            title="Total Marks per Student",
        )
        fig_bar.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig_bar, use_container_width=True)

    with c2:
        grade_counts = df["Grade"].value_counts().reset_index()
        grade_counts.columns = ["Grade", "Count"]
        fig_pie = px.pie(
            grade_counts, names="Grade", values="Count", title="Grade Distribution",
            hole=0.4,
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    c3, c4 = st.columns(2)

    with c3:
        fig_hist = px.histogram(
            df, x="Percentage", nbins=10, title="Percentage Distribution",
            color_discrete_sequence=["#3498db"],
        )
        st.plotly_chart(fig_hist, use_container_width=True)

    with c4:
        status_counts = df["Status"].value_counts().reset_index()
        status_counts.columns = ["Status", "Count"]
        fig_status = px.bar(
            status_counts, x="Status", y="Count", color="Status",
            color_discrete_map={"Pass": "#2ecc71", "Fail": "#e74c3c"},
            title="Pass vs Fail Count",
        )
        st.plotly_chart(fig_status, use_container_width=True)

# --- Tab 3: Subject-wise -----------------------------------------------------
with tab3:
    st.subheader("Subject-wise Performance")

    subj_avg = df[subject_cols].mean().round(2).reset_index()
    subj_avg.columns = ["Subject", "Average Marks"]

    c1, c2 = st.columns([1, 1])
    with c1:
        st.dataframe(subj_avg, use_container_width=True, hide_index=True)
    with c2:
        fig_subj = px.bar(
            subj_avg, x="Subject", y="Average Marks",
            title="Average Marks by Subject", color="Average Marks",
            color_continuous_scale="Blues",
        )
        st.plotly_chart(fig_subj, use_container_width=True)

    st.markdown("#### Subject-wise Highest & Lowest Scorer")
    subj_rows = []
    for s in subject_cols:
        top_row = df.loc[df[s].idxmax()]
        low_row = df.loc[df[s].idxmin()]
        subj_rows.append(
            {
                "Subject": s,
                "Highest Score": top_row[s],
                "Top Scorer": top_row["Name"],
                "Lowest Score": low_row[s],
                "Lowest Scorer": low_row["Name"],
            }
        )
    st.dataframe(pd.DataFrame(subj_rows), use_container_width=True, hide_index=True)

    st.markdown("#### Radar: Compare Students")
    selected_students = st.multiselect(
        "Pick students to compare", options=df["Name"].tolist(),
        default=df["Name"].tolist()[: min(3, len(df))],
    )
    if selected_students:
        fig_radar = go.Figure()
        for name in selected_students:
            row = df[df["Name"] == name].iloc[0]
            fig_radar.add_trace(
                go.Scatterpolar(
                    r=[row[s] for s in subject_cols],
                    theta=subject_cols,
                    fill="toself",
                    name=name,
                )
            )
        fig_radar.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
            showlegend=True,
        )
        st.plotly_chart(fig_radar, use_container_width=True)

# --- Tab 4: Highlights --------------------------------------------------------
with tab4:
    st.subheader("Class Highlights")

    highest = df.loc[df["Total"].idxmax()]
    lowest = df.loc[df["Total"].idxmin()]

    h1, h2 = st.columns(2)
    with h1:
        st.success(
            f"🏆 **Highest Scorer:** {highest['Name']}  \n"
            f"Total: {highest['Total']} | Percentage: {highest['Percentage']}% | Grade: {highest['Grade']}"
        )
    with h2:
        st.error(
            f"📉 **Lowest Scorer:** {lowest['Name']}  \n"
            f"Total: {lowest['Total']} | Percentage: {lowest['Percentage']}% | Grade: {lowest['Grade']}"
        )

    st.markdown("#### Top 5 Students")
    st.dataframe(
        df.nsmallest(5, "Rank")[["Rank", "Name", "Total", "Percentage", "Grade", "Status"]],
        use_container_width=True,
        hide_index=True,
    )

    st.markdown("#### Failing Students (need attention)")
    failing = df[df["Status"] == "Fail"][["Name", "Total", "Percentage", "Grade"]]
    if failing.empty:
        st.info("🎉 No failing students — great job!")
    else:
        st.dataframe(failing, use_container_width=True, hide_index=True)

st.markdown("---")
st.caption(
    "Built with ❤️ using Streamlit, Pandas, NumPy & Plotly | "
    "Student Performance Analyzer"
)
