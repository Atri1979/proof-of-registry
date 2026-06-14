import hashlib
import json

def make_anchor(record_id, sha256_hash):

    payload = {
        "record_id": record_id,
        "sha256": sha256_hash
    }

    return payload


def save_anchor(record_id, sha256_hash):

    payload = make_anchor(
        record_id,
        sha256_hash
    )

    filename = f"data/anchors/{record_id}.json"

    with open(
        filename,
        "w",
        encoding="utf-8"
    ) as f:
        json.dump(
            payload,
            f,
            indent=2
        )

    return filename
