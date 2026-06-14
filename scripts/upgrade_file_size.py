from pathlib import Path

path = Path("app/main.py")
text = path.read_text(encoding="utf-8")

if 'file_size_bytes: int = 0' not in text:
    text = text.replace(
        'filename: str\n    description: str',
        'filename: str\n    file_size_bytes: int = 0\n    description: str'
    )

if '"ALTER TABLE record ADD COLUMN file_size_bytes INTEGER DEFAULT 0"' not in text:
    text = text.replace(
        '"ALTER TABLE record ADD COLUMN status TEXT DEFAULT \'DRAFT\'"',
        '"ALTER TABLE record ADD COLUMN status TEXT DEFAULT \'DRAFT\'",\n            "ALTER TABLE record ADD COLUMN file_size_bytes INTEGER DEFAULT 0"'
    )

if '"file_size_bytes",' not in text:
    text = text.replace(
        '"filename",\n        "description",',
        '"filename",\n        "file_size_bytes",\n        "description",'
    )
    text = text.replace(
        'r.filename,\n            r.description,',
        'r.filename,\n            getattr(r, "file_size_bytes", 0),\n            r.description,'
    )

if 'file_size = os.path.getsize(saved_path)' not in text:
    text = text.replace(
        'digest = sha256_file(saved_path)',
        'digest = sha256_file(saved_path)\n    file_size = os.path.getsize(saved_path)',
        1
    )

if 'file_size_bytes=file_size,' not in text:
    text = text.replace(
        'filename=saved_name,\n            description=description,',
        'filename=saved_name,\n            file_size_bytes=file_size,\n            description=description,'
    )

if '<th>Size</th>' not in text:
    text = text.replace(
        '<th>SHA-256</th>',
        '<th>Size</th><th>SHA-256</th>'
    )
    text = text.replace(
        '<td><code>{esc(r.sha256)}</code></td>',
        '<td>{getattr(r, "file_size_bytes", 0)}</td><td><code>{esc(r.sha256)}</code></td>'
    )

if '<b>File size:</b>' not in text:
    text = text.replace(
        '<p><b>Original filename:</b> {esc(record.filename)}</p>',
        '<p><b>Original filename:</b> {esc(record.filename)}</p>\n<p><b>File size:</b> {getattr(record, "file_size_bytes", 0)} bytes</p>'
    )

if '"file_size_bytes": record.file_size_bytes' not in text:
    text = text.replace(
        '"filename": record.filename,',
        '"filename": record.filename,\n            "file_size_bytes": getattr(record, "file_size_bytes", 0),'
    )

path.write_text(text, encoding="utf-8")
print("OK file size upgrade installed")
