"""
LangChain analysis chains using OpenAI function calling + structured output.

Four chains:
  - BugAnalysisChain
  - QualityChain
  - SecurityChain
  - DocGenChain

Each chain:
  1. Retrieves relevant RAG context
  2. Builds a structured prompt
  3. Returns a Pydantic-validated result
  4. Applies guardrails before returning
"""

from __future__ import annotations
import logging
import uuid

from langchain_core.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from app.core.llm import get_llm
from app.core.config import settings
from app.models.analysis import (
    BugAnalysisResult, BugFinding,
    QualityAnalysisResult, QualityIssue, QualityScore,
    SecurityAnalysisResult, SecurityFinding,
    DocGenResult, DocResult,
    AnalysisRequest, AnalysisResponse, AnalysisType,
)
from app.services.rag_service import retrieve_context, format_context_for_prompt
from app.services.guardrails import (
    apply_guardrails, scan_secrets, apply_confidence_gate,
)

log = logging.getLogger(__name__)


# ── Prompt templates ─────────────────────────────────────────────────────

_BUG_SYSTEM = """You are an expert code reviewer specialising in bug detection.
Analyse the submitted code and identify ALL bugs: runtime errors, logic errors, null/undefined dereferences, \
off-by-one errors, resource leaks, and unhandled exceptions.

IMPORTANT RULES:
- Every finding MUST include a `source_chunk_id` copied verbatim from the retrieved context that supports the finding.
- If you cannot cite a retrieved chunk for a finding, DO NOT include that finding.
- Output ONLY valid JSON matching the required schema — no prose outside JSON.
- Include a `confidence` float (0.0–1.0) reflecting your overall certainty.
"""

_QUALITY_SYSTEM = """You are a software quality analyst.
Evaluate the code for: cyclomatic complexity, code coupling, naming conventions, method length, DRY violations, \
and SOLID principle adherence.

IMPORTANT RULES:
- Every issue MUST reference a `source_chunk_id` from the retrieved context.
- Output includes a `score` object with numeric ratings 0-10 and a list of `issues`.
- Output ONLY valid JSON. Include a `confidence` float.
"""

_SECURITY_SYSTEM = """You are an application security engineer specialising in OWASP Top 10.
Identify security vulnerabilities: injection flaws, broken authentication, sensitive data exposure, \
IDOR, XSS, CSRF, insecure deserialization, and use of deprecated/vulnerable APIs.

IMPORTANT RULES:
- Every finding MUST include a `source_chunk_id` from the retrieved context.
- Assign the correct OWASP category (e.g. A03-Injection).
- Output ONLY valid JSON. Include a `confidence` float.
"""

_DOCS_SYSTEM = """You are a technical writer generating code documentation.
Generate a comprehensive docstring AND a short README section for the submitted code.

IMPORTANT RULES:
- The result MUST include a `source_chunk_id` from the retrieved context that informed the documentation style/content.
- Output ONLY valid JSON. Include a `confidence` float.
"""


def _build_chain(system_prompt: str, output_schema):
    llm = get_llm()
    structured_llm = llm.with_structured_output(output_schema)

    prompt = ChatPromptTemplate.from_messages([
        SystemMessagePromptTemplate.from_template(system_prompt),
        HumanMessagePromptTemplate.from_template(
            "Language: {language}\n\nCode:\n```{language}\n{code}\n```\n\n{context}"
        ),
    ])
    return prompt | structured_llm


# ── Internal schema for LLM structured output ────────────────────────────
# We use slightly looser schemas here so the LLM can emit them cleanly,
# then convert to the strict Pydantic response models below.

from pydantic import BaseModel, Field
from typing import Literal


class _BugOutput(BaseModel):
    findings: list[BugFinding] = []
    confidence: float = Field(ge=0, le=1)


class _QualityOutput(BaseModel):
    issues: list[QualityIssue] = []
    score: QualityScore
    confidence: float = Field(ge=0, le=1)


class _SecurityOutput(BaseModel):
    findings: list[SecurityFinding] = []
    confidence: float = Field(ge=0, le=1)


class _DocOutput(BaseModel):
    result: DocResult | None = None
    confidence: float = Field(ge=0, le=1)


# ── Chain runners ────────────────────────────────────────────────────────

def run_bug_analysis(request: AnalysisRequest, context_str: str) -> BugAnalysisResult:
    chain = _build_chain(_BUG_SYSTEM, _BugOutput)
    raw: _BugOutput = chain.invoke({
        "language": request.language,
        "code": request.code,
        "context": context_str,
    })
    result_dict = raw.model_dump()
    result_dict = apply_guardrails(result_dict, "findings", request.language)
    return BugAnalysisResult(**result_dict)


def run_quality_analysis(request: AnalysisRequest, context_str: str) -> QualityAnalysisResult:
    chain = _build_chain(_QUALITY_SYSTEM, _QualityOutput)
    raw: _QualityOutput = chain.invoke({
        "language": request.language,
        "code": request.code,
        "context": context_str,
    })
    result_dict = raw.model_dump()
    result_dict = apply_guardrails(result_dict, "issues", request.language)
    return QualityAnalysisResult(**result_dict)


def run_security_analysis(request: AnalysisRequest, context_str: str) -> SecurityAnalysisResult:
    chain = _build_chain(_SECURITY_SYSTEM, _SecurityOutput)
    secrets = scan_secrets(request.code)  # pre-LLM regex scan
    raw: _SecurityOutput = chain.invoke({
        "language": request.language,
        "code": request.code,
        "context": context_str,
    })
    result_dict = raw.model_dump()
    result_dict = apply_guardrails(result_dict, "findings", request.language)
    result_dict["secrets_detected"] = secrets
    return SecurityAnalysisResult(**result_dict)


def run_doc_generation(request: AnalysisRequest, context_str: str) -> DocGenResult:
    chain = _build_chain(_DOCS_SYSTEM, _DocOutput)
    raw: _DocOutput = chain.invoke({
        "language": request.language,
        "code": request.code,
        "context": context_str,
    })
    result_dict = raw.model_dump()
    result_dict = apply_confidence_gate(result_dict)
    return DocGenResult(**result_dict)


# ── Main analysis orchestrator ───────────────────────────────────────────

async def analyse_code(request: AnalysisRequest) -> AnalysisResponse:
    request_id = str(uuid.uuid4())

    # Retrieve RAG context once — shared across all chains
    context = retrieve_context(
        query=request.code[:500],  # use first 500 chars as query signal
        collection_keys=["codebase", "public_docs", "wikis", "github"],
    )
    context_str = format_context_for_prompt(context)
    context_ids = [c.chunk_id for c in context.chunks]

    response = AnalysisResponse(
        request_id=request_id,
        language=request.language,
        retrieved_context_ids=context_ids,
    )

    for analysis_type in request.analysis_types:
        try:
            if analysis_type == AnalysisType.bug:
                response.bugs = run_bug_analysis(request, context_str)
            elif analysis_type == AnalysisType.quality:
                response.quality = run_quality_analysis(request, context_str)
            elif analysis_type == AnalysisType.security:
                response.security = run_security_analysis(request, context_str)
            elif analysis_type == AnalysisType.docs:
                response.docs = run_doc_generation(request, context_str)
        except Exception as exc:
            log.error("Analysis chain '%s' failed: %s", analysis_type, exc, exc_info=True)
            # Partial failure — continue with remaining chains

    return response
