"""Native Decision Cabinet workflows with Qwen confined to language generation."""
from __future__ import annotations

from pathlib import Path
import sys

from .integrations import SOURCES
from .model_gateway import models, openai_configured, query, ready
from .reading import decision_context

CABINET_ROOT = SOURCES / "decision-cabinet"
if str(CABINET_ROOT) not in sys.path:
    sys.path.insert(0,str(CABINET_ROOT))

from cabinet.advisors import get_advisors
from cabinet.council import deliberate, draft_decision_from_council
from cabinet.decision_map import build_decision_map
from cabinet.providers import ProviderAnswer
from cabinet.schema import FactSheet
from cabinet.store import CabinetStore


class QwenLanguageProvider:
    name="resonance-qwen"
    @property
    def configured(self): return ready("ideas") or openai_configured()
    @property
    def model(self):
        return models.active_model("ideas")["repo"] if ready("ideas") else "explicit-openai-compatible"
    def complete(self,messages,*,temperature=None,max_tokens=2000,stream_handler=None):
        system="\n\n".join(m["content"] for m in messages if m["role"]=="system")
        user="\n\n".join(m["content"] for m in messages if m["role"]!="system")
        content=query(task="ideas",system_message=system,user_message=user,model=self.model,temperature=temperature or 0.2,max_tokens=max_tokens)
        if stream_handler: stream_handler(content)
        return ProviderAnswer(content=content,provider=self.name,model=self.model)


class DecisionService:
    def __init__(self,resonance_store):
        self.resonance_store=resonance_store
        self.store=CabinetStore(str(Path(resonance_store.path).with_suffix(".cabinet.db")))

    def catalog(self):
        return {"advisors":[a.public_dict() for a in get_advisors(None)],"provider_configured":QwenLanguageProvider().configured,
                "engine":"native Decision Cabinet council + decision map","decisions":[d.to_dict() for d in self.store.list_decisions()]}

    def deliberate(self,resident_id:str,question:str,background:str,advisor_ids:list[str]|None=None):
        self.resonance_store.get_resident(resident_id)
        selected=tuple(advisor_ids or ("analyst","munger","jung"))
        provider=QwenLanguageProvider()
        memory=self.store.get_org_memory()
        recent=self.store.recent_decisions()
        # The native fallback remains visibly labeled by the upstream engine when no model is ready.
        session=deliberate(provider,question,org_memory=memory,recent_decisions=recent,advisor_ids=selected,
                           background=background,parallelism=1)
        grounding=background
        decision_map=build_decision_map(provider,question,grounding)
        self.store.save_council_session(session)
        draft=draft_decision_from_council(session)
        from dataclasses import replace
        draft=replace(draft,options_considered=tuple(o.name for o in decision_map.options),decision_map=decision_map.to_dict())
        self.store.save_decision(draft)
        return {"session":session.to_dict(),"decision":draft.to_dict(),"decision_map":decision_map.to_dict(),
                "english_context":decision_context(question,decision_map),
                "resident_id":resident_id,"provider_configured":provider.configured,
                "notice":"Qwen generated language only; Decision Cabinet executed its native workflow." if provider.configured else "Native offline workflow executed; model-dependent speeches and synthesis are explicitly marked ungenerated."}

    def review(self,decision_id:str,outcome:str):
        return self.store.review_decision(decision_id,outcome).to_dict()
