import streamlit as st
from db import (
    init_db, create_user, authenticate_user,
    add_plan, get_user_plans, update_plan_status,
    delete_plan, get_weekly_summary,
    create_user_profile, get_user_profile
)
from utils import (
    calculate_bmi, get_bmi_status,
    load_health_tips, export_plans_to_pdf
)
import datetime
import pandas as pd
import plotly.express as px

init_db()

# Theme
def set_theme():
    theme = st.session_state.get("theme", "light")
    if theme == "dark":
        st.markdown("""
            <style>
            body { background-color: #1e1e1e; color: white; }
            .stButton>button { background-color: #444; color: white; }
            </style>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
            <style>
            body { background-color: #f4f4f4; color: black; }
            .stButton>button { background-color: #fff; color: black; }
            </style>
        """, unsafe_allow_html=True)

if "theme" not in st.session_state:
    st.session_state["theme"] = "light"

with st.sidebar:
    if st.button("\U0001F31E Light" if st.session_state["theme"] == "dark" else "\U0001F319 Dark"):
        st.session_state["theme"] = "dark" if st.session_state["theme"] == "light" else "light"
set_theme()

st.title("\U0001F3CB FitTrack Pro")
menu = ["Login", "Sign Up"]
choice = st.sidebar.selectbox("\U0001F464 Menu", menu)

if choice == "Sign Up":
    st.subheader("Create New Account")
    new_user = st.text_input("Username")
    new_pass = st.text_input("Password", type="password")
    if st.button("Sign Up"):
        if create_user(new_user, new_pass):
            st.success("Account created! Login to continue.")
        else:
            st.error("Username already exists.")

elif choice == "Login":
    st.subheader("Login to your account")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        user_id = authenticate_user(username, password)
        if user_id:
            st.session_state["user_id"] = user_id
            st.session_state["username"] = username
            st.success(f"Welcome {username} \U0001F389")
        else:
            st.error("Invalid login.")

