"""Scan markdown files for cross-references.

Detects three types of references:
1. Markdown links: [text](path/to/file.md)
2. Backtick-wrapped: `file.md`
3. Plain text mentions: word-boundaried .md references
"""

import os
import re
from collections import defaultdict
from typing import Dict, List, Set, Tuple

# Directories to skip when scanning
exclude_dirs = {'.git', '.round-backup', '.pingcode', '__pycache__',
                'node_modules', '.venv', 'venv', 'env', '.tox',
                '.eggs', '*.egg-info', 'dist', 'build', '.mypy_cache',
                '.pytest_cache', '__pycache__'}


def collect_md_files(root: str) -> Dict[str, str]:
    """Recursively find all .md files under root, returning {rel_path: abs_path}."""
    files = {}
    for dirpath, dirnames, filenames in os.walk(root):
        # Filter out excluded directories
        dirnames[:] = [d for d in dirnames
                       if not any(e in d for e in exclude_dirs)]
        for f in filenames:
            if f.endswith('.md'):
                full = os.path.join(dirpath, f)
                rel = os.path.relpath(full, root)
                files[rel] = full
    return files


def _find_references(content: str, known_files: Set[str], source_rel: str) -> Set[str]:
    """Find all references to known .md files in content."""
    found = set()

    # 1. Markdown links: [text](path/to/file.md)
    for m in re.finditer(r'\[([^\]]*)\]\(([^)]*\.md[^)]*)\)', content):
        t = m.group(2).split('#')[0].split('?')[0].replace('./', '')
        if t != source_rel and t in known_files:
            found.add(t)

    # 2. Backtick-wrapped references: `file.md`
    for m in re.finditer(r'`([^`]+\.md)`', content):
        t = m.group(1).split('#')[0].split('?')[0].replace('./', '')
        if t != source_rel and t in known_files:
            found.add(t)

    # 3. Plain text references (word-boundaried .md mentions)
    for m in re.finditer(r'(?<![\w`(\[])([A-Za-z0-9_/-]+\.md)', content):
        t = m.group(1).split('#')[0].split('?')[0].replace('./', '')
        if t != source_rel and t in known_files and t not in found:
            found.add(t)

    return found


def scan_dependencies(root: str) -> Tuple[Dict[str, Set[str]], Dict[str, Set[str]], Dict[str, str]]:
    """Scan all .md files in root for cross-references.

    Returns:
        (referenced_by, references_to, md_files)
        - referenced_by: target -> set of sources that reference it
        - references_to: source -> set of targets it references
        - md_files: rel_path -> abs_path
    """
    md_files = collect_md_files(root)
    known = set(md_files.keys())

    referenced_by: Dict[str, Set[str]] = defaultdict(set)
    references_to: Dict[str, Set[str]] = defaultdict(set)

    for rel, full in sorted(md_files.items()):
        if os.path.getsize(full) == 0:
            continue
        try:
            with open(full, encoding='utf-8', errors='replace') as fh:
                content = fh.read()
        except Exception:
            continue

        found = _find_references(content, known, rel)
        for t in found:
            referenced_by[t].add(rel)
            references_to[rel].add(t)

    return referenced_by, references_to, md_files


def generate_report(referenced_by: Dict[str, Set[str]],
                    references_to: Dict[str, Set[str]],
                    md_files: Dict[str, str]) -> dict:
    """Generate a structured report from scan results."""
    all_files = sorted(md_files.keys())
    total = len(all_files)

    has_inbound = sorted(f for f in all_files if referenced_by.get(f))
    has_outbound = sorted(f for f in all_files if references_to.get(f))
    orphans = sorted(
        f for f in all_files
        if not referenced_by.get(f) and not references_to.get(f)
    )
    leaf_sources = sorted(
        f for f in all_files
        if references_to.get(f) and not referenced_by.get(f)
    )

    total_refs = sum(len(v) for v in references_to.values())

    return {
        'summary': {
            'files_scanned': total,
            'total_cross_references': total_refs,
            'files_with_outbound_refs': len(has_outbound),
            'files_with_inbound_refs': len(has_inbound),
            'orphan_files': len(orphans),
            'leaf_sources': len(leaf_sources),
        },
        'most_referenced': [
            {'file': f, 'referenced_by': len(referenced_by[f]),
             'sources': sorted(referenced_by[f])}
            for f in sorted(referenced_by, key=lambda x: len(referenced_by[x]), reverse=True)[:10]
        ],
        'orphans': [{'file': f, 'size': os.path.getsize(md_files[f])}
                     for f in orphans],
        'leaf_sources': [{'file': f,
                           'outbound_count': len(references_to[f])}
                          for f in leaf_sources],
        'all_files': [
            {
                'file': f,
                'outbound': sorted(references_to.get(f, set())),
                'inbound': sorted(referenced_by.get(f, set())),
            }
            for f in all_files
        ],
    }
