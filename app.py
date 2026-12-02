
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="People Analytics | HR Dashboard",
    page_icon="📊",
    layout="wide"
)

# Corporate styling
st.markdown("""
<style>
.stApp {
    background-color: #F4F7FB;
}
[data-testid="stSidebar"] {
    background-color: #14243A;
}
[data-testid="stSidebar"] * {
    color: white !important;
}
.main-title {
    font-size: 34px;
    font-weight: 750;
    color: #14243A;
}
.sub-title {
    color: #64748B;
    font-size: 15px;
}
.kpi-card {
    background: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #E2E8F0;
    box-shadow: 0 2px 8px rgba(15,23,42,0.04);
}
.kpi-label {
    color: #64748B;
    font-size: 14px;
}
.kpi-value {
    color: #14243A;
    font-size: 27px;
    font-weight: 750;
}
.section-title {
    color: #14243A;
    font-size: 21px;
    font-weight: 700;
}
</style>
""", unsafe_allow_html=True)

# Load dataset
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "Dataset" / "Employee_Engagement_Final_Analysis.csv"

@st.cache_data
def load_data():
    return pd.read_csv(DATA_FILE)

df = load_data()

# Header
st.markdown(
    '<div class="main-title">People Analytics Dashboard</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="sub-title">Employee Engagement | Satisfaction | Burnout Risk | Attrition</div>',
    unsafe_allow_html=True
)
st.write("")

# Sidebar filters
st.sidebar.title("HR ANALYTICS")
st.sidebar.caption("Dashboard Controls")
st.sidebar.divider()

departments = ["All"] + sorted(df["Department"].dropna().unique().tolist())
roles = ["All"] + sorted(df["JobRole"].dropna().unique().tolist())
overtime_options = ["All"] + sorted(df["OverTime"].dropna().unique().tolist())

selected_department = st.sidebar.selectbox("Department", departments)
selected_role = st.sidebar.selectbox("Job Role", roles)
selected_overtime = st.sidebar.selectbox("Overtime", overtime_options)

filtered_df = df.copy()

if selected_department != "All":
    filtered_df = filtered_df[filtered_df["Department"] == selected_department]

if selected_role != "All":
    filtered_df = filtered_df[filtered_df["JobRole"] == selected_role]

if selected_overtime != "All":
    filtered_df = filtered_df[filtered_df["OverTime"] == selected_overtime]

st.sidebar.divider()
st.sidebar.caption("People Analytics | HR Decision Support")

# KPIs
total = len(filtered_df)
engagement = filtered_df["Engagement_Index"].mean()
burnout = (filtered_df["Burnout_Risk_Level"] == "High").mean() * 100
worklife = filtered_df["WorkLife_Balance_Index"].mean()
attrition = (filtered_df["Attrition"] == 1).mean() * 100

st.markdown('<div class="section-title">Executive Overview</div>', unsafe_allow_html=True)

c1, c2, c3, c4, c5 = st.columns(5)

kpis = [
    ("Total Employees", f"{total:,}"),
    ("Engagement Index", f"{engagement:.1f}%"),
    ("High Burnout Risk", f"{burnout:.1f}%"),
    ("Work-Life Balance", f"{worklife:.1f}%"),
    ("Attrition Rate", f"{attrition:.1f}%")
]

for col, (label, value) in zip([c1, c2, c3, c4, c5], kpis):
    with col:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-label">{label}</div>'
            f'<div class="kpi-value">{value}</div></div>',
            unsafe_allow_html=True
        )

st.write("")
st.divider()

# Engagement chart
st.markdown('<div class="section-title">Engagement Insights</div>', unsafe_allow_html=True)

left, right = st.columns(2)

with left:
    dept_data = filtered_df.groupby(
        "Department", as_index=False
    )["Engagement_Index"].mean()

    fig1 = px.bar(
        dept_data,
        x="Department",
        y="Engagement_Index",
        color="Department",
        title="Engagement by Department",
        labels={"Engagement_Index": "Engagement Index (%)"}
    )
    fig1.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        showlegend=False
    )
    st.plotly_chart(fig1, use_container_width=True)

