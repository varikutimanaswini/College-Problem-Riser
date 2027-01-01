import streamlit as st
import pandas as pd
import plotly.express as px
import uuid
import tempfile
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet

st.set_page_config(page_title="College Problem Riser", page_icon="🎓", layout="wide")

COMPLAINT_CONFIG = {
    "Transportation": {"keywords": ["bus", "driver", "transport", "route", "vehicle", "late arrival"], "department": "Transport Department", "solution": "Review bus schedules and inspect vehicles."},
    "Infrastructure": {"keywords": ["classroom", "fan", "light", "bench", "building", "projector", "laboratory", "electricity"], "department": "Maintenance Department", "solution": "Inspect facilities and arrange necessary repairs."},
    "Academics": {"keywords": ["teacher", "faculty", "exam", "marks", "syllabus", "class", "timetable", "attendance"], "department": "Academic Department", "solution": "Review the academic concern with the concerned faculty."},
    "Canteen": {"keywords": ["food", "canteen", "water", "price", "hygiene", "quality", "menu"], "department": "Canteen Management", "solution": "Inspect food quality and hygiene."},
    "Library": {"keywords": ["library", "book", "reading", "librarian", "internet"], "department": "Library Department", "solution": "Review library facilities."},
    "Cleanliness": {"keywords": ["garbage", "dust", "washroom", "cleaning", "waste", "sanitation"], "department": "Housekeeping Department", "solution": "Arrange cleaning and sanitation inspection."},
    "Safety": {"keywords": ["security", "unsafe", "harassment", "emergency", "theft", "safety", "fire", "accident"], "department": "Security Department", "solution": "Forward the issue for immediate safety review."}
}
PRIORITY_RULES = {
    "High": ["emergency", "danger", "accident", "harassment", "fire", "theft", "unsafe", "electrical shock"],
    "Medium": ["not working", "broken", "damaged", "delay", "problem", "shortage", "leaking", "poor quality"],
    "Low": ["suggestion", "request", "improvement", "additional", "upgrade"]
}
VALID_STATUSES = ["Pending", "Under Review", "In Progress", "Resolved", "Rejected"]

if "complaints" not in st.session_state:
    st.session_state.complaints = []


def analyze_complaint(problem):
    text = " ".join(problem.lower().split())
    scores = {cat: sum(1 for word in cfg["keywords"] if word in text) for cat, cfg in COMPLAINT_CONFIG.items()}
    category = max(scores, key=scores.get)
    if scores[category] == 0:
        category, department, solution, confidence = "Other", "Administration Department", "Administration should review the complaint.", 0
    else:
        department = COMPLAINT_CONFIG[category]["department"]
        solution = COMPLAINT_CONFIG[category]["solution"]
        confidence = round(scores[category] / max(sum(scores.values()), 1) * 100, 2)
    priority = "Low"
    for level in ["High", "Medium", "Low"]:
        if any(word in text for word in PRIORITY_RULES[level]):
            priority = level
            break
    return {"category": category, "priority": priority, "department": department, "solution": solution, "rule_match_percentage": confidence}


def make_pdf(records):
    if not records:
        return None
    path = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf").name
    doc = SimpleDocTemplate(path, pagesize=landscape(A4))
    styles = getSampleStyleSheet()
    data = [["Complaint ID", "Category", "Priority", "Department", "Status", "Submitted"]]
    for r in records:
        data.append([r["complaint_id"], r["category"], r["priority"], r["department"], r["status"], r["submitted_at"]])
    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([("BACKGROUND", (0,0),(-1,0),colors.darkblue), ("TEXTCOLOR",(0,0),(-1,0),colors.white), ("GRID",(0,0),(-1,-1),0.5,colors.grey), ("PADDING",(0,0),(-1,-1),7)]))
    story = [Paragraph("COLLEGE PROBLEM RISER", styles["Title"]), Paragraph("Complaint Management Report", styles["Heading2"]), Paragraph("Generated: " + datetime.now().strftime("%d-%m-%Y %H:%M"), styles["Normal"]), Spacer(1, 18), Paragraph(f"Total complaints: {len(records)}", styles["Heading3"]), table]
    doc.build(story)
    return path

st.title("🎓 College Problem Riser")
st.caption("A smart college complaint management system — report, track and manage campus issues.")
records = st.session_state.complaints

tabs = st.tabs(["🏠 Dashboard", "📝 Submit Complaint", "🔎 Track Complaint", "🛠️ Admin Panel", "📄 Reports"])

