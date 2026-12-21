"""Creates the first admin, and sample data when DEMO_MODE is on."""
import datetime as dt
import os

from sqlalchemy import select

from .core import DEMO, hash_password
from .models import Appointment, Invoice, LabTest, Medicine, Patient, Prescription, Task, User, Ward

# username, password, name, role, specialty
DEMO_USERS = [
    ("admin", "admin123", "Admin User", "admin", None),
    ("drchen", "doctor123", "Dr. Elena Chen", "doctor", "Cardiology"),
    ("drsilva", "doctor123", "Dr. Marcus Silva", "doctor", "Orthopedics"),
    ("sara", "reception123", "Sara Malik", "receptionist", None),
    ("nina", "nurse123", "Nina Roy", "nurse", None),
    ("omar", "pharma123", "Omar Khan", "pharmacist", None),
    ("ravi", "lab12345", "Ravi Mehta", "lab", None),
]


def seed(db):
    if db.scalar(select(User).limit(1)):
        return
    if not DEMO:
        pw = os.getenv("ADMIN_PASSWORD", "change-me-now")
        db.add(User(username="admin", name="Administrator", role="admin", password_hash=hash_password(pw)))
        db.commit()
        return
    users = {}
    for u, p, n, r, s in DEMO_USERS:
        users[u] = User(username=u, name=n, role=r, specialty=s, email=f"{u}@carewell.demo", password_hash=hash_password(p))
        db.add(users[u])
    wards = [Ward(name="General ward", capacity=18), Ward(name="ICU", capacity=10), Ward(name="Private rooms", capacity=10), Ward(name="Pediatrics", capacity=11)]
    db.add_all(wards)
    db.flush()
    chen, silva = users["drchen"], users["drsilva"]
    pts = [Patient(name="James Donnelly", age=54, gender="Male", phone="98123 40021", status="urgent", dept="Cardiology", doctor_id=chen.id, vitals="37.2 C, 92 bpm"),
           Patient(name="Maria Rodriguez", age=38, gender="Female", phone="99150 77812", status="waiting", dept="Orthopedics", doctor_id=silva.id),
           Patient(name="Robert Kwon", age=9, gender="Male", phone="98960 11234", status="ready", dept="Pediatrics", doctor_id=chen.id),
           Patient(name="Linda Park", age=61, gender="Female", phone="98111 22334", status="waiting", dept="Neurology", doctor_id=chen.id)]
    db.add_all(pts)
    db.flush()
    pts[0].ward_id = wards[1].id
    today = dt.date.today()
    for p, d, t, s in [(pts[0], chen, "09:00", "confirmed"), (pts[1], silva, "09:30", "checked in"), (pts[3], chen, "11:00", "pending")]:
        db.add(Appointment(patient_id=p.id, doctor_id=d.id, date=today, time=t, dept=d.specialty, status=s))
    for n, q, u, pr in [("Paracetamol 500mg", 120, "tabs", 0.5), ("Amoxicillin 250mg", 8, "caps", 1.2), ("Insulin vial", 3, "vials", 14), ("Saline 500ml", 45, "bags", 2.5)]:
        db.add(Medicine(name=n, qty=q, unit=u, price=pr, expiry=today + dt.timedelta(days=400)))
    db.add(Invoice(patient_id=pts[0].id, items=[{"desc": "Consultation", "amount": 500}, {"desc": "ECG", "amount": 1950}], status="paid", method="card"))
    db.add(Invoice(patient_id=pts[1].id, items=[{"desc": "X-Ray", "amount": 1800}]))
    db.add(LabTest(patient_id=pts[0].id, test="Blood CBC"))
    db.add(LabTest(patient_id=pts[1].id, test="X-Ray Chest", status="completed", result="No fracture seen."))
    db.add(Prescription(patient_id=pts[0].id, doctor_id=chen.id, items=[{"drug": "Paracetamol 500mg", "dose": "1 tab, 3 times a day", "qty": 15}]))
    db.add(Task(text="Check vitals of James Donnelly", user_id=users["nina"].id))
    db.commit()