with right:
    burnout_data = (
        filtered_df["Burnout_Risk_Level"]
        .value_counts()
        .reindex(["Low", "Medium", "High"], fill_value=0)
        .rename_axis("Risk Level")
        .reset_index(name="Employees")
    )

    fig2 = px.pie(
        burnout_data,
        names="Risk Level",
        values="Employees",
        hole=0.55,
        title="Burnout Risk Distribution"
    )
    fig2.update_layout(paper_bgcolor="white")
    st.plotly_chart(fig2, use_container_width=True)

st.divider()

# Attrition and work-life balance
st.markdown('<div class="section-title">Workforce Health</div>', unsafe_allow_html=True)

left, right = st.columns(2)

with left:
    attrition_data = filtered_df.groupby(
        "Attrition", as_index=False
    )["Engagement_Index"].mean()

    attrition_data["Status"] = attrition_data["Attrition"].map(
        {0: "Stayed", 1: "Left"}
    )

    fig3 = px.bar(
        attrition_data,
        x="Status",
        y="Engagement_Index",
        color="Status",
        title="Engagement: Stayed vs Left",
        labels={"Engagement_Index": "Engagement Index (%)"}
    )
    fig3.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        showlegend=False
    )
    st.plotly_chart(fig3, use_container_width=True)

with right:
    balance_data = filtered_df.groupby(
        "OverTime", as_index=False
    )["WorkLife_Balance_Index"].mean()

    fig4 = px.bar(
        balance_data,
        x="OverTime",
        y="WorkLife_Balance_Index",
        color="OverTime",
        title="Work-Life Balance by Overtime",
        labels={"WorkLife_Balance_Index": "Work-Life Balance Index (%)"}
    )
    fig4.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        showlegend=False
    )
    st.plotly_chart(fig4, use_container_width=True)

st.divider()


# Advanced HR Analytics: Department-wise Burnout

st.divider()

st.markdown(
    '<div class="section-title">Advanced HR Analytics</div>',
    unsafe_allow_html=True
)

st.subheader("Department-wise Burnout Risk Analysis")

department_burnout = (
    filtered_df.groupby("Department", observed=False)
    .agg(
        Total_Employees=("Burnout_Risk_Level", "count"),
        High_Risk_Employees=(
            "Burnout_Risk_Level",
            lambda x: (x == "High").sum()
        )
    )
    .reset_index()
)

department_burnout["High_Risk_Percentage"] = (
    department_burnout["High_Risk_Employees"]
    / department_burnout["Total_Employees"] * 100
).round(2)

fig5 = px.bar(
    department_burnout,
    x="Department",
    y="High_Risk_Percentage",
    text="High_Risk_Percentage",
    color="High_Risk_Percentage",
    title="High Burnout Risk Percentage by Department",
    labels={
        "High_Risk_Percentage": "High Burnout Risk (%)"
    },
    color_continuous_scale="Reds"
)

fig5.update_traces(texttemplate="%{text:.1f}%", textposition="outside")

fig5.update_layout(
    plot_bgcolor="white",
    paper_bgcolor="white",
    yaxis_title="Employees with High Burnout Risk (%)"
)

st.plotly_chart(fig5, use_container_width=True)

st.markdown("**Department-wise Burnout Summary**")
st.dataframe(
    department_burnout,
    use_container_width=True,
    hide_index=True
)


# Advanced HR Analytics: Employee Attrition Analysis

st.divider()

st.subheader("Employee Attrition Analysis")

# Create age groups
age_data = filtered_df.copy()

age_data["Age_Group"] = pd.cut(
    age_data["Age"],
    bins=[17, 25, 35, 45, 55, 65],
    labels=["18-25", "26-35", "36-45", "46-55", "56-65"]
)

age_attrition = (
    age_data.groupby("Age_Group", observed=False)
    .agg(
        Total_Employees=("Attrition", "count"),
        Employees_Left=("Attrition", "sum")
    )
    .reset_index()
)

