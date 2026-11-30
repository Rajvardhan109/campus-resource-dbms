import os

md_path = os.path.join(os.path.dirname(__file__), "..", "PROJECT_REPORT.md")
html_path = os.path.join(os.path.dirname(__file__), "..", "PROJECT_REPORT.html")

with open(md_path, "r", encoding="utf-8") as f:
    text = f.read()

html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>DBMS Capstone Project Report - ETCCMS304</title>
<style>
  @page { size: A4; margin: 18mm; }
  body { font-family: 'Segoe UI', Arial, sans-serif; line-height: 1.6; color: #1e293b; max-width: 900px; margin: auto; padding: 25px; }
  h1 { color: #0f172a; border-bottom: 3px solid #2563eb; padding-bottom: 8px; margin-top: 28px; font-size: 22px; }
  h2 { color: #1e3a8a; border-bottom: 1px solid #cbd5e1; padding-bottom: 6px; margin-top: 24px; font-size: 17px; }
  h3 { color: #1e293b; margin-top: 16px; font-size: 14px; }
  table { width: 100%; border-collapse: collapse; margin: 15px 0; font-size: 12px; }
  th, td { border: 1px solid #cbd5e1; padding: 7px 10px; text-align: left; }
  th { background-color: #f1f5f9; color: #0f172a; font-weight: 600; }
  tr:nth-child(even) { background-color: #f8fafc; }
  pre, code { font-family: Consolas, 'Courier New', monospace; font-size: 11px; background-color: #0f172a; color: #38bdf8; padding: 10px; border-radius: 6px; overflow-x: auto; }
  p, li { font-size: 13px; text-align: justify; }
  .cover-page { border: 3px double #2563eb; padding: 35px; text-align: center; margin-bottom: 35px; background: #f8fafc; border-radius: 8px; }
  .cover-title { font-size: 24px; font-weight: 800; color: #1e3a8a; margin: 14px 0; }
  .cover-subtitle { font-size: 15px; font-weight: 600; color: #475569; margin-bottom: 20px; }
  .cover-meta { margin-top: 25px; font-size: 13px; color: #334155; line-height: 1.8; }
  @media print {
    body { padding: 0; }
    .no-print { display: none; }
    .page-break { page-break-after: always; }
  }
</style>
</head>
<body>

<div class="no-print" style="background:#e0e7ff; padding:12px; border-radius:8px; margin-bottom:20px; display:flex; justify-content:space-between; align-items:center;">
  <span style="font-weight:600; color:#3730a3;">📄 Printable DBMS Capstone Project Report</span>
  <button onclick="window.print()" style="background:#4338ca; color:white; border:none; padding:8px 16px; border-radius:6px; font-weight:bold; cursor:pointer;">🖨️ Print / Save as PDF</button>
</div>

<div class="cover-page">
  <div style="font-size: 13px; font-weight: 700; color: #64748b; letter-spacing: 1px;">DEPARTMENT OF COMPUTER SCIENCE & ENGINEERING</div>
  <div class="cover-title">SMART CAMPUS RESOURCE & LAB BOOKING SYSTEM</div>
  <div class="cover-subtitle">REAL-TIME DATABASE MANAGEMENT SYSTEMS CAPSTONE PROJECT</div>
  <hr style="width: 60%; border: 0; height: 1px; background: #cbd5e1; margin: 18px auto;">
  <div class="cover-meta">
    <strong>Course Code:</strong> Database Management Systems (ETCCMS304)<br>
    <strong>Academic Program:</strong> B.Tech. Computer Science & Engineering / Data Science / Cyber Security<br>
    <strong>Semester:</strong> III &nbsp;|&nbsp; <strong>Academic Year:</strong> 2026–2027<br><br>
    <strong>Submitted by:</strong><br>
    <span style="font-size:15px; font-weight:bold; color:#0f172a;">Rajvardhan Singh</span><br>
    Email: rajvardhan9875@gmail.com
  </div>
</div>

<div class="page-break"></div>
<div id="content">
"""

in_code = False
in_table = False

for line in text.split("\n"):
    if line.startswith("```"):
        if in_code:
            html += "</pre>\n"
            in_code = False
        else:
            html += "<pre>"
            in_code = True
    elif in_code:
        html += line.replace("<", "&lt;").replace(">", "&gt;") + "\n"
    elif line.startswith("# "):
        html += f"<h1>{line[2:]}</h1>\n"
    elif line.startswith("## "):
        html += f"<h2>{line[3:]}</h2>\n"
    elif line.startswith("### "):
        html += f"<h3>{line[4:]}</h3>\n"
    elif line.strip() == "---":
        html += '<hr style="border:0; height:1px; background:#cbd5e1; margin:20px 0;">\n'
    elif line.startswith("- "):
        html += f"<li>{line[2:]}</li>\n"
    elif line.startswith("|") and "---" not in line:
        cols = [c.strip() for c in line.split("|")[1:-1]]
        html += "<tr>" + "".join(f"<td>{c}</td>" for c in cols) + "</tr>\n"
    elif line.strip():
        html += f"<p>{line}</p>\n"

html += """
</div>
</body>
</html>
"""

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html)

print("Generated PROJECT_REPORT.html successfully")
