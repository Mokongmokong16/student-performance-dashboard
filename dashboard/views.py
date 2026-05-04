from django.shortcuts import render, redirect
from .firebase import db
import json

# -------------------------------
# Clear all students
# -------------------------------
def clear_students(request):
    docs = db.collection("students").stream()
    for doc in docs:
        db.collection("students").document(doc.id).delete()
    return redirect("/dashboard/")  # redirect to dashboard to see empty chart

# -------------------------------
# Add static students (optional)
# -------------------------------
def add_students(request):
    students = [
        {"name": "Ana", "subject": "Math", "score": 85, "exam_date": "2026-02-20"},
        {"name": "Ben", "subject": "Science", "score": 90, "exam_date": "2026-02-21"},
        {"name": "Cara", "subject": "English", "score": 78, "exam_date": "2026-02-22"},
    ]

    for student in students:
        db.collection("students").add(student)

    return redirect("/dashboard/")

# -------------------------------
# Add student dynamically from form
# -------------------------------
def add_student_dynamic(request):
    if request.method == "POST":
        name = request.POST.get("name")
        score = int(request.POST.get("score"))
        subject = request.POST.get("subject")
        exam_date = request.POST.get("exam_date")

        db.collection("students").add({
            "name": name,
            "score": score,
            "subject": subject,
            "exam_date": exam_date
        })

        return redirect("/dashboard/")

    docs = db.collection("students").stream()
    student_names = sorted({doc.to_dict().get("name") for doc in docs if doc.to_dict().get("name")})

    context = {"students": student_names}
    return render(request, "add_student.html", context)

# -------------------------------
# Fetch data for dashboard chart + ranking table + top student + subject filter
# -------------------------------
def student_data(request):
    # Get selected subject from GET parameters
    selected_subject = request.GET.get("subject", "All")

    # Fetch all students from Firestore
    docs = db.collection("students").stream()
    students = []
    for doc in docs:
        data = doc.to_dict()
        students.append({
            "name": data.get("name"),
            "score": data.get("score"),
            "subject": data.get("subject"),
            "exam_date": data.get("exam_date")
        })

    # -------------------------------
    # Filter students by selected subject
    # -------------------------------
    if selected_subject != "All":
        students = [s for s in students if s["subject"] == selected_subject]

    # Sort students by score (descending)
    students_sorted = sorted(students, key=lambda x: x["score"], reverse=True)

    # Top student info
    if students_sorted:
        top_student_data = students_sorted[0]
        top_student = top_student_data["name"]
        top_score = top_student_data["score"]
        top_subject = top_student_data["subject"]
    else:
        top_student = "No data"
        top_score = 0
        top_subject = "-"

    # Prepare data for Chart.js
    names = [s["name"] for s in students_sorted]
    scores = [s["score"] for s in students_sorted]
    subjects = [s["subject"] for s in students_sorted]
    exam_dates = [s["exam_date"] for s in students_sorted]

    # Get all unique subjects for the filter dropdown
    docs_all = db.collection("students").stream()
    subjects_list = sorted({doc.to_dict().get("subject") for doc in docs_all if doc.to_dict().get("subject")})

    context = {
        "students": students_sorted,       # For ranking table
        "names": json.dumps(names),
        "scores": json.dumps(scores),
        "subjects": json.dumps(subjects),
        "exam_dates": json.dumps(exam_dates),
        "top_student": top_student,        # Top student feature
        "top_score": top_score,
        "top_subject": top_subject,
        "selected_subject": selected_subject,
        "subjects_list": subjects_list,    # Dropdown options
    }

    return render(request, "dashboard.html", context)