age_attrition["Attrition_Rate"] = (
    age_attrition["Employees_Left"]
    / age_attrition["Total_Employees"] * 100
).round(2)

# Create experience groups
experience_data = filtered_df.copy()

experience_data["Experience_Group"] = pd.cut(
    experience_data["TotalWorkingYears"],
    bins=[-1, 2, 5, 10, 20, 50],
    labels=["0-2 Years", "3-5 Years", "6-10 Years", "11-20 Years", "20+ Years"]
)

experience_attrition = (
    experience_data.groupby("Experience_Group", observed=False)
    .agg(
        Total_Employees=("Attrition", "count"),
        Employees_Left=("Attrition", "sum")
    )
    .reset_index()
)

experience_attrition["Attrition_Rate"] = (
    experience_attrition["Employees_Left"]
    / experience_attrition["Total_Employees"] * 100
).round(2)

# Job role attrition
role_attrition = (
    filtered_df.groupby("JobRole")
    .agg(
        Total_Employees=("Attrition", "count"),
        Employees_Left=("Attrition", "sum")
    )
    .reset_index()
)

role_attrition["Attrition_Rate"] = (
    role_attrition["Employees_Left"]
    / role_attrition["Total_Employees"] * 100
).round(2)

# Charts
col1, col2 = st.columns(2)

with col1:
    fig6 = px.bar(
        age_attrition,
        x="Age_Group",
        y="Attrition_Rate",
        text="Attrition_Rate",
        title="Attrition Rate by Age Group",
        labels={"Attrition_Rate": "Attrition Rate (%)"},
        color="Attrition_Rate",
        color_continuous_scale="Blues"
    )
    fig6.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig6.update_layout(plot_bgcolor="white", paper_bgcolor="white")
    st.plotly_chart(fig6, use_container_width=True)

with col2:
    fig7 = px.bar(
        experience_attrition,
        x="Experience_Group",
        y="Attrition_Rate",
        text="Attrition_Rate",
        title="Attrition Rate by Total Work Experience",
        labels={"Attrition_Rate": "Attrition Rate (%)"},
        color="Attrition_Rate",
        color_continuous_scale="Oranges"
    )
    fig7.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig7.update_layout(plot_bgcolor="white", paper_bgcolor="white")
    st.plotly_chart(fig7, use_container_width=True)

fig8 = px.bar(
    role_attrition.sort_values("Attrition_Rate", ascending=False),
    x="JobRole",
    y="Attrition_Rate",
    text="Attrition_Rate",
    title="Attrition Rate by Job Role",
    labels={"Attrition_Rate": "Attrition Rate (%)"},
    color="Attrition_Rate",
    color_continuous_scale="Reds"
)

fig8.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
fig8.update_layout(
    plot_bgcolor="white",
    paper_bgcolor="white",
    xaxis_tickangle=-35
)

st.plotly_chart(fig8, use_container_width=True)

# Summary tables
with st.expander("View Age-wise Attrition Details"):
    st.dataframe(age_attrition, use_container_width=True, hide_index=True)

with st.expander("View Experience-wise Attrition Details"):
    st.dataframe(experience_attrition, use_container_width=True, hide_index=True)

with st.expander("View Job Role Attrition Details"):
    st.dataframe(role_attrition, use_container_width=True, hide_index=True)


# Advanced HR Analytics: Overtime Impact Analysis

st.divider()

st.subheader("Overtime vs Employee Experience")

# Calculate overtime metrics
overtime_analysis = (
    filtered_df.groupby("OverTime")
    .agg(
        Total_Employees=("OverTime", "count"),
        Average_Engagement=("Engagement_Index", "mean"),
        Average_WorkLife_Balance=("WorkLife_Balance_Index", "mean"),
        High_Burnout_Employees=(
            "Burnout_Risk_Level",
            lambda x: (x == "High").sum()
        )
    )
    .reset_index()
)

