
# ==========================================
# Sample Employer Data
# ==========================================

SAMPLE_EMPLOYER = {
    "employer_id": "EMP-001",
    "name": "MRT Inspection Services",
    "description": "Magnetic Rope Testing Inspection Company",
}


# ==========================================
# Sample Operator Data
# ==========================================

SAMPLE_OPERATORS = [
    {
        "operator_id": "OP-001",
        "name": "Alborz Mining Company",
        "contact_person": "Ali Ahmadi",
        "phone": "+989121234567",
        "email": "info@alborz-mining.example",
        "location": "Kerman, Iran",
        "description": "Mining and material transportation operations.",
        "status": "Active",
        "image_path": None,
    },
    {
        "operator_id": "OP-002",
        "name": "Pars Industrial Elevators",
        "contact_person": "Reza Mohammadi",
        "phone": "+989123456789",
        "email": "contact@pars-elevator.example",
        "location": "Tehran, Iran",
        "description": "Industrial lifting and transportation systems.",
        "status": "Active",
        "image_path": None,
    },
    {
        "operator_id": "OP-003",
        "name": "Zagros Cable Transport",
        "contact_person": "Mehdi Karimi",
        "phone": "+989351234567",
        "email": "office@zagros-transport.example",
        "location": "Lorestan, Iran",
        "description": "Cable transportation and material handling.",
        "status": "Inactive",
        "image_path": None,
    },
]


# ==========================================
# Sample Cableway Line Data
# ==========================================

SAMPLE_LINES = [
    {
        "line_id": "LINE-001",
        "operator_id": "OP-001",
        "name": "Main Mining Line",
        "location": "Northern Mining Site",
        "description": "Main material transportation line.",
        "status": "Active",
    },
    {
        "line_id": "LINE-002",
        "operator_id": "OP-001",
        "name": "Secondary Mining Line",
        "location": "Southern Mining Site",
        "description": "Secondary transportation line.",
        "status": "Active",
    },
    {
        "line_id": "LINE-003",
        "operator_id": "OP-002",
        "name": "Factory Lift Line A",
        "location": "Main Factory",
        "description": "Industrial lifting system.",
        "status": "Active",
    },
    {
        "line_id": "LINE-004",
        "operator_id": "OP-002",
        "name": "Factory Lift Line B",
        "location": "Storage Building",
        "description": "Material handling system.",
        "status": "Active",
    },
    {
        "line_id": "LINE-005",
        "operator_id": "OP-003",
        "name": "Transport Line 01",
        "location": "Western Site",
        "description": "Cable transportation system.",
        "status": "Inactive",
    },
]


# ==========================================
# Sample Cable Data
# ==========================================

SAMPLE_CABLES = [
    {
        "cable_id": "CAB-001",
        "designation": "Cable A-2025",
        "diameter_mm": 32,
        "length_m": 1200,
    },
    {
        "cable_id": "CAB-002",
        "designation": "Cable A-2026",
        "diameter_mm": 32,
        "length_m": 1200,
    },
    {
        "cable_id": "CAB-003",
        "designation": "Cable B-2025",
        "diameter_mm": 28,
        "length_m": 850,
    },
    {
        "cable_id": "CAB-004",
        "designation": "Cable C-2025",
        "diameter_mm": 24,
        "length_m": 600,
    },
    {
        "cable_id": "CAB-005",
        "designation": "Cable D-2025",
        "diameter_mm": 24,
        "length_m": 500,
    },
    {
        "cable_id": "CAB-006",
        "designation": "Cable E-2025",
        "diameter_mm": 30,
        "length_m": 900,
    },
]


# ==========================================
# Sample Cable Assignment History
# ==========================================

