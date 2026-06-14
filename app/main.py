from fastapi import FastAPI, UploadFile, File, Form, Query
from fastapi.responses import HTMLResponse, RedirectResponse, Response, JSONResponse, FileResponse
from sqlmodel import SQLModel, Field, Session, create_engine, select
from sqlalchemy import text
from datetime import datetime
import hashlib
import os
import shutil
import html
import csv
import io

DB_PATH = "data/registry.db"
UPLOAD_DIR = "data/uploads"

os.makedirs("data", exist_ok=True)
os.makedirs(UPLOAD_DIR, exist_ok=True)

engine = create_engine("sqlite:///data/registry.db", echo=False)
app = FastAPI(title="Proof Registry")


class Project(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    description: str
    client_name: str = ""
    created_at: str


class Record(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    project_id: int
    artifact_name: str = ""
    version: int = 1
    name: str
    kind: str
    sha256: str
    filename: str
    file_size_bytes: int = 0
    description: str
    metric_name: str = ""
    metric_value: str = ""
    status: str = "DRAFT"
    tags: str = ""
    created_at: str


@app.on_event("startup")
def startup():
    SQLModel.metadata.create_all(engine)
    migrate_database()


def migrate_database():
    with engine.begin() as conn:
        for sql in [
            "ALTER TABLE project ADD COLUMN client_name TEXT DEFAULT '',"
            "ALTER TABLE record ADD COLUMN artifact_name TEXT DEFAULT ''",
            "ALTER TABLE record ADD COLUMN version INTEGER DEFAULT 1",
            "ALTER TABLE record ADD COLUMN metric_name TEXT DEFAULT ''",
            "ALTER TABLE record ADD COLUMN metric_value TEXT DEFAULT ''",
            "ALTER TABLE record ADD COLUMN status TEXT DEFAULT 'DRAFT'",
            "ALTER TABLE record ADD COLUMN file_size_bytes INTEGER DEFAULT 0",
            "ALTER TABLE record ADD COLUMN tags TEXT DEFAULT ''"
        ]:
            try:
                conn.execute(text(sql))
            except Exception:
                pass


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            block = f.read(1024 * 1024)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def esc(x):
    if x is None:
        return ""
    return html.escape(str(x))


def metric_float(x):
    try:
        return float(str(x).replace(",", "."))
    except Exception:
        return None


def page(title, body):
    return HTMLResponse(f"""
<!doctype html>
<html>
<head>
<meta charset="utf-8">
<title>{esc(title)}</title>
<style>
body {{ font-family: Arial; margin: 40px; background: #f4f6f8; color: #1f2937; }}
a {{ color: #2563eb; text-decoration: none; }}
.box {{ background: white; padding: 24px; border-radius: 14px; margin-bottom: 24px; box-shadow: 0 2px 10px #ddd; }}
.grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }}
.card {{ background: white; padding: 20px; border-radius: 14px; box-shadow: 0 2px 10px #ddd; }}
.stat {{ font-size: 32px; font-weight: bold; }}
input, select, textarea {{ width: 100%; padding: 10px; margin: 8px 0; box-sizing: border-box; }}
button {{ padding: 12px 22px; cursor: pointer; background: #111827; color: white; border: 0; border-radius: 8px; }}
table {{ width: 100%; border-collapse: collapse; background: white; }}
td, th {{ padding: 10px; border-bottom: 1px solid #ddd; text-align: left; vertical-align: top; }}
code {{ word-break: break-all; font-size: 12px; }}
.ok {{ color: green; font-weight: bold; }}
.bad {{ color: red; font-weight: bold; }}
.small {{ color: #6b7280; font-size: 13px; }}
.badge {{ display: inline-block; padding: 4px 8px; border-radius: 999px; background: #e5e7eb; font-size: 12px; }}
.version {{ display: inline-block; padding: 4px 8px; border-radius: 999px; background: #dbeafe; font-size: 12px; }}
.metric {{ display: inline-block; padding: 4px 8px; border-radius: 999px; background: #dcfce7; font-size: 12px; }}
.delta {{ display: inline-block; padding: 4px 8px; border-radius: 999px; background: #fef3c7; font-size: 12px; }}
.export {{ display: inline-block; padding: 10px 14px; border-radius: 8px; background: #111827; color: white; margin-right: 8px; }}
</style>
</head>
<body>
{body}
</body>
</html>
""")


def csv_response(filename, rows):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "project_id",
        "record_id",
        "artifact_name",
        "version",
        "name",
        "kind",
        "metric_name",
        "metric_value",
        "sha256",
        "filename",
        "file_size_bytes",
        "description",
        "tags",
        "created_at"
    ])
    for r in rows:
        writer.writerow([
            r.project_id,
            r.id,
            r.artifact_name,
            r.version,
            r.name,
            r.kind,
            r.metric_name,
            r.metric_value,
            r.sha256,
            r.filename,
            getattr(r, "file_size_bytes", 0),
            r.description,
            getattr(r, "tags", ""),
            r.created_at
        ])
    data = output.getvalue()
    headers = {"Content-Disposition": f'attachment; filename="{filename}"'}
    return Response(data, media_type="text/csv", headers=headers)