if "user_id" in st.session_state:
    user_id = st.session_state["user_id"]
    st.sidebar.title("\U0001F4C6 Planner")
    nav = st.sidebar.radio("Navigation", [
        "Dashboard", "Add Plan", "BMI Calculator", "Profile",
        "Goal Analysis & Achievements", "Export Report", "Logout"
    ])

    if nav == "Dashboard":
        st.header("\U0001F4CA Weekly Progress")
        plans = get_user_plans(user_id)
        df = pd.DataFrame(plans, columns=[
            "ID", "User ID", "Date", "Type", "Category",
            "Description", "Calories", "Duration", "Status"
        ])
        if not df.empty:
            df["Date"] = pd.to_datetime(df["Date"])
            completed = df[df["Status"] == "Completed"]
            pie = completed["Status"].value_counts().reset_index()
            pie.columns = ["Status", "Count"]
            st.plotly_chart(px.pie(pie, names="Status", values="Count", title="Completion Ratio"))

            weekly = completed.groupby("Date").agg({
                "Calories": "sum", "Duration": "sum"
            }).reset_index()
            fig = px.bar(weekly, x="Date", y=["Calories", "Duration"], barmode='group',
                         title="Calories & Duration Over Time")
            st.plotly_chart(fig, use_container_width=True)

            st.subheader("\U0001F4C5 All Plans")
            for _, row in df.iterrows():
                with st.expander(f"{row['Date'].date()} | {row['Type']} - {row['Category']}"):
                    st.text(f"{row['Description']} | ⏱ {row['Duration']} min | \U0001F525 {row['Calories']} cal | Status: {row['Status']}")
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button("✅ Mark Completed", key=f"done{row['ID']}"):
                            update_plan_status(row["ID"], "Completed")
                            st.rerun()
                    with col2:
                        if st.button("\U0001F5D1 Delete", key=f"del{row['ID']}"):
                            delete_plan(row["ID"])
                            st.rerun()
        else:
            st.info("No entries yet. Add a plan first.")
        st.info(f"\U0001F4A1 Tip of the Day: {load_health_tips()}")

    elif nav == "Add Plan":
        st.header("➕ Add New Plan")
        with st.form("add_plan"):
            date = st.date_input("Date", value=datetime.date.today())
            type_ = st.selectbox("Type", ["Workout", "Diet"])
            category = st.selectbox("Category", ["Cardio", "Strength", "Yoga", "Protein", "Fiber", "Other"])
            desc = st.text_area("Description")
            calories = st.number_input("Calories burned/consumed", min_value=0)
            duration = st.number_input("Duration (in minutes)", min_value=0)
            submitted = st.form_submit_button("Add Entry")
            if submitted:
                add_plan(user_id, date.strftime("%Y-%m-%d"), type_, category, desc, calories, duration)
                st.success("✅ Entry added!")

    elif nav == "BMI Calculator":
        st.header("\U0001F4A0 BMI Calculator")
        weight = st.number_input("Enter your weight (kg)", min_value=1.0)
        height = st.number_input("Enter your height (cm)", min_value=50.0)
        if st.button("Calculate BMI"):
            bmi = calculate_bmi(weight, height)
            status = get_bmi_status(bmi)
            st.success(f"Your BMI is: {bmi} ({status})")

    elif nav == "Profile":
        st.header("\U0001F464 Your Profile")
        profile = get_user_profile(user_id)
        with st.form("profile_form"):
            name = st.text_input("Name", value=profile[1] if profile else "")
            age = st.number_input("Age", min_value=1, value=int(profile[2]) if profile else 20)
            height = st.number_input("Height (cm)", min_value=50.0, value=float(profile[3]) if profile else 170.0)
            weight = st.number_input("Weight (kg)", min_value=20.0, value=float(profile[4]) if profile else 60.0)
            goal = st.text_input("Your fitness goal", value=profile[5] if profile else "")
            goal_cal = st.number_input("Daily Calorie Goal (kcal)", min_value=100.0, value=float(profile[6]) if profile else 500.0)
            submit_profile = st.form_submit_button("Save Profile")
            if submit_profile:
                create_user_profile(user_id, name, age, height, weight, goal, goal_cal)
                st.success("✅ Profile saved successfully!")

    elif nav == "Goal Analysis & Achievements":
        st.header("\U0001F3AF Goal Analysis & Achievements")
        profile = get_user_profile(user_id)
        plans = get_user_plans(user_id)
        df = pd.DataFrame(plans, columns=[
            "ID", "User ID", "Date", "Type", "Category",
            "Description", "Calories", "Duration", "Status"
        ])

        if not profile:
            st.warning("⚠ Please complete your profile first.")
        elif df.empty:
            st.info("ℹ No data available. Add some plans.")
        else:
            goal = profile[6] if len(profile) > 6 else 500
            df["Date"] = pd.to_datetime(df["Date"])
            this_week = df[df["Date"] >= pd.Timestamp.now() - pd.Timedelta(days=7)]
            completed = this_week[this_week["Status"] == "Completed"]

            total_cal = completed["Calories"].sum()
            total_dur = completed["Duration"].sum()
            progress = min(int((total_cal / (goal * 7)) * 100), 100)

            st.subheader("\U0001F4C8 Weekly Goal Progress")
            st.markdown(f"**Weekly Target:** {goal * 7} cal")
            st.markdown(f"**Completed:** {total_cal} cal | ⏱ {total_dur} min")
            st.progress(progress / 100)

            st.subheader("\U0001F3C5 Achievements Unlocked")
            if total_cal > 3500:
                st.success("\U0001F525 Burned over 3500 calories this week!")
            if len(completed) >= 7:
                st.success("\U0001F4C5 7-Day Activity Streak!")
            if (df["Type"] == "Workout").sum() >= 5:
                st.success("\U0001F3CB️ Completed 5+ workouts!")

            st.caption("\U0001F396 More achievements coming soon!")

    elif nav == "Export Report":
        st.header("\U0001F4E4 Download Weekly PDF Report")
        plans = get_user_plans(user_id)
        if plans:
            filename = export_plans_to_pdf(plans, st.session_state.get("username", "User"))
            with open(filename, "rb") as f:
                st.download_button("\U0001F4E5 Download PDF", f, file_name="fittrack_report.pdf", mime="application/pdf")
        else:
            st.info("No data to export.")

    elif nav == "Logout":
        st.session_state.clear()
        st.success("Logged out!")
