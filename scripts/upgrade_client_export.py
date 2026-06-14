from pathlib import Path

path = Path("app/main.py")
text = path.read_text(encoding="utf-8")

if "/client/export/{client_name}" not in text:
    route = r'''

@app.get("/client/export/{client_name}")
def export_client(client_name: str):
    with Session(engine) as session:
        projects = session.exec(select(Project)).all()
        records = session.exec(select(Record)).all()

    selected_projects = [
        p for p in projects
        if (getattr(p, "client_name", "") or "Unassigned") == client_name
    ]

    project_ids = set([p.id for p in selected_projects])

    rows = [
        r for r in records
        if r.project_id in project_ids
    ]

    safe_client = client_name.replace(" ", "_").replace("/", "_").replace("\\", "_")
    filename = f"client_{safe_client}_audit_report.csv"

    return csv_response(filename, rows)
'''
    text = text + route

if "export client CSV" not in text:
    text = text.replace(
        '<h2>Client: {esc(client_name)}</h2>',
        '<h2>Client: {esc(client_name)}</h2>\n<p><a href="/client/export/{esc(client_name)}">export client CSV</a></p>'
    )

path.write_text(text, encoding="utf-8")
print("OK client export upgrade installed")