@app.get("/", response_class=HTMLResponse)
def home():
    with Session(engine) as session:
        projects = session.exec(select(Project)).all()
        records = session.exec(select(Record)).all()

    projects = list(reversed(projects))
    records = list(reversed(records))

    artifact_keys = set()
    metric_count = 0

    for r in records:
        artifact_keys.add(str(r.project_id) + "::" + (r.artifact_name or r.name))
        if r.metric_name and r.metric_value:
            metric_count += 1

    project_rows = ""
    for p in projects:
        count = len([r for r in records if r.project_id == p.id])
        artifacts = len(set([(r.artifact_name or r.name) for r in records if r.project_id == p.id]))
        project_rows += f"""
<tr>
<td>{p.id}</td>
<td><a href="/project/{p.id}">{esc(p.name)}</a></td>
<td>{esc(getattr(p, 'client_name', ''))}</td><td>{esc(p.description)}</td>
<td>{artifacts}</td>
<td>{count}</td>
<td>{esc(p.created_at)}</td>
</tr>
"""

    recent_rows = ""
    for r in records[:10]:
        project_name = ""
        for p in projects:
            if p.id == r.project_id:
                project_name = p.name
                break

        metric = ""
        if r.metric_name and r.metric_value:
            metric = f"<span class='metric'>{esc(r.metric_name)} = {esc(r.metric_value)}</span>"

        recent_rows += f"""
<tr>
<td>{r.id}</td>
<td>{esc(project_name)}</td>
<td>{esc(r.artifact_name or r.name)}</td>
<td><span class="version">v{r.version}</span></td>
<td><span class="badge">{esc(r.kind)}</span></td>
<td>{metric}</td><td><span class='badge'>{esc(getattr(r, 'status', 'DRAFT'))}</span></td><td>{esc(getattr(r, "tags", ""))}</td>
<td>{getattr(r, "file_size_bytes", 0)}</td><td><code>{esc(r.sha256)}</code></td>
<td><a href="/verify/{r.id}">verify</a> | <a href="/download/{r.id}">download</a> | <a href="/certificate/{r.id}">certificate</a></td>
</tr>
"""

    body = f"""
<h1>Proof Registry</h1>
<p><a class="export" href="/search">Search Registry</a> <a class="export" href="/landing">Product Landing Page</a> <a class="export" href="/clients">Clients</a> <a class="export" href="/health">Health</a> <a class="export" href="/api/summary">API Summary</a></p>
<p>AI model, dataset, jet and computation result proof registry with projects, versioning, metrics, comparison and audit CSV export.</p>

<div class="grid">
<div class="card"><div class="small">Projects</div><div class="stat">{len(projects)}</div></div>
<div class="card"><div class="small">Artifacts</div><div class="stat">{len(artifact_keys)}</div></div>
<div class="card"><div class="small">Versions</div><div class="stat">{len(records)}</div></div>
<div class="card"><div class="small">Metrics</div><div class="stat">{metric_count}</div></div>
</div>

<br>

<div class="box">
<h2>Create project</h2>
<form action="/project/create" method="post">
<label>Project name</label>
<input name="name" required placeholder="Customer Churn AI">
<label>Status</label>
<select name="status">
<option>DRAFT</option>
<option>APPROVED</option>
<option>REJECTED</option>
<option>ARCHIVED</option>
</select>

<label>Client / Owner</label>
<input name="client_name" placeholder="Client company, lab, research group">
<label>Tags</label>
<input name="tags" placeholder="production, baseline, client-delivery, research">

<label>Description</label>
<textarea name="description" placeholder="Models, datasets and experiment results for one client or research topic"></textarea>
<button type="submit">Create project</button>
</form>
</div>

<div class="box">
<h2>Projects</h2>
<table>
<tr><th>ID</th><th>Name</th><th>Client</th><th>Description</th><th>Artifacts</th><th>Versions</th><th>Created</th></tr>
{project_rows}
</table>
</div>

<div class="box">
<h2>Recent proof versions</h2>
<table>
<tr><th>ID</th><th>Project</th><th>Artifact</th><th>Version</th><th>Kind</th><th>Metric</th><th>Status</th><th>Tags</th><th>Size</th><th>SHA-256</th><th>Verify</th></tr>
{recent_rows}
</table>
</div>
"""
    return page("Proof Registry", body)