overtime_analysis["High_Burnout_Percentage"] = (
    overtime_analysis["High_Burnout_Employees"]
    / overtime_analysis["Total_Employees"] * 100
).round(2)

overtime_analysis["Average_Engagement"] = (
    overtime_analysis["Average_Engagement"].round(2)
)

overtime_analysis["Average_WorkLife_Balance"] = (
    overtime_analysis["Average_WorkLife_Balance"].round(2)
)

# Display comparison charts
col1, col2 = st.columns(2)

with col1:
    fig9 = px.bar(
        overtime_analysis,
        x="OverTime",
        y="Average_Engagement",
        text="Average_Engagement",
        color="OverTime",
        title="Engagement: Overtime vs No Overtime",
        labels={"Average_Engagement": "Engagement Index (%)"}
    )
    fig9.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        showlegend=False
    )
    st.plotly_chart(fig9, use_container_width=True)

with col2:
    fig10 = px.bar(
        overtime_analysis,
        x="OverTime",
        y="Average_WorkLife_Balance",
        text="Average_WorkLife_Balance",
        color="OverTime",
        title="Work-Life Balance: Overtime vs No Overtime",
        labels={"Average_WorkLife_Balance": "Work-Life Balance Index (%)"}
    )
    fig10.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        showlegend=False
    )
    st.plotly_chart(fig10, use_container_width=True)

# Burnout comparison
fig11 = px.bar(
    overtime_analysis,
    x="OverTime",
    y="High_Burnout_Percentage",
    text="High_Burnout_Percentage",
    color="OverTime",
    title="High Burnout Risk by Overtime Status",
    labels={"High_Burnout_Percentage": "High Burnout Risk (%)"}
)

fig11.update_layout(
    plot_bgcolor="white",
    paper_bgcolor="white",
    showlegend=False
)

st.plotly_chart(fig11, use_container_width=True)

# Department overtime patterns
department_overtime = (
    filtered_df.groupby("Department")
    .agg(
        Total_Employees=("OverTime", "count"),
        Overtime_Employees=(
            "OverTime",
            lambda x: (x == "Yes").sum()
        )
    )
    .reset_index()
)

department_overtime["Overtime_Percentage"] = (
    department_overtime["Overtime_Employees"]
    / department_overtime["Total_Employees"] * 100
).round(2)

fig12 = px.bar(
    department_overtime,
    x="Department",
    y="Overtime_Percentage",
    text="Overtime_Percentage",
    color="Overtime_Percentage",
    title="Overtime Exposure by Department",
    labels={"Overtime_Percentage": "Employees Working Overtime (%)"},
    color_continuous_scale="Oranges"
)

fig12.update_layout(
    plot_bgcolor="white",
    paper_bgcolor="white"
)

st.plotly_chart(fig12, use_container_width=True)

# Detailed metrics
with st.expander("View Overtime Analysis Details"):
    st.dataframe(
        overtime_analysis,
        use_container_width=True,
        hide_index=True
    )

with st.expander("View Department Overtime Details"):
    st.dataframe(
        department_overtime,
        use_container_width=True,
        hide_index=True
    )


# Advanced HR Analytics: Workforce Risk Matrix

st.divider()

st.subheader("High-Risk Workforce Segment Identification")

# Department-level risk metrics
risk_matrix = (
    filtered_df.groupby("Department")
    .agg(
        Total_Employees=("Department", "count"),
        Average_Engagement=("Engagement_Index", "mean"),
        Average_WorkLife_Balance=("WorkLife_Balance_Index", "mean"),
        High_Burnout_Employees=(
            "Burnout_Risk_Level",
            lambda x: (x == "High").sum()
        ),
        Employees_Left=("Attrition", "sum")
    )
    .reset_index()
)

risk_matrix["High_Burnout_Percentage"] = (
    risk_matrix["High_Burnout_Employees"]
    / risk_matrix["Total_Employees"] * 100
)

risk_matrix["Attrition_Rate"] = (
    risk_matrix["Employees_Left"]
    / risk_matrix["Total_Employees"] * 100
)

