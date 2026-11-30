import os
import markdown

md_path = os.path.join(os.path.dirname(__file__), "..", "PROJECT_REPORT.md")
html_path = os.path.join(os.path.dirname(__file__), "..", "PROJECT_REPORT.html")

with open(md_path, "r", encoding="utf-8") as f:
    text = f.read()

# Replace any markdown headers or text with clean page break anchors if needed
# Convert markdown using tables and code extensions
body_html = markdown.markdown(text, extensions=["tables", "fenced_code"])

full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>DBMS Capstone Project Report - ETCCMS304</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 15mm 16mm 18mm 16mm;
    @top-right {{
      content: "ETCCMS304: DBMS Capstone Project";
      font-family: Helvetica, Arial, sans-serif;
      font-size: 8pt;
      color: #64748b;
    }}
    @bottom-center {{
      content: "Page " counter(page);
      font-family: Helvetica, Arial, sans-serif;
      font-size: 8.5pt;
      color: #64748b;
    }}
  }}
  body {{
    font-family: Helvetica, Arial, sans-serif;
    line-height: 1.45;
    color: #1e293b;
    font-size: 10pt;
  }}
  h1 {{
    color: #0f172a;
    border-bottom: 2px solid #1e3a8a;
    padding-bottom: 4px;
    margin-top: 22px;
    margin-bottom: 8px;
    font-size: 13.5pt;
    font-weight: bold;
    text-transform: uppercase;
  }}
  h2 {{
    color: #1e3a8a;
    border-bottom: 1px solid #cbd5e1;
    padding-bottom: 3px;
    margin-top: 18px;
    margin-bottom: 6px;
    font-size: 11.5pt;
    font-weight: bold;
  }}
  h3 {{
    color: #334155;
    margin-top: 14px;
    margin-bottom: 4px;
    font-size: 10pt;
    font-weight: bold;
  }}
  p {{
    margin: 4px 0 6px 0;
    text-align: justify;
  }}
  li {{
    margin: 2px 0;
  }}
  ul, ol {{
    margin: 4px 0 8px 16px;
    padding: 0;
  }}
  table {{
    width: 100%;
    margin: 8px 0 12px 0;
    font-size: 8pt;
    border: 0.5pt solid #94a3b8;
  }}
  th, td {{
    border: 0.5pt solid #cbd5e1;
    padding: 4px 6px;
    text-align: left;
    vertical-align: top;
  }}
  th {{
    background-color: #f1f5f9;
    color: #0f172a;
    font-weight: bold;
  }}
  tr:nth-child(even) {{
    background-color: #f8fafc;
  }}
  pre {{
    font-family: Courier, monospace;
    font-size: 7.5pt;
    background-color: #f8fafc;
    color: #0f172a;
    border: 0.5pt solid #cbd5e1;
    padding: 6px 8px;
    margin: 6px 0;
    line-height: 1.25;
  }}
  code {{
    font-family: Courier, monospace;
    font-size: 8pt;
    background-color: #f1f5f9;
    color: #0369a1;
  }}
  pre code {{
    background-color: transparent;
    color: inherit;
  }}
  hr {{
    border: 0;
    height: 0.5pt;
    background: #cbd5e1;
    margin: 12px 0;
  }}
  .cover-page {{
    border: 2pt solid #1e3a8a;
    padding: 30px 20px;
    text-align: center;
    background: #ffffff;
    margin-top: 10px;
  }}
  .cover-inst {{
    font-size: 11pt;
    font-weight: bold;
    color: #475569;
    letter-spacing: 1.5px;
  }}
  .cover-title {{
    font-size: 17pt;
    font-weight: bold;
    color: #1e3a8a;
    margin: 14px 0 6px 0;
  }}
  .cover-subtitle {{
    font-size: 10.5pt;
    font-weight: bold;
    color: #64748b;
    margin-bottom: 14px;
  }}
  .cover-box {{
    width: 90%;
    margin: 20px auto;
    border: 1pt solid #cbd5e1;
    background: #f8fafc;
    padding: 12px 16px;
    text-align: left;
    font-size: 9.5pt;
    line-height: 1.7;
  }}
  .page-break {{
    page-break-after: always;
  }}
  @media print {{
    .no-print {{ display: none; }}
  }}
</style>
</head>
<body>

<div class="no-print" style="background:#e0e7ff; padding:10px 16px; border-radius:6px; margin-bottom:15px; display:flex; justify-content:space-between; align-items:center;">
  <span style="font-weight:bold; color:#3730a3; font-size:10pt;">[DOCUMENT] ETCCMS304 DBMS Capstone Project Submission Report</span>
  <button onclick="window.print()" style="background:#4338ca; color:white; border:none; padding:6px 14px; border-radius:4px; font-weight:bold; cursor:pointer; font-size:9pt;">Print / Save as PDF</button>
</div>

<div class="cover-page">
  <div class="cover-inst">DEPARTMENT OF COMPUTER SCIENCE &amp; ENGINEERING</div>
  <div class="cover-title">SMART CAMPUS RESOURCE &amp; LAB BOOKING SYSTEM</div>
  <div class="cover-subtitle">REAL-TIME DATABASE MANAGEMENT SYSTEMS CAPSTONE PROJECT</div>
  <hr style="width: 50%; border: 0; height: 1pt; background: #cbd5e1; margin: 12px auto;">
  
  <div class="cover-box">
    <table style="width: 100%; border: none; margin: 0; font-size: 9.5pt;">
      <tr>
        <td style="border:none; font-weight:bold; width:34%; color:#475569; padding:4px 0;">Submitted By:</td>
        <td style="border:none; font-weight:bold; color:#0f172a; font-size:10.5pt; padding:4px 0;">Rajvardhan Singh</td>
      </tr>
      <tr>
        <td style="border:none; font-weight:bold; color:#475569; padding:4px 0;">Roll Number:</td>
        <td style="border:none; font-weight:bold; color:#1e3a8a; font-size:10pt; padding:4px 0;">2501010132</td>
      </tr>
      <tr>
        <td style="border:none; font-weight:bold; color:#475569; padding:4px 0;">Course:</td>
        <td style="border:none; color:#1e293b; padding:4px 0;">B.Tech - Computer Science and Engineering</td>
      </tr>
      <tr>
        <td style="border:none; font-weight:bold; color:#475569; padding:4px 0;">Subject:</td>
        <td style="border:none; color:#1e293b; padding:4px 0;">Database Management System (DBMS)</td>
      </tr>
      <tr>
        <td style="border:none; font-weight:bold; color:#475569; padding:4px 0;">Academic Session:</td>
        <td style="border:none; color:#1e293b; padding:4px 0;">2026-2027</td>
      </tr>
      <tr>
        <td style="border:none; font-weight:bold; color:#475569; padding:4px 0;">Course Code:</td>
        <td style="border:none; color:#1e293b; padding:4px 0;">ETCCMS304 (Semester III)</td>
      </tr>
      <tr>
        <td style="border:none; font-weight:bold; color:#475569; padding:4px 0;">Course Outcomes:</td>
        <td style="border:none; color:#1e293b; padding:4px 0;">CO1 (ER &amp; Normalization), CO2 (Complex SQL), CO3 (ACID &amp; Security), CO4 (NoSQL)</td>
      </tr>
    </table>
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