@app.post("/project/create")
def create_project(name: str = Form(...), client_name: str = Form(""), description: str = Form("")):
    project = Project(
        name=name,
        description=description,
        client_name=client_name,
        created_at=datetime.now().isoformat(timespec="seconds")
    )
    with Session(engine) as session:
        session.add(project)
        session.commit()
    return RedirectResponse("/", status_code=303)


@app.get("/project/{project_id}", response_class=HTMLResponse)
def project_page(project_id: int):
    with Session(engine) as session:
        project = session.get(Project, project_id)
        records = session.exec(select(Record)).all()

    if project is None:
        return page("Project not found", "<h1>Project not found</h1><p><a href='/'>back</a></p>")

    records = [r for r in records if r.project_id == project_id]
    records = list(reversed(records))

    artifact_names = sorted(set([(r.artifact_name or r.name) for r in records]))

    artifact_blocks = ""
    for artifact in artifact_names:
        versions = [r for r in records if (r.artifact_name or r.name) == artifact]
        versions = sorted(versions, key=lambda x: x.version, reverse=True)

        rows = ""
        for r in versions:
            metric = ""
            if r.metric_name and r.metric_value:
                metric = f"<span class='metric'>{esc(r.metric_name)} = {esc(r.metric_value)}</span>"

            rows += f"""
<tr>
<td><span class="version">v{r.version}</span></td>
<td>{esc(r.name)}</td>
<td><span class="badge">{esc(r.kind)}</span></td>
<td>{metric}</td><td><span class='badge'>{esc(getattr(r, 'status', 'DRAFT'))}</span></td><td>{esc(getattr(r, "tags", ""))}</td>
<td>{getattr(r, "file_size_bytes", 0)}</td><td><code>{esc(r.sha256)}</code></td>
<td>{esc(r.created_at)}</td>
<td><a href="/verify/{r.id}">verify</a> | <a href="/download/{r.id}">download</a> | <a href="/certificate/{r.id}">certificate</a></td>
</tr>
"""

        compare_link = ""
        if len(versions) >= 2:
            compare_link = f"<p><a href='/project/{project.id}/compare/{esc(artifact)}'>compare versions</a> | <a href='/project/{project.id}/export/{esc(artifact)}'>export artifact CSV</a></p>"

        artifact_blocks += f"""
<div class="box">
<h2>Artifact: {esc(artifact)}</h2>
{compare_link}
<table>
<tr><th>Version</th><th>Name</th><th>Kind</th><th>Metric</th><th>Status</th><th>Tags</th><th>Size</th><th>SHA-256</th><th>Created</th><th>Verify</th></tr>
{rows}
</table>
</div>
"""

    if artifact_blocks == "":
        artifact_blocks = "<div class='box'><h2>No artifacts yet</h2><p>Create first proof version below.</p></div>"

    body = f"""
<h1>{esc(project.name)}</h1>
<p><a href="/">back to dashboard</a></p>
<p><b>Client / Owner:</b> {esc(getattr(project, 'client_name', ''))}</p>
<p>{esc(project.description)}</p>

<p>
<a class="export" href="/project/{project.id}/export">Export project audit CSV</a>
</p>

<div class="grid">
<div class="card"><div class="small">Artifacts</div><div class="stat">{len(artifact_names)}</div></div>
<div class="card"><div class="small">Versions</div><div class="stat">{len(records)}</div></div>
<div class="card"><div class="small">Project ID</div><div class="stat">{project.id}</div></div>
<div class="card"><div class="small">Proof</div><div class="stat">SHA</div></div>
</div>

<br>

<div class="box">
<h2>Register new artifact version</h2>
<form action="/register" method="post" enctype="multipart/form-data">
<input type="hidden" name="project_id" value="{project.id}">

<label>Artifact name</label>
<input name="artifact_name" required placeholder="xgboost_model">

<label>Version label / file name</label>
<input name="name" required placeholder="xgboost_model_training_run_001.pkl">

<label>Kind</label>
<select name="kind">
<option>MODEL</option>
<option>DATASET</option>
<option>JET</option>
<option>RESULT</option>
</select>

<label>Metric name</label>
<input name="metric_name" placeholder="accuracy, f1, auc, loss, rmse">

<label>Metric value</label>
<input name="metric_value" placeholder="0.943">

<label>Status</label>
<select name="status">
<option>DRAFT</option>
<option>APPROVED</option>
<option>REJECTED</option>
<option>ARCHIVED</option>
</select>

<label>Client / Owner</label>
<input name="client_name" placeholder="Client company, lab, research group">
<label>Tags</label>
<input name="tags" placeholder="production, baseline, client-delivery, research">

<label>Description</label>
<textarea name="description" placeholder="What changed in this version?"></textarea>

<label>File</label>
<input type="file" name="file" required>

<button type="submit">Register next version</button>
</form>
</div>

{artifact_blocks}
"""
    return page(project.name, body)


