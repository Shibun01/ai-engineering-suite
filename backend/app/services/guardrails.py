"""
Guardrails layer — three gates applied after every LLM response.

1. Syntax gate  — validate any code block in the suggestion via AST parsing
2. Confidence gate — flag results below threshold; strip no-citation findings
3. Citation gate — ensure every finding carries a valid source_chunk_id
"""

from __future__ import annotations
import ast
import re
import logging
import subprocess
import tempfile
import json
from pathlib import Path

from app.core.config import settings

log = logging.getLogger(__name__)

# ── Regex patterns for secrets pre-scan (run before LLM) ──────────────────

_SECRET_PATTERNS: list[tuple[str, re.Pattern]] = [
    ("AWS_ACCESS_KEY", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("PRIVATE_KEY_HEADER", re.compile(r"-----BEGIN (RSA |EC )?PRIVATE KEY-----")),
    ("GENERIC_API_KEY", re.compile(r"(?i)(api[_-]?key|apikey|secret)['\"]?\s*[:=]\s*['\"]([A-Za-z0-9/\+]{20,})")),
    ("PASSWORD_ASSIGN", re.compile(r"(?i)password\s*=\s*['\"].{6,}['\"]")),
    ("JWT_TOKEN", re.compile(r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}")),
]


def scan_secrets(code: str) -> list[str]:
    """Return list of matched secret pattern names found in code."""
    hits: list[str] = []
    for name, pattern in _SECRET_PATTERNS:
        if pattern.search(code):
            hits.append(name)
    return hits


# ── Syntax gate ────────────────────────────────────────────────────────────

def _validate_python(code: str) -> bool:
    try:
        ast.parse(code)
        return True
    except SyntaxError as exc:
        log.debug("Python syntax validation failed: %s", exc)
        return False


def _validate_javascript(code: str) -> bool:
    """Validate JS snippet by invoking esprima in a subprocess."""
    try:
        script = f"var esprima = require('esprima'); esprima.parseScript({json.dumps(code)});"
        result = subprocess.run(
            ["node", "-e", script],
            capture_output=True, text=True, timeout=5
        )
        return result.returncode == 0
    except Exception as exc:
        log.debug("JS syntax validation skipped (%s) — assuming valid", exc)
        return True  # fail-open if node/esprima unavailable


def validate_code_syntax(code: str, language: str) -> bool:
    lang = language.lower()
    if lang == "python":
        return _validate_python(code)
    if lang in ("javascript", "typescript", "js", "ts"):
        return _validate_javascript(code)
    # For other languages, pass through (no validator available)
    return True


def strip_invalid_code_fixes(findings: list[dict], language: str) -> list[dict]:
    """Remove fix snippets that fail syntax validation; keep the finding but clear the fix."""
    for finding in findings:
        fix = finding.get("fix", "")
        if fix and not validate_code_syntax(fix, language):
            log.warning("Guardrail(syntax): stripped invalid %s fix on finding %s", language, finding.get("bug_type"))
            finding["fix"] = "[Fix removed: failed syntax validation]"
    return findings


# ── Citation gate ──────────────────────────────────────────────────────────

def strip_uncited_findings(findings: list[dict]) -> list[dict]:
    """Drop findings that carry no source_chunk_id — they are hallucinated."""
    valid = [f for f in findings if f.get("source_chunk_id")]
    dropped = len(findings) - len(valid)
    if dropped:
        log.warning("Guardrail(citation): stripped %d uncited finding(s)", dropped)
    return valid


# ── Confidence gate ────────────────────────────────────────────────────────

def apply_confidence_gate(result: dict, threshold: float | None = None) -> dict:
    """Set low_confidence_warning flag if confidence is below threshold."""
    t = threshold if threshold is not None else settings.confidence_threshold
    confidence = result.get("confidence", 1.0)
    result["low_confidence_warning"] = confidence < t
    return result


# ── Composite pipeline ─────────────────────────────────────────────────────

def apply_guardrails(result: dict, findings_key: str, language: str) -> dict:
    """Run all three gates on a raw structured LLM result dict."""
    findings = result.get(findings_key, [])
    findings = strip_uncited_findings(findings)
    findings = strip_invalid_code_fixes(findings, language)
    result[findings_key] = findings
    result = apply_confidence_gate(result)
    return result
