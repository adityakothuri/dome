"""Minimal S-expression reader/writer for KiCad files.

Atoms come back as `Sym` (bare words) or `str` (quoted strings); numbers stay as
`Sym` so they round-trip exactly. Lists are Python lists.
"""
import re


class Sym(str):
    """A bare (unquoted) atom."""


_TOKEN = re.compile(r'\s*(?:(\()|(\))|"((?:[^"\\]|\\.)*)"|([^\s()"]+))', re.S)


def loads(text):
    stack, cur = [], []
    pos, n = 0, len(text)
    while pos < n:
        m = _TOKEN.match(text, pos)
        if not m:
            if text[pos:].strip() == "":
                break
            raise ValueError(f"bad token at {pos}: {text[pos:pos+40]!r}")
        pos = m.end()
        if m.group(1):
            stack.append(cur)
            cur = []
        elif m.group(2):
            done = cur
            cur = stack.pop()
            cur.append(done)
        elif m.group(3) is not None:
            cur.append(m.group(3).replace('\\"', '"').replace("\\\\", "\\"))
        else:
            cur.append(Sym(m.group(4)))
    if stack:
        raise ValueError("unbalanced parentheses")
    return cur[0] if len(cur) == 1 else cur


def _atom(a):
    if isinstance(a, Sym):
        return str(a)
    if isinstance(a, bool):
        return "yes" if a else "no"
    if isinstance(a, (int, float)):
        return fmt_num(a)
    s = str(a).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
    return f'"{s}"'


def fmt_num(v):
    v = round(float(v), 4)
    if v == int(v):
        return str(int(v))
    return f"{v:.4f}".rstrip("0").rstrip(".")


def dumps(node, indent=0):
    """KiCad-style layout: one list per line when it contains sub-lists."""
    if not isinstance(node, list):
        return _atom(node)
    tab = "\t" * indent
    if not any(isinstance(c, list) for c in node):
        return tab + "(" + " ".join(_atom(c) for c in node) + ")"
    head = []
    i = 0
    while i < len(node) and not isinstance(node[i], list):
        head.append(_atom(node[i]))
        i += 1
    lines = [tab + "(" + " ".join(head)]
    for c in node[i:]:
        if isinstance(c, list):
            lines.append(dumps(c, indent + 1))
        else:
            lines.append("\t" * (indent + 1) + _atom(c))
    lines.append(tab + ")")
    return "\n".join(lines)


def find(node, key):
    """First child list whose head is `key`."""
    for c in node:
        if isinstance(c, list) and c and c[0] == key:
            return c
    return None


def find_all(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]
