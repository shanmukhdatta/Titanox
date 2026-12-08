"""Closed, source-readable rule language. Input is never evaluated as code."""
from __future__ import annotations

import json
import re
from datetime import date
from decimal import Decimal, InvalidOperation

KEY_PATTERN = r"[a-z][a-z0-9_]*(?:\.[a-z0-9_]+)*"
KEY = re.compile(KEY_PATTERN + r"\Z", re.I | re.ASCII)
IDENT = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,63}\Z")
FACT = re.compile(r"FACT\s+(" + KEY_PATTERN + r")\s*=\s*(.+)", re.I | re.ASCII)
RULE = re.compile(r"RULE\s+([A-Za-z][A-Za-z0-9_-]{0,63})\s*:\s*(.+)", re.I)
TOKEN = re.compile(r'\s+|"(?:[^"\\\x00-\x1f]|\\.)*"|>=|<=|!=|==|[<>=()]|'
                   r'\d{4}-\d{2}-\d{2}|[+-]?\d+(?:\.\d+)?|[A-Za-z][A-Za-z0-9_.%-]*|°[Cc]|%')
OPS = {">=", "<=", ">", "<", "==", "=", "!="}
WORDS = {"AND", "OR", "NOT", "UNLESS"}
ALIASES = {"hrs": "h", "hr": "h", "hours": "h", "hour": "h", "minutes": "min",
           "minute": "min", "seconds": "s", "second": "s", "percent": "%",
           "celsius": "°c"}
# Only known unit tokens are accepted. No dimensional conversions are assumed.
UNITS = {"h", "min", "s", "kg", "g", "m", "cm", "mm", "l", "ml", "ma", "a", "v", "mv",
         "kwh", "wh", "kw", "w", "%", "usd", "inr", "°c", "c", "k", "bar", "mbar", "pa",
         "kpa", "mpa", "rpm", "hz", "ppm", "count", "days", "day", "units", "credits"}
# Kelvin K is normalized to k; 'C' is kept distinct from '°C'.
NUM = re.compile(r"[+-]?\d+(?:\.\d+)?\Z")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}\Z")


class Syntax(ValueError):
    pass


def key(s):
    if not isinstance(s, str) or len(s) > 90 or not KEY.fullmatch(s):
        raise Syntax("Use a field key such as case.hours or loop.current.")
    return s.lower()


def lex(s):
    if len(s) > 2500:
        raise Syntax("Statement is too long.")
    pos = 0
    out = []
    for m in TOKEN.finditer(s):
        if m.start() != pos:
            raise Syntax("Unsupported syntax near: " + s[pos:pos+20])
        if not m.group().isspace():
            out.append(m.group())
        pos = m.end()
    if pos != len(s) or len(out) > 160:
        raise Syntax("Unsupported or oversized expression.")
    return out


def literal(tokens):
    if not tokens or len(tokens) > 2:
        raise Syntax("A value must be a number with optional unit, ISO date, boolean, or quoted text.")
    t = tokens[0]
    if NUM.fullmatch(t):
        if len(t) > 42:
            raise Syntax("Numeric precision exceeds the supported limit.")
        try:
            d = Decimal(t)
            value = "0" if not d else format(d.normalize(), "f")
            # Decimal.normalize applies a context; reject lossy values.
            if Decimal(value) != d:
                raise Syntax("Numeric precision exceeds the supported limit.")
        except InvalidOperation as ex:
            raise Syntax("Invalid numeric value.") from ex
        unit = tokens[1].lower() if len(tokens) == 2 else ""
        unit = ALIASES.get(unit, unit)
        if unit and unit not in UNITS:
            raise Syntax(f"Unsupported unit: {unit}.")
        return {"type": "number", "value": value, "unit": unit}
    if len(tokens) != 1:
        raise Syntax("Only numeric values accept units.")
    if DATE.fullmatch(t):
        try:
            return {"type": "date", "value": date.fromisoformat(t).isoformat()}
        except ValueError as ex:
            raise Syntax("Date must be a real calendar date.") from ex
    if t.lower() in ("true", "false"):
        return {"type": "boolean", "value": t.lower() == "true"}
    if t.startswith('"'):
        try:
            value = json.loads(t)
        except ValueError as ex:
            raise Syntax("String must be valid quoted JSON text.") from ex
        if len(value) > 400 or any(ord(c) < 32 or 0xD800 <= ord(c) <= 0xDFFF for c in value):
            raise Syntax("Quoted text is too long or has control characters.")
        return {"type": "text", "value": value}
    raise Syntax("Quote text values; use true or false for booleans.")


def parse_literal(s):
    return literal(lex(s))