SAMPLE_CABLE_ASSIGNMENTS = [
    {
        "assignment_id": "ASG-001",
        "line_id": "LINE-001",
        "cable_id": "CAB-001",
        "installed_at": "2025-01-15",
        "removed_at": "2026-03-10",
        "replacement_reason": "Scheduled replacement",
    },
    {
        "assignment_id": "ASG-002",
        "line_id": "LINE-001",
        "cable_id": "CAB-002",
        "installed_at": "2026-03-10",
        "removed_at": None,
        "replacement_reason": None,
    },
    {
        "assignment_id": "ASG-003",
        "line_id": "LINE-002",
        "cable_id": "CAB-003",
        "installed_at": "2025-06-01",
        "removed_at": None,
        "replacement_reason": None,
    },
    {
        "assignment_id": "ASG-004",
        "line_id": "LINE-003",
        "cable_id": "CAB-004",
        "installed_at": "2025-09-20",
        "removed_at": None,
        "replacement_reason": None,
    },
    {
        "assignment_id": "ASG-005",
        "line_id": "LINE-004",
        "cable_id": "CAB-005",
        "installed_at": "2025-11-05",
        "removed_at": None,
        "replacement_reason": None,
    },
    {
        "assignment_id": "ASG-006",
        "line_id": "LINE-005",
        "cable_id": "CAB-006",
        "installed_at": "2025-02-10",
        "removed_at": None,
        "replacement_reason": None,
    },
]


# ==========================================
# Sample Inspection Data
# ==========================================

SAMPLE_INSPECTIONS = [
    {
        "inspection_id": "MRT-0001",
        "inspection_date": "2025-03-10",
        "operator_id": "OP-001",
        "line_id": "LINE-001",
        "cable_id": "CAB-001",
        "status": "Completed",
    },
    {
        "inspection_id": "MRT-0002",
        "inspection_date": "2025-08-15",
        "operator_id": "OP-001",
        "line_id": "LINE-002",
        "cable_id": "CAB-003",
        "status": "Completed",
    },
    {
        "inspection_id": "MRT-0003",
        "inspection_date": "2025-12-05",
        "operator_id": "OP-002",
        "line_id": "LINE-003",
        "cable_id": "CAB-004",
        "status": "Completed",
    },
    {
        "inspection_id": "MRT-0004",
        "inspection_date": "2026-02-18",
        "operator_id": "OP-001",
        "line_id": "LINE-001",
        "cable_id": "CAB-001",
        "status": "Completed",
    },
    {
        "inspection_id": "MRT-0005",
        "inspection_date": "2026-04-22",
        "operator_id": "OP-002",
        "line_id": "LINE-004",
        "cable_id": "CAB-005",
        "status": "Completed",
    },
    {
        "inspection_id": "MRT-0006",
        "inspection_date": "2026-08-12",
        "operator_id": "OP-001",
        "line_id": "LINE-001",
        "cable_id": "CAB-002",
        "status": "Completed",
    },
    {
        "inspection_id": "MRT-0007",
        "inspection_date": "2026-11-20",
        "operator_id": "OP-002",
        "line_id": "LINE-003",
        "cable_id": "CAB-004",
        "status": "Pending",
    },
    {
        "inspection_id": "MRT-0008",
        "inspection_date": "2026-12-05",
        "operator_id": "OP-003",
        "line_id": "LINE-005",
        "cable_id": "CAB-006",
        "status": "Pending",
    },
]


# ==========================================
# Sample Inspection File Data
# ==========================================

SAMPLE_FILES = [
    {
        "file_id": "FILE-001",
        "inspection_id": "MRT-0001",
        "file_name": "MRT_0001_signal.csv",
        "file_type": "CSV",
        "file_size_kb": 245,
    },
    {
        "file_id": "FILE-002",
        "inspection_id": "MRT-0002",
        "file_name": "MRT_0002_signal.csv",
        "file_type": "CSV",
        "file_size_kb": 310,
    },
    {
        "file_id": "FILE-003",
        "inspection_id": "MRT-0003",
        "file_name": "MRT_0003_signal.csv",
        "file_type": "CSV",
        "file_size_kb": 280,
    },
    {
        "file_id": "FILE-004",
        "inspection_id": "MRT-0004",
        "file_name": "MRT_0004_signal.csv",
        "file_type": "CSV",
        "file_size_kb": 325,
    },
    {
        "file_id": "FILE-005",
        "inspection_id": "MRT-0005",
        "file_name": "MRT_0005_signal.csv",
        "file_type": "CSV",
        "file_size_kb": 290,
    },
    {
        "file_id": "FILE-006",
        "inspection_id": "MRT-0006",
        "file_name": "MRT_0006_signal.csv",
        "file_type": "CSV",
        "file_size_kb": 350,
    },
]


