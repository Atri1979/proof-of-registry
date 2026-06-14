from pathlib import Path

path = Path("app/main.py")

text = path.read_text(
    encoding="utf-8"
)

if 'neo_txid: str = ""' not in text:

    text = text.replace(
        'tags: str = ""\n    created_at: str',
        'tags: str = ""\n    neo_txid: str = ""\n    created_at: str'
    )

if '"ALTER TABLE record ADD COLUMN neo_txid TEXT DEFAULT \'\'"' not in text:

    text = text.replace(
        '"ALTER TABLE record ADD COLUMN tags TEXT DEFAULT \'\'"',
        '"ALTER TABLE record ADD COLUMN tags TEXT DEFAULT \'\'",\n            "ALTER TABLE record ADD COLUMN neo_txid TEXT DEFAULT \'\'"'
    )

path.write_text(
    text,
    encoding="utf-8"
)

print("OK neo_txid upgrade installed")