with tabs[0]:
    st.subheader("Complaint Overview")
    df = pd.DataFrame(records)
    total = len(records)
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Total Complaints", total)
    c2.metric("Pending", sum(r["status"] == "Pending" for r in records))
    c3.metric("In Progress", sum(r["status"] == "In Progress" for r in records))
    c4.metric("Resolved", sum(r["status"] == "Resolved" for r in records))
    if not df.empty:
        left,right = st.columns(2)
        with left:
            st.plotly_chart(px.bar(df, x="category", title="Category-wise Complaints", color="category"), use_container_width=True)
        with right:
            counts = df["priority"].value_counts().reindex(["High","Medium","Low"], fill_value=0).rename_axis("Priority").reset_index(name="Complaints")
            st.plotly_chart(px.pie(counts, names="Priority", values="Complaints", title="Priority Distribution", hole=.4), use_container_width=True)
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("No complaints submitted yet. Use the Submit Complaint tab to add one.")

with tabs[1]:
    st.subheader("Submit a College Complaint")
    with st.form("complaint_form", clear_on_submit=True):
        problem = st.text_area("Describe your problem", placeholder="Example: The fan in our classroom is not working.", height=130)
        submitted = st.form_submit_button("Submit Complaint", type="primary")
    if submitted:
        if not problem.strip():
            st.error("Please enter your complaint.")
        elif any(r["complaint"].casefold() == problem.strip().casefold() for r in records):
            existing = next(r for r in records if r["complaint"].casefold() == problem.strip().casefold())
            st.warning(f"This complaint is already registered. ID: {existing['complaint_id']}")
        else:
            a = analyze_complaint(problem)
            now = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
            cid = "CPR-" + uuid.uuid4().hex[:8].upper()
            records.append({"complaint_id":cid,"complaint":problem.strip(),"category":a["category"],"priority":a["priority"],"department":a["department"],"suggested_solution":a["solution"],"rule_match_percentage":a["rule_match_percentage"],"status":"Pending","submitted_at":now,"updated_at":now})
            st.success("Complaint registered successfully!")
            st.info(f"Your Complaint ID: **{cid}**")
            st.write(f"**Category:** {a['category']}  |  **Priority:** {a['priority']}  |  **Department:** {a['department']}")
            st.write(f"**Suggested action:** {a['solution']}")
            st.warning("Save your Complaint ID to track its status later.")

with tabs[2]:
    st.subheader("Track Your Complaint")
    cid = st.text_input("Enter Complaint ID", placeholder="CPR-XXXXXXXX").strip().upper()
    if st.button("Track Complaint"):
        match = next((r for r in records if r["complaint_id"] == cid), None)
        if match:
            st.success("Complaint found")
            st.json({k: match[k] for k in ["complaint_id","complaint","category","priority","department","status","submitted_at","updated_at","suggested_solution"]})
        else:
            st.error("Complaint ID not found. Please check the ID.")

with tabs[3]:
    st.subheader("Administrator — Update Complaint Status")
    if not records:
        st.info("There are no complaints to manage yet.")
    else:
        choices = {f"{r['complaint_id']} — {r['category']} — {r['status']}": r["complaint_id"] for r in records}
        selected_label = st.selectbox("Select complaint", list(choices))
        new_status = st.selectbox("New status", VALID_STATUSES)
        if st.button("Update Status", type="primary"):
            selected_id = choices[selected_label]
            target = next(r for r in records if r["complaint_id"] == selected_id)
            target["status"] = new_status
            target["updated_at"] = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
            st.success(f"{selected_id} updated to {new_status}.")

with tabs[4]:
    st.subheader("Download Complaint Report")
    if records:
        pdf_path = make_pdf(records)
        with open(pdf_path, "rb") as f:
            st.download_button("⬇️ Download PDF Report", f, file_name="College_Problem_Riser_Report.pdf", mime="application/pdf")
        st.download_button("⬇️ Download CSV", pd.DataFrame(records).to_csv(index=False).encode("utf-8"), file_name="college_complaints.csv", mime="text/csv")
    else:
        st.info("Submit at least one complaint to generate reports.")

st.divider()
st.caption("Prototype note: complaints are stored in Streamlit session memory. For a production deployment with shared users and persistent records, connect a database such as Firebase, Supabase or PostgreSQL. Add authentication before exposing the Admin Panel publicly.")
