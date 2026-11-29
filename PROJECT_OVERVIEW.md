# DevLens-AI: Comprehensive Project & Architecture Documentation

> **DevLens-AI** is an enterprise-grade, full-stack AI platform for static code analysis, architectural health auditing, technical debt prediction, and automated vulnerability remediation.

---

## 1. Project Overview & Problem Statement

Modern software teams struggle with accumulating technical debt, hidden security vulnerabilities, tangled architecture dependencies ("God files" and circular imports), and complex pull requests that take hours to review manually.

**DevLens-AI** solves this by providing:
1. **Multi-Source Ingestion**: Analyzes complete GitHub repositories, targeted Pull Request diffs, or direct ZIP archive uploads.
2. **Multi-Tier Static Analysis**:
   - Python AST (Abstract Syntax Tree) parsing for dependency coupling, architecture bottlenecks, and boundary violations.
   - Radon-based cyclomatic complexity profiling.
   - High-throughput regex secret detection (AWS keys, private keys, API tokens).
   - Open-source vulnerability scanning (CVEs) powered by Google's OSV (Open Source Vulnerabilities) REST API.
3. **Calibrated Machine Learning Scoring**:
   - Feature vector extraction to predict repository risk and technical debt with an Explainability Engine highlighting top drivers and refactoring priorities.
4. **Grounded AI Assistance & Generative AI**:
   - Domain-specific RAG (Retrieval-Augmented Generation) chat engine using Google Gemini (`gemini-2.5-flash`), featuring intent routing and direct file-and-line citations.
   - Automated AI Git Diff Patch Generator that creates syntax-highlighted remediations for detected code smells.
5. **Continuous Verification & Team Trends**:
   - Scan diff comparison engine using SHA-1 finding fingerprinting to detect regressions vs. resolved issues between commits.
   - Cross-repository team analytics tracking code health trends over 14–90 day windows.

---

## 2. Production Deployment & Cloud Topology

The project is architected as a decoupled, cloud-native system designed for high availability and low cost:

```
                      +-----------------------------+
                      |       USER / BROWSER        |
                      +--------------+--------------+
                                     |
                                     v
                        +--------------------------+
                        |  Frontend: Vercel        |
                        |  Next.js 16 (App Router) |
                        |  React 19 + TypeScript   |
                        +------------+-------------+
                                     |  REST APIs / JSON
                                     v
                        +--------------------------+
                        |  Backend: Render         |
                        |  Dockerized Python 3.11  |
                        |  FastAPI + Uvicorn       |
                        |  + Embedded RQ Worker    |
                        +---+------------------+---+
                            |                  |
           Enqueues / Polls |                  | SQLAlchemy ORM
                            v                  v
                 +-------------------+   +--------------------+
                 |  Upstash Redis    |   |  Supabase Postgres |
                 |  (Serverless RQ)  |   |  (Managed Relational|
                 |  Job Queue & State|   |   Database + JSONB)|
                 +-------------------+   +--------------------+
                            |
                            +----------------> External Integrations:
                                               * Google Gemini AI API
                                               * Google OSV Vulnerability API
                                               * GitHub REST API & Git CLI
```

### Infrastructure Components
* **Frontend**: Hosted on **Vercel** (`https://devlens-ai.vercel.app` / `https://devlens-ai-frontend.vercel.app`).
* **Backend API & Worker**: Hosted on **Render** as a Linux Docker container (`python:3.11-slim` with `git`, `libpq-dev`, `build-essential`).
  - *Embedded Worker Architecture*: To eliminate the cost of maintaining a separate worker dyno on Render, FastAPI's `lifespan` manager dynamically spawns the Python `rq` background worker as an embedded subprocess (`python -m app.worker.worker`) monitored through the main web container.
* **Database**: Hosted on **Supabase** (Managed PostgreSQL 15). Uses `SQLAlchemy 2.0` ORM and `Alembic` migrations for relational schema versioning and storing JSONB scan payloads.
* **Task Queue / Broker**: Hosted on **Upstash Redis** (Redis 7). Uses Python `rq` (Redis Queue) to handle asynchronous, compute-heavy repository cloning, AST extraction, and ML scoring.
* **AI Provider**: **Google Gemini** (`gemini-2.5-flash` via the `google-genai` SDK) for grounded codebase summaries, intent-based RAG chat, and unified Git diff generation.

---

## 3. Monorepo Structure

Managed using **Turborepo** and **pnpm workspaces**:

