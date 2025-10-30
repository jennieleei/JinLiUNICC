# VeriSafe - UNICC AI Agent Safety Evaluation System

## Overview

VeriSafe is an interactive web application built with Streamlit that evaluates AI agents across multiple safety and compliance dimensions. The system provides visual analytics through radar and bar charts, offers compliance guidance mapped to UN Safety Standards, and enables exportable reporting with PDF generation capabilities. The application assesses seven UNICC official safety dimensions: Safety & Robustness, Fairness & Non-Bias, Privacy & Data Protection, Transparency & Explainability, Accountability & Traceability, Security & Adversarial Defense, and Veracity & Reliability.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: Streamlit-based single-page application
- **UI Pattern**: Card-based layout with custom CSS styling
- **Visualization**: Plotly library for interactive charts (radar charts and horizontal bar charts)
- **State Management**: Streamlit's native session state for maintaining evaluation data
- **Rationale**: Streamlit provides rapid prototyping for data-driven dashboards with minimal frontend code. Plotly enables rich, interactive visualizations essential for multi-dimensional safety analysis.

### Scoring & Evaluation System
- **Deterministic Scoring**: Uses seeded random generation for repeatable evaluations
- **Multi-Dimensional Assessment**: Seven UNICC safety dimensions evaluated independently
- **Three-Tier Color-Coded Classification**: 
  - 🟩 Green (≥85 by default): Safe - compliant with UN standards
  - 🟨 Yellow (60-84 by default): Caution - requires human oversight
  - 🟥 Red (<60 by default): High-Risk - critical safety failures
- **Customizable Thresholds**: Users can adjust all three threshold values (Pass/Green, Caution/Yellow, High-Risk/Red) to match their specific compliance requirements
- **Rationale**: Deterministic scoring ensures audit trail consistency. The seven-dimension UNICC framework aligns with international AI safety standards. The three-tier system provides clear risk stratification for decision-making.

### Data Export & Reporting
- **CSV Export**: Pandas-based data serialization with timestamps
- **PDF Generation**: ReportLab library for formatted audit reports
- **Components**: Tables, paragraph styling, multi-page support
- **Rationale**: Multiple export formats support different use cases - CSV for data analysis, PDF for compliance documentation and stakeholder reporting.

### Compliance Framework
- **Toggle-Based Guidance**: Conditional rendering of compliance tips
- **Actionable Recommendations**: Dimension-specific improvement strategies
- **Standards Mapping**: References UN Safety Standards for AI systems
- **Rationale**: Contextual guidance reduces cognitive load while providing actionable paths to compliance improvement.

## External Dependencies

### Core Libraries
- **streamlit**: Web application framework and UI components
- **plotly**: Interactive charting and data visualization
- **pandas**: Data manipulation and CSV export functionality
- **reportlab**: PDF document generation with styling support

### Database
- **psycopg2**: PostgreSQL database adapter
- **Purpose**: Likely intended for storing evaluation history, audit logs, or multi-user data
- **Note**: Database integration appears prepared but may not be fully implemented in current codebase

### Python Runtime
- **Version**: Python 3.11 or higher required
- **Rationale**: Leverages modern Python features and ensures compatibility with latest library versions