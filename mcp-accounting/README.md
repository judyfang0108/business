# MCP Accounting Servers

Seven Model Context Protocol (MCP) servers covering core accounting and finance skills. Feed these servers into any MCP-compatible AI client (Claude Desktop, Cursor, etc.) and interact with your accounting workflows directly in chat.

---

## Setup

### Requirements
- Python 3.11+
- `pip install -r python/requirements.txt`

### Install dependencies
```bash
cd mcp-accounting/python
pip install -r requirements.txt
```

### Run a single server (test it works)
```bash
python server_1_variance.py
```

---

## Connect to Claude Desktop

Add any or all servers to your `claude_desktop_config.json`:

**Mac:** `~/Library/Application Support/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "variance-analysis": {
      "command": "python",
      "args": ["/absolute/path/to/mcp-accounting/python/server_1_variance.py"]
    },
    "market-context": {
      "command": "python",
      "args": ["/absolute/path/to/mcp-accounting/python/server_2_market.py"]
    },
    "technical-accounting": {
      "command": "python",
      "args": ["/absolute/path/to/mcp-accounting/python/server_3_technical.py"]
    },
    "ai-strategy": {
      "command": "python",
      "args": ["/absolute/path/to/mcp-accounting/python/server_4_ai_strategy.py"]
    },
    "audit-data": {
      "command": "python",
      "args": ["/absolute/path/to/mcp-accounting/python/server_5_audit.py"]
    },
    "closing-procedures": {
      "command": "python",
      "args": ["/absolute/path/to/mcp-accounting/python/server_6_closing.py"]
    },
    "training-guidance": {
      "command": "python",
      "args": ["/absolute/path/to/mcp-accounting/python/server_7_training.py"]
    }
  }
}
```

Restart Claude Desktop after saving. You should see the tools available in the chat interface.

---

## Servers & Tools

### Server 1 — Variance Analysis (`server_1_variance.py`)
> Core month-end tool. Feed Excel data directly and get a full management-ready report.

| Tool | What it does |
|---|---|
| `analyze_variance_data` | **Main tool.** Pass rows from Excel (account, actual, budget) → get line-by-line breakdown, department rollup, material flags, trend vs prior period, forecast action items, and narrative commentary (executive / controller / board) |
| `calculate_variance` | Single account: compute absolute variance, % variance, favorability, and materiality flag |
| `batch_variance_report` | Sorted multi-account report with top-3 drivers and executive summary |
| `generate_excel_formula` | Returns exact Excel formula + explanation for: `absolute_variance`, `pct_variance`, `flag_direction`, `conditional_format_rule`, `sumifs_template`, `xlookup_template` |
| `alteryx_workflow_plan` | Generates a step-by-step Alteryx workflow design for automated variance reporting |

**Example — feed your Excel data:**
```
analyze_variance_data with rows=[
  {"account": "Marketing", "actual": 85000, "budget": 75000, "department": "Sales"},
  {"account": "Payroll",   "actual": 210000, "budget": 215000, "department": "HR"},
  {"account": "Revenue",   "actual": 520000, "budget": 500000, "account_type": "revenue"}
], report_period="March 2026", audience="controller"
```

---

### Server 2 — Market & Economic Context (`server_2_market.py`)
> Monitor macro factors and competitive intelligence that affect accounting decisions.

| Tool | What it does |
|---|---|
| `compute_rate_impact` | Models P&L impact of Fed rate changes on interest-bearing assets/liabilities |
| `sofr_transition_analysis` | Analyzes LIBOR → SOFR transition implications for specific instruments |
| `peer_accounting_comparison` | Compares accounting methods used by competitors and flags your exposure |
| `rate_environment_summary` | Summarizes current rate environment and accounting implications |

---

### Server 3 — Technical Accounting (`server_3_technical.py`)
> Specific accounting treatment questions, especially for financial instruments.

