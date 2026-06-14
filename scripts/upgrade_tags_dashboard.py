from pathlib import Path

path = Path("app/main.py")
text = path.read_text(encoding="utf-8")

if "/tags" not in text:
    route = r'''

@app.get("/tags", response_class=HTMLResponse)
def tags_page():
    with Session(engine) as session:
        projects = session.exec(select(Project)).all()
        records = session.exec(select(Record)).all()

    project_map = {p.id: p for p in projects}
    tag_map = {}

    for r in records:
        raw_tags = getattr(r, "tags", "") or ""
        for tag in raw_tags.split(","):
            tag = tag.strip()
            if tag:
                if tag not in tag_map:
                    tag_map[tag] = []
                tag_map[tag].append(r)

    blocks = ""

    for tag, tagged_records in sorted(tag_map.items()):
        rows = ""

        for r in sorted(tagged_records, key=lambda x: x.created_at, reverse=True):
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
<td><span class="badge">{esc(getattr(r, "status", "DRAFT"))}</span></td>
<td><code>{esc(r.sha256)}</code></td>
<td><a href="/verify/{r.id}">verify</a> | <a href="/certificate/{r.id}">certificate</a> | <a href="/download/{r.id}">download</a></td>
</tr>
"""

        blocks += f"""
<div class="box">
<h2>Tag: {esc(tag)}</h2>
<p>Records: {len(tagged_records)}</p>
<table>
<tr>
<th>ID</th>
<th>Project</th>
<th>Artifact</th>
<th>Version</th>
<th>Kind</th>
<th>Metric</th>
<th>Status</th>
<th>SHA-256</th>
<th>Actions</th>
</tr>
{rows}
</table>
</div>
"""

    if blocks == "":
        blocks = "<div class='box'><h2>No tags yet</h2><p>Add tags when registering artifact versions.</p></div>"

    body = f"""
<h1>Tags Dashboard</h1>
<p><a href="/">back to dashboard</a></p>

<div class="grid">
<div class="card">
<div class="small">Tags</div>
<div class="stat">{len(tag_map)}</div>
</div>
<div class="card">
<div class="small">Records</div>
<div class="stat">{len(records)}</div>
</div>
<div class="card">
<div class="small">Projects</div>
<div class="stat">{len(projects)}</div>
</div>
<div class="card">
<div class="small">Model</div>
<div class="stat">Audit</div>
</div>
</div>

<br>

{blocks}
"""
    return page("Tags Dashboard", body)
'''
    text = text + route

if 'href="/tags"' not in text:
    text = text.replace(
        '<a class="export" href="/clients">Clients</a>',
        '<a class="export" href="/clients">Clients</a> <a class="export" href="/tags">Tags</a>'
    )

path.write_text(text, encoding="utf-8")
print("OK tags dashboard upgrade installed")