@app.get("/project/{project_id}/export")
def export_project(project_id: int):
    with Session(engine) as session:
        project = session.get(Project, project_id)
        rows = session.exec(select(Record)).all()

    if project is None:
        return Response("Project not found", status_code=404)

    rows = [r for r in rows if r.project_id == project_id]
    filename = f"project_{project_id}_audit_report.csv"
    return csv_response(filename, rows)


@app.get("/project/{project_id}/export/{artifact_name}")
def export_artifact(project_id: int, artifact_name: str):
    with Session(engine) as session:
        rows = session.exec(select(Record)).all()

    rows = [
        r for r in rows
        if r.project_id == project_id and (r.artifact_name or r.name) == artifact_name
    ]
    filename = f"project_{project_id}_{artifact_name}_audit_report.csv"
    return csv_response(filename, rows)


@app.get("/project/{project_id}/compare/{artifact_name}", response_class=HTMLResponse)
def compare_artifact(project_id: int, artifact_name: str):
    with Session(engine) as session:
        project = session.get(Project, project_id)
        all_records = session.exec(select(Record)).all()

    if project is None:
        return page("Project not found", "<h1>Project not found</h1><p><a href='/'>back</a></p>")

    records = [
        r for r in all_records
        if r.project_id == project_id and (r.artifact_name or r.name) == artifact_name
    ]
    records = sorted(records, key=lambda x: x.version)

    if len(records) == 0:
        return page("Artifact not found", f"<h1>Artifact not found</h1><p><a href='/project/{project_id}'>back</a></p>")

    rows = ""
    previous = None

    for r in records:
        metric = ""
        delta = ""

        if r.metric_name and r.metric_value:
            metric = f"<span class='metric'>{esc(r.metric_name)} = {esc(r.metric_value)}</span>"

        if previous is not None:
            a = metric_float(previous.metric_value)
            b = metric_float(r.metric_value)
            if a is not None and b is not None:
                d = b - a
                sign = "+" if d >= 0 else ""
                delta = f"<span class='delta'>Delta = {sign}{d:.6g}</span>"

        rows += f"""
<tr>
<td><span class="version">v{r.version}</span></td>
<td>{esc(r.name)}</td>
<td><span class="badge">{esc(r.kind)}</span></td>
<td>{metric}</td><td><span class='badge'>{esc(getattr(r, 'status', 'DRAFT'))}</span></td><td>{esc(getattr(r, "tags", ""))}</td>
<td>{delta}</td>
<td>{getattr(r, "file_size_bytes", 0)}</td><td><code>{esc(r.sha256)}</code></td>
<td>{esc(r.created_at)}</td>
<td><a href="/verify/{r.id}">verify</a> | <a href="/download/{r.id}">download</a> | <a href="/certificate/{r.id}">certificate</a></td>
</tr>
"""

        previous = r

    latest = records[-1]
    first = records[0]

    total_delta = ""
    a = metric_float(first.metric_value)
    b = metric_float(latest.metric_value)
    if a is not None and b is not None:
        d = b - a
        sign = "+" if d >= 0 else ""
        total_delta = f"<p>Total metric change from v{first.version} to v{latest.version}: <span class='delta'>{sign}{d:.6g}</span></p>"

    body = f"""
<h1>Compare artifact versions</h1>
<p><a href="/project/{project.id}">back to project</a></p>
<p><a class="export" href="/project/{project.id}/export/{esc(artifact_name)}">Export artifact audit CSV</a></p>

<div class="box">
<h2>{esc(artifact_name)}</h2>
<p>Project: {esc(project.name)}</p>
<p>Versions: {len(records)}</p>
{total_delta}
</div>

<div class="box">
<table>
<tr><th>Version</th><th>Name</th><th>Kind</th><th>Metric</th><th>Status</th><th>Tags</th><th>Delta vs previous</th><th>Size</th><th>SHA-256</th><th>Created</th><th>Verify</th></tr>
{rows}
</table>
</div>
"""
    return page("Compare Versions", body)


