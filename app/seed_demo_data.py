import sys
import os
import hashlib
import json
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from sqlmodel import Session, select
from app.main import engine, Project, Record

os.makedirs("data/uploads", exist_ok=True)
os.makedirs("data/anchors", exist_ok=True)

def write_file(name, content):
    path = os.path.join("data/uploads", name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return path

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            block = f.read(1024 * 1024)
            if not block:
                break
            h.update(block)
    return h.hexdigest()

files = [
    ("demo_model_v1.txt", "AI MODEL VERSION 1\naccuracy=0.910\nweights=demo\n"),
    ("demo_model_v2.txt", "AI MODEL VERSION 2\naccuracy=0.943\nweights=demo-improved\n"),
    ("demo_dataset_v1.csv", "x,y\n1,2\n2,4\n3,6\n"),
    ("demo_jet_x2_t_order5.json", "{\"equation\":\"x_prime=x^2+t\",\"point\":{\"x\":1,\"t\":0},\"order\":5,\"jet\":[1,1,2,6,26,150]}"),
    ("demo_result_report.txt", "Computation result report\nstatus=verified\n")
]

with Session(engine) as session:
    projects = session.exec(select(Project)).all()

    project = None
    for p in projects:
        if p.name == "Demo Neo N3 Anchoring Project":
            project = p
            break

    if project is None:
        project = Project(
            name="Demo Neo N3 Anchoring Project",
            client_name="Atri1979 Research Lab",
            description="Sample AI, dataset, jet and computation artifacts prepared for Neo N3 anchoring.",
            created_at=datetime.now().isoformat(timespec="seconds")
        )
        session.add(project)
        session.commit()
        session.refresh(project)

    for filename, content in files:
        existing_records = session.exec(select(Record)).all()
        already_exists = False

        for r in existing_records:
            if r.project_id == project.id and r.name == filename:
                already_exists = True
                break

        if already_exists:
            continue

        path = write_file(filename, content)
        digest = sha256_file(path)
        size = os.path.getsize(path)

        if "model_v1" in filename:
            artifact_name = "demo_ai_model"
            version = 1
            kind = "MODEL"
            metric_name = "accuracy"
            metric_value = "0.910"
            tags = "demo,ai,baseline,neo-ready"
        elif "model_v2" in filename:
            artifact_name = "demo_ai_model"
            version = 2
            kind = "MODEL"
            metric_name = "accuracy"
            metric_value = "0.943"
            tags = "demo,ai,improved,neo-ready"
        elif "dataset" in filename:
            artifact_name = "demo_training_dataset"
            version = 1
            kind = "DATASET"
            metric_name = "rows"
            metric_value = "3"
            tags = "demo,dataset,neo-ready"
        elif "jet" in filename:
            artifact_name = "demo_infinite_jet"
            version = 1
            kind = "JET"
            metric_name = "order"
            metric_value = "5"
            tags = "demo,jet,differential-algebra,neo-ready"
        else:
            artifact_name = "demo_computation_result"
            version = 1
            kind = "RESULT"
            metric_name = "verified"
            metric_value = "1"
            tags = "demo,result,neo-ready"

        record = Record(
            project_id=project.id,
            artifact_name=artifact_name,
            version=version,
            name=filename,
            kind=kind,
            sha256=digest,
            filename=filename,
            file_size_bytes=size,
            description="Seed demo artifact prepared for future Neo N3 blockchain anchoring.",
            metric_name=metric_name,
            metric_value=metric_value,
            status="APPROVED",
            tags=tags,
            created_at=datetime.now().isoformat(timespec="seconds")
        )

        session.add(record)
        session.commit()
        session.refresh(record)

        anchor = {
            "network": "Neo N3 TestNet",
            "registry": "AI Model and Research Proof Registry",
            "record_id": record.id,
            "project_id": project.id,
            "artifact_name": record.artifact_name,
            "version": record.version,
            "kind": record.kind,
            "sha256": record.sha256,
            "file_size_bytes": record.file_size_bytes,
            "created_at": record.created_at,
            "neo_txid": "",
            "status": "prepared_not_submitted"
        }

        anchor_path = os.path.join("data/anchors", f"neo_anchor_record_{record.id}.json")

        with open(anchor_path, "w", encoding="utf-8") as f:
            json.dump(anchor, f, indent=2)

print("DEMO DATA CREATED")
print("NEO ANCHOR JSON FILES CREATED IN data/anchors")
