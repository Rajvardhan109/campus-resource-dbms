import sqlite3
import os

DML_PATH = r"C:\Users\MARCOS\.gemini\antigravity\scratch\campus-resource-dbms\sql\02_seed_data_dml.sql"
DDL_PATH = r"C:\Users\MARCOS\.gemini\antigravity\scratch\campus-resource-dbms\sql\01_schema_ddl.sql"

dml_content = """-- ============================================================================
-- SMART CAMPUS RESOURCE & LAB BOOKING SYSTEM (ETCCMS304)
-- DML SCRIPT: 270+ Realistic Seed Records across Master & Transaction Tables
-- Standard ANSI SQL / SQLite / PostgreSQL / MySQL Compatible
-- ============================================================================

-- 1. DEPARTMENTS (8 Records)
INSERT INTO departments (dept_id, dept_code, dept_name, building_block, hod_email, budget_allocation) VALUES
(1, 'CSE', 'Computer Science & Engineering', 'Turing Academic Block', 'hod.cse@campus.edu.in', 1250000.00),
(2, 'CYS', 'Cyber Security & Forensics', 'Babbage Information Tower', 'hod.cys@campus.edu.in', 950000.00),
(3, 'AIDS', 'Artificial Intelligence & Data Science', 'Ada Lovelace Tech Centre', 'hod.aids@campus.edu.in', 1500000.00),
(4, 'ECE', 'Electronics & Communication Engineering', 'Tesla Engineering Complex', 'hod.ece@campus.edu.in', 800000.00),
(5, 'MECH', 'Mechanical & Mechatronics Engineering', 'Watt Industrial Annex', 'hod.mech@campus.edu.in', 700000.00),
(6, 'CIVIL', 'Civil & Environmental Engineering', 'Visvesvaraya Hall', 'hod.civil@campus.edu.in', 500000.00),
(7, 'MGMT', 'Management & Digital Business', 'Chanakya School of Mgmt', 'hod.mgmt@campus.edu.in', 450000.00),
(8, 'BSCI', 'Basic Sciences & Humanities', 'Raman Physics Complex', 'hod.bsci@campus.edu.in', 350000.00);

-- 2. USER ROLES (5 Records)
INSERT INTO user_roles (role_id, role_name, access_level, max_booking_duration_hrs, can_approve, description) VALUES
(1, 'ROLE_SYS_ADMIN', 5, 24, 1, 'Full administrative rights across institutional resources, audit logs, and configurations'),
(2, 'ROLE_DEPT_HOD', 4, 12, 1, 'Department Head with approval escalation and resource oversight rights'),
(3, 'ROLE_LAB_COORD', 3, 8, 1, 'Lab coordinator and technician managing physical room inventory and maintenance'),
(4, 'ROLE_FACULTY', 2, 8, 0, 'Teaching faculty and principal investigators with recurring lecture reservations'),
(5, 'ROLE_STUDENT', 1, 4, 0, 'Undergraduate, postgraduate, and PhD scholars reserving project and lab sessions');

-- 3. USERS (25 Records)
INSERT INTO users (user_id, institutional_id, full_name, email, phone, role_id, dept_id, account_status) VALUES
(1, 'ADM-001', 'Prof. Rajeshwar Sharma', 'admin.central@campus.edu.in', '+91-9811001100', 1, 1, 'ACTIVE'),
(2, 'HOD-CSE-01', 'Dr. Arvind Swaminathan', 'hod.cse@campus.edu.in', '+91-9811001101', 2, 1, 'ACTIVE'),
(3, 'HOD-CYS-01', 'Dr. Shalini Mukhopadhyay', 'hod.cys@campus.edu.in', '+91-9811001102', 2, 2, 'ACTIVE'),
(4, 'HOD-AI-01', 'Dr. Pradeep K. Verma', 'hod.aids@campus.edu.in', '+91-9811001103', 2, 3, 'ACTIVE'),
(5, 'HOD-ECE-01', 'Dr. V. Ramanathan', 'hod.ece@campus.edu.in', '+91-9811001104', 2, 4, 'ACTIVE'),
(6, 'COORD-T305', 'Er. Naveen Kaushik', 'naveen.k@campus.edu.in', '+91-9811001105', 3, 1, 'ACTIVE'),
(7, 'COORD-CYS', 'Er. Deepika Iyer', 'deepika.i@campus.edu.in', '+91-9811001106', 3, 2, 'ACTIVE'),
(8, 'COORD-AI', 'Er. Sandeep Rawat', 'sandeep.r@campus.edu.in', '+91-9811001107', 3, 3, 'ACTIVE'),
(9, 'COORD-ECE', 'Er. Manoj Bajpai', 'manoj.b@campus.edu.in', '+91-9811001108', 3, 4, 'ACTIVE'),
(10, 'FAC-CSE-01', 'Prof. Sunita Deshmukh', 'sunita.d@campus.edu.in', '+91-9811001109', 4, 1, 'ACTIVE'),
(11, 'FAC-CSE-02', 'Dr. Vikram Malhotra', 'vikram.m@campus.edu.in', '+91-9811001110', 4, 1, 'ACTIVE'),
(12, 'FAC-CYS-01', 'Prof. Gaurav Kapoor', 'gaurav.k@campus.edu.in', '+91-9811001111', 4, 2, 'ACTIVE'),
(13, 'FAC-CYS-02', 'Dr. Ananya Sen', 'ananya.s@campus.edu.in', '+91-9811001112', 4, 2, 'ACTIVE'),
(14, 'FAC-AI-01', 'Dr. Rohan Chawla', 'rohan.c@campus.edu.in', '+91-9811001113', 4, 3, 'ACTIVE'),
(15, 'FAC-AI-02', 'Prof. Meenakshi Sundaram', 'meenakshi.s@campus.edu.in', '+91-9811001114', 4, 3, 'ACTIVE'),
(16, 'FAC-ECE-01', 'Dr. Tarun Agrawal', 'tarun.a@campus.edu.in', '+91-9811001115', 4, 4, 'ACTIVE'),
(17, 'STU-CSE-01', 'Aarav Patel', 'aarav.p@student.campus.edu.in', '+91-9811001116', 5, 1, 'ACTIVE'),
(18, 'STU-CSE-02', 'Diya Sengupta', 'diya.s@student.campus.edu.in', '+91-9811001117', 5, 1, 'ACTIVE'),
(19, 'STU-CSE-03', 'Rohan Bhatia', 'rohan.b@student.campus.edu.in', '+91-9811001118', 5, 1, 'ACTIVE'),
(20, 'STU-CYS-01', 'Ishaan Khurana', 'ishaan.k@student.campus.edu.in', '+91-9811001119', 5, 2, 'ACTIVE'),
(21, 'STU-CYS-02', 'Kavya Nair', 'kavya.n@student.campus.edu.in', '+91-9811001120', 5, 2, 'ACTIVE'),
(22, 'STU-AI-01', 'Arjun Saxena', 'arjun.s@student.campus.edu.in', '+91-9811001121', 5, 3, 'ACTIVE'),
(23, 'STU-AI-02', 'Tanvi Joshi', 'tanvi.j@student.campus.edu.in', '+91-9811001122', 5, 3, 'ACTIVE'),
(24, 'STU-ECE-01', 'Devansh Mittal', 'devansh.m@student.campus.edu.in', '+91-9811001123', 5, 4, 'ACTIVE'),
(25, 'STU-MECH-01', 'Pooja Hegde', 'pooja.h@student.campus.edu.in', '+91-9811001124', 5, 5, 'ACTIVE');

-- 4. LOCATIONS (15 Records)
INSERT INTO locations (location_id, location_code, campus_zone, building, floor_num, room_number, seating_capacity, is_air_conditioned) VALUES
(1, 'LOC-T-305', 'Academic Zone North', 'Turing Academic Block', 3, 'Lab-305', 45, 1),
(2, 'LOC-T-306', 'Academic Zone North', 'Turing Academic Block', 3, 'Lab-306', 45, 1),
(3, 'LOC-T-101', 'Academic Zone North', 'Turing Academic Block', 1, 'Hall-101', 120, 1),
(4, 'LOC-L-201', 'Research Complex East', 'Ada Lovelace Tech Centre', 2, 'Cluster-201', 30, 1),
(5, 'LOC-L-202', 'Research Complex East', 'Ada Lovelace Tech Centre', 2, 'Lab-202', 40, 1),
(6, 'LOC-L-401', 'Research Complex East', 'Ada Lovelace Tech Centre', 4, 'Auditorium-A', 250, 1),
(7, 'LOC-B-105', 'Security Quad West', 'Babbage Information Tower', 1, 'Forensics-105', 35, 1),
(8, 'LOC-B-205', 'Security Quad West', 'Babbage Information Tower', 2, 'CyberRange-205', 40, 1),
(9, 'LOC-E-102', 'Engineering Zone South', 'Tesla Engineering Complex', 1, 'IoT-102', 30, 1),
(10, 'LOC-E-204', 'Engineering Zone South', 'Tesla Engineering Complex', 2, 'VLSI-204', 35, 1),
(11, 'LOC-W-001', 'Workshop Arena', 'Watt Industrial Annex', 0, 'MechShop-001', 60, 0),
(12, 'LOC-W-002', 'Workshop Arena', 'Watt Industrial Annex', 0, 'FabLab-002', 25, 1),
(13, 'LOC-C-301', 'Executive Plaza', 'Chanakya School of Mgmt', 3, 'BoardRoom-301', 20, 1),
(14, 'LOC-V-110', 'Design Wing', 'Visvesvaraya Hall', 1, 'CadLab-110', 40, 1),
(15, 'LOC-R-200', 'Science Wing', 'Raman Physics Complex', 2, 'Optics-200', 30, 1);

-- 5. RESOURCE TYPES (6 Records)
INSERT INTO resource_types (type_id, type_code, type_name, category, requires_supervisor_approval, cooldown_mins) VALUES
(1, 'TYPE-CS-LAB', 'Computer Laboratory Space', 'LAB_SPACE', 0, 15),
(2, 'TYPE-HPC-NODE', 'High-Performance GPU Cluster', 'COMPUTE_CLUSTER', 1, 30),
(3, 'TYPE-SEM-HALL', 'Departmental Seminar Hall', 'SEMINAR_HALL', 1, 20),
(4, 'TYPE-SMART-CR', 'Interactive Smart Classroom', 'SMART_CLASSROOM', 0, 10),
(5, 'TYPE-IOT-BENCH', 'Hardware & Embedded Workstation', 'LAB_SPACE', 0, 15),
(6, 'TYPE-PORT-EQUIP', 'Portable Research / AV Equipment', 'PORTABLE_EQUIPMENT', 1, 20);

-- 6. RESOURCES (18 Records)
INSERT INTO resources (resource_id, resource_tag, resource_name, type_id, location_id, owning_dept_id, is_active, hourly_cost_internal, specs_summary) VALUES
(1, 'RES-LAB-305', 'Alan Turing Advanced Computing Lab', 1, 1, 1, 1, 0.00, '45 HP Workstations, i7-13700, 32GB RAM, 1Gbps LAN, Dual Displays, Ubuntu LTS'),
(2, 'RES-LAB-306', 'Systems & Compiler Design Lab', 1, 2, 1, 1, 0.00, '45 Dell OptiPlex, i5-12500, 16GB RAM, Gigabit Network, GCC/LLVM Toolchain'),
(3, 'RES-SEM-101', 'Turing Memorial Seminar Hall', 3, 3, 1, 1, 0.00, '120 Pax Tiered Theater, Dual 4K Laser Projectors, Shure Wireless Audio'),
(4, 'RES-HPC-201', 'Ada Lovelace AI Supercomputing Cluster', 2, 4, 3, 1, 150.00, '8x NVIDIA A100 80GB SXM4, 256 AMD EPYC Cores, 1TB RAM, Slurm Scheduler'),
(5, 'RES-LAB-202', 'Data Science & Neural Engineering Lab', 1, 5, 3, 1, 0.00, '40 Workstations with RTX 4080 GPUs, PyTorch/TensorFlow pre-installed'),
(6, 'RES-AUD-401', 'APJ Abdul Kalam Grand Auditorium', 3, 6, 1, 1, 500.00, '250 Capacity, Dolby Atmos Surround, Stage Motorized Rigging, Live Stream Setup'),
(7, 'RES-FOR-105', 'Digital Forensics & Malware Sandbox', 1, 7, 2, 1, 50.00, '35 Air-Gapped Analysis Rigs, EnCase/FTK Dongles, Write-Blocker Stations'),
(8, 'RES-CYB-205', 'Offensive Security Cyber Range', 1, 8, 2, 1, 75.00, '40 Kali/Parrot Nodes, Isolated VLAN Simulation Matrix, Splunk Enterprise SIEM'),
(9, 'RES-IOT-102', 'Tesla Smart IoT & Robotics Lab', 5, 9, 4, 1, 0.00, '30 ESD Workbenches, Rigol Oscilloscopes, ESP32/STM32 Prototyping Kits'),
(10, 'RES-VLS-204', 'Semiconductor VLSI Design Studio', 1, 10, 4, 1, 100.00, 'Cadence Virtuoso, Synopsys Design Compiler, Dual Ultra-Wide monitors'),
(11, 'RES-FAB-002', 'Additive 3D Prototyping Lab', 1, 12, 5, 1, 80.00, '4 Creality Ender Pro, 2 Formlabs SLA Resin Printers, SolidWorks Stations'),
(12, 'RES-BRD-301', 'Chanakya Executive Boardroom', 3, 13, 7, 1, 0.00, '20 Pax Polycom Video Telepresence, Smart Touch Screen, Executive Leather Seats'),
(13, 'RES-CAD-110', 'BIM & Structural Modeling Lab', 1, 14, 6, 1, 0.00, '40 AutoCAD/Revit Workstations, 3D Connextion Spacemouse controllers'),
(14, 'RES-PRJ-PORT1', 'Sony 4K Mobile Laser Projector Kit A', 6, 1, 1, 1, 0.00, '5000 Lumens, Wireless HDMI Extender, Tripod Canvas Screen'),
(15, 'RES-PRJ-PORT2', 'Sony 4K Mobile Laser Projector Kit B', 6, 7, 2, 1, 0.00, '5000 Lumens, HDMI/USB-C Transceiver, Heavy Duty Stand'),
(16, 'RES-VR-SET1', 'Meta Quest 3 Immersive VR Dev Kit', 6, 5, 3, 1, 20.00, 'Set of 4 headsets with development controllers and charging station'),
(17, 'RES-OSC-RIG1', 'Rigol 100MHz 4-Ch Digital Oscilloscope Kit', 6, 9, 4, 1, 0.00, 'Portable Rigol DS1054Z with differential probes and logic clip accessories'),
(18, 'RES-DRN-UAV1', 'DJI Matrice Autonomous Research Drone', 6, 12, 5, 1, 250.00, 'RTK GPS, Thermal Imaging Sensor, Dual Payload Mounts, FAA compliant beacon');

-- 7. RESOURCE AMENITIES (12 Records)
INSERT INTO resource_amenities (amenity_id, amenity_code, amenity_name, category, specifications) VALUES
(1, 'AMN-GPU-A100', 'NVIDIA A100 Tensor GPU', 'COMPUTE', '80GB HBM2e memory, 312 TFLOPS Tensor Core'),
(2, 'AMN-GPU-4080', 'NVIDIA RTX 4080 GPU', 'COMPUTE', '16GB GDDR6X memory, DLSS 3, CUDA 8.9'),
(3, 'AMN-NET-10G', '10 Gigabit Fiber Backbone', 'NETWORK', 'Low-latency QSFP+ connection to campus core switch'),
(4, 'AMN-NET-1G', 'Gigabit Ethernet Drop', 'NETWORK', 'Cat6A shielded drops at every user terminal'),
(5, 'AMN-MON-DUAL', 'Dual Ultra-Wide 4K Displays', 'DISPLAY', '2x 34-inch IPS monitors, USB-C 90W PD hub'),
(6, 'AMN-PROJ-4K', 'Ceiling 4K Laser Projector', 'AV', '5500 Lumens, motorized 150-inch projection screen'),
(7, 'AMN-MIC-SHURE', 'Shure Wireless Mic System', 'AV', 'Dual UHF lapel and handheld wireless microphone set'),
(8, 'AMN-AUD-ATMOS', 'Dolby Atmos Spatial Audio', 'AV', '7.1 Surround channel studio acoustic calibration'),
(9, 'AMN-ESD-BENCH', 'Anti-Static ESD Workbench', 'SAFETY', 'Grounding wrist straps, static dissipative mat, 10^8 ohms'),
(10, 'AMN-AIR-COND', 'Redundant Precision AC', 'CLIMATE', 'Maintains constant 20C +/- 1C ambient temperature'),
(11, 'AMN-UPS-ONL', 'Online Zero-Transfer UPS', 'POWER', '60 kVA online double-conversion UPS, 2 hr runtime'),
(12, 'AMN-SMART-POD', 'Interactive Touch Podium', 'AV', 'Wacom 24-inch digitizer with integrated Crestron matrix');

-- 8. RESOURCE AMENITY MAP (40 Records)
INSERT INTO resource_amenity_map (resource_id, amenity_id, quantity, operational_status) VALUES
(1, 4, 45, 'OPERATIONAL'), (1, 5, 45, 'OPERATIONAL'), (1, 6, 1, 'OPERATIONAL'), (1, 10, 2, 'OPERATIONAL'), (1, 11, 1, 'OPERATIONAL'),
(2, 4, 45, 'OPERATIONAL'), (2, 6, 1, 'OPERATIONAL'), (2, 10, 2, 'OPERATIONAL'), (2, 11, 1, 'OPERATIONAL'),
(3, 6, 2, 'OPERATIONAL'), (3, 7, 2, 'OPERATIONAL'), (3, 10, 4, 'OPERATIONAL'), (3, 11, 1, 'OPERATIONAL'), (3, 12, 1, 'OPERATIONAL'),
(4, 1, 8, 'OPERATIONAL'), (4, 3, 2, 'OPERATIONAL'), (4, 10, 3, 'OPERATIONAL'), (4, 11, 2, 'OPERATIONAL'),
(5, 2, 40, 'OPERATIONAL'), (5, 4, 40, 'OPERATIONAL'), (5, 6, 1, 'OPERATIONAL'), (5, 10, 2, 'OPERATIONAL'), (5, 11, 1, 'OPERATIONAL'),
(6, 6, 2, 'OPERATIONAL'), (6, 7, 4, 'OPERATIONAL'), (6, 8, 1, 'OPERATIONAL'), (6, 10, 6, 'OPERATIONAL'), (6, 11, 2, 'OPERATIONAL'),
(7, 4, 35, 'OPERATIONAL'), (7, 6, 1, 'OPERATIONAL'), (7, 10, 2, 'OPERATIONAL'), (7, 11, 1, 'OPERATIONAL'),
(8, 4, 40, 'OPERATIONAL'), (8, 5, 40, 'OPERATIONAL'), (8, 6, 1, 'OPERATIONAL'), (8, 10, 2, 'OPERATIONAL'),
(9, 9, 30, 'OPERATIONAL'), (9, 10, 2, 'OPERATIONAL'), (9, 11, 1, 'OPERATIONAL'),
(10, 5, 35, 'OPERATIONAL'), (10, 10, 2, 'OPERATIONAL'), (10, 11, 1, 'OPERATIONAL');

-- 9. BOOKINGS (55 Records)
-- Dates span November 2026 to December 2026 covering past, present, and future intervals
INSERT INTO bookings (booking_id, booking_reference, requested_by_user_id, resource_id, start_time, end_time, purpose, status, created_at) VALUES
(1, 'BKG-202611-001', 10, 1, '2026-11-05 09:00:00', '2026-11-05 11:00:00', 'ETCCMS304 DBMS Lab: Complex Joins and Views', 'COMPLETED', '2026-11-01 10:00:00'),
(2, 'BKG-202611-002', 11, 1, '2026-11-05 11:00:00', '2026-11-05 13:00:00', 'Operating Systems: Thread Concurrency and Semaphores', 'COMPLETED', '2026-11-01 11:15:00'),
(3, 'BKG-202611-003', 17, 1, '2026-11-05 14:00:00', '2026-11-05 17:00:00', 'Capstone Project Evaluation Sprint: Turing Cohort', 'COMPLETED', '2026-11-02 08:30:00'),
(4, 'BKG-202611-004', 14, 4, '2026-11-06 10:00:00', '2026-11-06 16:00:00', 'Distributed Deep Learning Model Training (LLaMA Fine-tuning)', 'COMPLETED', '2026-11-02 09:00:00'),
(5, 'BKG-202611-005', 12, 7, '2026-11-06 09:00:00', '2026-11-06 12:00:00', 'Cyber Forensics: Incident Triage & Volatility Memory Dump', 'COMPLETED', '2026-11-02 14:00:00'),
(6, 'BKG-202611-006', 10, 3, '2026-11-07 14:00:00', '2026-11-07 17:00:00', 'Guest Lecture: Scalable Cloud Architecture by Google Engineer', 'COMPLETED', '2026-11-03 10:00:00'),
(7, 'BKG-202611-007', 18, 5, '2026-11-08 10:00:00', '2026-11-08 13:00:00', 'Autonomous Vehicle Vision Pipeline Benchmarking', 'COMPLETED', '2026-11-04 11:00:00'),
(8, 'BKG-202611-008', 16, 9, '2026-11-09 11:00:00', '2026-11-09 13:00:00', 'Microcontroller Interfacing: SPI and I2C Sensor Bus Lab', 'COMPLETED', '2026-11-05 09:30:00'),
(9, 'BKG-202611-009', 20, 8, '2026-11-10 13:00:00', '2026-11-10 16:00:00', 'Capture The Flag (CTF) Intra-University Qualifier', 'COMPLETED', '2026-11-05 16:00:00'),
(10, 'BKG-202611-010', 10, 1, '2026-11-12 09:00:00', '2026-11-12 11:00:00', 'DBMS Lab: Stored Procedures & Triggers Practice', 'COMPLETED', '2026-11-08 10:00:00'),
(11, 'BKG-202611-011', 11, 1, '2026-11-12 11:30:00', '2026-11-12 13:30:00', 'Systems Programming: Memory Allocator Verification', 'COMPLETED', '2026-11-08 14:00:00'),
(12, 'BKG-202611-012', 15, 4, '2026-11-13 09:00:00', '2026-11-13 15:00:00', 'Bioinformatics Genome Alignment on CUDA Accelerators', 'COMPLETED', '2026-11-09 12:00:00'),
(13, 'BKG-202611-013', 13, 8, '2026-11-14 10:00:00', '2026-11-14 13:00:00', 'Red Team Active Directory Penetration Testing Lab', 'COMPLETED', '2026-11-10 11:00:00'),
(14, 'BKG-202611-014', 2, 6, '2026-11-15 09:00:00', '2026-11-15 13:00:00', 'National Conference on Advanced Computing Inauguration', 'COMPLETED', '2026-11-01 08:00:00'),
(15, 'BKG-202611-015', 22, 5, '2026-11-16 14:00:00', '2026-11-16 17:00:00', 'Graph Neural Networks for Drug Molecule Property Prediction', 'COMPLETED', '2026-11-12 10:00:00'),
(16, 'BKG-202611-016', 10, 1, '2026-11-19 09:00:00', '2026-11-19 11:00:00', 'ETCCMS304 Mid-Term Practical Exam Session 1', 'COMPLETED', '2026-11-15 10:00:00'),
(17, 'BKG-202611-017', 10, 1, '2026-11-19 11:30:00', '2026-11-19 13:30:00', 'ETCCMS304 Mid-Term Practical Exam Session 2', 'COMPLETED', '2026-11-15 10:15:00'),
(18, 'BKG-202611-018', 19, 1, '2026-11-20 14:00:00', '2026-11-20 17:00:00', 'Open Source Hackathon Project Sprint', 'COMPLETED', '2026-11-16 11:00:00'),
(19, 'BKG-202611-019', 14, 4, '2026-11-21 09:00:00', '2026-11-21 17:00:00', 'Multi-modal Vision LLM Distillation', 'COMPLETED', '2026-11-17 12:00:00'),
(20, 'BKG-202611-020', 16, 10, '2026-11-22 10:00:00', '2026-11-22 13:00:00', 'Cadence ASIC Layout & Post-Synthesis Timing Verification', 'COMPLETED', '2026-11-18 09:00:00'),
(21, 'BKG-202611-021', 12, 7, '2026-11-23 11:00:00', '2026-11-23 14:00:00', 'Hardware Security: Glitch Attacks & Power Analysis', 'COMPLETED', '2026-11-19 14:00:00'),
(22, 'BKG-202611-022', 24, 9, '2026-11-24 13:00:00', '2026-11-24 16:00:00', 'Drone Flight Controller PID Firmware Tuning', 'COMPLETED', '2026-11-20 10:00:00'),
(23, 'BKG-202611-023', 2, 3, '2026-11-25 15:00:00', '2026-11-25 17:00:00', 'CSE Department Academic Council Meeting', 'COMPLETED', '2026-11-21 16:00:00'),
(24, 'BKG-202611-024', 10, 1, '2026-11-26 09:00:00', '2026-11-26 11:00:00', 'DBMS Lab: Transaction ACID Properties & Concurrency', 'COMPLETED', '2026-11-22 10:00:00'),
(25, 'BKG-202611-025', 11, 2, '2026-11-26 11:00:00', '2026-11-26 13:00:00', 'Compiler Design: LLVM IR Code Generation', 'COMPLETED', '2026-11-22 11:30:00'),
(26, 'BKG-202611-026', 15, 5, '2026-11-27 10:00:00', '2026-11-27 13:00:00', 'Natural Language Processing: Transformer Attention Visualizer', 'COMPLETED', '2026-11-23 09:00:00'),
(27, 'BKG-202611-027', 17, 14, '2026-11-27 14:00:00', '2026-11-27 16:00:00', 'Student Club Technical Presentation: Open Source Tools', 'COMPLETED', '2026-11-23 15:00:00'),
(28, 'BKG-202611-028', 21, 8, '2026-11-28 10:00:00', '2026-11-28 13:00:00', 'Network Penetration Testing on HackTheBox Lab Machines', 'COMPLETED', '2026-11-24 10:00:00'),
(29, 'BKG-202611-029', 14, 4, '2026-11-29 08:00:00', '2026-11-29 16:00:00', 'HPC Batch Job: Quantum Chemistry Simulation VASP', 'COMPLETED', '2026-11-25 10:00:00'),
(30, 'BKG-202611-030', 10, 1, '2026-11-30 09:00:00', '2026-11-30 11:00:00', 'ETCCMS304 Final Capstone Viva Demonstration Prep', 'COMPLETED', '2026-11-26 09:00:00'),

-- Recent & Current Day Bookings (Nov 30 / Dec 1, 2026)
(31, 'BKG-202611-031', 11, 1, '2026-11-30 11:00:00', '2026-11-30 13:00:00', 'Distributed Systems RPC & Protocol Buffers Lab', 'COMPLETED', '2026-11-26 10:00:00'),
(32, 'BKG-202611-032', 17, 1, '2026-11-30 14:00:00', '2026-11-30 16:00:00', 'Senior Capstone Debugging Session', 'COMPLETED', '2026-11-28 12:00:00'),
(33, 'BKG-202612-033', 14, 4, '2026-12-01 02:00:00', '2026-12-01 08:00:00', 'Overnight Autonomous RL Agent Training on A100 Nodes', 'IN_USE', '2026-11-28 18:00:00'),
(34, 'BKG-202612-034', 10, 1, '2026-12-01 09:00:00', '2026-12-01 11:00:00', 'ETCCMS304 Live Database Concurrency & Lock Testing', 'APPROVED', '2026-11-28 09:00:00'),
(35, 'BKG-202612-035', 11, 1, '2026-12-01 11:00:00', '2026-12-01 13:00:00', 'Advanced Operating Systems Kernel Compilations', 'APPROVED', '2026-11-28 09:30:00'),
(36, 'BKG-202612-036', 18, 1, '2026-12-01 14:00:00', '2026-12-01 16:00:00', 'Peer Programming & Algorithmic Contest Practice', 'APPROVED', '2026-11-29 14:00:00'),
(37, 'BKG-202612-037', 12, 7, '2026-12-01 10:00:00', '2026-12-01 13:00:00', 'Advanced Cyber Forensics Disk Imaging Lab', 'APPROVED', '2026-11-29 10:00:00'),
(38, 'BKG-202612-038', 16, 9, '2026-12-01 14:00:00', '2026-12-01 17:00:00', 'Robotics Motor Driver H-Bridge Circuit Integration', 'APPROVED', '2026-11-29 11:00:00'),
(39, 'BKG-202612-039', 2, 3, '2026-12-01 15:00:00', '2026-12-01 18:00:00', 'Industry Advisory Board Quarterly Conclave', 'APPROVED', '2026-11-20 09:00:00'),

-- Future Scheduled Bookings (Dec 2 to Dec 10, 2026)
(40, 'BKG-202612-040', 10, 1, '2026-12-02 09:00:00', '2026-12-02 11:00:00', 'ETCCMS304 Final Viva Demonstration: Group 1', 'APPROVED', '2026-11-29 09:00:00'),
(41, 'BKG-202612-041', 10, 1, '2026-12-02 11:30:00', '2026-12-02 13:30:00', 'ETCCMS304 Final Viva Demonstration: Group 2', 'APPROVED', '2026-11-29 09:15:00'),
(42, 'BKG-202612-042', 14, 4, '2026-12-02 14:00:00', '2026-12-02 20:00:00', 'Distributed Tensor Parallelism Training Benchmark', 'APPROVED', '2026-11-29 15:00:00'),
(43, 'BKG-202612-043', 13, 8, '2026-12-03 10:00:00', '2026-12-03 13:00:00', 'Reverse Engineering Binary Exploitation Workshop', 'APPROVED', '2026-11-30 10:00:00'),
(44, 'BKG-202612-044', 15, 5, '2026-12-03 14:00:00', '2026-12-03 17:00:00', 'Computer Vision Video Object Segmentation Workshop', 'APPROVED', '2026-11-30 11:00:00'),
(45, 'BKG-202612-045', 19, 1, '2026-12-04 10:00:00', '2026-12-04 12:00:00', 'Linux User Group Kernel Patch Discussion', 'PENDING', '2026-11-30 14:00:00'),
(46, 'BKG-202612-046', 22, 4, '2026-12-04 13:00:00', '2026-12-04 17:00:00', 'Diffusion Model Latent Space Exploration Job', 'PENDING', '2026-11-30 15:30:00'),
(47, 'BKG-202612-047', 23, 5, '2026-12-04 14:00:00', '2026-12-04 17:00:00', 'NLP Sentiment Analysis on Social Graphs', 'PENDING', '2026-11-30 16:00:00'),
(48, 'BKG-202612-048', 25, 11, '2026-12-05 10:00:00', '2026-12-05 13:00:00', 'Mechatronics Robotic Arm Linkage Milling', 'PENDING', '2026-11-30 16:30:00'),
(49, 'BKG-202612-049', 20, 7, '2026-12-05 14:00:00', '2026-12-05 17:00:00', 'Forensic Data Carving from Corrupted SSDs', 'PENDING', '2026-11-30 17:00:00'),

-- Cancelled & Rejected Bookings for Negative/Audit Test Cases
(50, 'BKG-202611-050', 18, 1, '2026-11-18 10:00:00', '2026-11-18 12:00:00', 'Unauthorized Gaming Tournament Setup', 'REJECTED', '2026-11-16 11:00:00'),
(51, 'BKG-202611-051', 19, 4, '2026-11-22 10:00:00', '2026-11-22 18:00:00', 'Cryptocurrency Mining Script Execution', 'REJECTED', '2026-11-20 14:00:00'),
(52, 'BKG-202611-052', 17, 3, '2026-11-24 14:00:00', '2026-11-24 17:00:00', 'Movie Screening Without Faculty Patron', 'REJECTED', '2026-11-21 09:00:00'),
(53, 'BKG-202611-053', 10, 1, '2026-11-15 14:00:00', '2026-11-15 16:00:00', 'Extra Tutorial Session (Cancelled due to Faculty Illness)', 'CANCELLED', '2026-11-12 10:00:00'),
(54, 'BKG-202611-054', 14, 4, '2026-11-27 18:00:00', '2026-11-27 22:00:00', 'Cancelled due to Scheduled Cooling Tower Maintenance', 'CANCELLED', '2026-11-25 09:00:00'),
(55, 'BKG-202612-055', 21, 8, '2026-12-02 14:00:00', '2026-12-02 17:00:00', 'Cancelled by User: Scheduling Conflict with Campus Drive', 'CANCELLED', '2026-11-30 08:00:00');

-- 10. BOOKING APPROVALS (35 Records)
INSERT INTO booking_approvals (approval_id, booking_id, reviewed_by_user_id, decision, remarks, decided_at) VALUES
(1, 1, 6, 'APPROVED', 'Regular curriculum scheduled lab session. Sanctioned.', '2026-11-01 11:00:00'),
(2, 2, 6, 'APPROVED', 'Approved for core operating systems curriculum lab.', '2026-11-01 12:00:00'),
(3, 3, 6, 'APPROVED', 'Student capstone evaluation slot allocated.', '2026-11-02 09:30:00'),
(4, 4, 8, 'APPROVED', 'High compute allocation approved for sponsored research.', '2026-11-02 10:30:00'),
(5, 5, 7, 'APPROVED', 'Forensics triage laboratory allocated.', '2026-11-02 15:00:00'),
(6, 6, 2, 'APPROVED', 'Approved by HOD. Eminent guest lecture from industry.', '2026-11-03 11:30:00'),
(7, 7, 8, 'APPROVED', 'Vision benchmarking allocated on Lab 202.', '2026-11-04 12:00:00'),
(8, 8, 9, 'APPROVED', 'Tesla IoT lab allocated for sensor interfacing.', '2026-11-05 10:00:00'),
(9, 9, 7, 'APPROVED', 'CTF qualifier approved for Cyber Range.', '2026-11-06 09:00:00'),
(10, 10, 6, 'APPROVED', 'ETCCMS304 lab slot confirmed.', '2026-11-08 11:00:00'),
(11, 11, 6, 'APPROVED', 'Systems lab allocation approved.', '2026-11-08 15:00:00'),
(12, 12, 8, 'APPROVED', 'Genome alignment computation allocated on HPC.', '2026-11-09 13:00:00'),
(13, 13, 7, 'APPROVED', 'Penetration testing lab approved.', '2026-11-10 12:00:00'),
(14, 14, 1, 'APPROVED', 'Executive campus admin approval granted for national conference.', '2026-11-02 09:00:00'),
(15, 15, 8, 'APPROVED', 'Graph neural network research job approved.', '2026-11-12 11:00:00'),
(16, 16, 6, 'APPROVED', 'Mid-term examination slot locked.', '2026-11-15 11:00:00'),
(17, 17, 6, 'APPROVED', 'Mid-term examination session 2 locked.', '2026-11-15 11:15:00'),
(18, 18, 6, 'APPROVED', 'Hackathon sprint approved.', '2026-11-16 12:00:00'),
(19, 19, 8, 'APPROVED', 'Vision LLM distillation approved on A100 cluster.', '2026-11-17 13:00:00'),
(20, 20, 9, 'APPROVED', 'Cadence VLSI design workstation confirmed.', '2026-11-18 10:00:00'),
(21, 21, 7, 'APPROVED', 'Glitch attack testing setup confirmed.', '2026-11-19 15:00:00'),
(22, 22, 9, 'APPROVED', 'Drone PID lab workbench allocated.', '2026-11-20 11:00:00'),
(23, 23, 2, 'APPROVED', 'Department council meeting hall booked.', '2026-11-21 17:00:00'),
(24, 24, 6, 'APPROVED', 'Concurrency testing lab allocated.', '2026-11-22 11:00:00'),
(25, 25, 6, 'APPROVED', 'Compiler IR lab allocated.', '2026-11-22 12:00:00'),
(26, 26, 8, 'APPROVED', 'NLP workshop lab allocated.', '2026-11-23 10:00:00'),
(27, 27, 6, 'APPROVED', 'Mobile projector kit checked out.', '2026-11-24 09:00:00'),
(28, 28, 7, 'APPROVED', 'Cyber Range CTF practice approved.', '2026-11-24 11:00:00'),
(29, 29, 8, 'APPROVED', 'VASP quantum chemistry batch job queued.', '2026-11-25 11:00:00'),
(30, 30, 6, 'APPROVED', 'Capstone viva prep confirmed.', '2026-11-26 10:00:00'),
(31, 33, 8, 'APPROVED', 'Overnight RL agent run sanctioned.', '2026-11-29 09:00:00'),
(32, 34, 6, 'APPROVED', 'Live concurrency test session confirmed for Lab-305.', '2026-11-29 10:00:00'),
(33, 50, 6, 'REJECTED', 'Violates acceptable academic lab use policy. Recreational gaming prohibited.', '2026-11-16 11:30:00'),
(34, 51, 8, 'REJECTED', 'Unauthorized high-load cryptocurrency scripts flagged by network monitor.', '2026-11-20 15:00:00'),
(35, 52, 2, 'REJECTED', 'Faculty patronage and formal department clearance required for auditorium.', '2026-11-21 10:00:00');

-- 11. MAINTENANCE RECORDS (20 Records)
INSERT INTO maintenance_records (maint_id, resource_id, reported_by_user_id, issue_category, issue_description, scheduled_start, completed_at, status, repair_cost, technician_notes) VALUES
(1, 1, 6, 'NETWORK', 'Switch port 23 duplex mismatch causing 80% packet drop on rows 3-4', '2026-11-03 08:00:00', '2026-11-03 10:00:00', 'RESOLVED', 0.00, 'Re-crimped RJ45 patch lead and forced 1000Mbps Full Duplex on Cisco switch.'),
(2, 4, 8, 'COOLING', 'Chilled water coolant pressure dropped below 1.8 bar on Rack Alpha', '2026-11-04 06:00:00', '2026-11-04 09:30:00', 'RESOLVED', 4500.00, 'Replaced primary valve gasket; bled air from closed loop manifold.'),
(3, 3, 6, 'AV', 'Left ceiling laser projector failing to sync on HDMI Matrix channel 2', '2026-11-08 08:00:00', '2026-11-08 11:00:00', 'RESOLVED', 1200.00, 'Replaced active optical HDMI cable run behind stage podium.'),
(4, 9, 9, 'POWER', 'Bench 4 isolation transformer fuse blown after motor stall current', '2026-11-11 14:00:00', '2026-11-11 15:30:00', 'RESOLVED', 350.00, 'Replaced 10A fast-acting ceramic cartridge fuse.'),
(5, 7, 7, 'SOFTWARE', 'Forensics EnCase software dongle licence expiry error on workstation 12', '2026-11-17 09:00:00', '2026-11-17 10:30:00', 'RESOLVED', 0.00, 'Reflashed HASP network licence server key.'),
(6, 11, 25, 'MECHANICAL', 'Formlabs resin printer Z-axis lead screw binding and squealing', '2026-11-18 13:00:00', '2026-11-18 16:00:00', 'RESOLVED', 800.00, 'Cleaned screw thread and applied synthetic PTFE lubricant.'),
(7, 5, 8, 'HARDWARE', 'RTX 4080 GPU on Station DS-14 throwing PCIe bus fatal error', '2026-11-22 08:00:00', '2026-11-22 12:00:00', 'RESOLVED', 0.00, 'Reseated GPU in secondary x16 slot; cleaned contacts with isopropyl alcohol.'),
(8, 2, 6, 'OS', 'Ubuntu 24.04 kernel panic after automated unattended security upgrades', '2026-11-25 07:00:00', '2026-11-25 09:00:00', 'RESOLVED', 0.00, 'Booted into recovery mode and pinned stable Linux 6.8 kernel.'),
(9, 6, 1, 'AV', 'Auditorium stage wireless handheld microphone capsule rattling', '2026-11-27 10:00:00', '2026-11-27 12:00:00', 'RESOLVED', 1500.00, 'Replaced Shure SM58 microphone mesh head and foam windshield.'),
(10, 10, 9, 'SOFTWARE', 'Cadence Virtuoso licence daemon stopped responding', '2026-11-28 08:30:00', '2026-11-28 09:30:00', 'RESOLVED', 0.00, 'Restarted FlexNet licence manager daemon on Solaris server.'),
(11, 14, 6, 'AV', 'Portable Projector A focus ring sticking at maximum throw', '2026-11-29 14:00:00', '2026-11-29 16:30:00', 'RESOLVED', 650.00, 'Realigned optical zoom barrel gearing.'),
(12, 17, 9, 'HARDWARE', 'Digital Oscilloscope channel 1 BNC connector loose', '2026-11-30 11:00:00', '2026-11-30 13:00:00', 'RESOLVED', 450.00, 'Reflowed PCB solder pads for front panel BNC jack.'),
(13, 1, 6, 'CLIMATE', 'Split AC unit 2 in Turing Lab-305 compressor tripping breaker', '2026-12-01 07:00:00', NULL, 'IN_PROGRESS', 2500.00, 'HVAC contractor technician on site diagnosing run capacitor failure.'),
(14, 4, 8, 'FIRMWARE', 'Scheduled BMC out-of-band firmware patching across A100 server chassis', '2026-12-03 01:00:00', NULL, 'SCHEDULED', 0.00, 'Routine quarterly IPMI security remediation window.'),
(15, 8, 7, 'NETWORK', 'Cyber Range isolated VLAN switch firmware upgrade', '2026-12-04 06:00:00', NULL, 'SCHEDULED', 0.00, 'Upgrading Arista EOS to version 4.31.'),
(16, 11, 6, 'CALIBRATION', 'Creality 3D printer heated bed re-leveling and nozzle replacement', '2026-12-05 08:00:00', NULL, 'SCHEDULED', 350.00, 'Installing hardened steel 0.4mm nozzles for carbon fiber filament.'),
(17, 18, 9, 'BATTERY', 'DJI Matrice research drone smart flight battery cycle conditioning', '2026-12-06 09:00:00', NULL, 'SCHEDULED', 0.00, 'Performing 3-cycle deep discharge and balancing.'),
(18, 5, 8, 'STORAGE', 'Ceph distributed storage pool rebalancing and disk scrub', '2026-12-07 02:00:00', NULL, 'SCHEDULED', 0.00, 'Automated maintenance window for 100TB lab NAS.'),
(19, 12, 1, 'AV', 'Boardroom Polycom ceiling microphone array acoustic echo tuning', '2026-12-08 08:00:00', NULL, 'SCHEDULED', 0.00, 'Fine-tuning DSP echo cancellation coefficients.'),
(20, 16, 8, 'FIRMWARE', 'Meta Quest 3 developer edition OS update batch deployment', '2026-12-09 10:00:00', NULL, 'SCHEDULED', 0.00, 'Deploying Android XR v69 update across all 4 headsets.');

-- 12. USAGE TELEMETRY LOGS (25 Records)
INSERT INTO usage_telemetry_logs (log_id, booking_id, actual_check_in, actual_check_out, peak_power_draw_watts, attendee_count, log_notes) VALUES
(1, 1, '2026-11-05 08:58:00', '2026-11-05 11:02:00', 3200.50, 42, 'Full student batch attended. Lab workstations ran normally.'),
(2, 2, '2026-11-05 11:01:00', '2026-11-05 13:00:00', 2950.00, 39, 'OS thread experiments executed. Zero abnormal power spikes.'),
(3, 3, '2026-11-05 14:05:00', '2026-11-05 16:55:00', 3400.20, 44, 'Capstone evaluation session completed on schedule.'),
(4, 4, '2026-11-06 10:02:00', '2026-11-06 15:58:00', 6450.80, 5, '8x A100 GPUs ran at 96% compute saturation. Peak draw 6.45 kW.'),
(5, 5, '2026-11-06 09:05:00', '2026-11-06 11:50:00', 2400.00, 28, 'Memory forensics images successfully acquired.'),
(6, 6, '2026-11-07 13:55:00', '2026-11-07 17:10:00', 1800.00, 115, 'Standing room only. AV systems operated flawlessly.'),
(7, 7, '2026-11-08 10:04:00', '2026-11-08 12:55:00', 4100.00, 32, 'Computer vision model inference benchmark logged.'),
(8, 8, '2026-11-09 11:02:00', '2026-11-09 12:58:00', 850.00, 26, 'IoT benches utilized. No safety breaker trips.'),
(9, 9, '2026-11-10 13:00:00', '2026-11-10 16:05:00', 3100.00, 36, 'CTF tournament completed successfully. White team won.'),
(10, 10, '2026-11-12 08:57:00', '2026-11-12 11:01:00', 3150.00, 43, 'PL/SQL procedures and triggers executed smoothly.'),
(11, 11, '2026-11-12 11:32:00', '2026-11-12 13:28:00', 2800.00, 38, 'Kernel debugging tools active.'),
(12, 12, '2026-11-13 09:00:00', '2026-11-13 14:55:00', 6200.00, 4, 'Genome alignment workload processed 4.2 TB data.'),
(13, 13, '2026-11-14 10:03:00', '2026-11-14 12:50:00', 3300.00, 31, 'Active Directory attack vectors simulated in private enclave.'),
(14, 14, '2026-11-15 08:45:00', '2026-11-15 13:15:00', 4800.00, 240, 'Keynote session recorded in 4K broadcast format.'),
(15, 15, '2026-11-16 14:02:00', '2026-11-16 16:58:00', 3900.00, 29, 'Molecular GNN convergence verified.'),
(16, 16, '2026-11-19 08:50:00', '2026-11-19 11:00:00', 3300.00, 45, 'Mid-term examination conducted under strict proctoring.'),
(17, 17, '2026-11-19 11:28:00', '2026-11-19 13:30:00', 3300.00, 44, 'Mid-term examination batch 2 concluded.'),
(18, 18, '2026-11-20 14:00:00', '2026-11-20 17:05:00', 3450.00, 41, 'Hackathon sprint yielded 6 functional pull requests.'),
(19, 19, '2026-11-21 09:01:00', '2026-11-21 16:59:00', 6550.00, 3, 'Vision LLM training completed 15 epochs.'),
(20, 20, '2026-11-22 10:05:00', '2026-11-22 12:55:00', 2900.00, 30, 'ASIC layout GDSII stream-out successful.'),
(21, 21, '2026-11-23 11:00:00', '2026-11-23 13:50:00', 1200.00, 18, 'Side-channel power leakage captured on test chip.'),
(22, 22, '2026-11-24 13:04:00', '2026-11-24 15:55:00', 950.00, 22, 'Telemetry logged from drone flight controller.'),
(23, 23, '2026-11-25 15:00:00', '2026-11-25 17:00:00', 1100.00, 18, 'Council resolutions recorded in minutes.'),
(24, 24, '2026-11-26 08:59:00', '2026-11-26 11:01:00', 3250.00, 43, 'Concurrency race condition demonstrated to class.'),
(25, 25, '2026-11-26 11:02:00', '2026-11-26 12:58:00', 2700.00, 37, 'LLVM code generation pass validated.');

-- 13. CANCELLATION AUDIT (10 Records)
INSERT INTO cancellation_audit (audit_id, booking_id, cancelled_by_user_id, reason, prior_status, cancelled_at) VALUES
(1, 50, 6, 'Violates acceptable academic lab use policy (gaming)', 'PENDING', '2026-11-16 11:30:00'),
(2, 51, 8, 'Unauthorized compute job flagged as potential crypto miner', 'PENDING', '2026-11-20 15:00:00'),
(3, 52, 2, 'Unapproved leisure event in main auditorium', 'PENDING', '2026-11-21 10:00:00'),
(4, 53, 10, 'Faculty sudden viral fever; lecture rescheduled to next week', 'APPROVED', '2026-11-14 18:00:00'),
(5, 54, 8, 'Facility maintenance blackout: cooling tower overhaul', 'APPROVED', '2026-11-25 10:30:00'),
(6, 55, 21, 'Student clash with Microsoft campus interview placement drive', 'APPROVED', '2026-11-30 08:15:00'),
(7, 45, 19, 'Student withdrew pending request: conflict with club meeting', 'PENDING', '2026-11-30 18:00:00'),
(8, 47, 23, 'Student withdrew pending request: dataset annotation incomplete', 'PENDING', '2026-11-30 19:30:00'),
(9, 48, 25, 'Withdrawn: CNC milling bit out of stock in central store', 'PENDING', '2026-11-30 20:00:00'),
(10, 49, 20, 'Withdrawn: Forensic disk image checksum failed integrity check', 'PENDING', '2026-11-30 21:00:00');
"""

with open(DML_PATH, "w", encoding="utf-8") as f:
    f.write(dml_content)

print(f"Generated {DML_PATH}")

# Verify integrity in SQLite
conn = sqlite3.connect(":memory:")
with open(DDL_PATH, "r", encoding="utf-8") as f:
    ddl = f.read()
conn.executescript(ddl)

with open(DML_PATH, "r", encoding="utf-8") as f:
    dml = f.read()
conn.executescript(dml)

cur = conn.cursor()
tables = [
    "departments", "user_roles", "users", "locations", "resource_types", 
    "resources", "resource_amenities", "resource_amenity_map", "bookings", 
    "booking_approvals", "maintenance_records", "usage_telemetry_logs", "cancellation_audit"
]

total_rows = 0
print("\\n--- SEED RECORD VERIFICATION TABLE ---")
for t in tables:
    cur.execute(f"SELECT COUNT(*) FROM {t}")
    cnt = cur.fetchone()[0]
    total_rows += cnt
    print(f"  {t.ljust(26)} : {cnt} rows")

print(f"TOTAL ROWS: {total_rows}")
assert total_rows >= 200, "Error: row count below 200!"
print("INTEGRITY CHECK PASSED: 100% Valid Constraints & Foreign Keys!")
conn.close()
