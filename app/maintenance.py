from sqlalchemy import create_engine,text

engine=create_engine(
"sqlite:///data/registry.db"
)

with engine.begin() as conn:

    try:
        conn.execute(
            text(
            "ALTER TABLE record ADD COLUMN neo_txid TEXT DEFAULT ''"
            )
        )

        print("ADDED neo_txid")

    except Exception:

        print("OK neo_txid")
