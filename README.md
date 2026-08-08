# 📊 Sales Dashboard Generator

![Sales Dashboard Generator](screenshots/banner.png)

> A professional FastAPI-powered analytics platform that transforms raw Excel sales data into executive dashboards, interactive visualizations, and executive PDF reports.

---

## 📌 Overview

Sales Dashboard Generator is a backend analytics platform built with **FastAPI** that automates the process of cleaning, analyzing, and visualizing Excel sales datasets.

Instead of manually cleaning spreadsheets and building reports, users simply upload an Excel workbook and receive:

- A cleaned dataset
- Business KPI analysis
- Data quality assessment
- Interactive Plotly visualizations
- Executive HTML dashboard
- Executive PDF report
- AI-style executive business insights

This project demonstrates modern backend software engineering practices including API development, modular architecture, data processing, business analytics, automated reporting, visualization, testing, Docker containerization, configuration management, and clean software design.

---

# ✨ Features

## 📂 Data Processing

- Upload Excel workbooks (.xlsx)
- Automatic validation
- Remove duplicate rows
- Remove empty rows
- Normalize column names
- Trim text values
- Preserve original dataset statistics

---

## 📈 Business Analytics

- Total Revenue
- Total Orders
- Total Products Sold
- Average Order Value
- Best Selling Product
- Top Customer

---

## 📊 Data Quality Engine

- Overall Quality Score
- Letter Grade
- Completeness Analysis
- Consistency Analysis
- Duplicate Analysis
- Missing Value Analysis
- Standardization Analysis

---

## 📉 Interactive Visualizations

- Revenue by Product
- Revenue by Customer
- Product Distribution
- Revenue Trend
- Interactive Plotly Charts
- PNG Export Support

---

## 📑 Reporting

- Professional HTML Dashboard
- Executive PDF Report
- Executive Insights
- Dynamic Report Metadata
- Cleaning Report
- Data Quality Scorecard
- Report Generation Timestamp

---

## ⚙ Engineering Features

- FastAPI REST API
- Modular Service Architecture
- Docker Support
- Docker Compose
- Structured Logging
- Environment Configuration
- Unit Testing
- Integration Testing
- Swagger Documentation

---

# Architecture

```text
                   ┌────────────────────┐
                         │     Excel File     │
                         └──────────┬─────────┘
                                    │
                                    ▼
                         ┌────────────────────┐
                         │     FastAPI API    │
                         │    Upload Layer    │
                         └──────────┬─────────┘
                                    │
                                    ▼
                         ┌────────────────────┐
                         │   Data Processing  │
                         │       Pandas       │
                         └──────────┬─────────┘
                                    │
              ┌─────────────────────┼─────────────────────┐
              │                     │                     │
              ▼                     ▼                     ▼
       ┌────────────┐        ┌────────────┐        ┌────────────┐
       │  Cleaning  │        │    KPIs    │        │   Quality  │
       │   Report   │        │   Report   │        │   Report   │
       └──────┬─────┘        └──────┬─────┘        └──────┬─────┘
              │                     │                     │
              └─────────────────────┼─────────────────────┘
                                    │
                                    ▼
                         ┌────────────────────┐
                         │ Executive Insights │
                         └──────────┬─────────┘
                                    │
                                    ▼
                         ┌────────────────────┐
                         │ Plotly Charts      │
                         └──────────┬─────────┘
                                    │
                       ┌────────────┴────────────┐
                       │                         │
                       ▼                         ▼
              ┌─────────────────┐      ┌─────────────────┐
              │ HTML Dashboard  │      │   PDF Report    │
              └─────────────────┘      └─────────────────┘
```

---

## 🖼 Screenshots

## Dashboard Overview

![Dashboard Overview](screenshots/dashboard.png)

---

## Executive Insights

![Executive Insights](screenshots/executive-insights.png)

---

## Interactive Charts

![Interactive Charts](screenshots/charts.png)

---

## Data Quality Scorecard

![Data Quality Scorecard](screenshots/quality-score.png)

---

## Executive PDF Report

![Executive PDF Report](screenshots/pdf_report.png)

---

## Swagger API

![Swagger API](screenshots/swagger.png)

---

# 🛠 Tech Stack

| Category | Technologies |
|----------|--------------|
| Backend | FastAPI |
| Language | Python 3.14 |
| Data Processing | Pandas |
| Visualization | Plotly |
| PDF Generation | ReportLab |
| Testing | Pytest |
| Containerization | Docker, Docker Compose |
| Documentation | Swagger UI (OpenAPI) |
| Version Control | Git & GitHub |

