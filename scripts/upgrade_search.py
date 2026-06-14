from pathlib import Path

path = Path("app/main.py")
text = path.read_text(encoding="utf-8")

if "from fastapi import FastAPI, UploadFile, File, Form, Query" not in text:
    text = text.replace(
        "from fastapi import FastAPI, UploadFile, File, Form",
        "from fastapi import FastAPI, UploadFile, File, Form, Query"
    )

if "/search" not in text:
    route = r'''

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
<td>{metric}</td>
<td><code>{esc(r.sha256)}</code></td>
<td>{esc(r.created_at)}</td>
<td><a href="/verify/{r.id}">verify</a> | <a href="/certificate/{r.id}">certificate</a></td>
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
<th>Metric</th>
<th>SHA-256</th>
<th>Created</th>
<th>Actions</th>
</tr>
{rows}
</table>
</div>
"""
    return page("Search Proof Registry", body)
'''

    text = text + route

if "Search Registry" not in text:
    text = text.replace(
        "<h1>Proof Registry</h1>",
        '<h1>Proof Registry</h1>\n<p><a class="export" href="/search">Search Registry</a></p>',
        1
    )

path.write_text(text, encoding="utf-8")
print("OK search upgrade installed")
