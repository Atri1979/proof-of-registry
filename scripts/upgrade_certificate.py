from pathlib import Path

path = Path("app/main.py")
text = path.read_text(encoding="utf-8")

if "/certificate/{record_id}" not in text:
    text = text.replace(
        'verify</a></td>',
        'verify</a> | <a href="/certificate/{r.id}">certificate</a></td>'
    )

    route = r'''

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
<p><b>Created at:</b> {esc(record.created_at)}</p>
{metric}

<p><b>SHA-256 proof:</b></p>
<code>{esc(record.sha256)}</code>

<p><b>Original filename:</b> {esc(record.filename)}</p>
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
<p><a href="/verify/{record.id}">Verify this proof with a file upload</a></p>
</div>
"""
    return page("Proof Certificate", body)
'''
    text = text + route

path.write_text(text, encoding="utf-8")
print("OK main.py upgraded with certificates")