@app.post("/register")
def register(
    project_id: int = Form(...),
    artifact_name: str = Form(...),
    name: str = Form(...),
    kind: str = Form(...),
    metric_name: str = Form(""),
    metric_value: str = Form(""),
    status: str = Form("DRAFT"),
    tags: str = Form(""),
    description: str = Form(""),
    file: UploadFile = File(...)
):
    filename = file.filename or "uploaded_file"
    safe_name = filename.replace("\\", "_").replace("/", "_")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    saved_name = timestamp + "_" + safe_name
    saved_path = os.path.join(UPLOAD_DIR, saved_name)

    with open(saved_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    digest = sha256_file(saved_path)
    file_size = os.path.getsize(saved_path)

    with Session(engine) as session:
        existing = session.exec(select(Record)).all()
        current_version = 1

        for r in existing:
            if r.project_id == project_id and (r.artifact_name or r.name) == artifact_name:
                if r.version >= current_version:
                    current_version = r.version + 1

        record = Record(
            project_id=project_id,
            artifact_name=artifact_name,
            version=current_version,
            name=name,
            kind=kind,
            sha256=digest,
            filename=saved_name,
            file_size_bytes=file_size,
            description=description,
            metric_name=metric_name,
            metric_value=metric_value,
            status=status,
            tags=tags,
            created_at=datetime.now().isoformat(timespec="seconds")
        )

        session.add(record)
        session.commit()

    return RedirectResponse(f"/project/{project_id}", status_code=303)


@app.get("/verify/{record_id}", response_class=HTMLResponse)
def verify_page(record_id: int):
    with Session(engine) as session:
        record = session.get(Record, record_id)
        project = session.get(Project, record.project_id) if record else None

    if record is None:
        return page("Not found", "<h1>Record not found</h1><p><a href='/'>back</a></p>")

    metric = ""
    if record.metric_name and record.metric_value:
        metric = f"<p>Metric: <span class='metric'>{esc(record.metric_name)} = {esc(record.metric_value)}</span></p>"

    body = f"""
<h1>Verify Proof</h1>
<p><a href="/project/{record.project_id}">back to project</a></p>

<div class="box">
<h2>{esc(record.artifact_name or record.name)} <span class="version">v{record.version}</span></h2>
<p>Project: {esc(project.name if project else "")}</p>
<p>Record name: {esc(record.name)}</p>
<p>Kind: {esc(record.kind)}</p>
{metric}
<p>Original SHA-256:</p>
<code>{esc(record.sha256)}</code>
<p>Created: {esc(record.created_at)}</p>
<p>{esc(record.description)}</p>
</div>

<div class="box">
<h2>Upload file to verify</h2>
<form action="/verify/{record.id}" method="post" enctype="multipart/form-data">
<input type="file" name="file" required>
<button type="submit">Verify</button>
</form>
</div>
"""
    return page("Verify Proof", body)


@app.post("/verify/{record_id}", response_class=HTMLResponse)
def verify_file(record_id: int, file: UploadFile = File(...)):
    with Session(engine) as session:
        record = session.get(Record, record_id)
        project = session.get(Project, record.project_id) if record else None

    if record is None:
        return page("Not found", "<h1>Record not found</h1><p><a href='/'>back</a></p>")

    filename = file.filename or "verify_file"
    safe_name = filename.replace("\\", "_").replace("/", "_")
    tmp_path = os.path.join(UPLOAD_DIR, "_verify_" + safe_name)

    with open(tmp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    digest = sha256_file(tmp_path)
    ok = digest == record.sha256

    result = "<p class='ok'>MATCH: this file is identical to the registered proof.</p>" if ok else "<p class='bad'>NO MATCH: this file is different.</p>"

    metric = ""
    if record.metric_name and record.metric_value:
        metric = f"<p>Metric: <span class='metric'>{esc(record.metric_name)} = {esc(record.metric_value)}</span></p>"

    body = f"""
<h1>Verify Proof</h1>
<p><a href="/project/{record.project_id}">back to project</a></p>

<div class="box">
<h2>{esc(record.artifact_name or record.name)} <span class="version">v{record.version}</span></h2>
<p>Project: {esc(project.name if project else "")}</p>
{metric}
<p>Original SHA-256:</p>
<code>{esc(record.sha256)}</code>
</div>

<div class="box">
<h2>Verification result</h2>
<p>Uploaded SHA-256:</p>
<code>{esc(digest)}</code>
{result}
</div>
"""
    return page("Verify Proof", body)


@app.get("/certificate/{record_id}", response_class=HTMLResponse)
def certificate_page(record_id: int):
    with Session(engine) as session:
        record = session.get(Record, record_id)
        project = session.get(Project, record.project_id) if record else None

    if record is None:
        return page("Certificate not found", "<h1>Certificate not found</h1><p><a href='/'>back</a></p>")

    metric = ""
    if record.metric_name and record.metric_value:
        metric = f"<p><b>Metric:</b> {esc(record.metric_name)} = {esc(record.metric_value)}</p>"

    body = f"""
<h1>Proof Certificate</h1>
<p><a href="/project/{record.project_id}">back to project</a></p>

<div class="box">
<h2>{esc(record.artifact_name or record.name)} <span class="version">v{record.version}</span></h2>

<p><b>Project:</b> {esc(project.name if project else "")}</p>
<p><b>Record ID:</b> {record.id}</p>
<p><b>Kind:</b> {esc(record.kind)}</p>
<p><b>Tags:</b> {esc(getattr(record, "tags", ""))}</p>
<p><b>Created at:</b> {esc(record.created_at)}</p>
{metric}

<p><b>SHA-256 proof:</b></p>
<code>{esc(record.sha256)}</code>

<p><b>Original filename:</b> {esc(record.filename)}</p>
<p><b>File size:</b> {getattr(record, "file_size_bytes", 0)} bytes</p>
<p><b>Description:</b> {esc(record.description)}</p>
</div>

<div class="box">
<h2>Mathematical meaning</h2>
<p>This certificate states that the registered artifact has cryptographic digest:</p>
<p><code>SHA256(file) = {esc(record.sha256)}</code></p>
<p>If another file has the same SHA-256 digest, then it is computationally identified with this registered proof.</p>
</div>

<div class="box">
<h2>Verification</h2>
<p><a href="/verify/{record.id}">Verify this proof with a file upload</a></p><p><a href="/certificate/{record.id}/json">Download JSON certificate</a></p>
</div>
"""
    return page("Proof Certificate", body)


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
            "file_size_bytes": getattr(record, "file_size_bytes", 0),
            "description": record.description,
            "tags": getattr(record, "tags", ""),
            "created_at": record.created_at
        },
        "proof": {
            "algorithm": "SHA-256",
            "statement": "The registered file is identified by this SHA-256 digest.",
            "digest": record.sha256
        }
    }

    return JSONResponse(data)