---

# 📁 Project Structure

```text
sales-dashboard-generator/
│
├── app/
│   ├── api/
│   ├── core/
│   ├── models/
│   ├── services/
│   │   ├── cleaning_service.py
│   │   ├── kpi_service.py
│   │   ├── chart_service.py
│   │   ├── report_service.py
│   │   ├── pdf_report_service.py
│   │   ├── quality_service.py
│   │   └── insight_service.py
│   │
│   └── main.py
│
├── data/
│   ├── uploads/
│   ├── reports/
│   └── charts/
│
├── tests/
│
├── screenshots/
│   ├── banner.png
│   ├── dashboard.png
│   ├── pdf_report.png
│   └── swagger.png
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── README.md
└── .gitignore
```

---

# 🚀 Getting Started

## Clone Repository

```bash
git clone https://github.com/HothoLina/sales-dashboard-generator.git

cd sales-dashboard-generator
```

---

## Create Virtual Environment

```bash
python -m venv .venv
```

---

## Activate

### Windows

```bash
.venv\Scripts\activate
```

### Linux / macOS

```bash
source .venv/bin/activate
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

# ▶ Run the Application

Development

```bash
uvicorn app.main:app --reload
```

Production

```bash
uvicorn app.main:app
```

---

## Swagger Documentation

```
http://localhost:8000/docs
```

---

# 🐳 Run with Docker

Build

```bash
docker compose up --build
```

Run

```bash
docker compose up
```

Stop

```bash
docker compose down
```

---

# 📡 API Endpoint

## Upload Excel Workbook

```
POST /upload/
```

### Returns

- Cleaning Report
- KPI Report
- Quality Report
- Executive Insights
- Interactive Charts
- HTML Dashboard
- Executive PDF Report

---

# 📄 Example Response

```json
{
  "success": true,
  "filename": "Sales.xlsx",
  "worksheet": "Sheet1",
  "rows": 299,
  "columns": 5,
  "quality_score": 94,
  "grade": "Good",
  "report": "dashboard.pdf"
}
```

---

# 🧠 Executive Insights

The application automatically generates executive-level business summaries such as:

- Revenue performance
- Best selling product
- Highest value customer
- Data cleaning summary
- Overall data quality
- Business recommendations

---

# 💡 Skills Demonstrated

- REST API Development
- Backend Architecture
- Data Engineering Fundamentals
- Excel Data Processing
- Business KPI Analytics
- Data Cleaning Pipelines
- Interactive Data Visualization
- Executive Reporting
- PDF Generation
- Report Automation
- Software Testing
- Docker Containerization
- Configuration Management
- Structured Logging
- Error Handling
- Modular Software Design

---

# 🛣 Roadmap

## Completed

- [x] Excel Upload
- [x] Data Validation
- [x] Data Cleaning Pipeline
- [x] KPI Analytics
- [x] Data Quality Engine
- [x] Interactive Plotly Charts
- [x] HTML Dashboard
- [x] Executive PDF Report
- [x] Executive Insights
- [x] Dynamic Report Metadata
- [x] Revenue Trend Analytics
- [x] Enterprise Dashboard Styling

---

# 📚 What I Learned

Building this project strengthened my experience in:

- Designing modular backend architectures using FastAPI
- Building reusable service layers for analytics and reporting
- Processing and cleaning Excel datasets with Pandas
- Creating interactive visualizations with Plotly
- Generating professional PDF reports with ReportLab
- Structuring applications for maintainability and scalability
- Applying software engineering best practices such as testing, logging, configuration management, and Docker containerization

---

## Future Improvements

- [ ] User Authentication
- [ ] PostgreSQL Integration
- [ ] Scheduled Report Generation
- [ ] Email Report Delivery
- [ ] Cloud Deployment
- [ ] Multi-user Dashboard
- [ ] Role-Based Access Control
- [ ] Machine Learning Sales Forecasting

---

# 🎯 Why This Project?

This project was developed to demonstrate practical backend software engineering and business analytics skills rather than simply generating charts.

It showcases:

- Clean Architecture
- Service-Oriented Design
- Business Intelligence Reporting
- Data Engineering Fundamentals
- Professional Report Generation
- Interactive Analytics
- Modern Python Backend Development
- Production-Oriented Engineering Practices

---

# 👨‍💻 Author

**Hotho**

Software Engineer specializing in Backend Development, Data Engineering, and Python Automation.

GitHub:

https://github.com/HothoLina

---

# 📄 License

This project is released under the MIT License.