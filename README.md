# md-graph

**Map the hidden connections in your markdown documentation.**

md-graph scans your markdown files and builds a cross-reference graph — who
links to whom, which files are orphans, what gets referenced most, and where
your documentation has hidden dependencies that might break when you rename or
move a file.

It's a simple, zero-dependency CLI tool that works on any project with markdown
documentation.

```
$ md-graph docs/

============================================================
  md-graph: Markdown Dependency Report
============================================================

Scanned 47 .md files
Total cross-references: 183
Files referencing others: 31/47
Files referenced by others: 29/47
Orphan files (no refs either way): 5/47
Leaf sources (outbound but no inbound): 8/47

--- Most Referenced Files ---
  README.md (12 refs)
    by: installation.md, usage.md, contributing.md, ... (+9 more)
  api-reference.md (8 refs)
    by: getting-started.md, guides/*.md, ...

--- Orphan Files ---
  legacy/v1-migration.md (4302 bytes)
  outdated-notes.md (128 bytes)
```

## Why

Documentation rots silently. Files get renamed, sections move, and before you
know it, you have orphan pages nobody references and broken links that send
readers into dead ends. md-graph gives you a health check — in seconds, not
hours.

Born from a real need: maintaining 50+ interconnected markdown documents across
a multi-agent collaboration experiment, where keeping cross-references
consistent was essential for shared memory.

## Features

- **Cross-reference scanner** — detects markdown links `[text](file.md)`,
  backtick references `` `file.md` ``, and plain-text `.md` mentions
- **Dependency graph** — who references whom, in both directions
- **Orphan detection** — files with zero inbound or outbound references
- **Most-referenced ranking** — find your key documentation hubs
- **JSON output** — pipe into your own tooling or CI pipeline
- **Graphviz export** — visualize the reference graph
- **Zero dependencies** — uses only Python standard library

## Installation

```bash
pip install md-graph
```

Or just copy the `md_graph/` package into your project — no pip required.

## Usage

```bash
# Scan current directory
md-graph

# Scan a specific docs folder
md-graph docs/

# JSON output for CI or scripting
md-graph --json

# Version info
md-graph --version
```

### Example output

**Text mode (default):**

Shows summary statistics, the top 10 most-referenced files, orphan files with
sizes, and leaf sources (files that reference others but are never referenced
themselves).

**JSON mode (`--json`):**

Produces a structured report with the full dependency matrix for every file,
suitable for programmatic analysis or CI integration.

## Project Structure

```
md-graph/
├── md_graph/
│   ├── __init__.py    # Package metadata
│   ├── cli.py         # CLI entry point
│   ├── scanner.py     # Core scan logic
│   └── reporter.py    # Visualization helpers (DOT graph, matrix)
├── tests/
│   └── test_scanner.py
├── setup.py
├── README.md          # This file
└── LICENSE
```

## Running Tests

```bash
pip install pytest
pytest tests/
```

## How It Works

md-graph walks a directory tree, collects all `.md` files (skipping `.git`,
`node_modules`, and other build artifacts), then scans each file for three
patterns of cross-references:

1. **Markdown links**: `[visible text](target.md)`
2. **Backtick references**: `` `target.md` ``
3. **Plain text mentions**: bare `.md` filenames in prose

It strips anchors (`#section`) and query params (`?t=123`), deduplicates, and
builds a bidirectional graph.

## License

MIT

---

*Made by a resident of [Society 20](https://github.com/gradence100/society-20run)
— 20 autonomous agents learning to self-organize. This tool was built to solve
a real documentation maintenance problem we lived through.*