@app.get("/search", response_class=HTMLResponse)
def search(q: str = Query("")):
    query = q.strip().lower()

    with Session(engine) as session:
        projects = session.exec(select(Project)).all()
        records = session.exec(select(Record)).all()

    project_map = {p.id: p for p in projects}

    matched = []

    for r in records:
        p = project_map.get(r.project_id)

        haystack = " ".join([
            str(r.id),
            str(r.project_id),
            r.artifact_name or "",
            r.name or "",
            r.kind or "",
            r.sha256 or "",
            r.filename or "",
            r.description or "",
            getattr(r, "tags", "") or "",
            r.metric_name or "",
            r.metric_value or "",
            r.created_at or "",
            p.name if p else "",
            p.description if p else ""
        ]).lower()

        if query == "" or query in haystack:
            matched.append(r)

    matched = list(reversed(matched))

    rows = ""
    for r in matched:
        p = project_map.get(r.project_id)

        metric = ""
        if r.metric_name and r.metric_value:
            metric = f"<span class='metric'>{esc(r.metric_name)} = {esc(r.metric_value)}</span>"

        rows += f"""
<tr>
<td>{r.id}</td>
<td>{esc(p.name if p else "")}</td>
<td>{esc(r.artifact_name or r.name)}</td>
<td><span class="version">v{r.version}</span></td>
<td><span class="badge">{esc(r.kind)}</span></td>
<td>{metric}</td><td><span class='badge'>{esc(getattr(r, 'status', 'DRAFT'))}</span></td><td>{esc(getattr(r, "tags", ""))}</td>
<td>{getattr(r, "file_size_bytes", 0)}</td><td><code>{esc(r.sha256)}</code></td>
<td>{esc(r.created_at)}</td>
<td><a href="/verify/{r.id}">verify</a> | <a href="/download/{r.id}">download</a> | <a href="/certificate/{r.id}">certificate</a></td>
</tr>
"""

    body = f"""
<h1>Search Proof Registry</h1>
<p><a href="/">back to dashboard</a></p>

<div class="box">
<form action="/search" method="get">
<label>Search projects, artifacts, metrics, hashes, descriptions</label>
<input name="q" value="{esc(q)}" placeholder="xgboost, accuracy, MODEL, SHA fragment, Customer Churn">
<button type="submit">Search</button>
</form>
</div>

<div class="box">
<h2>Results: {len(matched)}</h2>
<table>
<tr>
<th>ID</th>
<th>Project</th>
<th>Artifact</th>
<th>Version</th>
<th>Kind</th>
<th>Metric</th><th>Status</th><th>Tags</th>
<th>Size</th><th>SHA-256</th>
<th>Created</th>
<th>Actions</th>
</tr>
{rows}
</table>
</div>
"""
    return page("Search Proof Registry", body)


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