# ==========================================
# Sample Analysis Results
# ==========================================

SAMPLE_ANALYSIS_RESULTS = [
    {
        "result_id": "RES-001",
        "inspection_id": "MRT-0001",
        "algorithm_version": "1.0",
        "analysis_date": "2025-03-11",
        "defect_count": 3,
        "maximum_signal": 0.82,
        "status": "Completed",
    },
    {
        "result_id": "RES-002",
        "inspection_id": "MRT-0002",
        "algorithm_version": "1.0",
        "analysis_date": "2025-08-16",
        "defect_count": 1,
        "maximum_signal": 0.54,
        "status": "Completed",
    },
    {
        "result_id": "RES-003",
        "inspection_id": "MRT-0003",
        "algorithm_version": "1.0",
        "analysis_date": "2025-12-06",
        "defect_count": 2,
        "maximum_signal": 0.67,
        "status": "Completed",
    },
    {
        "result_id": "RES-004",
        "inspection_id": "MRT-0004",
        "algorithm_version": "1.0",
        "analysis_date": "2026-02-19",
        "defect_count": 4,
        "maximum_signal": 0.91,
        "status": "Completed",
    },
    {
        "result_id": "RES-005",
        "inspection_id": "MRT-0005",
        "algorithm_version": "1.0",
        "analysis_date": "2026-04-23",
        "defect_count": 2,
        "maximum_signal": 0.63,
        "status": "Completed",
    },
    {
        "result_id": "RES-006",
        "inspection_id": "MRT-0006",
        "algorithm_version": "1.1",
        "analysis_date": "2026-08-13",
        "defect_count": 3,
        "maximum_signal": 0.76,
        "status": "Completed",
    },
]


# ==========================================
# Sample Activity Data
# ==========================================

SAMPLE_ACTIVITIES = [
    {
        "activity_id": "ACT-001",
        "description": "Inspection MRT-0006 completed.",
        "date": "2026-08-13",
        "operator_id": "OP-001",
    },
    {
        "activity_id": "ACT-002",
        "description": "New inspection file uploaded.",
        "date": "2026-11-20",
        "operator_id": "OP-002",
    },
    {
        "activity_id": "ACT-003",
        "description": "Inspection MRT-0007 registered.",
        "date": "2026-11-20",
        "operator_id": "OP-002",
    },
    {
        "activity_id": "ACT-004",
        "description": "Inspection MRT-0008 registered.",
        "date": "2026-12-05",
        "operator_id": "OP-003",
    },
]


# ==========================================
# Sample Signal Data
# ==========================================

SAMPLE_SIGNAL_DATA = {
    "position": [
        0, 1, 2, 3, 4, 5, 6, 7, 8, 9,
        10, 11, 12, 13, 14, 15, 16, 17, 18, 19,
    ],
    "signal": [
        0.10, 0.15, 0.12, 0.20, 0.18,
        0.25, 0.30, 0.22, 0.18, 0.15,
        0.20, 0.35, 0.45, 0.38, 0.25,
        0.20, 0.18, 0.22, 0.15, 0.10,
    ],
}


# ==========================================
# Sample MFL Results
# ==========================================

SAMPLE_MFL_RESULTS = {
    "analysis_status": "Not Performed",
    "defect_count": None,
    "maximum_signal": None,
    "analysis_note": (
        "MFL analysis is not connected yet. "
        "The results will be displayed in a future stage."
    ),
}


# ==========================================
# Sample Statistics
# ==========================================

SAMPLE_STATISTICS = {
    "total_inspections": len(SAMPLE_INSPECTIONS),
    "completed_inspections": sum(
        item["status"] == "Completed"
        for item in SAMPLE_INSPECTIONS
    ),
    "pending_inspections": sum(
        item["status"] == "Pending"
        for item in SAMPLE_INSPECTIONS
    ),
    "total_operators": len(SAMPLE_OPERATORS),
    "active_operators": sum(
        item["status"] == "Active"
        for item in SAMPLE_OPERATORS
    ),
    "total_lines": len(SAMPLE_LINES),
    "total_cables": len(SAMPLE_CABLES),
    "total_analysis_results": len(SAMPLE_ANALYSIS_RESULTS),
}
