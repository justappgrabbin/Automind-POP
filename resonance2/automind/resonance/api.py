"""FastAPI entry point for AutoMind + Resonance Network r1.6."""
from __future__ import annotations

from contextlib import asynccontextmanager
import os
from pathlib import Path
from typing import Literal
import re

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .chart import calculate_chart
from .cultivation import CultivationService
from .engine import generate, generate_from_idea, live_model_configured
from .local_models import models
from .model_gateway import provider
from .integrations import calculate_bazi, compare_bazi_signatures, bazi_followup, bazi_report_check, cabinet_context, retrieve_verified_evidence, sage_context, sage_catalog
from .human_design import bodygraph, relationship, structure, transit
from .human_design_llm import (
    calculation_boundary,
    consult as native_consult,
    english_report as native_english_report,
    native_structure,
    native_relationship,
    native_timing,
    native_uncertainty,
    native_workspace,
)
from .jyotish import calculate_jyotish
from .knowledge import KnowledgeService
from .decision_bridge import DecisionService
from .reading import english_reading, structured_reading
from .source_access import access
from .store import Store
from .stellar_lab import StellarLabService

ROOT = Path(__file__).resolve().parents[2]
SOURCE_COMMIT = "1a1ba234ee2bd1e831c6757cd2ec01c2e4ccf52e"
store = Store(os.environ.get("RESONANCE_DB", "/tmp/automind-resonance.db"))
cultivation = CultivationService(store)
knowledge = KnowledgeService(store)
decisions = DecisionService(store)
stellar = StellarLabService()

MYLIFE_GUIDES = {
    "career_style": "Career reflection: clarify the work conditions, contribution, boundaries, and next experiment you want.",
    "investment_style": "Investment reflection: record principles, risk limits, time horizons, and reasons to pause; this is not financial advice.",
    "life_compass": "Life compass: connect values, direction, relationships, work, and present choices without turning them into rigid rules.",
    "life_os": "Life operating system: an optional six-area reflection covering body, crisis, time, relationships, decisions, and identity.",
    "love_style": "Love and attachment reflection: name needs, boundaries, communication preferences, and repair practices in your own words.",
    "philosophy": "Philosophy: articulate what matters, why it matters, and how your choices can express it.",
    "relationship_protocol": "Relationship protocol: define communication, consent, expectations, repair, and escalation boundaries collaboratively.",
    "roadmap": "Roadmap: translate a long-term direction into stages, review dates, resources, and reversible next actions.",
    "saju": "Original Saju reference material preserved for source completeness; it is not the active Jyotish or resident-profile engine.",
    "self_profile": "Self-profile: describe your current state, aspirations, challenges, skills, support needs, and availability.",
    "side_project_strategy": "Side-project strategy: define purpose, scope, time budget, milestones, collaborators, and a sustainable next step.",
    "zodiac": "Original zodiac reference material preserved for source completeness; it is not used as a deterministic behavioral assessment.",
}
NON_ENGLISH = re.compile(r"[\u3400-\u9fff\u3040-\u30ff\uac00-\ud7af]")


def active_source_text(text: str) -> str:
    """Keep non-English originals in their snapshot, not in the active English UI."""
    return "" if NON_ENGLISH.search(text) else text


COACH_GUIDES = {
    "career": "English context: use this workflow to clarify career direction, evidence, options, and a resident-chosen experiment. It does not assign a career or rank the resident.",
    "crisis": "English context: use this workflow to slow down, identify immediate needs and support, and choose a safe next step. It is not emergency or clinical care.",
    "spiritual": "English context: use this workflow for reflection, meaning, practice, and integration without imposing beliefs or treating experiences as diagnoses.",
    "startup": "English context: use this workflow to examine the problem, customer evidence, constraints, reversible tests, and the next decision. It does not guarantee an outcome.",
}


@asynccontextmanager
async def lifespan(_: FastAPI):
    models.download_active_on_startup()
    cultivation.start()
    yield
    cultivation.stop()


app = FastAPI(title="AutoMind Resonance Network", version="1.6", lifespan=lifespan)