risk_matrix["Average_Engagement"] = risk_matrix[
    "Average_Engagement"
].round(2)

risk_matrix["Average_WorkLife_Balance"] = risk_matrix[
    "Average_WorkLife_Balance"
].round(2)

risk_matrix["High_Burnout_Percentage"] = risk_matrix[
    "High_Burnout_Percentage"
].round(2)

risk_matrix["Attrition_Rate"] = risk_matrix[
    "Attrition_Rate"
].round(2)

# Aggregate risk classification
def classify_risk(row):
    score = 0

    if row["Average_Engagement"] < 55:
        score += 1

    if row["High_Burnout_Percentage"] >= 15:
        score += 1

    if row["Average_WorkLife_Balance"] < 50:
        score += 1

    if row["Attrition_Rate"] >= 20:
        score += 1

    if score >= 3:
        return "High Priority"
    elif score >= 1:
        return "Needs Monitoring"
    else:
        return "Stable"

risk_matrix["HR_Risk_Category"] = risk_matrix.apply(
    classify_risk, axis=1
)

# Risk matrix table
st.markdown("**Department-wise HR Risk Matrix**")

st.dataframe(
    risk_matrix[
        [
            "Department",
            "Total_Employees",
            "Average_Engagement",
            "Average_WorkLife_Balance",
            "High_Burnout_Percentage",
            "Attrition_Rate",
            "HR_Risk_Category"
        ]
    ],
    use_container_width=True,
    hide_index=True
)

# Risk category chart
fig13 = px.bar(
    risk_matrix,
    x="Department",
    y="High_Burnout_Percentage",
    color="HR_Risk_Category",
    text="High_Burnout_Percentage",
    title="Department-level Workforce Risk Overview",
    labels={
        "High_Burnout_Percentage": "High Burnout Risk (%)",
        "HR_Risk_Category": "HR Priority"
    },
    color_discrete_map={
        "High Priority": "#DC2626",
        "Needs Monitoring": "#F59E0B",
        "Stable": "#16A34A"
    }
)

fig13.update_layout(
    plot_bgcolor="white",
    paper_bgcolor="white"
)

st.plotly_chart(fig13, use_container_width=True)

# HR priority recommendations
st.markdown("**HR Priority Recommendations**")

for _, row in risk_matrix.iterrows():
    if row["HR_Risk_Category"] == "High Priority":
        st.warning(
            f"{row['Department']}: Prioritise workload review, "
            "employee listening sessions and retention initiatives."
        )
    elif row["HR_Risk_Category"] == "Needs Monitoring":
        st.info(
            f"{row['Department']}: Monitor engagement, work-life balance "
            "and employee retention trends."
        )
    else:
        st.success(
            f"{row['Department']}: Continue existing engagement "
            "and employee support initiatives."
        )


# HR Management Insights and Business Action Plan

st.divider()

st.subheader("HR Management Insights & Business Action Plan")

