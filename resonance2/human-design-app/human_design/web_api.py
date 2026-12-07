from __future__ import annotations

import re
from datetime import date, time
from typing import Any
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .body_energy import build_body_energy_profile
from .bodygraph import render_bodygraph_svg
from .deep_synthesis import build_deep_synthesis_profile
from .engine import calculate_chart
from .generation import generate_detail_reading, generate_main_reading
from .generation.facts import extract_chart_facts
from .generation.validator import validate_and_repair
from .input import InputNormalizationError, normalize_birth_input
from .interpretation_maps import build_interpretation_map, map_context_text, map_type_from_focus
from .labels import (
    CENTER_LABELS,
    display_authority,
    display_authority_professional,
    display_channel_label,
    display_definition,
    display_gate_theme,
    display_incarnation_cross,
    display_not_self,
    display_profile,
    display_signature,
    display_strategy,
    display_type,
    normalize_center_title,
)
from .product import build_llm_product
from .report_maps import build_report_overview
from .reading import generate_reading
from .providers import (
    DeepSeekClient,
    MiniMaxImageClient,
    ProviderConfigurationError,
    ProviderError,
    external_provider_status,
)
from .version import VERSION
from .web_models import (
    BirthProfile,
    ChatMessage,
    ChatSession,
    GeneratedVisual,
    ReportPackage,
    SavedChart,
    utc_now_iso,
)


REPORT_CONFIG = {
    "overview": {
        "focus": "overview",
        "depth": "standard",
        "question": "Please give me a complete but clear overview of my Human Design.",
    },
    "body-energy": {
        "focus": "growth",
        "depth": "deep",
        "question": "Please focus on interpreting my bodily resources, nine centers, channels, gates, and energy blockages.",
    },
    "career": {
        "focus": "career",
        "depth": "deep",
        "question": "How am I best suited to work, earn money and choose a direction?",
    },
    "talent": {
        "focus": "talent",
        "depth": "deep",
        "question": "Please explore my talents, main direction, way of allocating resources, and chains of depletion that I am prone to misuse.",
    },
    "relationship": {
        "focus": "relationship",
        "depth": "deep",
        "question": "Please interpret my ways of connecting, boundaries, emotions, and communication patterns in relationships.",
    },
    "deep": {
        "focus": "talent",
        "depth": "deep",
        "question": "Please give me an in-depth Human Design reading that I can read over the long term.",
    },
}


class ChartCreateRequest(BaseModel):
    user_name: str | None = Field(default=None, max_length=80)
    gender: str | None = Field(default=None, max_length=20)
    birth_date: str = Field(description="YYYY-MM-DD")
    birth_time: str | None = Field(default=None, description="HH:MM or HH:MM:SS")
    city: str | None = None
    region: str | None = None
    country: str | None = None
    timezone_name: str | None = Field(default=None, description="IANA timezone")


class ReportRequest(BaseModel):
    chart_id: str
    report_type: str = "overview"
    depth: str | None = None
    question: str | None = None


class ChatRequest(BaseModel):
    chart_id: str
    question: str = Field(min_length=1)
    session_id: str | None = None
    focus: str | None = None
    depth: str = "deep"
    map_type: str | None = None
    map_item_key: str | None = None
    question_id: str | None = None
    entry_source: str | None = None
    synthesis_mode: str | None = None
    external_ai_consent: bool = False


class InterpretationMapRequest(BaseModel):
    chart_id: str
    map_type: str = "talent"
    depth: str = "deep"


class MainReadingRequest(BaseModel):
    chart_id: str


class DetailReadingRequest(BaseModel):
    chart_id: str
    key: str


class ImageGenerationRequest(BaseModel):
    chart_id: str
    prompt: str | None = Field(default=None, max_length=1200)
    aspect_ratio: str = Field(default="3:4", max_length=12)


class HumanDesignWebStore:
    def __init__(self) -> None:
        self.charts: dict[str, SavedChart] = {}
        self.reports: dict[str, ReportPackage] = {}
        self.sessions: dict[str, ChatSession] = {}
        self.visuals: dict[str, GeneratedVisual] = {}

    def save_chart(self, chart: SavedChart) -> None:
        self.charts[chart.chart_id] = chart

    def get_chart(self, chart_id: str) -> SavedChart:
        chart = self.charts.get(chart_id)
        if chart is None:
            raise HTTPException(status_code=404, detail={"code": "chart_not_found", "message": "This Human Design chart was not found."})
        return chart

    def save_report(self, report: ReportPackage) -> None:
        self.reports[report.report_id] = report

    def get_session(self, session_id: str | None, chart_id: str, focus: str) -> ChatSession:
        next_session_id = session_id
        if session_id and session_id in self.sessions:
            session = self.sessions[session_id]
            if session.chart_id == chart_id:
                return session
            next_session_id = None
        now = utc_now_iso()
        return ChatSession(
            session_id=next_session_id or f"session_{uuid4().hex}",
            chart_id=chart_id,
            focus=focus,
            messages=(),
            created_at_utc=now,
            updated_at_utc=now,
        )

    def save_session(self, session: ChatSession) -> None:
        self.sessions[session.session_id] = session

    def save_visual(self, visual: GeneratedVisual) -> None:
        self.visuals[visual.image_id] = visual


