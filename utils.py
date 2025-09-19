import random
import pandas as pd
from fpdf import FPDF

def calculate_bmi(weight, height_cm):
    height_m = height_cm / 100
    bmi = weight / (height_m ** 2)
    return round(bmi, 2)

def get_bmi_status(bmi):
    if bmi < 18.5:
        return "Underweight"
    elif 18.5 <= bmi < 24.9:
        return "Normal"
    elif 25 <= bmi < 29.9:
        return "Overweight"
    else:
        return "Obese"

def export_plans_to_pdf(plans, username, filename="fittrack_report.pdf"):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 14)
    pdf.cell(200, 10, f"FitTrack Pro - Weekly Report for {username}", ln=True, align="C")
    pdf.set_font("Arial", size=11)
    pdf.ln(10)

    # Table Headers
    headers = [
        "Date", "Type", "Category", "Description",
        "Calories", "Duration", "Status"
    ]
    col_widths = [25, 20, 25, 45, 20, 20, 30]

    for i, header in enumerate(headers):
        pdf.cell(col_widths[i], 10, header, 1)
    pdf.ln()

    # Table Rows
    for row in plans:
        _, _, date, type_, category, description, calories, duration, status = row
        values = [date, type_, category, description[:25], str(calories), str(duration), status]
        for i, val in enumerate(values):
            # Safely encode string for Latin-1
            safe_val = str(val).encode('latin-1', 'replace').decode('latin-1')
            pdf.cell(col_widths[i], 10, safe_val, 1)
        pdf.ln()

    pdf.output(filename)
    return filename

def load_health_tips(file_path="health_tips.txt"):
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            tips = f.readlines()
        return random.choice(tips).strip()
    except FileNotFoundError:
        return "Stay hydrated and take breaks!"