@app.get("/landing", response_class=HTMLResponse)
def landing_page():
    body = """
<h1>AI Model and Research Proof Registry</h1>

<div class="box">
<h2>Commercial SaaS Concept</h2>
<p>
Proof Registry is a lightweight audit system for AI models, datasets,
scientific computations, research artifacts and mathematical jets.
</p>
<p>
It creates cryptographic SHA-256 proofs, stores project history,
tracks versions, metrics, statuses and generates audit certificates.
</p>
</div>

<div class="grid">
<div class="card">
<div class="small">Use case</div>
<div class="stat">AI</div>
<p>Track model versions, metrics and proof hashes.</p>
</div>

<div class="card">
<div class="small">Use case</div>
<div class="stat">R&D</div>
<p>Register research results and computation outputs.</p>
</div>

<div class="card">
<div class="small">Use case</div>
<div class="stat">Audit</div>
<p>Generate certificates and CSV audit reports.</p>
</div>

<div class="card">
<div class="small">Future</div>
<div class="stat">Web3</div>
<p>Prepared for blockchain anchoring on Neo N3.</p>
</div>
</div>

<br>

<div class="box">
<h2>Value Proposition</h2>
<table>
<tr><th>Problem</th><th>Solution</th></tr>
<tr>
<td>Client disputes which model was delivered.</td>
<td>Verify file identity using SHA-256 certificate.</td>
</tr>
<tr>
<td>AI project has many model versions.</td>
<td>Track artifact versions and metrics.</td>
</tr>
<tr>
<td>Research results need an audit trail.</td>
<td>Export CSV audit reports and JSON certificates.</td>
</tr>
<tr>
<td>Future blockchain proof is needed.</td>
<td>Current architecture already separates local proof from anchoring.</td>
</tr>
</table>
</div>

<div class="box">
<h2>Product Structure</h2>
<p><code>Project -> Artifact -> Version -> Metric -> Status -> Certificate</code></p>
<p>
This is a minimal commercial MVP suitable for AI consultants,
research teams, small labs and software houses.
</p>
</div>

<div class="box">
<h2>Demo</h2>
<p><a class="export" href="/">Open dashboard</a></p>
</div>
"""
    return page("AI Model and Research Proof Registry", body)


@app.get("/health")
def health_check():
    with Session(engine) as session:
        project_count = len(session.exec(select(Project)).all())
        record_count = len(session.exec(select(Record)).all())

    return {
        "status": "ok",
        "app": "Proof Registry",
        "projects": project_count,
        "records": record_count,
        "proof_algorithm": "SHA-256"
    }


@app.get("/api/summary")
def api_summary():
    with Session(engine) as session:
        projects = session.exec(select(Project)).all()
        records = session.exec(select(Record)).all()

    artifact_keys = set()
    metric_count = 0
    status_counts = {}

    for r in records:
        artifact_keys.add(str(r.project_id) + "::" + (r.artifact_name or r.name))

        if r.metric_name and r.metric_value:
            metric_count += 1

        status = getattr(r, "status", "DRAFT")
        status_counts[status] = status_counts.get(status, 0) + 1

    return {
        "product": "AI Model and Research Proof Registry",
        "structure": "Project -> Artifact -> Version -> Metric -> Status -> Certificate",
        "counts": {
            "clients": len(set([getattr(p, "client_name", "") for p in projects if getattr(p, "client_name", "")])),
            "projects": len(projects),
            "artifacts": len(artifact_keys),
            "versions": len(records),
            "metrics": metric_count
        },
        "status_counts": status_counts,
        "features": [
            "SHA-256 proof registration",
            "project dashboard",
            "artifact versioning",
            "metrics tracking",
            "status workflow",
            "version comparison",
            "HTML certificates",
            "JSON certificates",
            "CSV audit export",
            "search",
            "landing page",
            "health check",
            "API summary"
        ]
    }