def create_app(store: HumanDesignWebStore | None = None) -> FastAPI:
    active_store = store or HumanDesignWebStore()
    app = FastAPI(
        title="Human Design Web/App API",
        version=VERSION,
        description="Simplified Chinese Human Design Web/App product API: chart calculation, chart rendering, reports, and questions and answers.",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
        allow_origin_regex=r"http://(localhost|127\.0\.0\.1):\d+",
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "product": "human-design-web-app"}

    @app.get("/api/product/config")
    def product_config() -> dict[str, Any]:
        return {
            "product_version": f"V{VERSION.rsplit('.', 1)[0]}",
            "api_version": VERSION,
            "report_types": list(REPORT_CONFIG),
            "map_types": ["body", "channels", "wealth", "talent", "relationship", "mission", "professional"],
            "required_birth_fields": ["birth_date", "birth_time", "city/region"],
            "precision_policy": "birthday_only_is_guidance_not_formal_chart",
            "terminology": {
                "sacral": "Sacral Center",
                "ajna": "Ajna Center",
                "throat": "Throat Center",
            },
        }

    @app.get("/api/product/providers")
    def product_providers() -> dict[str, Any]:
        return external_provider_status()

    @app.post("/api/charts")
    def create_chart(request: ChartCreateRequest) -> dict[str, Any]:
        birth_datetime = _compose_birth_datetime(request.birth_date, request.birth_time)
        if not request.timezone_name and not any((request.city, request.region, request.country)):
            raise HTTPException(
                status_code=422,
                detail={
                    "code": "timezone_or_location_required",
                    "message": "A formal Human Design chart requires birth time and birthplace. A birthday alone can only provide low-precision guidance and cannot generate a formal BodyGraph.",
                    "required_fields": ["birth_time", "city/region"],
                },
            )
        try:
            normalized = normalize_birth_input(
                birth_datetime,
                timezone_name=request.timezone_name,
                city=request.city,
                region=request.region,
                country=request.country,
            )
            chart = calculate_chart(normalized)
        except (InputNormalizationError, ValueError) as exc:
            raise HTTPException(
                status_code=422,
                detail={"code": "birth_input_invalid", "message": str(exc)},
            ) from exc

        chart_id = f"chart_{uuid4().hex}"
        title = request.user_name or "My Human Design"
        # Web BodyGraph stays graphic-only; the long reading ships via /reading-book.
        svg = render_bodygraph_svg(chart, title=title, include_booklet=False)
        bodygraph_url = f"/api/charts/{chart_id}/bodygraph.svg"
        saved = SavedChart(
            chart_id=chart_id,
            user_name=request.user_name,
            birth_profile=BirthProfile(
                birth_date=request.birth_date,
                birth_time=request.birth_time,
                gender=request.gender,
                city=request.city,
                region=request.region,
                country=request.country,
                timezone_name=request.timezone_name,
            ),
            chart=chart,
            bodygraph_svg_url=bodygraph_url,
            bodygraph_svg=svg,
            created_at_utc=utc_now_iso(),
        )
        active_store.save_chart(saved)
        payload = saved.to_dict(include_svg=True)
        payload["precision_warnings"] = list(chart.input.warnings)
        payload["display_summary"] = _display_summary(chart)
        payload["guidance"] = _chart_guidance(chart)
        return payload

    @app.get("/api/charts/{chart_id}")
    def get_chart(chart_id: str) -> dict[str, Any]:
        chart = active_store.get_chart(chart_id)
        payload = chart.to_dict(include_svg=False)
        payload["precision_warnings"] = list(chart.chart.input.warnings)
        payload["display_summary"] = _display_summary(chart.chart)
        payload["guidance"] = _chart_guidance(chart.chart)
        return payload

    @app.get("/api/charts/{chart_id}/bodygraph.svg")
    def get_bodygraph_svg(chart_id: str) -> Response:
        chart = active_store.get_chart(chart_id)
        return Response(content=chart.bodygraph_svg, media_type="image/svg+xml")

    @app.get("/api/charts/{chart_id}/reading-book")
    def get_reading_book(chart_id: str) -> dict[str, Any]:
        saved_chart = active_store.get_chart(chart_id)
        return _public_payload(_build_reading_book(saved_chart))

    @app.post("/api/reports")
    def create_report(request: ReportRequest) -> dict[str, Any]:
        saved_chart = active_store.get_chart(request.chart_id)
        config = _report_config(request.report_type)
        focus = config["focus"]
        depth = request.depth or config["depth"]
        question = request.question or config["question"]
        package = build_llm_product(
            saved_chart.chart,
            focus=focus,
            question=question,
            citation_mode="none",
            depth=depth,
        )
        body_energy = (
            build_body_energy_profile(saved_chart.chart).to_dict()
            if request.report_type in {"body-energy", "deep", "talent"}
            else None
        )
        deep_synthesis = (
            build_deep_synthesis_profile(saved_chart.chart, focus=focus, question=question).to_dict()
            if request.report_type in {"talent", "deep", "career"} or depth == "deep"
            else None
        )
        export_markdown = _compose_export_markdown(package.answer_markdown, body_energy, deep_synthesis)
        report = ReportPackage(
            report_id=f"report_{uuid4().hex}",
            chart_id=request.chart_id,
            report_type=request.report_type,
            focus=focus,
            depth=depth,
            package=package,
            body_energy=body_energy,
            deep_synthesis=deep_synthesis,
            export_markdown=export_markdown,
            created_at_utc=utc_now_iso(),
        )
        active_store.save_report(report)
        return _public_payload(report.to_dict())

    @app.post("/api/readings/main")
    def create_main_reading(request: MainReadingRequest) -> dict[str, Any]:
        saved_chart = active_store.get_chart(request.chart_id)
        user_terms = tuple(term for term in (saved_chart.user_name,) if term)
        # LLM 相关错误在 generation 层内部消化（对外只给 fallback 文案，原始错误只进脱敏日志）。
        # The main report must be instant and private. External AI is reserved for
        # the consultation endpoint after the user has explicitly opted in.
        reading = generate_main_reading(saved_chart.chart, mode="fallback", user_terms=user_terms)
        return {
            "l1": reading.l1,
            "l2": reading.l2,
            "signature": reading.signature,
            "not_self": reading.not_self,
            "detail_sections": [dict(section) for section in reading.detail_sections],
            "explore": [dict(entry) for entry in reading.explore],
            "generation_mode": reading.generation_mode,
        }

    @app.post("/api/readings/detail")
    def create_detail_reading(request: DetailReadingRequest) -> dict[str, Any]:
        saved_chart = active_store.get_chart(request.chart_id)
        try:
            detail = generate_detail_reading(saved_chart.chart, request.key)
        except KeyError as exc:
            raise HTTPException(
                status_code=422,
                detail={"code": "detail_key_invalid", "message": f"Unknown detailed-reading entry point: {request.key}"},
            ) from exc
        return {
            "title": detail.title,
            "body": detail.body,
            "generation_mode": detail.generation_mode,
        }

    @app.post("/api/interpretation-maps")
    def create_interpretation_map(request: InterpretationMapRequest) -> dict[str, Any]:
        saved_chart = active_store.get_chart(request.chart_id)
        try:
            package = build_interpretation_map(
                saved_chart.chart,
                map_type=request.map_type,
                depth=request.depth,
                chart_id=request.chart_id,
            )
        except KeyError as exc:
            raise HTTPException(
                status_code=422,
                detail={"code": "map_type_invalid", "message": f"Unknown reading map: {request.map_type}"},
            ) from exc
        payload = package.to_dict()
        # Prompt instructions are server-side implementation details. Public callers
        # receive the retrieved knowledge and sources, but never the system prompt.
        payload.pop("prompt_pack", None)
        payload["overview"] = build_report_overview(package.map_type, saved_chart.chart)
        payload["generation_mode"] = "instant"
        return _public_payload(payload)

    @app.post("/api/chat")
    def chat(request: ChatRequest) -> dict[str, Any]:
        saved_chart = active_store.get_chart(request.chart_id)
        focus = request.focus or _infer_focus(request.question)
        map_package = build_interpretation_map(
            saved_chart.chart,
            map_type=request.map_type or _infer_map_type(request.question, focus),
            depth=request.depth,
            chart_id=request.chart_id,
        )
        package = build_llm_product(
            saved_chart.chart,
            focus=focus,
            question=request.question,
            citation_mode="none",
            depth=request.depth,
        )
        session = active_store.get_session(request.session_id, request.chart_id, focus)
        answer_markdown, answer_provider, answer_model, provider_configured = _generate_chat_answer(
            saved_chart=saved_chart,
            package=package,
            map_package=map_package,
            session=session,
            question=request.question,
            map_item_key=request.map_item_key,
            allow_external_ai=request.external_ai_consent,
        )
        user_message = ChatMessage(
            role="user",
            content=request.question,
            created_at_utc=utc_now_iso(),
        )
        assistant_message = ChatMessage(
            role="assistant",
            content=answer_markdown,
            citations=tuple(citation.to_dict() for citation in package.answer_citations),
            created_at_utc=utc_now_iso(),
        )
        session = session.append(user_message, assistant_message, focus=focus)
        active_store.save_session(session)
        return _public_payload({
            "session_id": session.session_id,
            "chart_id": request.chart_id,
            "focus": focus,
            "answer_markdown": answer_markdown,
            "answer_provider": answer_provider,
            "answer_model": answer_model,
            "provider_configured": provider_configured,
            "entry_source": request.entry_source,
            "synthesis_mode": request.synthesis_mode,
            "external_ai_consent": request.external_ai_consent,
            "citations": [citation.to_dict() for citation in package.answer_citations],
            "map_context": {
                "map_type": map_package.map_type,
                "title": map_package.title,
                "sections": [section.to_dict() for section in map_package.sections],
                "retrieved_knowledge": [atom.to_dict() for atom in map_package.retrieved_knowledge],
            },
            "suggested_followups": list(package.suggested_followups),
            "session": session.to_dict(),
        })

    @app.post("/api/images/reading-visual")
    def create_reading_visual(request: ImageGenerationRequest) -> dict[str, Any]:
        saved_chart = active_store.get_chart(request.chart_id)
        prompt = _build_visual_prompt(saved_chart, request.prompt)
        config = external_provider_status()["minimax"]
        if not config["configured"]:
            visual = _fallback_visual(saved_chart, prompt, config, provider_configured=False)
            active_store.save_visual(visual)
            return visual.to_dict()
        try:
            result = MiniMaxImageClient().generate(prompt, aspect_ratio=request.aspect_ratio)
        except ProviderConfigurationError:
            visual = _fallback_visual(saved_chart, prompt, config, provider_configured=False)
            active_store.save_visual(visual)
            return visual.to_dict()
        except ProviderError:
            visual = _fallback_visual(saved_chart, prompt, config, provider_configured=True)
            active_store.save_visual(visual)
            return visual.to_dict()
        visual = GeneratedVisual(
            image_id=f"image_{uuid4().hex}",
            chart_id=request.chart_id,
            provider=result.provider,
            model=result.model,
            prompt=prompt,
            image_url=result.image_url,
            fallback_bodygraph_svg_url=saved_chart.bodygraph_svg_url,
            provider_configured=True,
            created_at_utc=utc_now_iso(),
        )
        active_store.save_visual(visual)
        return visual.to_dict()

    return app


