# MRT Inspection Software — Architecture

## 1. Project Overview

A software system for Magnetic Rope Testing (MRT) inspection, signal processing, MFL analysis, inspection history, and cable condition monitoring.

The initial user interface is developed with Python and Streamlit.

The architecture is designed to support future deployment as a web-based application.

## 2. Main Subsystems

1. **User Management**
   - Authentication
   - Roles and permissions
   - Account management

2. **Information Management**
   - Employer information
   - Operator information
   - Cableway lines
   - Cable information
   - Cable installation and replacement history

3. **Inspection Management**
   - Inspection records
   - Inspection file uploads
   - Inspection history
   - Inspection-to-cable relationships

4. **Engineering Analysis**
   - Signal processing
   - MFL analysis
   - LMA calculation
   - Defect detection
   - Analysis algorithm versioning

5. **Reporting and Monitoring**
   - Cable condition
   - Inspection results
   - Warnings
   - Trends and statistics
   - Comparison of inspection results

6. **User Interface**
   - Dashboards
   - Forms
   - Charts
   - Navigation
   - Role-based views

## 3. Software Layers

- **UI:** Streamlit interface and user interaction.
- **Services:** Application logic, validation coordination, and workflow management.
- **Core:** Engineering calculations, signal processing, and domain validation.
- **Database:** Relational data models and persistence.
- **Storage:** Uploaded inspection files and storage operations.

The storage implementation must remain independent of the selected storage backend. Local storage is used during development, while cloud storage may be introduced in deployment.

## 4. Dependency Rules

- UI communicates with Services.
- Services coordinate Core, Database, and Storage.
- Core must remain independent of UI and Database.
- Database must remain independent of Streamlit.
- Storage manages file storage operations independently of the application workflow.
- File parsing and engineering analysis should remain separate from storage implementation.
- Application modules should communicate through clearly defined service interfaces.

## 5. Initial Data Model

The initial organizational hierarchy is:

Employer → Operator → CablewayLine

The current system supports one employer and multiple operators.

Each operator may have multiple cableway lines.

CablewayLine ↔ Cable:

Managed through `LineCableAssignment` to preserve cable installation and replacement history.

A cableway line can have only one active cable at a time.

Cable → Inspection → AnalysisResult

Each inspection belongs to a specific cable.

Inspection → InspectionFile:

The relationship supports one or multiple files per inspection.

Inspection → AnalysisResult:

An inspection may have multiple analysis results. Previous results must be preserved to support comparison between different analysis algorithm versions.

## 6. User Access Principles

- The employer is responsible for uploading inspection files.
- Operators have read-only access to the information and results made available to them.
- Operator visibility is controlled by employer-defined permissions.
- User interface access restrictions should be enforced through application services, not only by hiding UI elements.

Detailed authentication and authorization implementation will be developed in a later stage.

## 7. Development Principles

- Build and test modules incrementally.
- Keep engineering algorithms independent of the user interface.
- Separate static cable information from inspection results.
- Preserve historical inspection records and previous analysis results.
- Keep file parsing independent of file formats and storage backends.
- Design the application to allow a future frontend replacement.
- Keep storage implementation independent of the selected backend.
- Avoid unnecessary changes to working modules.
- Prefer readable, modular, and maintainable Python code.