class Parser:
    def __init__(self, tokens):
        self.ts = tokens
        self.i = 0

    def peek(self):
        return self.ts[self.i] if self.i < len(self.ts) else ""

    def take(self):
        t = self.peek()
        if not t:
            raise Syntax("Unexpected end of policy.")
        self.i += 1
        return t

    def accept(self, t):
        if self.peek().upper() == t:
            self.i += 1
            return True
        return False

    def expr(self, depth=0):
        if depth > 12:
            raise Syntax("Policy nesting exceeds the limit.")
        node = self.and_(depth)
        while self.accept("OR"):
            node = {"op": "OR", "items": [node, self.and_(depth)]}
        return node

    def and_(self, depth):
        node = self.atom(depth)
        while self.accept("AND"):
            node = {"op": "AND", "items": [node, self.atom(depth)]}
        return node

    def atom(self, depth):
        if depth > 12:
            raise Syntax("Policy nesting exceeds the limit.")
        if self.accept("NOT"):
            return {"op": "NOT", "items": [self.atom(depth+1)]}
        if self.accept("("):
            inside = self.expr(depth+1)
            if not self.accept(")"):
                raise Syntax("Expected a closing parenthesis.")
            return inside
        field = key(self.take())
        operator = self.take()
        if operator not in OPS:
            raise Syntax("Expected a comparison operator.")
        v = [self.take()]
        if (NUM.fullmatch(v[0]) and self.peek() and self.peek().upper() not in WORDS
                and self.peek() != ")"):
            v.append(self.take())
        operand = literal(v)
        if operand["type"] in {"boolean", "text"} and operator not in {"=", "==", "!="}:
            raise Syntax("Booleans and text support only equality and inequality.")
        return {"op": "CMP", "key": field, "cmp": "==" if operator == "=" else operator, "value": operand}


def parse_statement(s):
    """Return exactly one formal fact or rule with no ignored trailing syntax."""
    s = s.strip()
    f = FACT.fullmatch(s)
    if f:
        return {"kind": "fact", "key": key(f[1]), "value": parse_literal(f[2])}
    r = RULE.fullmatch(s)
    if not r:
        raise Syntax("Use FACT field = value or RULE identifier: expression.")
    parser = Parser(lex(r[2]))
    expr = parser.expr()
    exception = parser.expr() if parser.accept("UNLESS") else None
    if parser.peek():
        raise Syntax("Unexpected extra tokens after policy.")
    return {"kind": "rule", "id": r[1].lower(), "condition": expr, "exception": exception}


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)


def field_set(node):
    if node is None:
        return set()
    if node["op"] == "CMP":
        return {node["key"]}
    return set().union(*(field_set(x) for x in node["items"]))


def compare(a, b, op):
    if a["type"] != b["type"] or a.get("unit") != b.get("unit"):
        return None
    if a["type"] == "number":
        x, y = Decimal(a["value"]), Decimal(b["value"])
    elif a["type"] == "date":
        x, y = date.fromisoformat(a["value"]), date.fromisoformat(b["value"])
    else:
        x, y = a["value"], b["value"]
    if op == "==":
        return x == y
    if op == "!=":
        return x != y
    return {">": x > y, ">=": x >= y, "<": x < y, "<=": x <= y}[op]


def evaluate(node, resolve, path="condition"):
    """Return four-valued proof steps. Material incompatible units stay unknown."""
    op = node["op"]
    if op == "CMP":
        observed = resolve(node["key"])
        if observed["status"] != "supported":
            status = observed["status"]
            reason = observed["reason"]
        else:
            ok = compare(observed["value"], node["value"], node["cmp"])
            status = "unknown" if ok is None else ("true" if ok else "false")
            reason = "incompatible_type_or_unit" if ok is None else "comparison_evaluated"
        return {"op": op, "path": path, "key": node["key"], "comparison": node["cmp"],
                "status": status, "reason": reason, "refs": observed["refs"]}
    results = [evaluate(x, resolve, f"{path}.{i+1}") for i,x in enumerate(node["items"])]
    sts = [x["status"] for x in results]
    if "conflict" in sts:
        status = "conflict"  # This slice does not ignore a disputed material input on either branch.
    elif op == "NOT":
        status = {"true":"false", "false":"true", "unknown":"unknown"}[sts[0]]
    elif op == "AND":
        status = "false" if "false" in sts else ("unknown" if "unknown" in sts else "true")
    else:
        status = "true" if "true" in sts else ("unknown" if "unknown" in sts else "false")
    return {"op": op, "path": path, "status": status, "items": results}


def render_literal(a):
    if a["type"] == "number":
        return (a["value"] + " " + a.get("unit", "")).strip()
    if a["type"] == "text":
        return a["value"]
    return str(a["value"]).lower()