```
DevLens-AI/
├── apps/
│   ├── backend/               # FastAPI, RQ Worker, ML, AST Analysis, Gemini AI
│   │   ├── app/
│   │   │   ├── api/routes/    # REST endpoints: /scans, /team, /health
│   │   │   ├── core/          # Pydantic Settings, paths, config
│   │   │   ├── db/            # SQLAlchemy database engine and session
│   │   │   ├── models/        # Postgres schema definitions (Scan model)
│   │   │   ├── schemas/       # Pydantic request/response validation
│   │   │   ├── services/
│   │   │   │   ├── ai/        # Gemini LLM, RAG retriever, fix generator
│   │   │   │   ├── analysis/  # AST parser, Radon, OSV client, Git cloner
│   │   │   │   └── ml/        # Risk model, debt model, explainability
│   │   │   └── worker/        # RQ queue setup, worker process, job runner
│   │   ├── Dockerfile         # Python 3.11 production container
│   │   └── requirements.txt   # Backend Python dependencies
│   │
│   └── frontend/              # Next.js 16 App Router web application
│       ├── app/               # Routes: /analyze, /scanning, /dashboard, /compare, /team
│       ├── components/        # Radix UI, Framer Motion, Recharts components
│       ├── hooks/             # Custom React hooks (toast, polling)
│       ├── lib/api/           # Strongly typed API client & interfaces
│       └── package.json       # Frontend dependencies (React 19, Tailwind)
│
├── packages/
│   ├── ui/                    # Reusable React component library
│   ├── eslint-config/         # Shared ESLint configuration
│   └── typescript-config/     # Base tsconfig configurations
│
├── infra/
│   └── docker/
│       └── docker-compose.yml # Local development orchestrator (API, Worker, Postgres, Redis)
├── turbo.json                 # Turborepo task pipeline configuration
├── pnpm-workspace.yaml        # Workspace package definitions
└── package.json               # Root monorepo script definitions
```

---

## 4. Backend Engineering Deep Dive (`apps/backend`)

### 4.1 Ingestion Engine (`jobs.py`, `git_utils.py`, `github_api.py`, `zip_utils.py`)
1. **GitHub Full Repository**:
   - Clones with `--depth=1` to minimize bandwidth and disk consumption.
   - Verifies target refs (branches, tags, SHAs) using `checkout_ref`.
2. **GitHub Pull Request (Diff-Only)**:
   - Fetches PR metadata and changed file lists via GitHub REST API (`/repos/{owner}/{repo}/pulls/{number}`).
   - Fetches the PR head directly via synthetic Git refs (`git fetch origin pull/{pr_number}/head`).
   - Scopes static analysis exclusively to the changed files, reducing execution time by up to 90%.
3. **ZIP Archive Upload**:
   - Receives multipart streaming upload via `/api/scans/upload-zip`.
   - Extracts into an ephemeral workspace with path traversal protection (`safe_extract_zip`).
   - Ensures guaranteed file cleanup in `finally` blocks upon scan completion or failure.

### 4.2 Multi-Stage Asynchronous Job Runner (`jobs.py`)
Scans transition asynchronously through a structured state machine with real-time percentage updates:
* `5%` $\to$ `preparing`: Job initialized in Redis Queue.
* `15%` $\to$ `fetching_source`: Shallow Git clone / synthetic ref fetch / ZIP unpack.
* `35%` $\to$ `dependency_security`: OSV package scanning and secret pattern matching.
* `60%` $\to$ `complexity_findings`: Radon cyclomatic complexity and AST coupling analysis.
* `80%` $\to$ `ml_scoring`: Feature vector calculation, ML risk prediction, debt estimation.
* `92%` $\to$ `report_building`: Grounded AI summary generation and final report payload persistence.
* `100%` $\to$ `completed`: Result stored in PostgreSQL `result_json` column.

### 4.3 Static Code Analysis & AST Parsing
* **AST Dependency & Architecture Detector** (`architecture_detector.py`, `import_coupling_analyzer.py`):
  - Safely reads Python source code and constructs Abstract Syntax Trees using Python's `ast` module.
  - Resolves absolute and relative module imports across packages.
  - Builds an internal dependency graph calculating:
    - **Inbound Fan-In**: Measures how many files depend on this module. Files with high fan-in are flagged as **Dependency Hubs**.
    - **Outbound Fan-Out**: Measures how many modules this file imports. Files with high fan-out are flagged as **Coupling Hotspots**.
    - **God Files**: Modules exceeding 800 LOC combined with high complexity and multi-category findings.
    - **Boundary Warnings**: Identifies improper cross-directory imports that violate layer boundaries.
* **Radon Cyclomatic Complexity** (`complexity_analyzer.py`):
  - Uses `radon.complexity.cc_visit` to inspect block complexity (A to F scale).
  - Flags functions and classes with complexity scores $\ge 10$ (medium) and $\ge 20$ (high).
