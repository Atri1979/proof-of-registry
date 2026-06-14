from pathlib import Path

path = Path("app/main.py")
text = path.read_text(encoding="utf-8")

if "/tag/export/{tag_name}" not in text:
    route = r'''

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
'''
    text = text + route

if "export tag CSV" not in text:
    text = text.replace(
        '<h2>Tag: {esc(tag)}</h2>',
        '<h2>Tag: {esc(tag)}</h2>\n<p><a href="/tag/export/{esc(tag)}">export tag CSV</a></p>'
    )

path.write_text(text, encoding="utf-8")
print("OK tag export upgrade installed")
