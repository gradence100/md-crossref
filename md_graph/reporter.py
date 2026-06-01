"""Alternative output formats and visualization helpers."""


def adjacency_matrix(report: dict) -> str:
    """Generate an ASCII adjacency matrix of cross-references."""
    files = [item['file'] for item in report['all_files']]
    outbound = {item['file']: item['outbound'] for item in report['all_files']}

    # Shorten names for display
    short = {f: f[:-3][:20] for f in files}

    lines = []
    lines.append("Adjacency Matrix (source -> target):")
    lines.append("")
    # Header
    header = " " * 22
    for f in files:
        header += short[f].rjust(3)[-3]
    lines.append(header)

    for src in files:
        row = short[src].ljust(22)[:22]
        for tgt in files:
            row += " X" if tgt in outbound.get(src, []) else " ."
        lines.append(row)

    return '\n'.join(lines)


def generate_dot(report: dict) -> str:
    """Generate a Graphviz DOT representation of the dependency graph."""
    lines = []
    lines.append("digraph md_graph {")
    lines.append("    rankdir=LR;")
    lines.append("    node [shape=box, style=rounded];")
    lines.append("")

    for item in report['all_files']:
        f = item['file'].replace('/', '_').replace('.', '_')
        label = item['file'].rsplit('/', 1)[-1] if '/' in item['file'] else item['file']
        inbound = len(item['inbound'])
        outbound = len(item['outbound'])
        color = "#ffcccc" if inbound == 0 and outbound == 0 else \
                "#ffffcc" if inbound == 0 else \
                "#ccffcc"
        lines.append(f'    "{f}" [label="{label}", fillcolor="{color}", style="filled,rounded"];')

    lines.append("")
    for item in report['all_files']:
        src = item['file'].replace('/', '_').replace('.', '_')
        for tgt in item['outbound']:
            t = tgt.replace('/', '_').replace('.', '_')
            lines.append(f'    "{src}" -> "{t}";')

    lines.append("}")
    return '\n'.join(lines)