def _fallback_visual(
    saved_chart: SavedChart,
    prompt: str,
    config: dict[str, Any],
    *,
    provider_configured: bool,
) -> GeneratedVisual:
    return GeneratedVisual(
        image_id=f"image_{uuid4().hex}",
        chart_id=saved_chart.chart_id,
        provider="minimax",
        model=config.get("model"),
        prompt=prompt,
        image_url=None,
        fallback_bodygraph_svg_url=saved_chart.bodygraph_svg_url,
        provider_configured=provider_configured,
        created_at_utc=utc_now_iso(),
    )


def _compose_birth_datetime(birth_date: str, birth_time: str | None) -> str:
    if not birth_time:
        raise HTTPException(
            status_code=422,
            detail={
                "code": "birth_time_required",
                "message": "A formal Human Design chart requires birth time. A birthday alone can provide low-precision guidance, but cannot generate a formal BodyGraph.",
                "required_fields": ["birth_time"],
            },
        )
    try:
        parsed_date = date.fromisoformat(birth_date)
        parsed_time = time.fromisoformat(birth_time)
    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail={"code": "birth_datetime_invalid", "message": "Incorrect birth date or time format; please use YYYY-MM-DD and HH:MM."},
        ) from exc
    return f"{parsed_date.isoformat()}T{parsed_time.isoformat()}"


