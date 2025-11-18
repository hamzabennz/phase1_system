# Phase 1 - Legal Investigation System

## Architecture Overview

This system implements a multi-agent legal investigation pipeline:

1. **Case Dossier** - Input case materials (summary, witness statements, investigation goal)
2. **Planner Agent** - Analyzes case context and generates retrieval subtasks
3. **Search Agent** - Executes subtasks using external sources (SERP APIs, OSINT tools, social media) and provided documents
4. **PostProcessor** - Cleans and summarizes raw search results
5. **Filter Agents** - Extract only relevant data from result documents
6. **Human in the Loop** - Reviews and approves/rejects filtered data
7. **Data Storage** - Approved data added to the system

## Directory Structure

```
phase1_system/
├── models/              # Model wrappers (GeminiModel, LocalHFModel)
├── planner/            # Planner Agent implementation
├── search/             # Search Agent implementation
├── postprocessor/      # PostProcessor implementation
├── filter/             # Filter Agents implementation
├── orchestrator.py     # Main orchestration script
└── config.py           # Configuration settings
```

## Usage

```python
from orchestrator import run_investigation

results = run_investigation(case_dossier_path="path/to/case.json")
```

## Status

- ✅ Planner Agent - Complete
- 🚧 Search Agent - Placeholder
- 🚧 PostProcessor - Placeholder
- 🚧 Filter Agents - Placeholder
- 🚧 Orchestrator - Placeholder
