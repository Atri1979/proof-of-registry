from pathlib import Path

path = Path("app/main.py")
text = path.read_text(encoding="utf-8")

if "/neo" not in text:
    route = r'''

@app.get("/neo", response_class=HTMLResponse)
def neo_dashboard():
    anchor_dir = "data/anchors"
    os.makedirs(anchor_dir, exist_ok=True)

    files = [x for x in os.listdir(anchor_dir) if x.endswith(".json")]
    files = sorted(files)

    rows = ""

    for filename in files:
        full_path = os.path.join(anchor_dir, filename)

        try:
            import json
            with open(full_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            rows += f"""
<tr>
<td>{esc(data.get("record_id", ""))}</td>
<td>{esc(data.get("artifact_name", ""))}</td>
<td><span class="version">v{esc(data.get("version", ""))}</span></td>
<td><span class="badge">{esc(data.get("kind", ""))}</span></td>
<td><code>{esc(data.get("sha256", ""))}</code></td>
<td>{esc(data.get("network", ""))}</td>
<td>{esc(data.get("status", ""))}</td>
<td>{esc(data.get("neo_txid", ""))}</td>
</tr>
"""
        except Exception:
            rows += f"""
<tr>
<td colspan="8">Could not read {esc(filename)}</td>
</tr>
"""

    body = f"""
<h1>Neo N3 Anchoring Dashboard</h1>
<p><a href="/">back to dashboard</a></p>

<div class="box">
<h2>Purpose</h2>
<p>
This page shows local Neo N3 anchor payloads prepared from registered proof records.
They are not yet real blockchain transactions. The next step is to deploy a Neo N3
smart contract and submit each SHA-256 digest on TestNet.
</p>
</div>

<div class="box">
<h2>Prepared Neo N3 Anchors</h2>
<table>
<tr>
<th>Record ID</th>
<th>Artifact</th>
<th>Version</th>
<th>Kind</th>
<th>SHA-256</th>
<th>Network</th>
<th>Status</th>
<th>Neo TXID</th>
</tr>
{rows}
</table>
</div>
"""
    return page("Neo N3 Anchoring", body)
'''
    text = text + route

if 'href="/neo"' not in text:
    text = text.replace(
        '<a class="export" href="/tags">Tags</a>',
        '<a class="export" href="/tags">Tags</a> <a class="export" href="/neo">Neo N3 Anchors</a>'
    )

path.write_text(text, encoding="utf-8")
print("OK Neo anchor dashboard installed")