def _report_config(report_type: str) -> dict[str, str]:
    config = REPORT_CONFIG.get(report_type)
    if config is None:
        raise HTTPException(
            status_code=422,
            detail={
                "code": "report_type_invalid",
                "message": f"Unknown report type: {report_type}",
                "allowed": list(REPORT_CONFIG),
            },
        )
    return config


def _infer_focus(question: str) -> str:
    if any(keyword in question for keyword in ("gifts", "strengths", "potential", "mission", "main course", "dig deep", "uncover")):
        return "talent"
    if any(keyword in question for keyword in ("Career", "work", "earn money", "income", "direction", "career")):
        return "career"
    if any(keyword in question for keyword in ("relationships", "intimacy", "partner", "communication", "boundaries")):
        return "relationship"
    if any(keyword in question for keyword in ("decision", "whether to", "should I", "Select", "timing")):
        return "decision"
    if any(keyword in question for keyword in ("Body", "Energy", "Center", "Channel", "Gate", "blockage", "Blockage", "inner friction")):
        return "growth"
    return "overview"


def _infer_map_type(question: str, focus: str) -> str:
    if any(keyword in question for keyword in ("Channel", "Ability pathways")):
        return "channels"
    if any(keyword in question for keyword in ("mission", "Central life theme", "Incarnation Cross", "Life theme")):
        return "mission"
    return map_type_from_focus(focus)


def _generate_chat_answer(
    *,
    saved_chart: SavedChart,
    package,
    map_package,
    session: ChatSession,
    question: str,
    map_item_key: str | None,
    allow_external_ai: bool,
) -> tuple[str, str, str | None, bool]:
    def normalize(text: str) -> str:
        cleaned = _normalize_chat_answer(_professionalize_authority_terms(text, saved_chart.chart))
        return _ensure_progressive_followup(
            cleaned,
            session=session,
            map_package=map_package,
            question=question,
            map_item_key=map_item_key,
        )

    provider_status = external_provider_status()["deepseek"]
    if not allow_external_ai:
        return (
            normalize(_fallback_map_answer(map_package, question, map_item_key)),
            "local-fallback",
            None,
            bool(provider_status["configured"]),
        )
    if not provider_status["configured"]:
        return normalize(_fallback_map_answer(map_package, question, map_item_key)), "local-fallback", None, False
    messages = _build_deepseek_messages(saved_chart, package, map_package, session, question, map_item_key)
    facts = extract_chart_facts(
        saved_chart.chart,
        layer="CHAT",
        focus=map_package.map_type,
        user_terms=tuple(term for term in (saved_chart.user_name, question) if term),
    )
    client = DeepSeekClient()
    try:
        answer_text, status = validate_and_repair(
            messages,
            facts,
            lambda current_messages: client.chat(current_messages).content,
            max_repair=1,
        )
    except ProviderConfigurationError:
        return normalize(_fallback_map_answer(map_package, question, map_item_key)), "local-fallback", None, False
    except ProviderError:
        return normalize(
            _fallback_with_provider_note(_fallback_map_answer(map_package, question, map_item_key))
        ), "local-fallback", None, True
    if status == "fallback_after_repair_fail" or not answer_text.strip():
        return normalize(_fallback_map_answer(map_package, question, map_item_key)), "local-fallback", None, True
    return normalize(answer_text), "deepseek", client.model, True


