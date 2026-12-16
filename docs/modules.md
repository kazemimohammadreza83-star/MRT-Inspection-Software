# MRT Inspection Software — Module Documentation

## 1. Purpose

This document describes the responsibilities, interfaces, and dependencies of the software modules.

It will be updated as modules are implemented or modified.

## 2. Existing Modules

### 2.1 UI

| Module | Responsibility |
|---|---|
| `dashboard.py` | Main dashboard |
| `inspection_info.py` | Display inspection and related information |
| `mfl_view.py` | Display MFL analysis results |
| `signal_view.py` | Display and visualize inspection signals |
| `statistics_view.py` | Display statistical information |
| `trend_view.py` | Display inspection trends |
| `upload.py` | Inspection file upload interface |
| `history_view.py` | Display inspection history |
| `layout.py` | Shared layout and interface components |
| `operator_management.py` | Operator management interface |
| `cableway_management.py` | Cableway line management interface |
| `cableway_information.py` | Display cableway, cable, and inspection information |
| `system_management.py` | System management interface |
| `table_utils.py` | Shared table utilities |
### 2.2 Visualization

| Module | Responsibility |
|---|---|
| `plots.py` | Plotly-based charts and signal visualization |

### 2.3 Data

| Module | Responsibility |
|---|---|
| `sample_data.py` | Temporary sample data for development and testing |

### 2.4 Application

| Module | Responsibility |
|---|---|
| `app.py` | Application entry point and page integration |
| `config.py` | Application configuration |

`Back_Up.py` is a personal backup file and is not part of the application architecture.

### 2.5 Services

| Module | Responsibility | Status |
|---|---|---|
| `operator_service.py` | Operator registration and retrieval | Tested |
| `line_service.py` | Cableway line management | Tested |
| `cable_service.py` | Cable management, assignment, and replacement | Tested |
| `inspection_service.py` | Inspection registration and retrieval | Tested |
| `inspection_file_service.py` | Inspection file registration, upload, retrieval, opening, and deletion | Tested |
| `analysis_result_service.py` | Analysis result registration, retrieval, validation, and deletion | Tested |
| `employer_service.py` | Employer registration and retrieval | Implemented |
| `operator_permission_service.py` | Operator access permission management | Implemented |
| `pdf_report_service.py` | PDF report generation | Implemented |
### 2.6 Database

| Module | Responsibility |
|---|---|
| `connection.py` | Database connection and session management |
| `models.py` | SQLAlchemy database models |

### 2.7 Storage

| Module | Responsibility |
|---|---|
| `file_storage.py` | Physical file storage, retrieval, deletion, and temporary file staging |

The storage implementation is currently local and designed to remain independent of the final storage backend.

## 3. Planned Modules

### 3.1 User Management

- Authentication
- User accounts
- Roles and permissions
- Account administration

### 3.2 Information Management

- Employer management
- Operator management
- Cableway line management
- Cable information
- Cable installation and replacement history

### 3.3 Inspection Management

- Inspection registration
- File upload and validation
- File storage
- Inspection history
- Inspection-to-cable association

### 3.4 Engineering Analysis

- Signal processing
- MFL analysis
- LMA calculation
- Defect detection
- Cable condition classification
- Analysis result management
- Analysis version tracking

### 3.5 Reporting and Monitoring

- Inspection reports
- Cable status
- Warnings
- Statistical analysis
- Inspection trends

## 4. Layer Responsibilities

| Layer | Main Responsibility |
|---|---|
| UI | User interaction and data presentation |
| Services | Application workflows and coordination |
| Core | Engineering algorithms and technical validation |
| Database | Persistent data storage and retrieval |
| Storage | Uploaded file storage and file access |
| Visualization | Charts and graphical representation |

## 5. Module Dependency Rules

1. UI modules communicate with Services.
2. Services coordinate Core, Database, and Storage.
3. Core modules must not depend on Streamlit or UI modules.
4. Database modules must not depend on Streamlit.
5. Visualization modules should receive prepared data rather than implement engineering calculations.
6. File parsers must be independent of the UI.
7. The application entry point coordinates the UI but should not contain engineering logic.
8. Services should not contain UI-specific code.
9. Storage implementation should remain independent of the application workflow and replaceable when necessary.

## 6. Development Status

Module status:

- Existing: Present in the current project.
- Planned: Not yet implemented.
- In Progress: Currently being developed.
- Tested: Implementation has passed its relevant tests.

The status of each module will be updated during development.

## 7. Documentation Rules

Whenever a module is created or significantly modified, document:

- Purpose
- Main functions
- Inputs
- Outputs
- Dependencies
- Testing status

## 8. Important Design Considerations

- Inspection records and inspection files are separate entities.
- Inspection records are associated with cables to preserve cable inspection history.
- Analysis results are stored separately from cable information and raw inspection files.
- Multiple analysis results may be associated with one inspection.
- Previous analysis results should be preserved to support future comparison between algorithm versions.
- Group deletion of analysis results is not currently implemented but may be added later.
- Storage should support future migration from local storage to a cloud-based backend.
