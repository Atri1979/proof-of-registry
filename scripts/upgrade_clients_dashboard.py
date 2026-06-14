from pathlib import Path

path = Path("app/main.py")
text = path.read_text(encoding="utf-8")

if "/clients" not in text:
    route = r'''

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
'''
    text = text + route

if 'href="/clients"' not in text:
    text = text.replace(
        '<a class="export" href="/landing">Product Landing Page</a>',
        '<a class="export" href="/landing">Product Landing Page</a> <a class="export" href="/clients">Clients</a>'
    )

path.write_text(text, encoding="utf-8")
print("OK clients dashboard upgrade installed")
