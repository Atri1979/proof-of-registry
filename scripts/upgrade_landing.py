from pathlib import Path

path = Path("app/main.py")
text = path.read_text(encoding="utf-8")

if "/landing" not in text:
    route = r'''

@app.get("/landing", response_class=HTMLResponse)
def landing_page():
    body = """
<h1>AI Model and Research Proof Registry</h1>

<div class="box">
<h2>Commercial SaaS Concept</h2>
<p>
Proof Registry is a lightweight audit system for AI models, datasets,
scientific computations, research artifacts and mathematical jets.
</p>
<p>
It creates cryptographic SHA-256 proofs, stores project history,
tracks versions, metrics, statuses and generates audit certificates.
</p>
</div>

<div class="grid">
<div class="card">
<div class="small">Use case</div>
<div class="stat">AI</div>
<p>Track model versions, metrics and proof hashes.</p>
</div>

<div class="card">
<div class="small">Use case</div>
<div class="stat">R&D</div>
<p>Register research results and computation outputs.</p>
</div>

<div class="card">
<div class="small">Use case</div>
<div class="stat">Audit</div>
<p>Generate certificates and CSV audit reports.</p>
</div>

<div class="card">
<div class="small">Future</div>
<div class="stat">Web3</div>
<p>Prepared for blockchain anchoring on Neo N3.</p>
</div>
</div>

<br>

<div class="box">
<h2>Value Proposition</h2>
<table>
<tr><th>Problem</th><th>Solution</th></tr>
<tr>
<td>Client disputes which model was delivered.</td>
<td>Verify file identity using SHA-256 certificate.</td>
</tr>
<tr>
<td>AI project has many model versions.</td>
<td>Track artifact versions and metrics.</td>
</tr>
<tr>
<td>Research results need an audit trail.</td>
<td>Export CSV audit reports and JSON certificates.</td>
</tr>
<tr>
<td>Future blockchain proof is needed.</td>
<td>Current architecture already separates local proof from anchoring.</td>
</tr>
</table>
</div>

<div class="box">
<h2>Product Structure</h2>
<p><code>Project -> Artifact -> Version -> Metric -> Status -> Certificate</code></p>
<p>
This is a minimal commercial MVP suitable for AI consultants,
research teams, small labs and software houses.
</p>
</div>

<div class="box">
<h2>Demo</h2>
<p><a class="export" href="/">Open dashboard</a></p>
</div>
"""
    return page("AI Model and Research Proof Registry", body)
'''
    text = text + route

if 'href="/landing"' not in text:
    text = text.replace(
        '<p><a class="export" href="/search">Search Registry</a></p>',
        '<p><a class="export" href="/search">Search Registry</a> <a class="export" href="/landing">Product Landing Page</a></p>'
    )

path.write_text(text, encoding="utf-8")
print("OK landing page upgrade installed")
