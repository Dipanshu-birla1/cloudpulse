# CloudPulse — Serverless API Uptime & Latency Monitor

![AWS](https://img.shields.io/badge/AWS-Lambda%20%7C%20API%20Gateway%20%7C%20DynamoDB%20%7C%20EventBridge-FF9900?style=flat-square&logo=amazon-aws&logoColor=white)
![AWS SAM](https://img.shields.io/badge/IaC-AWS%20SAM-232F3E?style=flat-square&logo=amazon-aws&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![Powertools](https://img.shields.io/badge/Observability-Powertools%20for%20AWS%20Lambda-00A4A6?style=flat-square)

**CloudPulse** is a lightweight, serverless API uptime and latency monitoring platform built for developers, indie hackers, and small engineering teams. Register any HTTP/HTTPS endpoint through a clean dark-mode dashboard, trigger on-demand health checks, and track automated background pings recording HTTP status codes, `UP`/`DOWN` status, and response latency in milliseconds.

---

## Architecture & AWS Usage

CloudPulse is architected as a fully serverless stack defined in `template.yaml` using **AWS SAM**.

### AWS Open Source Tools
- **AWS SAM (Serverless Application Model):** Defines the entire infrastructure as code in `template.yaml` (Lambda functions, API Gateway routes, DynamoDB table, and EventBridge cron schedule).
- **Powertools for AWS Lambda (Python):** Provides structured JSON logging (`Logger`) and custom **Amazon CloudWatch** latency metrics (`Metrics`).

### AWS Services
- **AWS Lambda (Python 3.12):** Runs both the REST API handler (`backend/api.py`) and the scheduled health-check worker (`backend/monitor.py`).
- **Amazon API Gateway:** Exposes REST CRUD endpoints (`/monitors`, `/monitors/{id}`) with CORS enabled for the dashboard.
- **Amazon DynamoDB:** Serverless NoSQL storage (`CloudPulseMonitors`) for registered endpoints, status codes, and latency history.
- **Amazon EventBridge:** Triggers the monitoring Lambda automatically every 5 minutes (`rate(5 minutes)`).
- **Amazon CloudWatch:** Collects structured Lambda logs and custom `EndpointLatency` metrics.

---

## Project Structure

```text
cloudpulse/
├── backend/
│   ├── api.py            # AWS Lambda REST API handler (CRUD + immediate ping)
│   ├── monitor.py        # EventBridge-scheduled AWS Lambda health-check worker
│   └── local_server.py   # Zero-dependency local preview server for demos
├── frontend/
│   └── index.html        # Dark-mode Tailwind CSS monitoring dashboard
├── tests/
│   └── test_monitor.py   # Unit tests for URL pinging logic (pytest)
├── template.yaml         # AWS SAM Infrastructure as Code template
├── requirements.txt      # Python dependencies
└── README.md             # Project documentation
