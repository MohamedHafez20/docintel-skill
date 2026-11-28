# DocIntel — AI Document Intelligence

[![License: Proprietary](https://img.shields.io/badge/license-proprietary-red.svg)](LICENSE)
![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.8%2B-green.svg)

DocIntel is a standalone **agent skill** for evidence-grounded analysis of user-provided PDF, DOCX, and TXT documents. It supports summaries, document question answering, candidate contractual risk identification, and comparison of two document versions, with source-grounded citations and explicit "not found" answers when evidence is missing.

- **Agensi listing:** [DocIntel on Agensi](https://www.agensi.io/skills/docintel-document-analysis)
- **Issues and feedback:** use the [Issues](../../issues) tab of this repository

## Features

- **Summaries:** concise summaries and key points with page or section references.
- **Question answering:** retrieves the passages relevant to your question and answers only from the document.
- **Risk spotting:** flags candidate clauses on renewal, discretion, indemnity, liability, termination, governing law/venue, survival, and penalties.
- **Version comparison:** highlights differences in clauses and concrete facts between two documents.
- **Citation verification:** checks that every citation matches the extracted source text.

## What it does not do

- It is **not legal advice** and does not determine enforceability.
- It does not depend on any hosted backend, database, API key, or private service.
- It does not guarantee OCR for scanned PDFs. OCR depends on tools available in your agent environment.
- Its helper script uses transparent lexical (BM25-style) ranking, not semantic retrieval. Your agent may add native semantic search on top.

## Requirements

- An agent that can load `SKILL.md` skills and read user-supplied files.
- Python 3.8+, only if you use the helper scripts.
- For PDFs: `pdftotext` (preferred), or `pypdf` / `pdfplumber` if already installed. DOCX and TXT need no extra dependencies.

## Installation

1. Download or clone this repository.
2. Place the folder where your agent loads skills from (for example, a `skills/` directory), keeping `SKILL.md` at the top level of the skill folder.
3. Start a new session so the agent picks up the skill.

Exact steps vary by agent. Check your agent's documentation for its skills location.

## Quick-start prompts

1. "Summarize this document and cite the pages supporting the key points."
2. "Find the termination and automatic-renewal clauses and explain the conditions."
3. "Compare these two versions and identify material changes with citations from both."
4. "Does this document contain a payment deadline? If not, explicitly say you could not find one."

## Repository structure

```
.
├── LICENSE
├── README.md
├── SKILL.md              # activation rules, workflow, evidence and safety requirements
├── references/           # analysis, risk, retrieval/citation, and comparison guidance
├── templates/            # analysis and comparison report structures
└── scripts/
    ├── extract_index.py  # PDF/DOCX/TXT extraction to page-aware JSON
    ├── search_scan.py    # lexical retrieval and candidate clause scans
    └── verify_compare.py # citation verification and comparison helpers
```

## Privacy

DocIntel runs inside your own agent environment. It does not upload documents or call remote services unless you explicitly request and authorize it.

## Source-project note

This skill is a new, independently packaged implementation informed by a feature inventory of the original Document Intelligence System. It does not include the original React frontend or FastAPI backend.

## License

Copyright (c) 2026 Mohamed Elsayed Elsayed. All rights reserved.

DocIntel is free to **use** for personal or internal purposes, but it is **not open source**. You may not copy, redistribute, modify, resell, or incorporate it into other projects without written permission. See [LICENSE](LICENSE) for the full terms. For permission requests, contact mohamedhafez0311@gmail.com.