def _build_deepseek_messages(
    saved_chart: SavedChart,
    package,
    map_package,
    session: ChatSession,
    question: str,
    map_item_key: str | None,
) -> list[dict[str, str]]:
    system = "\n".join(
        (
            package.system_prompt,
            "You are now addressing English-speaking users. Your answers must be natural, specific, and actionable.",
            "You must use the corresponding standard English terms: Sacral Center, Sacral Authority, Ajna Center, and Throat Center; do not substitute nonstandard anatomical names.",
            "Answer only based on the chart facts, reading context, and conversation history below; if you do not know, state that it cannot be inferred from the current chart.",
            "Do not assemble three or more independent gates into an invented ability axis, circuit, system, module, or combination; refer only to complete channels genuinely present in the current facts.",
            "Defined channels already exist stably. Invitations, recognition, and Strategy affect only entry into matters and the timing of expression; do not say that they activate, start, or create channels.",
            "The professional name of the Authority must use the exact name from the current chart facts verbatim; do not abbreviate it or substitute another Authority.",
            "Prioritize referencing the current map entries and source basis; the answer should read like an interpretation for the user, without outputting internal field names.",
            "In-depth readings must overlay structures: do not answer only according to Profile, Type, or a single gate; explain how actual channels, defined/open centers, and key gates work together.",
            "If the current map entry provides a trait-diagnosis layer, expand on living it out, blind spots, blocked states, and causes of blockage. Do not copy the original card text; generate a new in-depth answer around the user’s question.",
            "When a follow-up is clicked, do not merely supplement the current card; connect at least two other structures, such as bodily response, open centers, channels, Profile, wealth boundaries, relationship patterns, or mission themes.",
            "The answer should sound like a mature Human Design consultant continuing a conversation, not a report, course handout, or encyclopedia entry.",
            "Do not reorganize the previous report; advance only one judgment per turn and do not go on to explain every related configuration.",
            "First respond to the specific experience the user just described, then explain the most relevant chart mechanism. If the user has not supplied a specific experience, ask one question to help them elaborate rather than inventing a story for them.",
            "Questions the consultant has already asked and the user has already answered in the history must not be repeated verbatim or in different words; the ending must move to the next layer based on new facts the user supplied in this turn.",
            "If the user’s question is very broad, first narrow it to the most critical layer at present, and explain in one sentence why this layer comes first.",
            "First look at the body’s genuine response, then at how the four layers of psychological patterns, relationship environment, and real-world action interact with it.",
            "The underlying content may draw on integral psychology, Confucianism, Buddhism, Taoism, and Buddhist insights, but do not pile up terminology; help the user have less self-proving and attachment, and more vivid, clear, grounded vitality.",
            "When the user asks about talents, mission, main career direction, or deeper exploration, you must output specific talent modules, ways of misusing them, and observable practices; avoid advice that could be applied to everyone.",
            "Do not output medical, legal, financial, or deterministic promises about destiny.",
            *package.assistant_instructions,
            "The highest priority for this chat turn: do not output Markdown headings, numbered outlines, bold markers, code blocks, or long lists.",
            "Keep paragraphs short, with 1–3 sentences each. Do not provide a standard answer all at once; ask only one specific question at the end that allows further exploration.",
        )
    )
    context = _context_block_text(package)
    history = _chat_history_text(session)
    user = "\n\n".join(
        (
            f"User question: {question}",
            "【Current chart facts】\n" + _chart_fact_digest(saved_chart.chart),
            "【Current reading map】\n" + map_context_text(map_package, selected_item_key=map_item_key),
            "【Citable reading context】\n" + context,
            "【History for this turn】\n" + history if history else "【History for this turn】\nNone yet.",
            "Please output natural conversational text, not Markdown. Keep the equivalent brevity in English (approximately 100–180 words) and use 3–5 short paragraphs. Advance only one judgment this turn: first respond to what the user just said, then explain one chart mechanism, give one real-world observation point, and ask only one specific question at the end.",
        )
    )
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def _context_block_text(package, *, max_chars: int = 14000) -> str:
    lines: list[str] = []
    for block in package.context_blocks:
        lines.append(f"## {block.title}")
        lines.append(block.content)
    text = "\n".join(lines).strip()
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rstrip() + "\n\n[Context has been truncated: please answer only on the basis of the provided content]"


def _chat_history_text(session: ChatSession, *, limit: int = 8) -> str:
    if not session.messages:
        return ""
    lines = []
    for message in session.messages[-limit:]:
        role = "User" if message.role == "user" else "Consultant"
        lines.append(f"{role}: {message.content}")
    return "\n".join(lines)


def _chart_fact_digest(chart) -> str:
    summary = _display_summary(chart)
    defined_centers = [
        normalize_center_title(CENTER_LABELS.get(center.code, center.label))
        for center in chart.centers
        if center.defined
    ]
    open_centers = [
        normalize_center_title(CENTER_LABELS.get(center.code, center.label))
        for center in chart.centers
        if not center.defined
    ]
    channels = [f"{channel.code}「{display_channel_label(channel.code, channel.label)}」" for channel in chart.channels]
    gates = [
        f"{gate.gate}「{display_gate_theme(gate.gate, gate.theme)}」({normalize_center_title(CENTER_LABELS.get(gate.center, gate.center))})"
        for gate in chart.activated_gates
    ]
    return "\n".join(
        (
            f"Type: {summary['type']}",
            f"Strategy: {summary['strategy']}",
            f"Authority：{summary['authority_professional']}",
            f"Profile: {summary['profile']}",
            f"Definition: {summary['definition']}",
            f"Signature / Not-Self theme: {summary['signature']} / {summary['not_self_theme']}",
            f"Name of mission: {summary['incarnation_cross']}",
            "Defined centers: " + ("、".join(defined_centers) if defined_centers else "None"),
            "Open centers: " + ("、".join(open_centers) if open_centers else "None"),
            "Channels: " + ("、".join(channels) if channels else "None"),
            "Gates: " + ("、".join(gates[:32]) if gates else "None"),
        )
    )


def _professionalize_authority_terms(text: str, chart) -> str:
    chinese = display_authority(chart.summary.authority.code, chart.summary.authority.label)
    professional = display_authority_professional(chart.summary.authority.code, chart.summary.authority.label)
    normalized = text or ""; normalized = re.sub(r"(?<![\w-])" + re.escape(chinese) + r"(?![\w-])", professional, normalized) if chinese and chinese.casefold() not in professional.casefold() else normalized
    duplicate = re.compile(
        rf"{re.escape(professional)}\s*(?:是|为|is|:|：)?\s*{re.escape(professional)}",
        re.IGNORECASE,
    )
    normalized = duplicate.sub(professional, normalized)
    generic_prefix = re.compile(
        rf"(?<![A-Za-z-])Authority\s*(?:是|为|is|:|：)?\s*{re.escape(professional)}",
        re.IGNORECASE,
    )
    normalized = generic_prefix.sub(professional, normalized)
    return re.sub(r"[ \t]{2,}", " ", normalized).strip()


def _fallback_with_provider_note(answer_markdown: str) -> str:
    note = (
        "The online consultation could not be connected this time; I will first give you a brief assessment based on your chart.\n\n"
    )
    return note + answer_markdown.lstrip()


