/**
 * SMART CAMPUS RESOURCE & LAB BOOKING SYSTEM (ETCCMS304)
 * MONGODB DOCUMENT SCHEMA MODELS & VALIDATORS (CO4 Extension)
 * Demonstrating Semi-Structured Document Modeling for IoT Telemetry & Maintenance
 */

// MongoDB Schema Validation using JSON Schema (mongosh command)
use campus_dbms;

db.createCollection("equipment_maintenance_telemetry", {
  validator: {
    $jsonSchema: {
      bsonType: "object",
      required: ["resource_tag", "category", "maintenance_event", "diagnostic_telemetry"],
      properties: {
        resource_tag: {
          bsonType: "string",
          description: "Unique resource code (e.g., RES-HPC-201, RES-LAB-305)"
        },
        resource_name: {
          bsonType: "string"
        },
        category: {
          enum: ["COMPUTE_CLUSTER", "LAB_SPACE", "PORTABLE_EQUIPMENT", "SEMINAR_HALL"],
          description: "Resource hardware classification"
        },
        maintenance_event: {
          bsonType: "object",
          required: ["ticket_id", "issue_type", "severity", "cost_inr", "status"],
          properties: {
            ticket_id: { bsonType: "string" },
            issue_type: { bsonType: "string" },
            severity: { enum: ["LOW", "MEDIUM", "HIGH", "CRITICAL"] },
            cost_inr: { bsonType: ["double", "int", "decimal"] },
            status: { enum: ["SCHEDULED", "IN_PROGRESS", "RESOLVED"] },
            technician_remarks: { bsonType: "string" }
          }
        },
        diagnostic_telemetry: {
          bsonType: "object",
          description: "Polymorphic sensor data varying by equipment type",
          properties: {
            firmware_version: { bsonType: "string" },
            ambient_temp_celsius: { bsonType: ["double", "int"] },
            coolant_pressure_bar: { bsonType: ["double", "int"] },
            power_draw_watts: { bsonType: ["double", "int"] },
            sensor_fault_codes: {
              bsonType: "array",
              items: { bsonType: "string" }
            }
          }
        },
        vendor_warranty: {
          bsonType: "object",
          properties: {
            vendor_name: { bsonType: "string" },
            sla_tier: { bsonType: "string" },
            contract_expiry: { bsonType: "date" }
          }
        },
        recorded_at: {
          bsonType: "date"
        }
      }
    }
  }
});

// Create Indexes on Document Collection for High-Speed Querying
db.equipment_maintenance_telemetry.createIndex({ "resource_tag": 1, "recorded_at": -1 });
db.equipment_maintenance_telemetry.createIndex({ "maintenance_event.issue_type": 1 });
db.equipment_maintenance_telemetry.createIndex({ "maintenance_event.severity": 1 });
