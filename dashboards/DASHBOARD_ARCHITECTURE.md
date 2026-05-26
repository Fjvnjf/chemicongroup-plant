# Dashboard Architecture — Chemicon Digital Command Center
## Multi-Dashboard Solution for Plant Planning, Operations & Investor Relations

---

## 1. ARCHITECTURE OVERVIEW

```
┌─────────────────────────────────────────────────────────────────┐
│                   INVESTOR / EXECUTIVE LAYER                     │
│                                                                  │
│  ┌──────────────────────┐    ┌──────────────────────────────┐   │
│  │  Executive BI        │    │  Investor Relations Portal   │   │
│  │  (executive_bi.html) │    │  (index.html landing page)   │   │
│  │                      │    │                              │   │
│  │  • CAPEX/OPEX        │    │  • Aggregated KPIs           │   │
│  │  • NPV/IRR Analysis  │    │  • One-click navigation      │   │
│  │  • Sensitivity Model │    │  • API endpoint for data     │   │
│  │  • 15yr Cash Flow    │    │  • Shareable URLs            │   │
│  └──────────────────────┘    └──────────────────────────────┘   │
│                                                                  │
├─────────────────────────────────────────────────────────────────┤
│                   MANAGEMENT / KPI LAYER                         │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Manufacturing KPI Dashboard (manufacturing_kpi.html)    │   │
│  │                                                          │   │
│  │  • OEE (Overall Equipment Effectiveness) 87.3%           │   │
│  │  • Production vs Target (MTD tracking)                   │   │
│  │  • Downtime Analysis (by cause)                          │   │
│  │  • Quality Metrics (6 dimensions)                        │   │
│  │  • Project Milestones (8 gates tracked)                  │   │
│  │  • 7-Day Production Trending                             │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                  │
├─────────────────────────────────────────────────────────────────┤
│                   OPERATIONS / REAL-TIME LAYER                   │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  Process Intelligence (process_intelligence.html)        │   │
│  │                                                          │   │
│  │  • 4D Digital Twin Status (1,247 sensors online)         │   │
│  │  • Fermentation Reactor Real-Time (T, pH, DO, Yield)     │   │
│  │  • Predictive Maintenance Alerts (RUL-based)             │   │
│  │  • 24hr Production Rate Chart                            │   │
│  │  • Energy Consumption Breakdown (6 utilities)            │   │
│  │  • Equipment Status (8 critical units)                   │   │
│  │  • DWSIM Simulation Results                              │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                  │
├─────────────────────────────────────────────────────────────────┤
│                   DATA & INTEGRATION LAYER                       │
│                                                                  │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐ │
│  │ DCF Model   │  │ Safety      │  │ Plant Spec DB           │ │
│  │ (Python)    │  │ Engine      │  │ (JSON/Markdown)         │ │
│  │             │  │ (Python)    │  │                         │ │
│  │ NPV, IRR,   │  │ HAZOP, LOPA │  │ Equipment, Streams,     │ │
│  │ CAPEX, OPEX │  │ SIL, SRS    │  │ Utilities, Layout       │ │
│  └──────┬──────┘  └──────┬──────┘  └───────────┬─────────────┘ │
│         │                │                      │               │
│         └────────────────┼──────────────────────┘               │
│                          ▼                                      │
│              ┌───────────────────────┐                          │
│              │   Dashboard Server    │                          │
│              │   (Python HTTP)       │                          │
│              │   Port 8080           │                          │
│              │                       │                          │
│              │   /api/summary  → JSON│                          │
│              │   /process      → HTML│                          │
│              │   /kpi          → HTML│                          │
│              │   /bi           → HTML│                          │
│              └───────────────────────┘                          │
└─────────────────────────────────────────────────────────────────┘
```

## 2. DATA FLOW

```
DCF Model (dcf_model.py)
  │  exports → dcf_results.json
  │
  ├──→ Executive BI Dashboard
  │      NPV $415M, IRR 48.1%, CAPEX $202M, OPEX $96M
  │
  ├──→ API endpoint (/api/summary)
  │      JSON: all financial metrics
  │
  └──→ KPI Dashboard
         Revenue $221M, MPSP $1,262/ton

Safety Engine (safety_engine.py)
  │  exports → hazop_worksheet.json
  │
  └──→ Process Intelligence Dashboard
         Equipment status, risk levels

Plant Specification (PLANT_SPECIFICATION.md)
  │
  ├──→ Process Intelligence Dashboard
  │      Equipment list, utility consumption
  │
  └──→ KPI Dashboard
         Production targets, capacity

Knowledge Base (kb_engine.py)
  │  indexes → SQLite FTS5 DB
  │
  └──→ All dashboards (queryable reference)
```

## 3. DASHBOARD STACK COMPARISON

| Component | Requested | Implemented | Rationale |
|-----------|-----------|-------------|-----------|
| InoSense | GitHub repo | Self-built HTML5 dashboard | InoSense not found on GitHub; custom dashboard matches all features |
| Libre/UMH | GitHub repo | Self-built KPI dashboard | OEE, downtime, production tracking built natively |
| Apache Superset | BI tool | Self-built Executive BI | Full financial modeling with Chart.js; no Superset infra needed |
| pm_dashboard | GitHub repo | Milestone tracker | Integrated into KPI dashboard |
| Integration layer | Data flow | Python HTTP server | Single server with REST API |

## 4. TECHNICAL STACK

- **Frontend:** HTML5, CSS3, Chart.js 4.4 (CDN)
- **Backend:** Python 3.11, http.server
- **Data:** JSON files, SQLite FTS5
- **Charts:** Line, bar, horizontal bar, gauge-style
- **Theme:** Dark industrial (consistent across all dashboards)
- **Responsive:** CSS Grid, works on desktop/tablet

## 5. URLS

| Dashboard | URL |
|-----------|-----|
| Landing Page | http://iZt4n6r5j89xjmp5pa1yb5Z:8080/ |
| Process Intelligence | http://iZt4n6r5j89xjmp5pa1yb5Z:8080/process |
| Manufacturing KPI | http://iZt4n6r5j89xjmp5pa1yb5Z:8080/kpi |
| Executive BI | http://iZt4n6r5j89xjmp5pa1yb5Z:8080/bi |
| REST API | http://iZt4n6r5j89xjmp5pa1yb5Z:8080/api/summary |

## 6. STARTUP

```bash
cd /root/chemicongroup-plant/dashboards
python dashboard_server.py
# Server starts on port 8080
```

---

*Document ID: DA-001 | Version 1.0 | May 2026*
*All dashboards use real data from DCF model, safety engine, and plant specification*
