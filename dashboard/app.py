"""
SMART CAMPUS RESOURCE & LAB BOOKING SYSTEM (ETCCMS304)
ENHANCEMENT: Live Interactive Demonstration Dashboard Server
Zero-Dependency Python Web Server (uses standard library http.server + sqlite3 + pymongo)
"""

import http.server
import socketserver
import json
import os
import sys
import urllib.parse

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

from engine.db_manager import get_db_connection, demonstrate_sqli_defense, check_interval_availability
from engine.concurrency_simulator import simulate_concurrency_challenge

PORT = 8080

class DashboardHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/" or path == "/index.html":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            template_path = os.path.join(os.path.dirname(__file__), "templates", "index.html")
            with open(template_path, "r", encoding="utf-8") as f:
                self.wfile.write(f.read().encode("utf-8"))
            return

        elif path == "/api/resources":
            self.send_json(self.get_resources())
            return

        elif path == "/api/kpis":
            self.send_json(self.get_kpis())
            return

        elif path == "/api/department-summary":
            self.send_json(self.get_dept_summary())
            return

        elif path == "/api/query/window-ranking":
            self.send_json(self.get_window_rankings())
            return

        elif path == "/api/query/turnaround-buffer":
            self.send_json(self.get_turnaround_buffer())
            return

        elif path == "/api/mongo-analytics":
            self.send_json(self.get_mongo_analytics())
            return

        elif path.startswith("/static/"):
            super().do_GET()
            return

        self.send_error(404, "Endpoint not found")

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        length = int(self.headers.get("Content-Length", 0))
        post_data = self.rfile.read(length) if length > 0 else b"{}"

        try:
            body = json.loads(post_data.decode("utf-8"))
        except Exception:
            body = {}

        if path == "/api/test/concurrency":
            res = simulate_concurrency_challenge()
            self.send_json({"status": "SUCCESS", "results": res})
            return

        elif path == "/api/test/sqli":
            payload = body.get("payload", "admin.central@campus.edu.in' OR '1'='1' --")
            res = demonstrate_sqli_defense(payload)
            self.send_json(res)
            return

        elif path == "/api/check-availability":
            res_id = body.get("resource_id", 1)
            s_time = body.get("start_time", "2026-12-01 10:00:00")
            e_time = body.get("end_time", "2026-12-01 12:00:00")
            avail, reason = check_interval_availability(res_id, s_time, e_time)
            self.send_json({"is_available": avail, "reason": reason})
            return

        self.send_error(404, "Endpoint not found")

    def send_json(self, data):
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data, default=str).encode("utf-8"))

    # Data Extractors
    def get_kpis(self):
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM resources")
        total_resources = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM bookings")
        total_bookings = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM users")
        total_users = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM maintenance_records WHERE status = 'RESOLVED'")
        resolved_maint = cur.fetchone()[0]
        conn.close()
        return {
            "total_resources": total_resources,
            "total_bookings": total_bookings,
            "total_users": total_users,
            "resolved_maint": resolved_maint,
            "system_rows": 276
        }

    def get_resources(self):
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT resource_id, resource_tag, resource_name, resource_category,
                   building, room_number, seating_capacity, controlling_dept, operational_availability
            FROM vw_current_available_resources
            ORDER BY resource_id;
        """)
        rows = [dict(r) for r in cur.fetchall()]
        conn.close()
        return rows

    def get_dept_summary(self):
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM vw_department_utilization_summary ORDER BY total_hours_consumed DESC;")
        rows = [dict(r) for r in cur.fetchall()]
        conn.close()
        return rows

    def get_window_rankings(self):
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT 
                rt.category,
                r.resource_tag,
                r.resource_name,
                ROUND(SUM((JULIANDAY(b.end_time) - JULIANDAY(b.start_time)) * 24.0), 2) AS total_hours_booked,
                DENSE_RANK() OVER (
                    PARTITION BY rt.category 
                    ORDER BY SUM((JULIANDAY(b.end_time) - JULIANDAY(b.start_time)) * 24.0) DESC
                ) AS rank_in_cat,
                RANK() OVER (
                    ORDER BY SUM((JULIANDAY(b.end_time) - JULIANDAY(b.start_time)) * 24.0) DESC
                ) AS campus_rank
            FROM resources r
            JOIN resource_types rt ON r.type_id = rt.type_id
            JOIN bookings b ON r.resource_id = b.resource_id
            WHERE b.status IN ('COMPLETED', 'APPROVED', 'IN_USE')
            GROUP BY r.resource_id, rt.category, r.resource_tag, r.resource_name
            ORDER BY campus_rank ASC
            LIMIT 10;
        """)
        rows = [dict(r) for r in cur.fetchall()]
        conn.close()
        return rows

    def get_turnaround_buffer(self):
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT 
                b.booking_reference,
                b.start_time,
                b.end_time,
                LAG(b.end_time, 1) OVER (ORDER BY b.start_time) AS prev_booking_end,
                ROUND((JULIANDAY(b.start_time) - JULIANDAY(LAG(b.end_time, 1) OVER (ORDER BY b.start_time))) * 24.0, 2) AS buffer_hours
            FROM bookings b
            WHERE b.resource_id = 1 AND b.status IN ('COMPLETED', 'APPROVED', 'IN_USE')
            ORDER BY b.start_time DESC
            LIMIT 8;
        """)
        rows = [dict(r) for r in cur.fetchall()]
        conn.close()
        return rows

    def get_mongo_analytics(self):
        try:
            from pymongo import MongoClient
            client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=2000)
            db = client["campus_dbms"]
            pipeline = [
                {"$match": {"maintenance_event.status": {"$in": ["RESOLVED", "IN_PROGRESS", "SCHEDULED"]}}},
                {
                    "$group": {
                        "_id": {
                            "category": "$category",
                            "issue_type": "$maintenance_event.issue_type"
                        },
                        "incident_count": {"$sum": 1},
                        "total_cost": {"$sum": "$maintenance_event.cost_inr"},
                        "avg_cost": {"$avg": "$maintenance_event.cost_inr"}
                    }
                },
                {"$sort": {"total_cost": -1}}
            ]
            results = []
            for doc in db.equipment_maintenance_telemetry.aggregate(pipeline):
                results.append({
                    "category": doc["_id"]["category"],
                    "issue_type": doc["_id"]["issue_type"],
                    "count": doc["incident_count"],
                    "total_cost": round(doc["total_cost"], 2),
                    "avg_cost": round(doc["avg_cost"], 2)
                })
            client.close()
            return {"connected": True, "data": results}
        except Exception as e:
            return {"connected": False, "error": str(e), "data": []}

def run_server():
    server_address = ("127.0.0.1", PORT)
    httpd = socketserver.TCPServer(server_address, DashboardHandler)
    print(f"[*] Smart Campus Demonstration Portal LIVE at: http://127.0.0.1:{PORT}")
    print("[*] Press Ctrl+C to terminate.")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[*] Server shutdown.")
        httpd.server_close()

if __name__ == "__main__":
    run_server()
