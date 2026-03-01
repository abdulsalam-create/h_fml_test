# AI-Powered Bug Bounty Assistant

A modular, AI-powered bug bounty assistant designed to help ethical hackers discover, organize, and prioritize vulnerabilities across web applications and APIs. This tool integrates outputs from popular security scanners (Nmap, Subfinder, Amass, WPScan, Nuclei, Nikto, Burp Suite), normalizes them, and uses a hybrid architecture (LLM reasoning core + rule-based engine) to classify findings, reduce false positives, correlate duplicate results, and rank vulnerabilities.

**Crucially, this tool implements strict ethical guardrails: it generates safe validation checklists, does not perform automated exploitation, brute-forcing, or DoS, and requires authorization.**

## Architecture Overview

The system uses a **Hybrid Architecture** combining a Rule-Based Engine and an LLM Reasoning Core:

1.  **Ingestion & Parsers:** Standardized parsers ingest JSON/XML/TXT outputs from various scanners and normalize them into a standard internal format.
2.  **Rule-Based Engine:** Fast, deterministic classification and correlation (e.g., matching known CVEs, clustering duplicate IPs/endpoints).
3.  **LLM Reasoning Core:** AI-driven analysis for context-aware classification (e.g., distinguishing true business logic flaws from false positives), generating non-destructive validation checklists, and ranking based on impact and potential bounty value.
4.  **Vector Embeddings:** (Future/Scaling) For clustering similar vulnerabilities across large scopes.
5.  **Ethical Guardrails:** A strict layer ensuring generated steps are authorized and non-destructive.

## Database Schema (MVP: SQLite, Scalable to Postgres)

*   **Project:** Groups multiple targets and scans under a specific bug bounty program.
    *   `id`, `name`, `description`, `created_at`
*   **Target:** Domains, subdomains, IPs, or APIs.
    *   `id`, `project_id`, `identifier` (e.g., `api.example.com`), `type` (domain, ip, url), `created_at`
*   **Scan:** A specific run of a tool against a target.
    *   `id`, `target_id`, `tool_name` (e.g., nmap, nuclei), `status`, `scanned_at`
*   **Finding:** Normalized vulnerability or misconfiguration.
    *   `id`, `scan_id`, `title`, `description`, `severity`, `type` (e.g., XSS, SQLi), `raw_data`, `llm_analysis`, `validation_steps`, `status` (open, validated, false_positive), `bounty_value_estimate`, `created_at`

## API Design

*   `POST /api/v1/projects` - Create a new project.
*   `GET /api/v1/projects/{project_id}/findings` - List findings for a project.
*   `POST /api/v1/scans/upload` - Upload raw scan results (JSON/XML).
    *   Payload: `{ "project_id": 1, "tool": "nuclei", "data": "..." }`
*   `GET /api/v1/findings/{finding_id}` - Get detailed finding info including LLM validation checklist.
*   `POST /api/v1/findings/{finding_id}/analyze` - Trigger LLM re-analysis or correlation.
*   `GET /api/v1/reports/export` - Export findings (JSON, Markdown, PDF).

## MVP Structure

```
.
├── app
│   ├── api              # FastAPI endpoints
│   ├── core             # Config, DB setup, logging
│   ├── models           # SQLAlchemy models
│   ├── schemas          # Pydantic schemas (Dast/Request/Response)
│   └── services         # Parsers, LLM/Rule engine, Guardrails
├── cli                  # Typer-based CLI for easy interaction
├── tests                # Pytest unit and integration tests
├── requirements.txt
└── README.md
```

## Roadmap for Scaling

1.  **Phase 1 (MVP):** SQLite, FastAPI, Basic Rule Engine + Mock/Basic OpenAI integration, Nmap/Nuclei parsers.
2.  **Phase 2 (Scale):** Migrate to PostgreSQL. Add asynchronous processing (Celery + Redis) for large scan file parsing and LLM API calls.
3.  **Phase 3 (AI & Insights):** Introduce Vector Database (e.g., Qdrant or Pinecone) for clustering similar findings. Implement a researcher feedback loop where human validation improves future LLM classifications.
4.  **Phase 4 (Enterprise):** RBAC (Role-Based Access Control), Multi-tenant support, automated Jira/Slack integrations.