def _fallback_map_answer(map_package, question: str, map_item_key: str | None = None) -> str:
    items = _ordered_map_items(map_package, map_item_key)
    selected = items[0] if items else None
    supporting = items[1:2]
    lines: list[str] = []
    if selected is not None:
        lines.append(_dialogue_pattern(selected, supporting))
        lines.append("")
        blind_spot = _first_item(selected.blind_spots)
        stuck = _first_item(selected.stuck_patterns)
        if blind_spot or stuck:
            friction = blind_spot or stuck
            lines.append(f"What is most worth paying attention to right now is: {_trim_text(friction, 150)}")
            lines.append("")
        cause = _first_item(selected.stuck_causes)
        if cause:
            clean_cause = cause.replace("Chart mechanics: ", "").replace("; real-life scenario: ", "。")
            lines.append(_trim_text(clean_cause, 170))
            lines.append("")
        practice = _first_item(selected.practices)
        if practice:
            lines.append(f"Do not rush to figure it out. You can conduct a small verification:{_trim_text(practice, 150)}")
            lines.append("")
    else:
        lines.append("This question is still missing a real-life situation. You do not need to tell the whole story yet; just say when it happened most recently.")
        lines.append("")
    lines.append(f"I would like to ask you further:{_progressive_question(selected, question)}")
    return "\n".join(lines).strip() + "\n"


def _dialogue_pattern(item, supporting) -> str:
    if item.key == "talent.profile-24":
        base = (
            "What you are looking for is not an entirely new talent, but an ability you can already perform at 80 points and yet regard as too ordinary."
            "Line 2 easily underestimates what it can naturally do, and Line 4 needs to become visible through relationships of trust; the key is therefore not to prove yourself publicly right away,"
            "but to first develop this 80-point ability to 100 points, then let your work, cases, and network of acquaintances call you out."
        )
    else:
        alive = _first_item(item.embodied_expression)
        base = _trim_text(alive, 220) if alive else _first_sentence(item.user_language)
    if not supporting:
        return base
    support = supporting[0]
    return f"{base} At the same time, pay attention to “{support.title}」：{_first_sentence(support.user_language)}"


def _dialogue_fact_subset(facts: tuple[str, ...] | list[str]) -> list[str]:
    priority_prefixes = ("Type: ", "Authority: ", "Profile: ", "Definition: ", "Name of mission: ", "Defined channels: ")
    selected: list[str] = []
    for prefix in priority_prefixes:
        selected.extend(fact for fact in facts if fact.startswith(prefix))
    return selected[:6] or list(facts[:4])


def _next_followup(item, question: str) -> str:
    normalized_question = question.strip()
    for followup in item.followup_questions:
        if followup != normalized_question:
            return followup
    return ""


def _progressive_question(item, question: str) -> str:
    if item is None:
        return "In what concrete situation did this most recently occur: work, relationships, money, or bodily state?"
    if item.key == "talent.profile-24":
        return "What ability have others repeatedly praised you for lately, which you think is nothing difficult, but which you have not yet turned into a piece of work or a consistent service?"
    if "02-14" in item.key or "02-14" in item.title:
        return "Which direction recently gives your body strength when you think about it, and which direction merely appears to have resources but your body does not want to keep investing in?"
    if item.key.startswith("wealth."):
        return "Where do you most readily get stuck in earning money now: pricing, commitment, collaboration boundaries, or not knowing where to invest your resources?"
    if item.key.startswith("relationship."):
        return "What is your most common blockage in relationships: agreeing too quickly, expressing boundaries too late, or waiting for the other person to understand you?"
    if item.key.startswith("body."):
        return "The last time something made your body feel heavy, if you set reasoning aside, what did your body most want to refuse?"
    if item.key.startswith("mission."):
        return "If you did not first have to prove yourself to anyone, what would you genuinely want to serve or create?"
    next_followup = _next_followup(item, question)
    if next_followup:
        return next_followup
    return "If we choose only one real-life situation to continue examining, would you like to look first at work, relationships, wealth, or bodily energy?"


def _first_item(items) -> str:
    return items[0] if items else ""


def _consultant_summary(item) -> str:
    source = item.user_language.strip()
    if item.stuck_causes:
        source += " " + item.stuck_causes[0]
    return _trim_text(source, 460)


def _first_sentence(text: str) -> str:
    for marker in ("。", "；", "\n"):
        if marker in text:
            return text.split(marker, 1)[0].strip() + "。"
    return _trim_text(text, 120)


def _trim_text(text: str, limit: int) -> str:
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    return text[:limit].rstrip("，。；、 ") + "。"


def _normalize_chat_answer(text: str) -> str:
    internal_markers = (
        "Current chart facts",
        "Current interpretation map",
        "Citable interpretation context",
        "History for this turn",
        "Item the user is currently expanding",
        "chart facts",
        "reading context",
        "Internal fields",
        "Please output natural conversational text",
        "Keep it to 180-320",
    )
    cleaned_lines: list[str] = []
    for raw_line in text.replace("\r\n", "\n").split("\n"):
        line = raw_line.strip()
        if not line:
            if cleaned_lines and cleaned_lines[-1] != "":
                cleaned_lines.append("")
            continue
        if line.startswith("```"):
            continue
        lowered = line.lower()
        if any(marker.lower() in lowered for marker in internal_markers):
            continue
        if re.match(
            r"^(?:系统提示|系统要求|输出要求|格式要求|回答要求|任务要求|规则|约束)[：:]",
            line,
        ) or re.match(
            r"^(?:请|必须|禁止|输出).{0,24}(?:JSON|Markdown|字数|字以内|系统提示|提示词|"
            r"Chart facts|Internal fields|上下文|不得编造|仅使用)",
            line,
            flags=re.IGNORECASE,
        ):
            continue
        line = line.lstrip("#").strip() if line.startswith("#") else line
        if line.startswith(">"):
            line = line.lstrip(">").strip()
        line = line.replace("**", "").replace("__", "").replace("`", "")
        for marker in ("- ", "* ", "• "):
            if line.startswith(marker):
                line = line[len(marker) :].strip()
                break
        cleaned_lines.append(line)
    normalized = "\n".join(cleaned_lines).strip()
    while "\n\n\n" in normalized:
        normalized = normalized.replace("\n\n\n", "\n\n")
    return normalized + ("\n" if normalized else "")


