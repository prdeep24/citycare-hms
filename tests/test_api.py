import datetime as dt


def test_login_and_me(client, login):
    h = login("admin", "admin123")
    assert client.get("/api/auth/me", headers=h).json()["role"] == "admin"


def test_bad_login_and_no_token(client):
    assert client.post("/api/auth/login", json={"username": "admin", "password": "nope"}).status_code == 401
    assert client.get("/api/patients").status_code == 401


def test_forgot_and_reset_flow(client):
    d = client.post("/api/auth/forgot", json={"username": "ravi"}).json()
    code = d["demo_code"]
    bad = client.post("/api/auth/reset", json={"username": "ravi", "code": "000000", "new_password": "newpass99"})
    assert bad.status_code == 400
    ok = client.post("/api/auth/reset", json={"username": "ravi", "code": code, "new_password": "newpass99"})
    assert ok.status_code == 200
    assert client.post("/api/auth/login", json={"username": "ravi", "password": "newpass99"}).status_code == 200
    again = client.post("/api/auth/reset", json={"username": "ravi", "code": code, "new_password": "another99"})
    assert again.status_code == 400


def test_roles_are_enforced(client, login):
    rec = login("sara", "reception123")
    assert client.delete("/api/patients/1", headers=rec).status_code == 403
    assert client.get("/api/users", headers=rec).status_code == 403
    nurse = login("nina", "nurse123")
    assert client.post("/api/invoices", headers=nurse, json={"patient_id": 1, "items": [{"desc": "x", "amount": 5}]}).status_code == 403


def test_patient_crud_and_vitals(client, login):
    rec, nurse = login("sara", "reception123"), login("nina", "nurse123")
    r = client.post("/api/patients", headers=rec, json={"name": "Test Patient", "age": 30})
    assert r.status_code == 201
    pid = r.json()["id"]
    v = client.post(f"/api/patients/{pid}/vitals", headers=nurse, json={"temp": 37.5, "pulse": 80, "bp": "120/80", "spo2": 98})
    assert v.status_code == 201
    found = client.get("/api/patients?q=Test Patient", headers=rec).json()
    assert found[0]["vitals"].startswith("37.5 C")


def test_appointment_conflict(client, login):
    rec = login("sara", "reception123")
    doc = client.get("/api/doctors", headers=rec).json()[0]["id"]
    day = (dt.date.today() + dt.timedelta(days=3)).isoformat()
    body = {"patient_id": 1, "doctor_id": doc, "date": day, "time": "15:30"}
    assert client.post("/api/appointments", headers=rec, json=body).status_code == 201
    assert client.post("/api/appointments", headers=rec, json=body).status_code == 409


def test_ward_capacity(client, login):
    admin = login("admin", "admin123")
    w = client.post("/api/wards", headers=admin, json={"name": "Tiny", "capacity": 1}).json()
    assert client.post(f"/api/wards/{w['id']}/admit", headers=admin, json={"patient_id": 2}).status_code == 200
    assert client.post(f"/api/wards/{w['id']}/admit", headers=admin, json={"patient_id": 3}).status_code == 409
    assert client.post("/api/wards/discharge/2", headers=admin).status_code == 200


def test_prescription_dispense_reduces_stock(client, login):
    doc, ph = login("drchen", "doctor123"), login("omar", "pharma123")
    stock = {m["name"]: m for m in client.get("/api/medicines", headers=ph).json()}
    para = stock["Paracetamol 500mg"]
    rx = client.post("/api/prescriptions", headers=doc, json={"patient_id": 1, "items": [{"drug": "Paracetamol 500mg", "dose": "1 tab", "qty": 10}]}).json()
    assert client.post(f"/api/prescriptions/{rx['id']}/dispense", headers=ph).status_code == 200
    now = {m["name"]: m for m in client.get("/api/medicines", headers=ph).json()}
    assert now["Paracetamol 500mg"]["qty"] == para["qty"] - 10
    big = client.post("/api/prescriptions", headers=doc, json={"patient_id": 1, "items": [{"drug": "Insulin vial", "dose": "x", "qty": 99}]}).json()
    assert client.post(f"/api/prescriptions/{big['id']}/dispense", headers=ph).status_code == 400


def test_invoice_pay_and_csv(client, login):
    rec = login("sara", "reception123")
    inv = client.post("/api/invoices", headers=rec, json={"patient_id": 1, "items": [{"desc": "Visit", "amount": 100}, {"desc": "Test", "amount": 50.5}]}).json()
    assert inv["amount"] == 150.5
    assert client.post(f"/api/invoices/{inv['id']}/pay", headers=rec, json={"method": "upi"}).json()["status"] == "paid"
    assert "INV-" in client.get("/api/invoices/export.csv", headers=rec).text


def test_lab_and_dashboard(client, login):
    lab = login("ravi", "newpass99")
    t = client.get("/api/lab", headers=lab).json()[0]
    r = client.patch(f"/api/lab/{t['id']}", headers=lab, json={"result": "Normal"})
    assert r.json()["status"] == "completed"
    for u, p in [("admin", "admin123"), ("drchen", "doctor123"), ("nina", "nurse123")]:
        d = client.get("/api/dashboard", headers=login(u, p)).json()
        assert d["stats"]
