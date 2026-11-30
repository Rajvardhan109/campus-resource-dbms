import os

build_script_path = os.path.join(os.path.dirname(__file__), "build_15_page_pdf.py")

with open(build_script_path, "r", encoding="utf-8") as f:
    code = f.read()

img_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "docs", "images")).replace("\\", "/")
eer_img = f"{img_dir}/eer_diagram.png"
conc_img = f"{img_dir}/concurrency_timeline.png"
term_img = f"{img_dir}/terminal_test_suite_ss.png"
dash_img = f"{img_dir}/dashboard_overview_ss.png"

# 1. Embed EER diagram in Page 6
eer_replacement = f'''<div style="text-align:center; margin:4px 0;">
  <img src="{eer_img}" style="width:100%; max-height:200px; border:0.5pt solid #cbd5e1; border-radius:2px;">
  <div style="font-size:7.5pt; color:#64748b; font-weight:bold; margin-top:2px;">Figure 2.1: Extended Entity-Relationship (EER) Conceptual Architecture</div>
</div>'''

# Target block on Page 6
target_ascii_eer = """    <pre>
                        +----------------------------+
                        |          RESOURCE          |
                        | (Generalized Superclass)   |
                        | PK: resource_id            |
                        | UK: resource_tag           |
                        +--------------+-------------+
                                       |
                                     ( d )  Disjoint, Total
                                    /     \\
                                   /       \\
                                  v         v
        +---------------------------+     +---------------------------+
        |      PHYSICAL_SPACE       |     |     MOVABLE_EQUIPMENT     |
        |  (Specialized Subclass)   |     |  (Specialized Subclass)   |
        |---------------------------|     |---------------------------|
        | seating_capacity (int)    |     | serial_number (string)    |
        | workstation_count (int)   |     | battery_operated (bool)   |
        | is_air_conditioned (bool) |     | storage_locker_id (int)   |
        +---------------------------+     +---------------------------+
    </pre>"""

if target_ascii_eer in code:
    code = code.replace(target_ascii_eer, eer_replacement)
    print("Embedded EER diagram successfully!")
else:
    print("Warning: target_ascii_eer not matched exactly.")

# 2. Embed Concurrency timeline in Page 13
conc_replacement = f'''<div style="text-align:center; margin:4px 0;">
  <img src="{conc_img}" style="width:100%; max-height:140px; border:0.5pt solid #cbd5e1; border-radius:2px;">
  <div style="font-size:7.5pt; color:#64748b; font-weight:bold; margin-top:2px;">Figure 5.1: Two-Session Concurrency &amp; Locking Timeline on Turing Lab-305</div>
</div>'''

target_conc_pre = """    <pre>
[SESSION_1] >>> Transaction BEGIN IMMEDIATE requested for slot (10:00 to 12:00)
[SESSION_2] >>> Transaction BEGIN IMMEDIATE requested for slot (11:00 to 13:00)
[SESSION_1] [COMMIT SUCCESS] Reservation locked and confirmed (62.9ms)!
[SESSION_2] [ABORT &amp; ROLLBACK] Blocked by trigger: COLLISION ERROR: 
            Resource is already booked for an overlapping time interval. (67.4ms)

[SESSION_3] Testing Adjacent Request: 12:00 to 14:00 on Lab-305...
[SESSION_3] [COMMIT SUCCESS] Adjacent slot 12:00-14:00 successfully booked!
    </pre>"""

if target_conc_pre in code:
    code = code.replace(target_conc_pre, conc_replacement)
    print("Embedded Concurrency Timeline successfully!")
else:
    print("Warning: target_conc_pre not matched exactly.")

# 3. Embed Screenshots table in Page 15
ss_replacement = f'''<h2>2. Live Demonstration Portal &amp; Test Suite Verification Screenshots</h2>
<table style="width:100%; border:none; margin:3px 0;">
  <tr>
    <td style="width:50%; border:none; text-align:center; padding:2px;">
      <img src="{term_img}" style="width:98%; border:0.5pt solid #cbd5e1; border-radius:2px;">
      <div style="font-size:6.8pt; color:#64748b; font-weight:bold; margin-top:1px;">Screenshot 7.1: Master Verification Suite (Terminal)</div>
    </td>
    <td style="width:50%; border:none; text-align:center; padding:2px;">
      <img src="{dash_img}" style="width:98%; border:0.5pt solid #cbd5e1; border-radius:2px;">
      <div style="font-size:6.8pt; color:#64748b; font-weight:bold; margin-top:1px;">Screenshot 7.2: Live Demonstration Dashboard (Web UI)</div>
    </td>
  </tr>
</table>'''

target_p15_text = """    <h2>2. Live Interactive Demonstration Portal Enhancement</h2>
    <p style="font-size:8.5pt;">
      A zero-dependency Python web application (<code>dashboard/app.py</code>) running on port 8080 allows examiners to test the system live with one click:
    </p>
    <ul>
      <li><strong>Interactive Concurrency Trigger:</strong> Real-time race condition execution visualizer.</li>
      <li><strong>SQLi Attack Sandbox:</strong> Side-by-side comparison of string concatenation vs parameterized security.</li>
      <li><strong>MongoDB Live Feeds:</strong> Real-time hardware downtime analytics loaded from local MongoDB.</li>
    </ul>"""

if target_p15_text in code:
    code = code.replace(target_p15_text, ss_replacement)
    print("Embedded Screenshots Table successfully!")
else:
    print("Warning: target_p15_text not matched exactly.")

with open(build_script_path, "w", encoding="utf-8") as f:
    f.write(code)

print("build_15_page_pdf.py updated successfully.")
