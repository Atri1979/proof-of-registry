from pathlib import Path

path = Path("app/main.py")
text = path.read_text(encoding="utf-8")

if 'tags: str = ""' not in text:
    text = text.replace(
        'status: str = "DRAFT"\n    created_at: str',
        'status: str = "DRAFT"\n    tags: str = ""\n    created_at: str'
    )

if '"ALTER TABLE record ADD COLUMN tags TEXT DEFAULT' not in text:
    text = text.replace(
        '"ALTER TABLE record ADD COLUMN file_size_bytes INTEGER DEFAULT 0"',
        '"ALTER TABLE record ADD COLUMN file_size_bytes INTEGER DEFAULT 0",\n            "ALTER TABLE record ADD COLUMN tags TEXT DEFAULT \'\'"'
    )

if '"tags",' not in text:
    text = text.replace(
        '"description",\n        "created_at"',
        '"description",\n        "tags",\n        "created_at"'
    )
    text = text.replace(
        'r.description,\n            r.created_at',
        'r.description,\n            getattr(r, "tags", ""),\n            r.created_at'
    )

if 'name="tags"' not in text:
    text = text.replace(
        '<label>Description</label>',
        '<label>Tags</label>\n<input name="tags" placeholder="production, baseline, client-delivery, research">\n\n<label>Description</label>'
    )

if 'tags: str = Form("")' not in text:
    text = text.replace(
        'status: str = Form("DRAFT"),\n    description: str = Form(""),',
        'status: str = Form("DRAFT"),\n    tags: str = Form(""),\n    description: str = Form(""),'
    )

if 'tags=tags,' not in text:
    text = text.replace(
        'status=status,\n            created_at=',
        'status=status,\n            tags=tags,\n            created_at='
    )

if '<th>Tags</th>' not in text:
    text = text.replace(
        '<th>Status</th>',
        '<th>Status</th><th>Tags</th>'
    )
    text = text.replace(
        '<td><span class=\'badge\'>{esc(getattr(r, \'status\', \'DRAFT\'))}</span></td>',
        '<td><span class=\'badge\'>{esc(getattr(r, \'status\', \'DRAFT\'))}</span></td><td>{esc(getattr(r, "tags", ""))}</td>'
    )

if '<b>Tags:</b>' not in text:
    text = text.replace(
        '<p><b>Kind:</b> {esc(record.kind)}</p>',
        '<p><b>Kind:</b> {esc(record.kind)}</p>\n<p><b>Tags:</b> {esc(getattr(record, "tags", ""))}</p>'
    )

if '"tags": getattr(record, "tags", "")' not in text:
    text = text.replace(
        '"description": record.description,',
        '"description": record.description,\n            "tags": getattr(record, "tags", ""),'
    )

if 'r.tags or ""' not in text:
    text = text.replace(
        'r.description or "",',
        'r.description or "",\n            getattr(r, "tags", "") or "",'
    )

path.write_text(text, encoding="utf-8")
print("OK tags upgrade installed")
