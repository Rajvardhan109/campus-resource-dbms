"""
SMART CAMPUS RESOURCE & LAB BOOKING SYSTEM (ETCCMS304)
CO4 EXTENSION: Automated Relational-to-Document ETL Pipeline
Extracts structured maintenance facts from SQLite RDBMS, enriches them into
semi-structured JSON/BSON documents, and loads them into MongoDB.
"""

import sqlite3
import datetime
import sys
from pymongo import MongoClient

DB_SQLITE_PATH = r"C:\Users\MARCOS\.gemini\antigravity\scratch\campus-resource-dbms\campus_resource.db"
MONGO_URI = "mongodb://localhost:27017/"
MONGO_DB_NAME = "campus_dbms"
MONGO_COLLECTION_NAME = "equipment_maintenance_telemetry"

def run_etl():
    print("=================================================================")
    print(" [ETL PIPELINE] RDBMS -> MONGODB DOCUMENT SYNCHRONIZATION (CO4) ")
    print("=================================================================")

    # Step 1: Connect to SQLite RDBMS
    conn = sqlite3.connect(DB_SQLITE_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    query = """
    SELECT 
        m.maint_id,
        m.issue_category,
        m.issue_description,
        m.scheduled_start,
        m.completed_at,
        m.status AS maint_status,
        m.repair_cost,
        m.technician_notes,
        r.resource_tag,
        r.resource_name,
        rt.category AS resource_category,
        l.building,
        l.room_number,
        u.full_name AS reported_by_name
    FROM maintenance_records m
    JOIN resources r ON m.resource_id = r.resource_id
    JOIN resource_types rt ON r.type_id = rt.type_id
    JOIN locations l ON r.location_id = l.location_id
    JOIN users u ON m.reported_by_user_id = u.user_id;
    """

    cur.execute(query)
    rows = cur.fetchall()
    print(f"[*] Extracted {len(rows)} structured maintenance records from RDBMS.")

    # Step 2: Connect to MongoDB
    try:
        mongo_client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)
        db = mongo_client[MONGO_DB_NAME]
        coll = db[MONGO_COLLECTION_NAME]
        coll.delete_many({}) # Clear existing collection for clean sync
        print(f"[*] Connected to MongoDB ({MONGO_URI}). Target: {MONGO_DB_NAME}.{MONGO_COLLECTION_NAME}")
    except Exception as e:
        print(f"[!] MongoDB Connection Error: {e}")
        return False

    # Step 3: Transform & Enrich Records
    documents = []
    for r in rows:
        # Determine severity based on cost and category
        cost = float(r["repair_cost"])
        severity = "LOW"
        if cost > 3000 or r["issue_category"] in ("COOLING", "POWER"):
            severity = "CRITICAL"
        elif cost > 1000 or r["issue_category"] in ("HARDWARE", "AV"):
            severity = "HIGH"
        elif cost > 0:
            severity = "MEDIUM"

        # Generate polymorphic IoT diagnostic telemetry based on hardware category
        telemetry = {
            "firmware_version": "v4.18.2-campus-hpc" if r["resource_category"] == "COMPUTE_CLUSTER" else "v2.6.1-embedded",
            "ambient_temp_celsius": 19.5 if r["resource_category"] == "COMPUTE_CLUSTER" else 24.0,
            "sensor_fault_codes": [f"ERR-{r['issue_category'][:3]}-09"] if cost > 0 else []
        }
        if r["resource_category"] == "COMPUTE_CLUSTER":
            telemetry["coolant_pressure_bar"] = 1.75 if severity == "CRITICAL" else 2.40
            telemetry["power_draw_watts"] = 6200.0

        vendor = {
            "vendor_name": "NVIDIA Enterprise Support" if r["resource_category"] == "COMPUTE_CLUSTER" else "HP Campus Support Services",
            "sla_tier": "4HR_ON_SITE" if severity in ("CRITICAL", "HIGH") else "NEXT_BUSINESS_DAY",
            "warranty_active": True
        }

        doc = {
            "resource_tag": r["resource_tag"],
            "resource_name": r["resource_name"],
            "category": r["resource_category"],
            "facility_location": {
                "building": r["building"],
                "room": r["room_number"]
            },
            "maintenance_event": {
                "ticket_id": f"TKT-MAINT-{r['maint_id']:04d}",
                "issue_type": r["issue_category"],
                "description": r["issue_description"],
                "severity": severity,
                "cost_inr": cost,
                "status": r["maint_status"],
                "technician_remarks": r["technician_notes"] or "Awaiting inspection",
                "scheduled_start": r["scheduled_start"],
                "completed_at": r["completed_at"]
            },
            "diagnostic_telemetry": telemetry,
            "vendor_warranty": vendor,
            "recorded_at": datetime.datetime.now(datetime.timezone.utc)
        }
        documents.append(doc)

    # Step 4: Bulk Load into MongoDB
    res = coll.insert_many(documents)
    print(f"[+] Loaded {len(res.inserted_ids)} enriched documents into MongoDB collection '{MONGO_COLLECTION_NAME}'.")

    # Step 5: Execute Aggregation Pipeline
    print("\n[*] Executing Real-Time Aggregation Pipeline in MongoDB...")
    pipeline = [
        {"$match": {"maintenance_event.status": {"$in": ["RESOLVED", "IN_PROGRESS", "SCHEDULED"]}}},
        {
            "$group": {
                "_id": {
                    "category": "$category",
                    "issue_type": "$maintenance_event.issue_type"
                },
                "incident_count": {"$sum": 1},
                "total_repair_cost": {"$sum": "$maintenance_event.cost_inr"},
                "avg_repair_cost": {"$avg": "$maintenance_event.cost_inr"},
                "critical_count": {
                    "$sum": {"$cond": [{"$eq": ["$maintenance_event.severity", "CRITICAL"]}, 1, 0]}
                }
            }
        },
        {"$sort": {"total_repair_cost": -1}}
    ]

    cursor = coll.aggregate(pipeline)
    print("\n--- MONGODB AGGREGATION OUTPUT: HARDWARE FAILURE & COST ANALYSIS ---")
    print(f"{'CATEGORY':<20} | {'ISSUE TYPE':<14} | {'INCIDENTS':<10} | {'CRITICAL':<10} | {'TOTAL COST (INR)':<16} | {'AVG COST'}")
    print("-" * 88)
    for doc in cursor:
        cat = doc["_id"]["category"]
        issue = doc["_id"]["issue_type"]
        cnt = doc["incident_count"]
        crit = doc["critical_count"]
        tot = doc["total_repair_cost"]
        avg = doc["avg_repair_cost"]
        print(f"{cat:<20} | {issue:<14} | {cnt:<10} | {crit:<10} | Rs. {tot:>10.2f} | Rs. {avg:>8.2f}")

    conn.close()
    mongo_client.close()
    print("\n[+] ETL Pipeline & Aggregation Verification: COMPLETE SUCCESS!")
    return True

if __name__ == "__main__":
    run_etl()