if not filtered_df.empty:

    # Overall workforce indicators
    overtime_percentage = (
        (filtered_df["OverTime"] == "Yes").mean() * 100
    )

    high_burnout_percentage = (
        (filtered_df["Burnout_Risk_Level"] == "High").mean() * 100
    )

    low_engagement_percentage = (
        (filtered_df["Engagement_Index"] < 40).mean() * 100
    )

    attrition_percentage = (
        (filtered_df["Attrition"] == 1).mean() * 100
    )

    # Business insight cards
    st.markdown("### Workforce Health Indicators")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Overtime Exposure", f"{overtime_percentage:.1f}%")
    col2.metric("High Burnout Risk", f"{high_burnout_percentage:.1f}%")
    col3.metric("Low Engagement", f"{low_engagement_percentage:.1f}%")
    col4.metric("Employee Attrition", f"{attrition_percentage:.1f}%")

    st.markdown("### Recommended HR Action Plan")

    # Engagement recommendations
    st.markdown("#### 1. Employee Engagement")

    if low_engagement_percentage >= 20:
        st.warning(
            "Action: Conduct employee listening sessions, "
            "manager feedback discussions and engagement improvement initiatives."
        )
    else:
        st.success(
            "Action: Continue engagement activities and periodically "
            "review employee satisfaction."
        )

    # Burnout recommendations
    st.markdown("#### 2. Burnout Prevention")

    if high_burnout_percentage >= 15:
        st.warning(
            "Action: Review workload allocation, overtime frequency, "
            "resource availability and employee support mechanisms."
        )
    else:
        st.info(
            "Action: Continue monitoring workload patterns and "
            "provide preventive employee support."
        )

    # Retention recommendations
    st.markdown("#### 3. Employee Retention")

    if attrition_percentage >= 20:
        st.warning(
            "Action: Review retention factors, career growth opportunities, "
            "manager relationships and employee feedback."
        )
    else:
        st.success(
            "Action: Continue career development, recognition and "
            "employee retention initiatives."
        )

    # Work-life balance recommendations
    st.markdown("#### 4. Work-Life Balance")

    if overtime_percentage >= 30:
        st.warning(
            "Action: Review overtime distribution, staffing requirements "
            "and workload planning."
        )
    else:
        st.info(
            "Action: Maintain balanced work allocation and "
            "monitor overtime patterns."
        )

    # Department action plan
    st.markdown("### Department-wise Management Action Plan")

    action_plan = risk_matrix[
        ["Department", "HR_Risk_Category"]
    ].copy()

    action_plan["Recommended_Action"] = action_plan[
        "HR_Risk_Category"
    ].map({
        "High Priority": "Immediate workload and retention review",
        "Needs Monitoring": "Regular engagement and wellbeing monitoring",
        "Stable": "Maintain current employee support practices"
    })

    st.dataframe(
        action_plan,
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No employee records available for the selected filters.")


# Excel Report Download

import io

st.divider()
st.subheader("Download HR Analytics Report")

if not filtered_df.empty:

    # Prepare Excel file in memory
    excel_buffer = io.BytesIO()

    # Executive KPI Summary
    excel_kpis = pd.DataFrame({
        "KPI": [
            "Total Employees",
            "Employee Engagement Index",
            "High Burnout Risk (%)",
            "Work-Life Balance Index",
            "Attrition Rate (%)"
        ],
        "Value": [
            len(filtered_df),
            round(filtered_df["Engagement_Index"].mean(), 2),
            round((filtered_df["Burnout_Risk_Level"] == "High").mean() * 100, 2),
            round(filtered_df["WorkLife_Balance_Index"].mean(), 2),
            round((filtered_df["Attrition"] == 1).mean() * 100, 2)
        ]
    })

    # Department HR Action Plan
    excel_action_plan = risk_matrix[
        ["Department", "HR_Risk_Category"]
    ].copy()

    excel_action_plan["Recommended_Action"] = (
        excel_action_plan["HR_Risk_Category"].map({
            "High Priority": "Immediate workload and retention review",
            "Needs Monitoring": "Regular engagement and wellbeing monitoring",
            "Stable": "Maintain current employee support practices"
        })
    )

    # Create workbook
    with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:

        excel_kpis.to_excel(
            writer, sheet_name="Executive KPIs", index=False
        )

        department_burnout.to_excel(
            writer, sheet_name="Department Burnout", index=False
        )

        age_attrition.to_excel(
            writer, sheet_name="Age Attrition", index=False
        )

        experience_attrition.to_excel(
            writer, sheet_name="Experience Attrition", index=False
        )

        role_attrition.to_excel(
            writer, sheet_name="Job Role Attrition", index=False
        )

        overtime_analysis.to_excel(
            writer, sheet_name="Overtime Analysis", index=False
        )

        department_overtime.to_excel(
            writer, sheet_name="Department Overtime", index=False
        )

        risk_matrix.to_excel(
            writer, sheet_name="HR Risk Matrix", index=False
        )

        excel_action_plan.to_excel(
            writer, sheet_name="HR Action Plan", index=False
        )

    excel_buffer.seek(0)

    st.download_button(
        label="📥 Download HR Analytics Excel Report",
        data=excel_buffer,
        file_name="Employee_Engagement_HR_Analytics_Report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

else:
    st.info("Select at least one employee segment to generate the Excel report.")


# PDF HR Analytics Report

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer,
    Table, TableStyle, PageBreak
)
from reportlab.lib.enums import TA_CENTER
import io

st.divider()
st.subheader("Download Professional PDF Report")

if not filtered_df.empty:

    pdf_buffer = io.BytesIO()

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#17365D"),
        alignment=TA_CENTER,
        fontSize=19,
        spaceAfter=12
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#17365D"),
        fontSize=13,
        spaceBefore=12,
        spaceAfter=7
    )

    normal_style = styles["BodyText"]

    story = []

    story.append(Paragraph(
        "EMPLOYEE ENGAGEMENT &amp; BURNOUT ANALYSIS",
        title_style
    ))

    story.append(Paragraph(
        "People Analytics | HR Decision Support",
        ParagraphStyle(
            "Subtitle",
            parent=normal_style,
            alignment=TA_CENTER,
            fontSize=10
        )
    ))

    story.append(Spacer(1, 20))

    story.append(Paragraph("1. Executive Summary", heading_style))

    total_employees = len(filtered_df)
    engagement = filtered_df["Engagement_Index"].mean()
    high_burnout = (
        (filtered_df["Burnout_Risk_Level"] == "High").mean() * 100
    )
    worklife = filtered_df["WorkLife_Balance_Index"].mean()
    attrition = (filtered_df["Attrition"] == 1).mean() * 100

    kpi_data = [
        ["Workforce KPI", "Result"],
        ["Total Employees", f"{total_employees:,}"],
        ["Engagement Index", f"{engagement:.1f}%"],
        ["High Burnout Risk", f"{high_burnout:.1f}%"],
        ["Work-Life Balance", f"{worklife:.1f}%"],
        ["Attrition Rate", f"{attrition:.1f}%"]
    ]

    kpi_table = Table(kpi_data, colWidths=[3.4*inch, 2.2*inch])

    kpi_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F1F5F9"))
    ]))

    story.append(kpi_table)

    story.append(Paragraph("2. Department-wise Burnout Risk", heading_style))

    dept_pdf = department_burnout[
        ["Department", "Total_Employees",
         "High_Risk_Employees", "High_Risk_Percentage"]
    ].copy()

    dept_data_pdf = [[
        "Department", "Employees", "High Risk", "Risk %"
    ]]

    for _, row in dept_pdf.iterrows():
        dept_data_pdf.append([
            str(row["Department"]),
            str(row["Total_Employees"]),
            str(row["High_Risk_Employees"]),
            f'{row["High_Risk_Percentage"]:.1f}%'
        ])

    dept_table = Table(
        dept_data_pdf,
        colWidths=[1.7*inch, 1.2*inch, 1.2*inch, 1.1*inch]
    )

    dept_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 6)
    ]))

    story.append(dept_table)

    story.append(Paragraph("3. Employee Attrition Analysis", heading_style))

    for heading, data in [
        ("Age-wise Attrition", age_attrition),
        ("Experience-wise Attrition", experience_attrition),
        ("Job Role-wise Attrition", role_attrition)
    ]:
        story.append(Paragraph(heading, styles["Heading3"]))

        table_data = [
            [str(col) for col in data.columns]
        ]

        for _, row in data.iterrows():
            table_data.append([
                str(round(value, 2)) if isinstance(value, (int, float))
                else str(value)
                for value in row
            ])

        report_table = Table(table_data, repeatRows=1)
        report_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#D9EAF7")),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 7),
            ("PADDING", (0, 0), (-1, -1), 5)
        ]))

        story.append(report_table)
        story.append(Spacer(1, 10))

    story.append(PageBreak())

    story.append(Paragraph("4. Overtime &amp; Work-Life Balance", heading_style))

    overtime_pdf = overtime_analysis.copy()

    overtime_data_pdf = [
        [str(col) for col in overtime_pdf.columns]
    ]

    for _, row in overtime_pdf.iterrows():
        overtime_data_pdf.append([
            str(round(value, 2)) if isinstance(value, (int, float))
            else str(value)
            for value in row
        ])

    overtime_table = Table(overtime_data_pdf, repeatRows=1)
    overtime_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("PADDING", (0, 0), (-1, -1), 5)
    ]))

    story.append(overtime_table)

    story.append(Paragraph("5. Workforce Risk Matrix", heading_style))

    risk_pdf = risk_matrix.copy()

    risk_data_pdf = [
        [str(col) for col in risk_pdf.columns]
    ]

    for _, row in risk_pdf.iterrows():
        risk_data_pdf.append([
            str(round(value, 2)) if isinstance(value, (int, float))
            else str(value)
            for value in row
        ])

    risk_table = Table(risk_data_pdf, repeatRows=1)
    risk_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 6),
        ("PADDING", (0, 0), (-1, -1), 5)
    ]))

    story.append(risk_table)

    story.append(Paragraph("6. HR Recommendations &amp; Business Action Plan", heading_style))

    recommendations = [
        "<b>Employee Engagement:</b> Continue engagement activities and periodically review employee satisfaction.",
        "<b>Burnout Prevention:</b> Monitor workload patterns and provide preventive employee support.",
        "<b>Employee Retention:</b> Strengthen career development, recognition and retention initiatives.",
        "<b>Work-Life Balance:</b> Maintain balanced work allocation and monitor overtime patterns."
    ]

    for recommendation in recommendations:
        story.append(Paragraph(recommendation, normal_style))
        story.append(Spacer(1, 7))

    story.append(Paragraph("7. Management Conclusion", heading_style))

    story.append(Paragraph(
        "The analysis provides an aggregate view of employee engagement, "
        "satisfaction, workload exposure and attrition patterns. HR teams "
        "can use these findings to prioritize engagement initiatives, "
        "review workload distribution and strengthen employee retention. "
        "Department-level findings should guide further investigation "
        "rather than be treated as individual employee predictions.",
        normal_style
    ))

    story.append(Spacer(1, 15))

    story.append(Paragraph(
        "<b>Data Note:</b> Sample dataset used for a Palo Alto Networks "
        "case study; not verified internal company data. Burnout Risk is "
        "a two-factor screening proxy, not a clinical diagnosis. "
        "All insights are aggregate.",
        normal_style
    ))

    doc = SimpleDocTemplate(
        pdf_buffer,
        pagesize=A4,
        rightMargin=35,
        leftMargin=35,
        topMargin=40,
        bottomMargin=40
    )

    doc.build(story)
    pdf_buffer.seek(0)

    st.download_button(
        label="📄 Download HR Analytics PDF Report",
        data=pdf_buffer,
        file_name="Employee_Engagement_HR_Analytics_Report.pdf",
        mime="application/pdf"
    )

else:
    st.info("Select at least one employee segment to generate the PDF report.")

# HR recommendations
st.markdown('<div class="section-title">HR Management Action Centre</div>', unsafe_allow_html=True)

if filtered_df.empty:
    st.info("No employees match the selected filters.")
else:
    if burnout >= 15:
        st.warning("Review overtime, workload distribution and employee support in this segment.")
    else:
        st.success("High burnout-risk share is below 15% in this segment. Continue monitoring.")

    if engagement < 55:
        st.warning("Consider employee listening sessions and focused engagement initiatives.")
    else:
        st.success("Engagement index is at least 55%. Maintain current engagement practices and monitor trends.")

    if attrition >= 20:
        st.warning("Review retention factors and conduct aggregate-level attrition analysis.")
    else:
        st.info("Continue tracking retention trends and employee experience.")

st.caption(
    "Data note: Sample dataset used for a Palo Alto Networks case study; "
    "not verified internal company data. Burnout Risk is a two-factor "
    "screening proxy, not a clinical diagnosis. All insights are aggregate."
)