* **Secret Leak Detector** (`secret_scanner.py`):
  - High-speed regex engine scanning for RSA/EC/SSH private keys, AWS access key IDs (`AKIA...`), and sensitive credential assignments (`password = '...'`, `api_key = '...'`).
  - Implements exclusion rules to eliminate false positives in test directories, build artifacts, and sample environment templates (`.env.example`).
* **Vulnerability Audit via Google OSV API** (`dependency_scanner.py`, `osv_client.py`):
  - Extracts packages from `requirements.txt` and `package.json`.
  - Queries Google's OSV database (`https://api.osv.dev/v1/query`) over HTTP to match vulnerable versions against official CVE and GHSA advisories.

### 4.4 Machine Learning Engine (`apps/backend/app/services/ml`)
* **Feature Vector Extractor** (`feature_vector.py`): Extracts 20+ normalized indicators (LOC, language diversity, finding severity ratios, hotspot ratios, concentration of top 5 problematic files, security sub-score).
* **Calibrated Risk Model** (`risk_model.py`): Applies weighted severity penalties (critical findings $\times 20$, secrets $\times 15$, risky file ratios $\times 35$) with damping mechanisms to prevent over-penalizing healthy repositories.
* **Technical Debt Model** (`debt_model.py`): Estimates total remediation debt hours and assigns health debt classifications.
* **Explainability Engine** (`explainability.py`): Translates numeric scores into plain-English causal drivers (e.g., *"High coupling in database layer combined with 3 critical credentials"*), prioritizes top files needing refactoring, and estimates effort per file.

### 4.5 Grounded AI & Domain RAG Engine (`apps/backend/app/services/ai`)
* **Google Gemini Integration** (`llm_client.py`, `insight_generator.py`):
  - Uses `google-genai` with `gemini-2.5-flash` to craft executive summaries and refactoring plans.
  - Features fail-open error handling: if the LLM is rate-limited or fails, deterministic fallback summaries ensure reports remain functional.
* **Domain-Specific RAG Chatbot** (`chat_retriever.py`, `chat_generator.py`):
  - **Intent Classification**: Evaluates questions against 14 recognized software engineering intents (`summary`, `risk`, `fix_priority`, `quick_wins`, `architecture`, `security`, `complexity`, `technical_debt`, `production_readiness`, `files`, `quality`, `maintainability`, `testing`, `general_repo`).
  - **Guardrail Filter**: Automatically rejects out-of-scope non-coding prompts (politics, weather, sports).
  - **Context-Retrieval & Citations**: Assembles relevant findings, metrics, and file paths to provide answers backed by exact file references and confidence ratings.
* **AI Fix Diff Generator** (`fix_generator.py`):
  - Generates patch remediations for identified vulnerabilities, returning explanation notes, before/after code blocks, and valid unified `git diff` syntax.

### 4.6 Scan Comparison & Team Analytics (`compare_results.py`, `team_analytics.py`)
* **SHA-1 Finding Fingerprinting**: Each finding is cryptographically hashed based on `(severity|type|ruleId|title|filePath|message)`. Comparing scans allows instant detection of newly introduced issues vs. resolved issues.
* **Drift & Regression Tracking**: Computes health score deltas, grade changes, refactoring priority rank shifts, and architecture smell deltas.
* **Team-Level Analytics**: Aggregates multi-scan telemetry across repos to generate time-series health trajectories and repository risk rankings over 14 to 90 days.

---

## 5. Frontend Engineering Deep Dive (`apps/frontend`)

* **Framework & UI Foundation**:
  - **Next.js 16** (App Router) + **React 19** + **TypeScript**.
  - **Tailwind CSS** with custom dark-glassmorphism theme, gradients, and micro-interactions.
  - **Radix UI** primitives (`@radix-ui/react-tabs`, `dialog`, `dropdown-menu`, `progress`, `toast`, `separator`, `tooltip`).
  - **Framer Motion** for animated layout state transitions and loaders.
  - **Recharts** for visual representations of severity breakdowns and historical team trends.