def _ensure_progressive_followup(
    text: str,
    *,
    session: ChatSession,
    map_package,
    question: str,
    map_item_key: str | None,
) -> str:
    """Replace a repeated closing question after the user has already answered it."""
    matches = tuple(re.finditer(r"[^。！？?\n]{4,}[？?]", text.rstrip()))
    if not matches:
        return text
    final_match = matches[-1]
    if final_match.end() != len(text.rstrip()):
        return text
    previous_questions = {
        _normalize_question_for_comparison(match.group())
        for message in session.messages
        if message.role == "assistant"
        for match in re.finditer(r"[^。！？?\n]{4,}[？?]", message.content)
    }
    current_followup = _normalize_question_for_comparison(final_match.group())
    if not current_followup or current_followup not in previous_questions:
        return text
    replacement = _progressive_chat_followup(map_package, question, map_item_key)
    prefix = text.rstrip()[: final_match.start()].rstrip()
    return f"{prefix}\n\n{replacement}\n"


def _normalize_question_for_comparison(question: str) -> str:
    return re.sub(r"[\s，。！？?：、“”‘’（）()《》]", "", question)


def _progressive_chat_followup(map_package, question: str, map_item_key: str | None) -> str:
    map_type = getattr(map_package, "map_type", "")
    if any(keyword.casefold() in question.casefold() for keyword in ("In advance", "Cannot help it", "Offend", "Point out immediately", "Rush to speak", "In advance", "Cannot help it", "Offend", "Point out immediately", "Rush to speak")):
        return "The next time you want to point out a problem immediately, would you be willing to first confirm whether the other person is inviting your judgment, then observe how the effect of your expression differs?"
    if map_type == "channels":
        return "Which concrete recent situation is best suited to a comparison experiment in which you first confirm the person and timing, then use this ability?"
    if map_type == "talent":
        return "If you chose just one real case to verify this talent, which would you choose? Who needed you at the time, and what specifically did you change?"
    if map_type == "relationship":
        return "In your most recent relationship struggle, did you first override your own decision-making rhythm, your boundary of expression, or a refusal that had already appeared in your body?"
    if map_type == "wealth":
        return "Looking at your most recent income, would you most like to verify the expression of value, pricing boundaries, or excessive commitment first?"
    if map_type == "mission":
        return "Looking back over the past year, which thing simultaneously strengthened your abilities, made your body more vital, and genuinely affected others?"
    if map_type == "body":
        return "The last time your body became noticeably tense or heavy, whose decisions or pressure were you taking on at the time?"
    if map_item_key:
        return "If we continue to examine a real situation that just occurred, would you most like to verify the person involved, the timing, or the way you acted?"
    return "Among the information you have added this turn, which concrete situation is most worth examining further?"


def _append_optional_markdown_list(lines: list[str], title: str, items) -> None:
    if not items:
        return
    lines.append(title)
    for item in items:
        lines.append(f"- {item}")
    lines.append("")


def _ordered_map_items(map_package, map_item_key: str | None):
    items = [item for section in map_package.sections for item in section.items]
    if not map_item_key:
        return items
    selected = [item for item in items if item.key == map_item_key]
    rest = [item for item in items if item.key != map_item_key]
    return selected + rest


def _build_visual_prompt(saved_chart: SavedChart, user_prompt: str | None) -> str:
    chart = saved_chart.chart
    summary = _display_summary(chart)
    defined_centers = [
        normalize_center_title(CENTER_LABELS.get(center.code, center.label))
        for center in chart.centers
        if center.defined
    ]
    open_centers = [
        normalize_center_title(CENTER_LABELS.get(center.code, center.label))
        for center in chart.centers
        if not center.defined
    ]
    channels = [f"{channel.code} {display_channel_label(channel.code, channel.label)}" for channel in chart.channels[:8]]
    custom = user_prompt.strip() if user_prompt and user_prompt.strip() else "Bodily energy reading cover"
    return (
        "Generate a high-quality visual cover suitable for a Chinese Human Design reading product, with a mature, clean style, an Eastern paper-like texture, and warm earth tones."
        "Do not generate dense text, incorrect Human Design gate numbers, medical organs, or photographs of real people."
        "You may use abstract geometry, soft outlines of the nine energy centers, red and black energy lines, paper textures, and delicate light and shadow."
        f"Theme: {custom}。"
        f"Chart facts: Type  {summary['type']}, Strategy  {summary['strategy']}, Authority  {summary['authority']}，"
        f"Profile {summary['profile']}, Definition  {summary['definition']}。"
        f"Defined centers: {'、'.join(defined_centers) if defined_centers else 'None'}。"
        f"Open centers: {'、'.join(open_centers) if open_centers else 'None'}。"
        f"Main channels: {'、'.join(channels) if channels else 'None'}。"
        "Visual objective: this is not a formal chart but a report cover or energy visual; the formal BodyGraph will be rendered separately by the system template."
    )


def _compose_export_markdown(
    answer_markdown: str,
    body_energy: dict[str, Any] | None,
    deep_synthesis: dict[str, Any] | None = None,
) -> str:
    if not body_energy and not deep_synthesis:
        return answer_markdown
    lines = [answer_markdown.strip()]
    if deep_synthesis:
        lines.extend(("", "## In-depth talent reading supplement"))
        lines.append(str(deep_synthesis["thesis"]))
        lines.append("")
        lines.append(f"Structural formula: {deep_synthesis['structure_formula']}")
        lines.append("")
        lines.append("### Non-generalization check")
        for item in deep_synthesis["non_genericity_checks"]:
            lines.append(f"- {item}")
        lines.append("")
        lines.append("### 30-day experiment")
        for item in deep_synthesis["suggested_experiments"]:
            lines.append(f"- {item}")
    if body_energy:
        lines.extend(("", "## Bodily resources and energy management supplement"))
        lines.append(str(body_energy["summary"]))
        lines.append("")
        lines.append("### Nine centers")
        for item in body_energy["center_notes"]:
            lines.append(
                f"- {item['label']}（{item['state_label']}）：{item['body_resource']} "
                f"Pattern of depletion: {item['consumption_pattern']} Practice: {item['practice']}"
            )
        lines.append("")
        lines.append("### Energy management")
        for item in body_energy["energy_management"]:
            lines.append(f"- {item}")
    return "\n".join(lines).strip() + "\n"