class ResidentInput(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    birth_date: str
    birth_time: str
    place: str = Field(min_length=2, max_length=200)
    bazi_gender: str = "unspecified"
    bazi_sect: int = Field(default=2, ge=1, le=2)


class IdeaInput(BaseModel):
    resident_id: str
    text: str = Field(min_length=3, max_length=12000)


class SessionInput(BaseModel):
    resident_id: str
    experience_id: str


class EventInput(BaseModel):
    sequence: int = Field(ge=0)
    event_type: str = Field(min_length=1, max_length=100)
    payload: dict
    client_time: str | None = None


class SearchInput(BaseModel):
    resident_id: str
    idea: str = Field(min_length=3, max_length=12000)
    steps: int = Field(default=3, ge=1, le=8)


class ModelInput(BaseModel):
    id: str
    install: bool = False
    uninstall: bool = False
    on: bool | None = None


class SourcePermissionInput(BaseModel):
    external_allowed: bool


class BaziInput(BaseModel):
    gender: str
    sect: int = Field(default=2, ge=1, le=2)


class BaziComparisonInput(BaseModel):
    other_resident_id: str = Field(min_length=1, max_length=128)
    first: BaziInput
    second: BaziInput


class BaziFollowupInput(BaziInput):
    gender: Literal["male", "female"]
    year: int = Field(ge=1900, le=2150)
    focus: Literal["overview", "career", "intimacy", "wealth", "health", "timing", "blockage", "spiritual"] = "overview"


class BaziReportInput(BaziInput):
    report: str = Field(min_length=1, max_length=20000)
    previous: str = Field(default="", max_length=20000)


class CultivationInput(BaseModel):
    enabled: bool = False
    initial_layer: int = Field(default=2, ge=1, le=6)
    north_star: str = Field(default="", max_length=1000)
    quarter_goal: str = Field(default="", max_length=1000)
    current_pattern: str = Field(default="", max_length=2000)
    risk_signal: str = Field(default="", max_length=1000)
    sounding_board: str = Field(default="", max_length=200)


class DailyLogInput(BaseModel):
    log_date: str
    resonance_score: int = Field(ge=0, le=4)
    mood_score: int = Field(ge=0, le=4)
    note: str = Field(default="", max_length=5000)
    selected_tags: list[str] = Field(default_factory=list, max_length=15)


class PodInput(BaseModel):
    resident_id: str
    name: str = Field(min_length=1, max_length=120)
    description: str = Field(min_length=1, max_length=2000)
    resonance_theme: str = Field(min_length=1, max_length=200)
    guidance: str = Field(default="", max_length=2000)


class PodMemberInput(BaseModel):
    resident_id: str


class PodMessageInput(BaseModel):
    resident_id: str
    message: str = Field(min_length=1, max_length=4000)


class RelationshipInput(BaseModel):
    other_resident_id: str


class TransitInput(BaseModel):
    local_datetime: str | None = None


class ProfileInput(BaseModel):
    values: dict = Field(default_factory=dict)


class EndeavorInput(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    domain: str = Field(default="project", max_length=80)
    status: str = Field(default="exploring", max_length=40)
    purpose: str = Field(default="", max_length=4000)
    next_action: str = Field(default="", max_length=2000)
    milestone: str = Field(default="", max_length=2000)
    collaborators: str = Field(default="", max_length=2000)
    review_date: str = Field(default="", max_length=30)


class EndeavorUpdate(BaseModel):
    status: str | None = None
    purpose: str | None = None
    next_action: str | None = None
    milestone: str | None = None
    collaborators: str | None = None
    review_date: str | None = None


class KnowledgeTextInput(BaseModel):
    resident_id: str
    title: str = Field(min_length=1, max_length=300)
    text: str = Field(min_length=1, max_length=2000000)


class KnowledgeSearchInput(BaseModel):
    query: str = Field(min_length=1, max_length=1000)


class DeliberationInput(BaseModel):
    resident_id: str
    question: str = Field(min_length=3, max_length=4000)
    background: str = Field(default="", max_length=16000)
    advisor_ids: list[str] = Field(default_factory=list, max_length=16)


class DecisionReviewInput(BaseModel):
    outcome: str = Field(min_length=1, max_length=8000)


class CoachInput(BaseModel):
    resident_id: str
    skill: str
    answers: dict = Field(default_factory=dict)


class ReadingInput(BaseModel):
    focus: str


class SettingsInput(BaseModel):
    assessment_enabled: bool
    assessment_time: str
    assessment_app_id: str = Field(min_length=1, max_length=100)


class ExtensionInput(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    kind: str = Field(default="app", max_length=30)
    description: str = Field(default="", max_length=2000)
    launch_url: str = Field(default="", max_length=2000)
    assessment_prompt: str = Field(default="", max_length=2000)


class ExtensionToggleInput(BaseModel):
    enabled: bool


class AssessmentDueInput(BaseModel):
    local_date: str
    local_time: str


class AssessmentInput(BaseModel):
    extension_id: str = Field(min_length=1, max_length=100)
    scheduled_date: str
    response: str = Field(min_length=1, max_length=8000)


class NativeReportInput(BaseModel):
    map_type: str = "overview"
    depth: str = "deep"


class ConsultationInput(BaseModel):
    question: str = Field(min_length=3, max_length=4000)
    focus: str = "overview"
    history: list[dict[str, str]] = Field(default_factory=list, max_length=12)


class UncertaintyInput(BaseModel):
    minutes_before: int = Field(default=30, ge=0, le=720)
    minutes_after: int = Field(default=30, ge=0, le=720)
    interval_minutes: int = Field(default=30, ge=5, le=120)


class StellarExperimentInput(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    question: str = Field(default="", max_length=8000)
    hypothesis: str = Field(default="", max_length=8000)
    program: str = Field(default="Stellar Proximology", max_length=200)


class StellarObservationInput(BaseModel):
    resident_id: str
    observation: str = Field(min_length=1, max_length=12000)


class StellarFindingInput(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    summary: str = Field(min_length=1, max_length=12000)
    evidence_state: str
    experiment_id: int | None = None
    reviewed_public: bool = False


def public_prediction(prediction: dict) -> dict:
    """Do not reveal an unobserved prediction before independent responses."""
    if prediction.get("outcome"):
        return prediction
    sealed = dict(prediction)
    sealed["statement"] = "Prediction sealed until this session is complete."
    sealed["target_option"] = None
    sealed["expected_value"] = None
    sealed["prediction_disclosure"] = "sealed"
    return sealed


def public_cultivation_state(state: dict) -> dict:
    """Apply the same disclosure boundary to every cultivation response."""
    if state.get("current_prediction"):
        state["current_prediction"] = public_prediction(state["current_prediction"])
    return state


def call(action):
    try:
        return action()
    except KeyError as error:
        raise HTTPException(404, str(error)) from error
    except PermissionError as error:
        raise HTTPException(403, str(error)) from error
    except (ValueError, RuntimeError) as error:
        raise HTTPException(400, str(error)) from error


@app.get("/api/status")
def status():
    return {
        "product": "AutoMind Resonance Network", "version": "r1.6",
        "upstream": "https://github.com/zjunlp/AutoMind.git", "source_commit": SOURCE_COMMIT,
        "automind_model_configured": live_model_configured("ideas"),
        "ideas_model_ready": live_model_configured("ideas"), "coder_model_ready": live_model_configured("coder"),
        "ideas_provider": provider("ideas"), "coder_provider": provider("coder"),
        "original_mle_path": "preserved", "residents": len(store.list_residents()),
        "human_design_llm": "0.7.1@0d4590683b81542aedc15e4e7738f75ccbd3cbee",
        "model_auto_download": os.environ.get("RESONANCE_MODEL_AUTO_DOWNLOAD", "1") == "1",
    }


@app.get("/api/models")
def model_status():
    return {"models": models.status(), "root": str(models.root)}


@app.post("/api/models")
def configure_model(input: ModelInput):
    def action():
        if input.uninstall:
            models.uninstall(input.id)
        elif input.install:
            models.ensure(input.id)
        if input.on is not None:
            models.switch(input.id, input.on)
        return {"models": models.status()}
    return call(action)


@app.post("/api/models/{model_id}/exercise")
def exercise_model(model_id: str):
    return call(lambda: models.exercise(model_id))


@app.get("/api/development-resources")
def development_resources():
    from .development_resources import inventory
    return inventory()


@app.get("/api/assistance/{resident_id}")
def assistance(resident_id: str):
    from .assistance import AssistanceService
    return call(lambda: AssistanceService(store).build(resident_id))


@app.get("/api/sources")
def sources():
    return {"sources": access.catalog(), "external_default": "deny"}


@app.get("/api/sources/{source_id}/terms")
def source_terms(source_id: str):
    return call(lambda: access.terms(source_id))


@app.post("/api/sources/{source_id}/permission")
def source_permission(source_id: str, input: SourcePermissionInput):
    return call(lambda: access.set_permission(source_id, input.external_allowed))


@app.post("/api/sources/{source_id}/refresh")
def refresh_source(source_id: str):
    return call(lambda: access.refresh(source_id))


@app.post("/api/residents", status_code=201)
def create_resident(input: ResidentInput):
    def action():
        chart = calculate_chart(input.birth_date, input.birth_time, input.place)
        if input.bazi_gender != "unspecified":
            chart["bazi"] = calculate_bazi(input.birth_date, input.birth_time, input.bazi_gender, input.bazi_sect)
        resident = store.create_resident(input.name, input.birth_date, input.birth_time, input.place, chart)
        generated, notice = generate(resident, "", automatic=True)
        designs = [store.add_design(resident["id"], None, design) for design in generated]
        return {"resident": resident, "initial_designs": [{**item, "prediction": public_prediction(item["prediction"])} for item in designs],
                "research_generation": {"created": len(designs), "local_model_ready": models.ready("ideas"),
                    "active_model": models.active_model("ideas"), "download": models.job("ideas"),
                    "condition": notice}}
    return call(action)


@app.get("/api/residents")
def residents():
    return {"residents": store.list_residents()}


@app.post("/api/residents/{resident_id}/bazi")
def resident_bazi(resident_id: str, input: BaziInput):
    def action():
        resident = store.get_resident(resident_id)
        return calculate_bazi(resident["birth_date"], resident["birth_time"], input.gender, input.sect)
    return call(action)


@app.post("/api/residents/{resident_id}/bazi/compare")
def compare_resident_bazi(resident_id: str, input: BaziComparisonInput):
    def action():
        if resident_id == input.other_resident_id:
            raise ValueError("Choose two different residents.")
        a = store.get_resident(resident_id)
        b = store.get_resident(input.other_resident_id)
        first = calculate_bazi(a["birth_date"], a["birth_time"], input.first.gender, input.first.sect)
        second = calculate_bazi(b["birth_date"], b["birth_time"], input.second.gender, input.second.sect)
        return {"differences": compare_bazi_signatures(first["signature"], second["signature"]),
                "engine": first["engine"], "scope": "local structural comparison"}
    return call(action)


@app.post("/api/residents/{resident_id}/bazi/followup")
def resident_bazi_followup(resident_id: str, input: BaziFollowupInput):
    def action():
        resident = store.get_resident(resident_id)
        return bazi_followup(resident["birth_date"], resident["birth_time"],
                             input.gender, input.sect, input.year, input.focus)
    return call(action)


@app.post("/api/residents/{resident_id}/bazi/report-check")
def resident_bazi_report(resident_id: str, input: BaziReportInput):
    def action():
        if not input.report.strip():
            raise ValueError("Enter a report draft before checking it.")
        resident = store.get_resident(resident_id)
        chart = calculate_bazi(resident["birth_date"], resident["birth_time"], input.gender, input.sect)
        return bazi_report_check(chart["signature"], input.report, input.previous)
    return call(action)


@app.get("/api/network")
def network():
    return store.network()


@app.get("/api/predictions")
def predictions(resident_id: str | None = None):
    return {"predictions": [public_prediction(item) for item in store.list_predictions(resident_id)]}


@app.post("/api/ideas", status_code=201)
def ideas(input: IdeaInput):
    def action():
        resident = store.get_resident(input.resident_id)
        evidence_result = retrieve_verified_evidence(store.list_ideas(input.resident_id), input.resident_id, input.text)
        source_context = {"evidence": evidence_result["evidence"], "evidence_verified": evidence_result["verified"],
                          "cabinet": cabinet_context(input.text), "sage": sage_context(input.text)}
        designs, engine = generate_from_idea(input.text, resident, source_context)
        idea = store.create_idea(input.resident_id, input.text, engine)
        saved = [store.add_design(input.resident_id, idea["id"], design) for design in designs]
        return {"idea": idea, "designs": [{**item, "prediction": public_prediction(item["prediction"])} for item in saved]}
    return call(action)


@app.get("/api/cultivation/{resident_id}")
def cultivation_state(resident_id: str):
    def action():
        return public_cultivation_state(cultivation.state(resident_id))
    return call(action)


@app.put("/api/cultivation/{resident_id}")
def save_cultivation(resident_id: str, input: CultivationInput):
    return call(lambda: public_cultivation_state(cultivation.save_profile(resident_id, input.model_dump())))


@app.post("/api/cultivation/{resident_id}/cycle")
def cultivation_cycle(resident_id: str):
    return call(lambda: public_cultivation_state(cultivation.run_cycle(resident_id, "manual-review")))


@app.get("/api/logs/{resident_id}")
def daily_logs(resident_id: str):
    return call(lambda: {
        "logs": store.list_daily_logs(resident_id),
        "source": "resonance-network-knowledge",
        "tags": ["clarity", "friction", "creativity", "connection", "renewal", "transformation", "balance", "insight", "flow", "resistance", "breakthrough", "harmony", "challenge", "growth", "peace"],
    })


@app.put("/api/logs/{resident_id}")
def save_daily_log(resident_id: str, input: DailyLogInput):
    def action():
        log = store.save_daily_log(resident_id, input.model_dump())
        cultivation.run_cycle(resident_id, "daily-check-in")
        return {"log": log, "logs": store.list_daily_logs(resident_id)}
    return call(action)


@app.get("/api/pods")
def pods():
    return {"pods": store.list_pods(), "source": "resonance-network-knowledge", "storage": "local SQLite; no external app service called"}


@app.post("/api/pods", status_code=201)
def create_pod(input: PodInput):
    value = input.model_dump()
    resident_id = value.pop("resident_id")
    return call(lambda: store.create_pod(resident_id, value))


@app.post("/api/pods/{pod_id}/members")
def join_pod(pod_id: str, input: PodMemberInput):
    return call(lambda: store.join_pod(pod_id, input.resident_id))


@app.get("/api/pods/{pod_id}/messages")
def pod_messages(pod_id: str):
    return call(lambda: {"messages": store.list_pod_messages(pod_id)})


@app.post("/api/pods/{pod_id}/messages", status_code=201)
def create_pod_message(pod_id: str, input: PodMessageInput):
    return call(lambda: store.create_pod_message(pod_id, input.resident_id, input.message))


@app.get("/api/human-design/{resident_id}")
def human_design_chart(resident_id: str):
    def action():
        chart = store.get_resident(resident_id)["chart"]
        return {
            "structure": native_structure(chart),
            "stellar_structure": structure(chart),
            "bodygraph": bodygraph(chart),
            "chart": chart,
            "english_context": structured_reading(chart, "human-design"),
            "calculation_boundary": calculation_boundary(),
            "native": native_workspace(chart),
        }
    return call(action)


@app.post("/api/human-design/{resident_id}/relationship")
def human_design_relationship(resident_id: str, input: RelationshipInput):
    def action():
        left = store.get_resident(resident_id); right = store.get_resident(input.other_resident_id)
        result = relationship(left["chart"], right["chart"])
        result.update({"left_resident": {"id": left["id"], "name": left["name"]}, "right_resident": {"id": right["id"], "name": right["name"]},
                       "native": native_relationship(left["chart"], right["chart"], left["name"], right["name"])})
        return result
    return call(action)


@app.post("/api/human-design/{resident_id}/transit")
def human_design_transit(resident_id: str, input: TransitInput):
    def action():
        chart = store.get_resident(resident_id)["chart"]
        return {**transit(chart, input.local_datetime), "native": native_timing(chart, input.local_datetime)}
    return call(action)


@app.post("/api/human-design/{resident_id}/native-report")
def human_design_native_report(resident_id: str, input: NativeReportInput):
    return call(lambda: native_english_report(store.get_resident(resident_id)["chart"], input.map_type, input.depth))


@app.post("/api/human-design/{resident_id}/uncertainty")
def human_design_uncertainty(resident_id: str, input: UncertaintyInput):
    return call(lambda: native_uncertainty(store.get_resident(resident_id)["chart"], input.minutes_before, input.minutes_after, input.interval_minutes))


@app.post("/api/human-design/{resident_id}/consult")
def human_design_consult(resident_id: str, input: ConsultationInput):
    def action():
        if not models.ready("ideas"):
            return {
                "status": "local-model-unavailable",
                "provider": "local-qwen",
                "message": (
                    "Human Design consultation needs the enabled local Qwen ideas checkpoint. "
                    "Download or enable it in Models; no DeepSeek, hosted inference, or scripted "
                    "consultation answer was used. No consultation record was saved."
                ),
                "record": None,
            }
        chart = store.get_resident(resident_id)["chart"]
        result = native_consult(chart, input.question, input.focus, input.history, models)
        record = store.create_hd_consultation(resident_id, input.question, result)
        return {**result, "record": record}
    return call(action)


@app.get("/api/human-design/{resident_id}/consultations")
def human_design_consultations(resident_id: str):
    return call(lambda: {"consultations": store.list_hd_consultations(resident_id)})


@app.get("/api/jyotish/{resident_id}")
def jyotish_chart(resident_id: str):
    def action():
        chart = store.get_resident(resident_id)["chart"]
        return {**calculate_jyotish(chart), "english_context": structured_reading(chart, "jyotish")}
    return call(action)


@app.post("/api/readings/{resident_id}")
def resident_reading(resident_id: str, input: ReadingInput):
    return call(lambda: english_reading(store.get_resident(resident_id)["chart"], input.focus))


@app.get("/api/mylife/templates")
def mylife_templates():
    root = ROOT / "sources" / "mylife-vault" / "templates"
    templates = []
    for path in sorted(root.glob("*.md")):
        original = path.read_text(encoding="utf-8")
        templates.append({
            "name": path.stem,
            "text": active_source_text(original),
            "english_guide": MYLIFE_GUIDES.get(path.stem, "Optional source resource; use only the parts that serve your own direction."),
            "original_source_preserved": True,
            "original_source_in_english": not bool(NON_ENGLISH.search(original)),
            "reader_boundary": "Active English usage adaptation, not a literal translation of the pristine source.",
        })
    return {"templates": templates,
            "usage": "Every template has an active English reader. Non-English originals remain unchanged under sources/ and are not inserted into the active UI; none governs the ecosystem."}


@app.get("/api/mylife/{resident_id}")
def mylife_state(resident_id: str):
    return call(lambda: {"profile": store.personal_profile(resident_id), "endeavors": store.list_endeavors(resident_id)})


@app.put("/api/mylife/{resident_id}")
def save_mylife(resident_id: str, input: ProfileInput):
    allowed = {"current_state", "challenge", "dream", "skills", "needs", "availability", "philosophy", "identity", "strengths", "career", "work_preferences", "burnout", "relationships", "love_style", "investment_principles", "risk_rules", "quarter_goals", "roadmap", "life_baseline"}
    values = {key: input.values.get(key, "") for key in allowed if key in input.values}
    return call(lambda: store.save_personal_profile(resident_id, values))


@app.post("/api/mylife/{resident_id}/endeavors", status_code=201)
def create_endeavor(resident_id: str, input: EndeavorInput):
    return call(lambda: store.create_endeavor(resident_id, input.model_dump()))


@app.patch("/api/endeavors/{endeavor_id}")
def update_endeavor(endeavor_id: str, input: EndeavorUpdate):
    return call(lambda: store.update_endeavor(endeavor_id, {key: value for key, value in input.model_dump().items() if value is not None}))


@app.get("/api/knowledge/{resident_id}")
def knowledge_documents(resident_id: str):
    return call(lambda: {"documents": store.list_knowledge_documents(resident_id)})


@app.post("/api/knowledge/text", status_code=201)
def ingest_knowledge_text(input: KnowledgeTextInput):
    return call(lambda: knowledge.ingest(input.resident_id, input.title + ".md", input.text.encode("utf-8"), input.title))


@app.post("/api/knowledge/upload", status_code=201)
async def ingest_knowledge_file(request: Request):
    resident_id = request.query_params.get("resident_id", "")
    filename = request.query_params.get("filename", "document.txt")
    title = request.query_params.get("title") or None
    content = await request.body()
    if len(content) > 10_000_000:
        raise HTTPException(413, "Upload exceeds the 10 MB local ingestion limit")
    return call(lambda: knowledge.ingest(resident_id, filename, content, title))


@app.post("/api/knowledge/{resident_id}/search")
def search_knowledge(resident_id: str, input: KnowledgeSearchInput):
    return call(lambda: knowledge.search(resident_id, input.query))


@app.get("/api/decisions")
def decision_catalog():
    return call(decisions.catalog)


@app.post("/api/decisions/deliberate", status_code=201)
def deliberate_decision(input: DeliberationInput):
    return call(lambda: decisions.deliberate(input.resident_id, input.question, input.background, input.advisor_ids or None))


@app.post("/api/decisions/{decision_id}/review")
def review_decision(decision_id: str, input: DecisionReviewInput):
    return call(lambda: decisions.review(decision_id, input.outcome))


@app.get("/api/coach")
def coach_catalog():
    workflows = []
    for workflow in sage_catalog():
        original = workflow["text"]
        workflows.append({
            **workflow,
            "text": active_source_text(original),
            "english_guide": COACH_GUIDES.get(workflow["skill"], "Optional specialized workflow; follow only what serves your context."),
            "original_source_preserved": True,
            "original_source_in_english": not bool(NON_ENGLISH.search(original)),
            "reader_boundary": "Active English context adaptation, not a literal translation of the pristine source.",
        })
    return {"workflows": workflows, "optional": True, "governing": False}


@app.get("/api/coach/{resident_id}/sessions")
def coach_sessions(resident_id: str):
    return call(lambda: {"sessions": store.list_coach_sessions(resident_id)})


@app.post("/api/coach/sessions", status_code=201)
def save_coach_session(input: CoachInput):
    if input.skill not in {item["skill"] for item in sage_catalog()}:
        raise HTTPException(400, "Unknown Sage Coach workflow")
    return call(lambda: store.save_coach_session(input.resident_id, input.skill, input.answers))


@app.post("/api/sessions", status_code=201)
def start_session(input: SessionInput):
    return call(lambda: store.start_session(input.experience_id, input.resident_id))


@app.post("/api/sessions/{session_id}/events", status_code=201)
def record_event(session_id: str, input: EventInput):
    return call(lambda: store.add_event(session_id, input.sequence, input.event_type, input.payload, input.client_time))


@app.post("/api/sessions/{session_id}/complete")
def complete_session(session_id: str):
    def action():
        outcome = store.complete_session(session_id)
        prediction = next(p for p in store.list_predictions() if p["id"] == outcome["prediction_id"])
        cultivation.review_outcome(prediction["resident_id"])
        return outcome
    return call(action)


@app.get("/api/settings/{resident_id}")
def resident_settings(resident_id: str):
    return call(lambda: store.settings(resident_id))


@app.put("/api/settings/{resident_id}")
def save_resident_settings(resident_id: str, input: SettingsInput):
    return call(lambda: store.save_settings(resident_id, input.model_dump()))


@app.get("/api/extensions/{resident_id}")
def list_extensions(resident_id: str):
    return call(lambda: {"extensions": store.list_extensions(resident_id)})


@app.post("/api/extensions/{resident_id}", status_code=201)
def create_extension(resident_id: str, input: ExtensionInput):
    return call(lambda: store.create_extension(resident_id, input.model_dump()))


@app.patch("/api/extensions/{resident_id}/{extension_id}")
def toggle_extension(resident_id: str, extension_id: str, input: ExtensionToggleInput):
    return call(lambda: store.set_extension_enabled(resident_id, extension_id, input.enabled))


@app.post("/api/assessments/{resident_id}/due")
def due_assessment(resident_id: str, input: AssessmentDueInput):
    return call(lambda: store.due_assessment(resident_id, input.local_date, input.local_time))


@app.get("/api/assessments/{resident_id}")
def list_assessments(resident_id: str):
    return call(lambda: {"assessments": store.list_assessments(resident_id)})


@app.post("/api/assessments/{resident_id}", status_code=201)
def record_assessment(resident_id: str, input: AssessmentInput):
    return call(lambda: store.record_assessment(resident_id, input.extension_id, input.scheduled_date, input.response))


@app.get("/api/stellar/status")
def stellar_status():
    return call(stellar.status)


@app.post("/api/stellar/experiments", status_code=201)
def create_stellar_experiment(input: StellarExperimentInput):
    return call(lambda: stellar.create_experiment(input.model_dump()))


@app.post("/api/stellar/experiments/{experiment_id}/observations", status_code=201)
def create_stellar_observation(experiment_id: int, input: StellarObservationInput):
    def action():
        store.get_resident(input.resident_id)
        return stellar.add_observation(experiment_id, input.observation, f"resident:{input.resident_id}")
    return call(action)


@app.post("/api/stellar/findings", status_code=201)
def create_stellar_finding(input: StellarFindingInput):
    return call(lambda: stellar.add_finding(input.model_dump()))


@app.post("/api/automind/search")
def automind_search(input: SearchInput):
    def action():
        from .search import ResonanceSearch
        resident = store.get_resident(input.resident_id)
        from .assistance import AssistanceService
        resident["mylife_assistance"] = AssistanceService(store).build(input.resident_id)
        # In the app, only the original deterministic generator may produce executable
        # branches. The upstream model-generated Python runner is retained as source,
        # not enabled by having a local checkpoint present.
        idea = store.create_idea(input.resident_id, input.idea, "automind-native-adaptive-search")
        search_root = Path(os.environ.get("RESONANCE_SEARCH_ROOT", str(ROOT / "data" / "searches")))
        search = ResonanceSearch(
            input.idea, resident, search_root / f"{input.resident_id[:8]}-{os.urandom(3).hex()}",
            model=None, native=True,
        )
        result = search.run(input.steps)
        result["provider"] = "AutoMind native deterministic computation"
        result["qwen_contribution"] = "none; native search executed without model weights"
        result["remote_inference"] = "none"
        artifact = result.pop("artifact", None)
        if artifact and (result.get("best_evaluation") or {}).get("valid"):
            address = resident["chart"]["personality"]["Sun"]["stellar_address"]
            basis = artifact["prediction"].setdefault("basis", {})
            basis.setdefault("source", "automind-native-adaptive-search")
            basis.setdefault("stellar_address", address)
            basis.setdefault("dimension", address["dimension"])
            basis.setdefault("scope", "one prerecorded session only; no general behavior claim")
            basis.setdefault("epistemic_status", "model-generated computational hypothesis; not an observation or empirical finding")
            basis.setdefault("idea", input.idea)
            saved = store.add_design(input.resident_id, idea["id"], artifact)
            result["prediction"] = public_prediction(saved["prediction"])
            result["experience"] = saved["experience"]
        else:
            result["prediction"] = None
            result["experience"] = None
        return result
    return call(action)


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(ROOT / "index.html")


app.mount("/src", StaticFiles(directory=ROOT / "src"), name="src")
app.mount("/assets", StaticFiles(directory=ROOT / "assets"), name="assets")
