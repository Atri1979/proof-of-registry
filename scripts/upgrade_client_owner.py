from pathlib import Path

path = Path("app/main.py")
text = path.read_text(encoding="utf-8")

if 'client_name: str = ""' not in text:
    text = text.replace(
        'description: str\n    created_at: str',
        'description: str\n    client_name: str = ""\n    created_at: str'
    )

if '"ALTER TABLE project ADD COLUMN client_name TEXT DEFAULT' not in text:
    text = text.replace(
        'for sql in [',
        'for sql in [\n            "ALTER TABLE project ADD COLUMN client_name TEXT DEFAULT \'\',"',
        1
    )

if 'name="client_name"' not in text:
    text = text.replace(
        '<label>Description</label>\n<textarea name="description"',
        '<label>Client / Owner</label>\n<input name="client_name" placeholder="Client company, lab, research group">\n<label>Description</label>\n<textarea name="description"'
    )

if 'client_name: str = Form("")' not in text:
    text = text.replace(
        'def create_project(name: str = Form(...), description: str = Form("")):',
        'def create_project(name: str = Form(...), client_name: str = Form(""), description: str = Form("")):'
    )

if 'client_name=client_name,' not in text:
    text = text.replace(
        'description=description,\n        created_at=',
        'description=description,\n        client_name=client_name,\n        created_at=',
        1
    )

if "<th>Client</th>" not in text:
    text = text.replace(
        "<th>Description</th>",
        "<th>Client</th><th>Description</th>",
        1
    )

    text = text.replace(
        "<td>{esc(p.description)}</td>",
        "<td>{esc(getattr(p, 'client_name', ''))}</td><td>{esc(p.description)}</td>",
        1
    )

if "Client / Owner:" not in text:
    text = text.replace(
        "<p>{esc(project.description)}</p>",
        "<p><b>Client / Owner:</b> {esc(getattr(project, 'client_name', ''))}</p>\n<p>{esc(project.description)}</p>",
        1
    )

if '"clients"' not in text:
    text = text.replace(
        '"counts": {\n            "projects": len(projects),',
        '"counts": {\n            "clients": len(set([getattr(p, "client_name", "") for p in projects if getattr(p, "client_name", "")])),\n            "projects": len(projects),'
    )

path.write_text(text, encoding="utf-8")
print("OK client owner upgrade installed")
