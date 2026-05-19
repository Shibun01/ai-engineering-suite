from __future__ import annotations
from enum import Enum
from typing import Literal
from pydantic import BaseModel, Field


# ── Enums ──────────────────────────────────────────────────────────────────

class Severity(str, Enum):
    critical = "critical"
    high = "high"
    medium = "medium"
    low = "low"
    info = "info"


class AnalysisType(str, Enum):
    bug = "bug"
    quality = "quality"
    security = "security"
    docs = "docs"


# ── Per-finding schemas ─────────────────────────────────────────────────────

class BugFinding(BaseModel):
    line: int | None = Field(None, description="Line number of the bug, if known")
    severity: Severity
    bug_type: str = Field(description="E.g. null_deref, off_by_one, unhandled_exception")
    message: str = Field(description="Human-readable description of the bug")
    fix: str = Field(description="Suggested fix as a code snippet or prose")
    source_chunk_id: str = Field(description="RAG chunk ID that grounded this finding")


class QualityIssue(BaseModel):
    line: int | None = None
    severity: Severity
    rule: str = Field(description="Rule ID or short label, e.g. 'high-complexity', 'long-method'")
    message: str
    source_chunk_id: str


class QualityScore(BaseModel):
    overall: float = Field(ge=0, le=10, description="Aggregate quality score 0-10")
    complexity: float = Field(ge=0, le=10)
    maintainability: float = Field(ge=0, le=10)
    naming: float = Field(ge=0, le=10)


class SecurityFinding(BaseModel):
    line: int | None = None
    severity: Severity
    owasp_category: str = Field(description="E.g. A01-BrokenAccessControl, A03-Injection")
    message: str
    recommendation: str
    source_chunk_id: str


class DocResult(BaseModel):
    docstring: str = Field(description="Generated docstring for the submitted code")
    readme_section: str = Field(description="Markdown README section describing the code")
    source_chunk_id: str


# ── Top-level request / response ────────────────────────────────────────────

class AnalysisRequest(BaseModel):
    code: str = Field(description="Source code to analyse")
    language: str = Field(default="python", description="Programming language, e.g. python, javascript")
    analysis_types: list[AnalysisType] = Field(
        default=[AnalysisType.bug, AnalysisType.quality, AnalysisType.security, AnalysisType.docs]
    )
    filename: str | None = None


class BugAnalysisResult(BaseModel):
    findings: list[BugFinding] = []
    confidence: float = Field(ge=0, le=1)
    low_confidence_warning: bool = False


class QualityAnalysisResult(BaseModel):
    issues: list[QualityIssue] = []
    score: QualityScore
    confidence: float = Field(ge=0, le=1)
    low_confidence_warning: bool = False


class SecurityAnalysisResult(BaseModel):
    findings: list[SecurityFinding] = []
    confidence: float = Field(ge=0, le=1)
    low_confidence_warning: bool = False
    secrets_detected: list[str] = Field(
        default=[], description="Patterns matched by pre-LLM regex scanner"
    )


class DocGenResult(BaseModel):
    result: DocResult | None = None
    confidence: float = Field(ge=0, le=1)
    low_confidence_warning: bool = False


class AnalysisResponse(BaseModel):
    request_id: str
    language: str
    bugs: BugAnalysisResult | None = None
    quality: QualityAnalysisResult | None = None
    security: SecurityAnalysisResult | None = None
    docs: DocGenResult | None = None
    retrieved_context_ids: list[str] = []