* **Core Pages & Feature Walkthrough**:
  1. `/analyze`: Multi-tab trigger allowing developers to submit a GitHub repo URL, a specific branch/tag, a GitHub Pull Request number, or drag-and-drop a project ZIP.
  2. `/scanning`: Live polling screen communicating with `/api/scans/{id}` to display active phase progress, step descriptions, and error states.
  3. `/report/[scanId]` & Public View:
     - **Executive Overview**: Health score badge (0–100), letter grade (A–F), Quality, Security, and Maintainability sub-scores.
     - **AI Summary & Why This Matters**: Plain-English narrative powered by Gemini with actionable next steps.
     - **Ask DevLens AI**: Interactive chat component supporting technical queries with citation badges.
     - **Tabbed Deep Dive**:
       - *Overview*: Severity distributions and language breakdown charts.
       - *Quality & Security*: Filterable tables of vulnerabilities and code smells.
       - *Complexity*: Cyclomatic complexity hotspots list.
       - *Architecture Explorer*: Graph visualization of internal dependencies, God files, and boundary warnings.
       - *Fixes & Remediation*: Quick-win recommendations with an **AI Fix Modal** rendering unified Git diffs.
     - **Public Share Button**: Generates shareable, read-only report URLs.
  4. `/compare`: Two-scan diff engine allowing developers to select a base scan and target scan to review regression status, new vs. fixed issues, and score improvements.
  5. `/team`: Organization-wide code governance dashboard tracking average health scores, high-risk repositories, and historical health curves.
  6. `/history`: Paginated table of all previous repository scans with status filters.

---

## 6. Complete Technology & Library Reference

| Category | Technology / Library | Purpose in DevLens-AI |
| :--- | :--- | :--- |
| **Monorepo** | Turborepo | High-performance monorepo build system & task caching |
| **Monorepo** | pnpm | Fast, disk-efficient workspace package manager |
| **Frontend** | Next.js 16 (App Router) | Server-side rendering, routing, and modern React 19 architecture |
| **Frontend** | React 19 & TypeScript | Declarative UI components with strict static type safety |
| **Frontend** | Tailwind CSS & tailwindcss-animate | Glassmorphic dark styling, responsive layouts, and keyframes |
| **Frontend** | Radix UI Primitives | Accessible headless UI components (Tabs, Modals, Menus, Sliders) |
| **Frontend** | Framer Motion | Smooth component entry animations and tab transitions |
| **Frontend** | Recharts | Responsive charting for language metrics and team trends |
| **Frontend** | Lucide React | Modern developer-focused icon set |
| **Backend API**| FastAPI 0.133.0 | High-performance asynchronous Python REST framework |
| **Backend API**| Uvicorn 0.41.0 | Lightning-fast ASGI server implementation |
| **Database** | Supabase (PostgreSQL 15) | Relational persistence for scan records, metadata, and JSONB results |
| **Database** | SQLAlchemy 2.0 & Psycopg2 | Modern Python ORM and PostgreSQL driver |
| **Database** | Alembic 1.18.4 | Database schema migrations and versioning |
| **Task Queue** | Upstash Redis 7.2 | Serverless distributed in-memory cache and task message broker |
| **Task Queue** | RQ (Redis Queue) 2.7.0 | Distributed background worker execution for scan jobs |
| **Code Analysis**| Python `ast` module | Native AST parsing to extract Python module import graphs |
| **Code Analysis**| Radon 6.0.1 | Cyclomatic complexity calculation and code metrics |
| **Security** | Google OSV REST API | Open Source Vulnerability database querying for CVEs |
| **AI / LLM** | Google Gemini (`google-genai`) | `gemini-2.5-flash` model for summaries, RAG chat, and Git diff generation |
| **DevOps** | Docker & Docker Compose | Multi-container environment (API, Worker, Redis, Postgres) |
| **Hosting** | Render | Production Docker container host for FastAPI & embedded RQ worker |
| **Hosting** | Vercel | Global edge CDN deployment for Next.js frontend |

---

## 7. What You Learned & Can Explain in an Interview

1. **Distributed Asynchronous Systems**:
   - Why compute-heavy code analysis and Git operations cannot run in standard HTTP request cycles, and how Redis + RQ decouples user requests from execution.
   - Handling embedded subprocess workers on single-container platforms (Render) vs. dedicated multi-container deployments.
2. **Abstract Syntax Tree (AST) vs. Regex Analysis**:
   - The superiority of AST parsing over simple text pattern matching when analyzing code semantics, module relationships, and circular dependencies.
3. **Pragmatic Machine Learning in Developer Tools**:
   - How to build explainable ML scoring systems that balance raw severity penalties with repository size and distribution heuristics to avoid false alarms.
4. **Grounded Retrieval-Augmented Generation (RAG)**:
   - Preventing LLM hallucinations by restricting Gemini's responses strictly to structured JSON scan outputs.
   - Building domain-specific intent classifiers and citation engines that provide direct file and line references.
5. **Architectural Code Smells & Refactoring Metrics**:
   - Measuring software coupling, dependency fan-in/fan-out, God files, and Cyclomatic Complexity using established industry metrics.
6. **Full-Stack Monorepo Engineering**:
   - Sharing configuration, type definitions, and reusable UI components across frontend and backend boundaries using Turborepo.
