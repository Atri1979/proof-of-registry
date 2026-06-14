from pathlib import Path

path = Path("app/main.py")
text = path.read_text(encoding="utf-8")

if "FileResponse" not in text:
    text = text.replace(
        "from fastapi.responses import HTMLResponse, RedirectResponse, Response, JSONResponse",
        "from fastapi.responses import HTMLResponse, RedirectResponse, Response, JSONResponse, FileResponse"
    )

if "/download/{record_id}" not in text:
    route = r'''

@app.get("/download/{record_id}")
def download_artifact(record_id: int):
    with Session(engine) as session:
        record = session.get(Record, record_id)

    if record is None:
        return Response("Record not found", status_code=404)

    path = os.path.join(UPLOAD_DIR, record.filename)

    if not os.path.exists(path):
        return Response("Stored file not found", status_code=404)

    return FileResponse(path, filename=record.filename)
'''
    text = text + route

if "download</a>" not in text:
    text = text.replace(
        '<a href="/verify/{r.id}">verify</a>',
        '<a href="/verify/{r.id}">verify</a> | <a href="/download/{r.id}">download</a>'
    )

path.write_text(text, encoding="utf-8")
print("OK download artifact upgrade installed")
