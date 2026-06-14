from pathlib import Path

path = Path("app/main.py")
text = path.read_text(encoding="utf-8")

if "/health" not in text:
    route = r'''

@app.get("/health")
def health_check():
    with Session(engine) as session:
        project_count = len(session.exec(select(Project)).all())
        record_count = len(session.exec(select(Record)).all())

    return {
        "status": "ok",
        "app": "Proof Registry",
        "projects": project_count,
        "records": record_count,
        "proof_algorithm": "SHA-256"
    }


@app.get("/api/summary")
def api_summary():
    with Session(engine) as session:
        projects = session.exec(select(Project)).all()
        records = session.exec(select(Record)).all()

    artifact_keys = set()
    metric_count = 0
    status_counts = {}

    for r in records:
        artifact_keys.add(str(r.project_id) + "::" + (r.artifact_name or r.name))

        if r.metric_name and r.metric_value:
            metric_count += 1

        status = getattr(r, "status", "DRAFT")
        status_counts[status] = status_counts.get(status, 0) + 1

    return {
        "product": "AI Model and Research Proof Registry",
        "structure": "Project -> Artifact -> Version -> Metric -> Status -> Certificate",
        "counts": {
            "projects": len(projects),
            "artifacts": len(artifact_keys),
            "versions": len(records),
            "metrics": metric_count
        },
        "status_counts": status_counts,
        "features": [
            "SHA-256 proof registration",
            "project dashboard",
            "artifact versioning",
            "metrics tracking",
            "status workflow",
            "version comparison",
            "HTML certificates",
            "JSON certificates",
            "CSV audit export",
            "search",
            "landing page",
            "health check",
            "API summary"
        ]
    }
'''
    text = text + route

if 'href="/health"' not in text:
    text = text.replace(
        '<a class="export" href="/landing">Product Landing Page</a>',
        '<a class="export" href="/landing">Product Landing Page</a> <a class="export" href="/health">Health</a> <a class="export" href="/api/summary">API Summary</a>'
    )

path.write_text(text, encoding="utf-8")
print("OK health and API summary upgrade installed")
