from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
import json

from app.models.analysis import AnalysisRequest, AnalysisResponse
from app.services.code_analyzer import analyse_code

router = APIRouter(prefix="/analyze", tags=["analysis"])


@router.post("", response_model=AnalysisResponse)
async def analyze(request: AnalysisRequest) -> AnalysisResponse:
    """
    Submit code for analysis. Returns structured findings for each
    requested analysis type (bug, quality, security, docs).
    """
    try:
        return await analyse_code(request)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/stream")
async def analyze_stream(request: AnalysisRequest):
    """
    SSE endpoint — streams each analysis result as it completes
    so the frontend can update progressively without waiting for all chains.
    """
    async def event_generator():
        from app.services.code_analyzer import (
            retrieve_context, format_context_for_prompt,
            run_bug_analysis, run_quality_analysis,
            run_security_analysis, run_doc_generation,
        )
        from app.models.analysis import AnalysisType
        import uuid

        context = retrieve_context(request.code[:500])
        context_str = format_context_for_prompt(context)

        runners = {
            AnalysisType.bug: ("bugs", run_bug_analysis),
            AnalysisType.quality: ("quality", run_quality_analysis),
            AnalysisType.security: ("security", run_security_analysis),
            AnalysisType.docs: ("docs", run_doc_generation),
        }

        for analysis_type in request.analysis_types:
            if analysis_type not in runners:
                continue
            key, runner = runners[analysis_type]
            try:
                result = runner(request, context_str)
                payload = {key: result.model_dump()}
                yield f"data: {json.dumps(payload)}\n\n"
            except Exception as exc:
                yield f"data: {json.dumps({'error': str(exc), 'type': analysis_type})}\n\n"

        yield "data: [DONE]\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")
