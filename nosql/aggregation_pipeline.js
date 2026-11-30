/**
 * SMART CAMPUS RESOURCE & LAB BOOKING SYSTEM (ETCCMS304)
 * MONGODB AGGREGATION PIPELINE (CO4 Requirement)
 * Analyzing Equipment Failure Patterns, Mean Repair Cost & Telemetry Anomalies
 */

use campus_dbms;

db.equipment_maintenance_telemetry.aggregate([
  // Stage 1: Filter events that have resolved or active status
  {
    $match: {
      "maintenance_event.status": { $in: ["RESOLVED", "IN_PROGRESS", "SCHEDULED"] }
    }
  },

  // Stage 2: Group by hardware category and failure type
  {
    $group: {
      _id: {
        category: "$category",
        issue_type: "$maintenance_event.issue_type"
      },
      incident_count: { $sum: 1 },
      total_repair_cost: { $sum: "$maintenance_event.cost_inr" },
      avg_repair_cost: { $avg: "$maintenance_event.cost_inr" },
      avg_ambient_temp: { $avg: "$diagnostic_telemetry.ambient_temp_celsius" },
      critical_severity_count: {
        $sum: {
          $cond: [{ $eq: ["$maintenance_event.severity", "CRITICAL"] }, 1, 0]
        }
      },
      affected_resources: { $addToSet: "$resource_tag" }
    }
  },

  // Stage 3: Reshape output documents for executive reporting
  {
    $project: {
      _id: 0,
      hardware_category: "$_id.category",
      failure_classification: "$_id.issue_type",
      incident_count: 1,
      total_repair_cost_inr: { $round: ["$total_repair_cost", 2] },
      avg_cost_per_incident_inr: { $round: ["$avg_repair_cost", 2] },
      avg_operating_temp_c: { $round: ["$avg_ambient_temp", 1] },
      critical_incidents: "$critical_severity_count",
      unique_resources_affected: { $size: "$affected_resources" },
      resource_list: "$affected_resources"
    }
  },

  // Stage 4: Sort by financial impact (highest maintenance expenditure first)
  {
    $sort: { total_repair_cost_inr: -1 }
  }
]);
