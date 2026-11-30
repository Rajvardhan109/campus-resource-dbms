import os
import markdown

md_path = os.path.join(os.path.dirname(__file__), "..", "PROJECT_REPORT.md")
html_path = os.path.join(os.path.dirname(__file__), "..", "PROJECT_REPORT.html")

with open(md_path, "r", encoding="utf-8") as f:
    text = f.read()

# Convert markdown using tables and code extensions
body_html = markdown.markdown(text, extensions=["tables", "fenced_code"])

full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>DBMS Capstone Project Report - ETCCMS304</title>
<style>
  @page {{
    size: A4;
    margin: 16mm 18mm 18mm 18mm;
    @bottom-center {{
      content: counter(page);
    }}
  }}
  body {{
    font-family: 'Times New Roman', Times, serif;
    line-height: 1.5;
    color: #111827;
    max-width: 850px;
    margin: auto;
    padding: 20px;
  }}
  h1 {{
    font-family: 'Segoe UI', Arial, sans-serif;
    color: #0f172a;
    border-bottom: 2.5px solid #1e3a8a;
    padding-bottom: 6px;
    margin-top: 30px;
    font-size: 20px;
    text-transform: uppercase;
  }}
  h2 {{
    font-family: 'Segoe UI', Arial, sans-serif;
    color: #1e3a8a;
    border-bottom: 1px solid #cbd5e1;
    padding-bottom: 4px;
    margin-top: 24px;
    font-size: 16px;
  }}
  h3 {{
    font-family: 'Segoe UI', Arial, sans-serif;
    color: #334155;
    margin-top: 18px;
    font-size: 14px;
  }}
  p, li {{
    font-size: 13px;
    text-align: justify;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 16px 0;
    font-size: 11px;
    font-family: 'Segoe UI', Arial, sans-serif;
  }}
  th, td {{
    border: 1px solid #94a3b8;
    padding: 6px 9px;
    text-align: left;
    vertical-align: top;
  }}
  th {{
    background-color: #f1f5f9;
    color: #0f172a;
    font-weight: 700;
  }}
  tr:nth-child(even) {{
    background-color: #f8fafc;
  }}
  pre {{
    font-family: 'Consolas', 'Courier New', monospace;
    font-size: 10.5px;
    background-color: #f8fafc;
    color: #0f172a;
    border: 1px solid #cbd5e1;
    padding: 10px;
    border-radius: 4px;
    overflow-x: auto;
    line-height: 1.4;
  }}
  code {{
    font-family: 'Consolas', monospace;
    font-size: 11px;
    background-color: #f1f5f9;
    padding: 1px 4px;
    border-radius: 3px;
    color: #0369a1;
  }}
  pre code {{
    background-color: transparent;
    padding: 0;
    color: inherit;
  }}
  .cover-page {{
    border: 3px double #1e3a8a;
    padding: 40px 30px;
    text-align: center;
    margin-bottom: 30px;
    background: #ffffff;
    border-radius: 4px;
  }}
  .cover-inst {{
    font-size: 13px;
    font-weight: 800;
    color: #475569;
    letter-spacing: 1.5px;
    font-family: 'Segoe UI', Arial, sans-serif;
  }}
  .cover-title {{
    font-size: 22px;
    font-weight: 800;
    color: #1e3a8a;
    margin: 18px 0 8px 0;
    font-family: 'Segoe UI', Arial, sans-serif;
  }}
  .cover-subtitle {{
    font-size: 14px;
    font-weight: 600;
    color: #64748b;
    margin-bottom: 20px;
    font-family: 'Segoe UI', Arial, sans-serif;
  }}
  .cover-meta {{
    margin-top: 30px;
    font-size: 13px;
    color: #1e293b;
    line-height: 1.9;
  }}
  .page-break {{
    page-break-after: always;
    break-after: page;
  }}
  @media print {{
    body {{ padding: 0; max-width: 100%; }}
    .no-print {{ display: none; }}
  }}
</style>
</head>
<body>

<div class="no-print" style="background:#e0e7ff; padding:12px 18px; border-radius:6px; margin-bottom:20px; display:flex; justify-content:space-between; align-items:center; font-family:'Segoe UI',sans-serif;">
  <span style="font-weight:600; color:#3730a3;">📄 ETCCMS304 DBMS Capstone Project Submission Report</span>
  <button onclick="window.print()" style="background:#4338ca; color:white; border:none; padding:7px 16px; border-radius:5px; font-weight:bold; cursor:pointer;">🖨️ Print / Save as PDF</button>
</div>

<div class="cover-page">
  <div class="cover-inst">DEPARTMENT OF COMPUTER SCIENCE &amp; ENGINEERING</div>
  <div class="cover-title">SMART CAMPUS RESOURCE &amp; LAB BOOKING SYSTEM</div>
  <div class="cover-subtitle">REAL-TIME DATABASE MANAGEMENT SYSTEMS CAPSTONE PROJECT (ETCCMS304)</div>
  <hr style="width: 50%; border: 0; height: 1.5px; background: #cbd5e1; margin: 18px auto;">
  <div class="cover-meta">
    <strong>Academic Degree:</strong> Bachelor of Technology (B.Tech.)<br>
    <strong>Specialization:</strong> Computer Science &amp; Engineering / Cyber Security / Data Science<br>
    <strong>Semester:</strong> III &nbsp;|&nbsp; <strong>Academic Year:</strong> 2026–2027<br><br>
    <strong>Submitted by:</strong><br>
    <span style="font-size:16px; font-weight:bold; color:#0f172a; font-family:'Segoe UI', Arial, sans-serif;">Rajvardhan Singh</span><br>
    Institutional Email: <code>rajvardhan9875@gmail.com</code><br><br>
    <strong>Curriculum Outcomes Addressed:</strong> CO1 (Relational Design &amp; Normalization), CO2 (Complex SQL &amp; Optimization),<br>
    CO3 (ACID, Concurrency &amp; Security), CO4 (NoSQL Document Store &amp; Polyglot Persistence)
  </div>
</div>

<div class="page-break"></div>

<div class="report-content">
{body_html}
</div>

</body>
</html>
"""

with open(html_path, "w", encoding="utf-8") as f:
    f.write(full_html)

print("Generated enhanced PROJECT_REPORT.html successfully")