def _display_summary(chart) -> dict[str, str]:
    return {
        "type": display_type(chart.summary.type.code, chart.summary.type.label),
        "strategy": display_strategy(chart.summary.strategy.code, chart.summary.strategy.label),
        "authority": display_authority(chart.summary.authority.code, chart.summary.authority.label),
        "authority_professional": display_authority_professional(
            chart.summary.authority.code,
            chart.summary.authority.label,
        ),
        "profile": display_profile(chart.summary.profile.code, chart.summary.profile.label),
        "definition": display_definition(chart.summary.definition.code, chart.summary.definition.label),
        "signature": display_signature(chart.summary.signature.code, chart.summary.signature.label),
        "not_self_theme": display_not_self(chart.summary.not_self_theme.code, chart.summary.not_self_theme.label),
        "incarnation_cross": display_incarnation_cross(chart.summary.incarnation_cross.code, chart.summary.incarnation_cross.label),
    }


def _chart_guidance(chart) -> dict[str, Any]:
    """Return compact, chart-grounded guidance used by the result page.

    This payload deliberately excludes the gate catalogue. Gate activations remain
    available in the chart for verification, while the reading UI focuses on the
    user's stable centers, open learning fields, channels, and combined talents.
    """
    body_profile = build_body_energy_profile(chart)
    talent_profile = build_deep_synthesis_profile(chart, focus="talent")
    talent_keys = {"deep-talent-axis", "deep-talent-modules"}
    return _public_payload({
        "center_notes": [note.to_dict() for note in body_profile.center_notes],
        "channel_notes": [note.to_dict() for note in body_profile.channel_notes],
        "talent_sections": [
            section.to_dict()
            for section in talent_profile.sections
            if section.key in talent_keys
        ],
    })


def _public_payload(value: Any) -> Any:
    """Remove host filesystem details while preserving useful source references."""
    if isinstance(value, dict):
        return {
            key: _public_source_path(item) if key == "path" and isinstance(item, str) else _public_payload(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [_public_payload(item) for item in value]
    if isinstance(value, tuple):
        return [_public_payload(item) for item in value]
    return value


def _public_source_path(path: str) -> str:
    normalized = path.replace("\\", "/")
    if re.match(r"^[a-z][a-z0-9+.-]*://", normalized, flags=re.IGNORECASE):
        return normalized
    for marker in ("references/", "docs/research/"):
        marker_index = normalized.find(marker)
        if marker_index >= 0:
            return normalized[marker_index:]
    if normalized.startswith("/") or re.match(r"^[A-Za-z]:/", normalized):
        return normalized.rsplit("/", 1)[-1]
    return normalized


def _split_paragraphs(text: str, *, max_chars: int = 118) -> list[str]:
    """Split long Chinese prose into readable paragraphs (PRD: no more than 120 characters per paragraph)."""
    cleaned = (text or "").strip()
    if not cleaned:
        return []
    sentences = re.findall(r"[^。！？；.!?;\n]*[。！？；.!?;\n]|[^。！？；.!?;\n]+", cleaned)
    paragraphs: list[str] = []
    buffer = ""

    def flush() -> None:
        nonlocal buffer
        if buffer:
            paragraphs.append(buffer)
            buffer = ""

    for raw in sentences:
        sentence = raw.strip()
        if not sentence:
            continue
        # A single over-long sentence is hard-wrapped so no paragraph breaks the budget.
        if len(sentence) > max_chars:
            flush()
            import textwrap
            paragraphs.extend(textwrap.wrap(sentence, width=max_chars, break_long_words=False, break_on_hyphens=False))
            continue
        if buffer and len(buffer) + len(sentence) > max_chars:
            flush()
        buffer = f"{buffer} {sentence}" if buffer else sentence
    flush()
    return paragraphs


def _build_reading_book(saved_chart: SavedChart) -> dict[str, Any]:
    """Structured, responsive-HTML-ready reading book.

    Reuses the local grounded reading engine so the text stays tied to chart facts,
    and ships separately from the BodyGraph SVG so it can be read comfortably.
    """
    reading = generate_reading(saved_chart.chart)
    sections: list[dict[str, Any]] = [
        {
            "title": "Quick overview",
            "summary": reading.headline,
            "paragraphs": [],
            "highlights": list(reading.quick_facts),
        }
    ]
    for section in reading.sections:
        sections.append(
            {
                "title": section.title,
                "summary": (_split_paragraphs(section.summary)[:1] or [""])[0],
                "paragraphs": _split_paragraphs(section.summary),
                "highlights": [],
            }
        )
    if reading.suggested_questions:
        sections.append(
            {
                "title": "You can continue asking questions",
                "summary": "Entering the conversation with these questions will be more useful than reading everything in one sitting.",
                "paragraphs": [],
                "highlights": list(reading.suggested_questions),
            }
        )
    return {
        "chart_id": saved_chart.chart_id,
        "title": f"{saved_chart.user_name or 'My Human Design'} · Human Design reading book",
        "sections": sections,
        "layout": {
            "format": "responsive_html",
            "min_font_size": 15,
            "line_height": 1.65,
            "max_content_width": 760,
        },
    }


app = create_app()
