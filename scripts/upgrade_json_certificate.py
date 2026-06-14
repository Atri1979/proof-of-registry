from pathlib import Path

path = Path("app/main.py")
text = path.read_text(encoding="utf-8")

if "from fastapi.responses import JSONResponse" not in text:
    text = text.replace(
        "from fastapi.responses import HTMLResponse, RedirectResponse, Response",
        "from fastapi.responses import HTMLResponse, RedirectResponse, Response, JSONResponse"
    )

if "/certificate/{record_id}/json" not in text:
    route = r'''

@app.get("/certificate/{record_id}/json")
def certificate_json(record_id: int):
    with Session(engine) as session:
        record = session.get(Record, record_id)
        project = session.get(Project, record.project_id) if record else None

    if record is None:
        return JSONResponse({"error": "record not found"}, status_code=404)

    data = {
        "certificate_type": "Proof Registry Certificate",
        "project": {
            "id": project.id if project else None,
            "name": project.name if project else None
        },
        "record": {
            "id": record.id,
            "artifact_name": record.artifact_name or record.name,
            "version": record.version,
            "name": record.name,
            "kind": record.kind,
            "metric_name": record.metric_name,
            "metric_value": record.metric_value,
            "sha256": record.sha256,
            "filename": record.filename,
            "description": record.description,
            "created_at": record.created_at
        },
        "proof": {
            "algorithm": "SHA-256",
            "statement": "The registered file is identified by this SHA-256 digest.",
            "digest": record.sha256
        }
    }

    return JSONResponse(data)
'''
    text = text + route

if 'JSON certificate' not in text:
    text = text.replace(
        '<p><a href="/verify/{record.id}">Verify this proof with a file upload</a></p>',
        '<p><a href="/verify/{record.id}">Verify this proof with a file upload</a></p><p><a href="/certificate/{record.id}/json">Download JSON certificate</a></p>'
    )

path.write_text(text, encoding="utf-8")
print("OK JSON certificate upgrade installed")
