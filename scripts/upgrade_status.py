from pathlib import Path

path = Path("app/main.py")
text = path.read_text(encoding="utf-8")

if 'status: str = "DRAFT"' not in text:
    text = text.replace(
        'metric_value: str = ""\n    created_at: str',
        'metric_value: str = ""\n    status: str = "DRAFT"\n    created_at: str'
    )

if '"ALTER TABLE record ADD COLUMN status TEXT DEFAULT' not in text:
    text = text.replace(
        '"ALTER TABLE record ADD COLUMN metric_value TEXT DEFAULT \'\'"',
        '"ALTER TABLE record ADD COLUMN metric_value TEXT DEFAULT \'\'",\n            "ALTER TABLE record ADD COLUMN status TEXT DEFAULT \'DRAFT\'"'
    )

if "Status</th>" not in text:
    text = text.replace(
        "<th>Metric</th>",
        "<th>Metric</th><th>Status</th>"
    )
    text = text.replace(
        "<td>{metric}</td>",
        "<td>{metric}</td><td><span class='badge'>{esc(getattr(r, 'status', 'DRAFT'))}</span></td>"
    )

if "name=\"status\"" not in text:
    text = text.replace(
        '<label>Description</label>',
        '<label>Status</label>\n<select name="status">\n<option>DRAFT</option>\n<option>APPROVED</option>\n<option>REJECTED</option>\n<option>ARCHIVED</option>\n</select>\n\n<label>Description</label>'
    )

if 'status: str = Form("DRAFT")' not in text:
    text = text.replace(
        'metric_value: str = Form(""),\n    description: str = Form(""),',
        'metric_value: str = Form(""),\n    status: str = Form("DRAFT"),\n    description: str = Form(""),'
    )

if "status=status," not in text:
    text = text.replace(
        "metric_value=metric_value,\n            created_at=",
        "metric_value=metric_value,\n            status=status,\n            created_at="
    )

if "/status/{record_id}" not in text:
    route = r'''

@app.post("/status/{record_id}")
def update_status(record_id: int, status: str = Form(...)):
    allowed = {"DRAFT", "APPROVED", "REJECTED", "ARCHIVED"}
    if status not in allowed:
        status = "DRAFT"

    with Session(engine) as session:
        record = session.get(Record, record_id)
        if record is None:
            return RedirectResponse("/", status_code=303)

        record.status = status
        project_id = record.project_id
        session.add(record)
        session.commit()

    return RedirectResponse(f"/project/{project_id}", status_code=303)
'''
    text = text + route

if "Change status" not in text:
    text = text.replace(
        '<td><a href="/verify/{r.id}">verify</a></td>',
        '<td><a href="/verify/{r.id}">verify</a><form action="/status/{r.id}" method="post"><select name="status"><option>DRAFT</option><option>APPROVED</option><option>REJECTED</option><option>ARCHIVED</option></select><button type="submit">Change status</button></form></td>'
    )

path.write_text(text, encoding="utf-8")
print("OK status upgrade installed")
