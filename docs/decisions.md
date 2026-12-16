# MRT Inspection Software — Decisions Log

This document records confirmed decisions, provisional assumptions, and unresolved questions.

## 1. Confirmed Decisions

| ID | Decision |
|---|---|
| D001 | Python is the main programming language. |
| D002 | Streamlit is the initial UI framework. |
| D003 | Plotly is used for interactive plots. |
| D004 | The application must support Persian UI text. |
| D005 | Jalali dates are required in the user interface. |
| D006 | Both light and dark themes must be supported. |
| D007 | The current system supports one employer with multiple operators and cableway lines. |
| D008 | Each operator may manage multiple cableway lines. Each cableway line belongs to one operator. |
| D009 | Operators have read-only access to information and results authorized by the employer. |
| D010 | Only the employer can upload inspection files. |
| D011 | Inspection results must be stored separately from static cable information. |
| D012 | Previous cables and inspection records must remain accessible after cable replacement. |
| D013 | Each cableway line can have only one active cable at a time. |
| D014 | Cable installation and replacement history is managed through LineCableAssignment records. |
| D015 | Each inspection belongs to a specific cable. |
| D016 | An inspection may contain one or multiple files. |
| D017 | An inspection may have multiple analysis results. Previous results must be preserved for comparison between algorithm versions. |
| D018 | Individual analysis results can be deleted by their IDs. Bulk deletion is not currently required. |
| D019 | Inspection file storage must remain independent of the selected storage backend. Local storage is used during development; cloud storage remains a possible deployment option. |
| D020 | Signal Viewer is accessed through the MFL page, not the sidebar. |
| D021 | Inspection history and its filters are integrated into the MFL section. |
| D022 | The main application entry point (app.py) will be integrated after the required modules are developed. |
| D023 | Application services must enforce access permissions; hiding UI elements alone is not sufficient. |

## 2. Provisional Assumptions

| ID | Assumption |
|---|---|
| A001 | The application may eventually be deployed as a multi-user web application. |
| A002 | The relationship between a cable and a cableway line may change over time through cable replacement. |
| A003 | The employer may be represented by a company rather than an individual person. |

These assumptions may be revised when more project information becomes available.

## 3. Unresolved Questions

| ID | Question |
|---|---|
| U001 | What are the actual inspection file formats and extensions? |
| U002 | What is the internal structure of inspection files? |
| U003 | What are the signal units and sampling rate? |
| U004 | Can one file contain multiple inspections? |
| U005 | Which database technology will be used in deployment? |
| U006 | Will deployment use cloud hosting or a private server? |
| U007 | What are the final MFL analysis and cable classification algorithms? |
| U008 | What are the final inspection report fields and warning rules? |
| U009 | What is the final relationship between cable replacement events and inspection scheduling? |
| U010 | What are the detailed access permissions and visibility rules for each operator? |

## 4. Change History

Decisions and assumptions should be updated here whenever important project requirements change.

| Date | ID | Change |
|---|---|---|
| 2026-12-08 | Initial | Initial project decisions and assumptions recorded. |
| 2026-12-13 | D007-D023 | Updated decisions based on the implemented database models, services, cable replacement logic, analysis result management, storage architecture, and access principles. |
| 2026-12-13 | A001-A003 | Reviewed and updated provisional assumptions. |
| 2026-12-13 | U001-U010 | Updated unresolved questions to reflect the current project state. |