| Tool | What it does |
|---|---|
| `classify_cd` | Determines correct accounting classification for Certificates of Deposit (90-day CDs, etc.) under ASC 310/320/825 |
| `generate_journal_entries` | Generates debit/credit entries for common transactions with account codes and explanations |
| `accounting_policy_lookup` | Returns applicable standard, measurement basis, and disclosure requirements for a given instrument or transaction |
| `fdic_coverage_analyzer` | Analyzes FDIC insurance coverage across deposit accounts and flags uninsured exposure |

---

### Server 4 — AI & Technology Strategy (`server_4_ai_strategy.py`)
> Evaluate AI tools for accounting use and build a GL implementation roadmap.

| Tool | What it does |
|---|---|
| `score_ai_tool_fit` | Scores whether a general-purpose AI or specialized accounting AI is better for a given use case — returns weighted recommendation + governance checklist |
| `gle_anomaly_rules` | Generates prioritized anomaly detection rules for GL entry review (round numbers, off-hours postings, SOD violations, etc.) |
| `ai_use_case_roadmap` | Builds a phased AI implementation roadmap for your finance function based on current maturity and team size |
| `gl_control_framework` | Generates a controls matrix for AI-assisted GL processes with SOD checks and required audit trail fields |

---

### Server 5 — Audit & Data Management (`server_5_audit.py`)
> Define audit criteria, data strategy, and key data points for audit trails.

| Tool | What it does |
|---|---|
| `generate_audit_checklist` | Full audit checklist for a given account area with risk ratings and evidence requirements |
| `audit_trail_field_validator` | Validates whether a GL entry has all required audit trail fields and flags gaps |
| `reconciling_items_analyzer` | Analyzes open reconciling items by age and materiality, flags items requiring escalation |
| `data_retention_policy` | Returns data retention requirements by document/record type based on regulatory standards |

---

### Server 6 — Closing Procedures (`server_6_closing.py`)
> Month-end and year-end close policies, timelines, and readiness checks.

| Tool | What it does |
|---|---|
| `generate_close_checklist` | Full month-end or year-end close checklist with owner, due day, and dependencies |
| `close_day_calculator` | Calculates close calendar dates for a period, accounting for weekends and holidays |
| `accrual_calculator` | Computes accrual amounts for standard recurring items (rent, insurance, depreciation, etc.) |
| `period_lock_readiness` | Checks whether all required steps are complete before locking the period |

---

### Server 7 — Training & Guidance (`server_7_training.py`)
> Document examples, build decision trees, and create guidance materials for the team.

| Tool | What it does |
|---|---|
| `build_training_example` | Creates a worked accounting example with journal entries, narrative, and common mistakes to avoid |
| `generate_decision_tree` | Builds a step-by-step decision tree for a given accounting judgment (e.g. lease classification, revenue recognition) |
| `escalation_trigger_checker` | Defines the criteria that should trigger escalation to senior staff or external advisors |
| `quiz_question_generator` | Generates quiz questions and answers for team training on a given accounting topic |
| `guidance_version_tracker` | Tracks which version of an accounting standard or internal policy applies to a given period |

---

## Project Structure

```
mcp-accounting/
├── README.md
└── python/
    ├── requirements.txt
    ├── shared/
    │   └── utils.py          # Shared formatting and math helpers
    ├── server_1_variance.py
    ├── server_2_market.py
    ├── server_3_technical.py
    ├── server_4_ai_strategy.py
    ├── server_5_audit.py
    ├── server_6_closing.py
    └── server_7_training.py
```

---

## Tips

- **Start with Server 1** for month-end work — `analyze_variance_data` is the most used tool.
- **Audience parameter** on variance tools: use `executive` for short bullet summaries, `controller` for detailed commentary, `board` for high-level narrative.
- **Data masking:** Before passing real financial data to any AI client, mask company names and account numbers if your data governance policy requires it.
- Each server runs independently — you can load only the servers relevant to your current task.