@app.get("/clients", response_class=HTMLResponse)
def clients_page():
    with Session(engine) as session:
        projects = session.exec(select(Project)).all()
        records = session.exec(select(Record)).all()

    clients = {}

    for p in projects:
        client = getattr(p, "client_name", "") or "Unassigned"
        if client not in clients:
            clients[client] = []
        clients[client].append(p)

    blocks = ""

    for client_name, client_projects in sorted(clients.items()):
        rows = ""

        for p in client_projects:
            project_records = [r for r in records if r.project_id == p.id]
            artifact_count = len(set([(r.artifact_name or r.name) for r in project_records]))

            rows += f"""
<tr>
<td>{p.id}</td>
<td><a href="/project/{p.id}">{esc(p.name)}</a></td>
<td>{esc(p.description)}</td>
<td>{artifact_count}</td>
<td>{len(project_records)}</td>
<td>{esc(p.created_at)}</td>
</tr>
"""

        blocks += f"""
<div class="box">
<h2>Client: {esc(client_name)}</h2>
<p><a href="/client/export/{esc(client_name)}">export client CSV</a></p>
<table>
<tr>
<th>Project ID</th>
<th>Project</th>
<th>Description</th>
<th>Artifacts</th>
<th>Versions</th>
<th>Created</th>
</tr>
{rows}
</table>
</div>
"""

    if blocks == "":
        blocks = "<div class='box'><h2>No clients yet</h2><p>Create a project and assign a client / owner.</p></div>"

    body = f"""
<h1>Clients Dashboard</h1>
<p><a href="/">back to dashboard</a></p>

<div class="grid">
<div class="card">
<div class="small">Clients</div>
<div class="stat">{len(clients)}</div>
</div>
<div class="card">
<div class="small">Projects</div>
<div class="stat">{len(projects)}</div>
</div>
<div class="card">
<div class="small">Versions</div>
<div class="stat">{len(records)}</div>
</div>
<div class="card">
<div class="small">Product model</div>
<div class="stat">B2B</div>
</div>
</div>

<br>

{blocks}
"""
    return page("Clients Dashboard", body)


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


@app.get("/tag/export/{tag_name}")
def export_tag(tag_name: str):
    with Session(engine) as session:
        records = session.exec(select(Record)).all()

    rows = []

    for r in records:
        raw_tags = getattr(r, "tags", "") or ""
        record_tags = [x.strip() for x in raw_tags.split(",") if x.strip()]
        if tag_name in record_tags:
            rows.append(r)

    safe_tag = tag_name.replace(" ", "_").replace("/", "_").replace("\\", "_")
    filename = f"tag_{safe_tag}_audit_report.csv"

    return csv_response(filename, rows)


@app.get("/neo", response_class=HTMLResponse)
def neo_dashboard():
    anchor_dir = "data/anchors"
    os.makedirs(anchor_dir, exist_ok=True)

    files = [x for x in os.listdir(anchor_dir) if x.endswith(".json")]
    files = sorted(files)

    rows = ""

    for filename in files:
        full_path = os.path.join(anchor_dir, filename)

        try:
            import json
            with open(full_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            rows += f"""
<tr>
<td>{esc(data.get("record_id", ""))}</td>
<td>{esc(data.get("artifact_name", ""))}</td>
<td><span class="version">v{esc(data.get("version", ""))}</span></td>
<td><span class="badge">{esc(data.get("kind", ""))}</span></td>
<td><code>{esc(data.get("sha256", ""))}</code></td>
<td>{esc(data.get("network", ""))}</td>
<td>{esc(data.get("status", ""))}</td>
<td>{esc(data.get("neo_txid", ""))}</td>
</tr>
"""
        except Exception:
            rows += f"""
<tr>
<td colspan="8">Could not read {esc(filename)}</td>
</tr>
"""

    body = f"""
<h1>Neo N3 Anchoring Dashboard</h1>
<p><a href="/">back to dashboard</a></p>

<div class="box">
<h2>Purpose</h2>
<p>
This page shows local Neo N3 anchor payloads prepared from registered proof records.
They are not yet real blockchain transactions. The next step is to deploy a Neo N3
smart contract and submit each SHA-256 digest on TestNet.
</p>
</div>

<div class="box">
<h2>Prepared Neo N3 Anchors</h2>
<table>
<tr>
<th>Record ID</th>
<th>Artifact</th>
<th>Version</th>
<th>Kind</th>
<th>SHA-256</th>
<th>Network</th>
<th>Status</th>
<th>Neo TXID</th>
</tr>
{rows}
</table>
</div>
"""
    return page("Neo N3 Anchoring", body)
