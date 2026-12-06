"""SQLite persistence for the additive Resonance Network layer."""
from __future__ import annotations

import hashlib
import json
import sqlite3
import uuid
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def dumps(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def loads(value: str | None) -> Any:
    return json.loads(value) if value else None


class Store:
    def __init__(self, path: str | Path):
        self.path = str(path)
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def initialize(self) -> None:
        with self.connect() as db:
            db.executescript(
                """
                CREATE TABLE IF NOT EXISTS residents (
                    id TEXT PRIMARY KEY, name TEXT NOT NULL, birth_date TEXT NOT NULL,
                    birth_time TEXT NOT NULL, place TEXT NOT NULL, chart_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS ideas (
                    id TEXT PRIMARY KEY, resident_id TEXT NOT NULL REFERENCES residents(id),
                    raw_text TEXT NOT NULL, engine TEXT NOT NULL, created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS predictions (
                    id TEXT PRIMARY KEY, resident_id TEXT NOT NULL REFERENCES residents(id),
                    idea_id TEXT REFERENCES ideas(id), statement TEXT NOT NULL,
                    target_option TEXT NOT NULL, operator TEXT NOT NULL,
                    expected_value REAL NOT NULL, basis_json TEXT NOT NULL,
                    created_at TEXT NOT NULL, immutable_hash TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS experiences (
                    id TEXT PRIMARY KEY, prediction_id TEXT NOT NULL REFERENCES predictions(id),
                    title TEXT NOT NULL, kind TEXT NOT NULL, config_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS sessions (
                    id TEXT PRIMARY KEY, experience_id TEXT NOT NULL REFERENCES experiences(id),
                    resident_id TEXT NOT NULL REFERENCES residents(id),
                    started_at TEXT NOT NULL, completed_at TEXT
                );
                CREATE TABLE IF NOT EXISTS events (
                    id TEXT PRIMARY KEY, session_id TEXT NOT NULL REFERENCES sessions(id),
                    sequence INTEGER NOT NULL, event_type TEXT NOT NULL, payload_json TEXT NOT NULL,
                    client_time TEXT, recorded_at TEXT NOT NULL,
                    UNIQUE(session_id, sequence)
                );
                CREATE TABLE IF NOT EXISTS outcomes (
                    id TEXT PRIMARY KEY, prediction_id TEXT NOT NULL REFERENCES predictions(id),
                    session_id TEXT UNIQUE NOT NULL REFERENCES sessions(id),
                    observed_value REAL NOT NULL, status TEXT NOT NULL,
                    summary TEXT NOT NULL, created_at TEXT NOT NULL
                );
                CREATE TRIGGER IF NOT EXISTS predictions_are_immutable
                BEFORE UPDATE ON predictions BEGIN SELECT RAISE(ABORT, 'predictions are immutable'); END;
                CREATE TRIGGER IF NOT EXISTS predictions_cannot_be_deleted
                BEFORE DELETE ON predictions BEGIN SELECT RAISE(ABORT, 'predictions are immutable'); END;
                CREATE TABLE IF NOT EXISTS cultivation_profiles (
                    resident_id TEXT PRIMARY KEY REFERENCES residents(id),
                    enabled INTEGER NOT NULL DEFAULT 0,
                    initial_layer INTEGER NOT NULL DEFAULT 2,
                    north_star TEXT NOT NULL DEFAULT '',
                    quarter_goal TEXT NOT NULL DEFAULT '',
                    current_pattern TEXT NOT NULL DEFAULT '',
                    risk_signal TEXT NOT NULL DEFAULT '',
                    sounding_board TEXT NOT NULL DEFAULT '',
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS cultivation_cycles (
                    id TEXT PRIMARY KEY,
                    resident_id TEXT NOT NULL REFERENCES residents(id),
                    trigger_source TEXT NOT NULL,
                    status TEXT NOT NULL,
                    layer INTEGER,
                    dose INTEGER,
                    prediction_id TEXT REFERENCES predictions(id),
                    decision_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS daily_logs (
                    id TEXT PRIMARY KEY,
                    resident_id TEXT NOT NULL REFERENCES residents(id),
                    log_date TEXT NOT NULL,
                    resonance_score INTEGER NOT NULL,
                    mood_score INTEGER NOT NULL,
                    note TEXT NOT NULL DEFAULT '',
                    selected_tags_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    UNIQUE(resident_id, log_date)
                );
                CREATE TABLE IF NOT EXISTS pods (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    description TEXT NOT NULL,
                    resonance_theme TEXT NOT NULL,
                    guidance TEXT NOT NULL DEFAULT '',
                    status TEXT NOT NULL DEFAULT 'active',
                    created_by TEXT NOT NULL REFERENCES residents(id),
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS pod_members (
                    id TEXT PRIMARY KEY,
                    pod_id TEXT NOT NULL REFERENCES pods(id),
                    resident_id TEXT NOT NULL REFERENCES residents(id),
                    joined_at TEXT NOT NULL,
                    left_at TEXT,
                    UNIQUE(pod_id, resident_id)
                );
                CREATE TABLE IF NOT EXISTS pod_messages (
                    id TEXT PRIMARY KEY,
                    pod_id TEXT NOT NULL REFERENCES pods(id),
                    resident_id TEXT NOT NULL REFERENCES residents(id),
                    message TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS personal_profiles (
                    resident_id TEXT PRIMARY KEY REFERENCES residents(id),
                    payload_json TEXT NOT NULL, updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS endeavors (
                    id TEXT PRIMARY KEY, resident_id TEXT NOT NULL REFERENCES residents(id),
                    title TEXT NOT NULL, domain TEXT NOT NULL, status TEXT NOT NULL,
                    payload_json TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS knowledge_documents (
                    id TEXT PRIMARY KEY, resident_id TEXT NOT NULL REFERENCES residents(id),
                    title TEXT NOT NULL, source_name TEXT NOT NULL, media_type TEXT NOT NULL,
                    sha256 TEXT NOT NULL, text TEXT NOT NULL, extraction_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS knowledge_chunks (
                    id TEXT PRIMARY KEY, document_id TEXT NOT NULL REFERENCES knowledge_documents(id),
                    sequence INTEGER NOT NULL, text TEXT NOT NULL,
                    UNIQUE(document_id, sequence)
                );
                CREATE TABLE IF NOT EXISTS coach_sessions (
                    id TEXT PRIMARY KEY, resident_id TEXT NOT NULL REFERENCES residents(id),
                    skill TEXT NOT NULL, answers_json TEXT NOT NULL,
                    created_at TEXT NOT NULL, updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS resident_settings (
                    resident_id TEXT PRIMARY KEY REFERENCES residents(id),
                    assessment_enabled INTEGER NOT NULL DEFAULT 0,
                    assessment_time TEXT NOT NULL DEFAULT '18:00',
                    assessment_app_id TEXT NOT NULL DEFAULT 'stellar-lab',
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS resident_extensions (
                    id TEXT PRIMARY KEY, resident_id TEXT NOT NULL REFERENCES residents(id),
                    name TEXT NOT NULL, kind TEXT NOT NULL, description TEXT NOT NULL DEFAULT '',
                    launch_url TEXT NOT NULL DEFAULT '', assessment_prompt TEXT NOT NULL,
                    enabled INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS assessment_records (
                    id TEXT PRIMARY KEY, resident_id TEXT NOT NULL REFERENCES residents(id),
                    extension_id TEXT NOT NULL, scheduled_date TEXT NOT NULL,
                    response TEXT NOT NULL, created_at TEXT NOT NULL,
                    UNIQUE(resident_id, extension_id, scheduled_date)
                );
                CREATE TABLE IF NOT EXISTS hd_consultations (
                    id TEXT PRIMARY KEY, resident_id TEXT NOT NULL REFERENCES residents(id),
                    question TEXT NOT NULL, answer TEXT NOT NULL, focus TEXT NOT NULL,
                    provider TEXT NOT NULL, model TEXT NOT NULL,
                    native_product_version TEXT NOT NULL, created_at TEXT NOT NULL
                );
                """
            )

    def create_resident(self, name: str, birth_date: str, birth_time: str, place: str, chart: dict) -> dict:
        resident = {
            "id": uuid.uuid4().hex, "name": name.strip(), "birth_date": birth_date,
            "birth_time": birth_time, "place": place, "chart": chart, "created_at": now(),
        }
        with self.connect() as db:
            db.execute(
                "INSERT INTO residents VALUES (?,?,?,?,?,?,?)",
                (resident["id"], resident["name"], birth_date, birth_time, place, dumps(chart), resident["created_at"]),
            )
        return resident

    def _resident(self, row: sqlite3.Row) -> dict:
        result = dict(row)
        result["chart"] = loads(result.pop("chart_json"))
        return result

    def list_residents(self) -> list[dict]:
        with self.connect() as db:
            rows = db.execute("SELECT * FROM residents ORDER BY created_at").fetchall()
        return [self._resident(row) for row in rows]

    def get_resident(self, resident_id: str) -> dict:
        with self.connect() as db:
            row = db.execute("SELECT * FROM residents WHERE id=?", (resident_id,)).fetchone()
        if not row:
            raise KeyError("Resident not found")
        return self._resident(row)

    def create_idea(self, resident_id: str, text: str, engine: str) -> dict:
        idea = {"id": uuid.uuid4().hex, "resident_id": resident_id, "raw_text": text.strip(), "engine": engine, "created_at": now()}
        with self.connect() as db:
            db.execute("INSERT INTO ideas VALUES (?,?,?,?,?)", tuple(idea.values()))
        return idea

    def list_ideas(self, resident_id: str) -> list[dict]:
        with self.connect() as db:
            rows = db.execute("SELECT * FROM ideas WHERE resident_id=? ORDER BY created_at", (resident_id,)).fetchall()
        return [dict(row) for row in rows]

    def create_hd_consultation(self, resident_id: str, question: str, result: dict) -> dict:
        record = {
            "id": uuid.uuid4().hex, "resident_id": resident_id, "question": question.strip(),
            "answer": result["text"], "focus": result["native_focus"], "provider": result["provider"],
            "model": result["model"], "native_product_version": result["native_product_version"],
            "created_at": now(),
        }
        with self.connect() as db:
            db.execute("INSERT INTO hd_consultations VALUES (?,?,?,?,?,?,?,?,?)", tuple(record.values()))
        return record

    def list_hd_consultations(self, resident_id: str, limit: int = 20) -> list[dict]:
        self.get_resident(resident_id)
        with self.connect() as db:
            rows = db.execute(
                "SELECT * FROM hd_consultations WHERE resident_id=? ORDER BY created_at DESC LIMIT ?",
                (resident_id, limit),
            ).fetchall()
        return [dict(row) for row in rows]

    def create_prediction(self, resident_id: str, idea_id: str | None, specification: dict) -> dict:
        prediction = {
            "id": uuid.uuid4().hex, "resident_id": resident_id, "idea_id": idea_id,
            "statement": specification["statement"], "target_option": specification["target_option"],
            "operator": specification.get("operator", ">="),
            "expected_value": float(specification.get("expected_value", 0.5)),
            "basis": specification["basis"], "created_at": now(),
        }
        canonical = dumps({key: value for key, value in prediction.items() if key != "id"})
        prediction["immutable_hash"] = hashlib.sha256(canonical.encode()).hexdigest()
        with self.connect() as db:
            db.execute(
                "INSERT INTO predictions VALUES (?,?,?,?,?,?,?,?,?,?)",
                (prediction["id"], resident_id, idea_id, prediction["statement"], prediction["target_option"],
                 prediction["operator"], prediction["expected_value"], dumps(prediction["basis"]),
                 prediction["created_at"], prediction["immutable_hash"]),
            )
        return prediction

    def create_experience(self, prediction_id: str, specification: dict) -> dict:
        experience = {
            "id": uuid.uuid4().hex, "prediction_id": prediction_id,
            "title": specification["title"], "kind": specification.get("kind", "choice-field"),
            "config": specification["config"], "created_at": now(),
        }
        with self.connect() as db:
            db.execute(
                "INSERT INTO experiences VALUES (?,?,?,?,?,?)",
                (experience["id"], prediction_id, experience["title"], experience["kind"], dumps(experience["config"]), experience["created_at"]),
            )
        return experience

    def add_design(self, resident_id: str, idea_id: str | None, specification: dict) -> dict:
        prediction = self.create_prediction(resident_id, idea_id, specification["prediction"])
        experience = self.create_experience(prediction["id"], specification["experience"])
        return {"prediction": prediction, "experience": experience}

    def list_predictions(self, resident_id: str | None = None) -> list[dict]:
        query = """
            SELECT p.*, e.id AS experience_id, e.title, e.kind, e.config_json,
                   o.observed_value, o.status, o.summary
            FROM predictions p JOIN experiences e ON e.prediction_id=p.id
            LEFT JOIN outcomes o ON o.prediction_id=p.id
        """
        params: tuple = ()
        if resident_id:
            query += " WHERE p.resident_id=?"
            params = (resident_id,)
        query += " ORDER BY p.created_at DESC"
        with self.connect() as db:
            rows = db.execute(query, params).fetchall()
        results = []
        for row in rows:
            item = dict(row)
            item["basis"] = loads(item.pop("basis_json"))
            item["experience"] = {
                "id": item.pop("experience_id"), "title": item.pop("title"),
                "kind": item.pop("kind"), "config": loads(item.pop("config_json")),
            }
            item["outcome"] = None
            if item.get("observed_value") is not None:
                item["outcome"] = {"observed_value": item["observed_value"], "status": item["status"], "summary": item["summary"]}
            for key in ("observed_value", "status", "summary"):
                item.pop(key, None)
            results.append(item)
        return results

    def start_session(self, experience_id: str, resident_id: str) -> dict:
        session = {"id": uuid.uuid4().hex, "experience_id": experience_id, "resident_id": resident_id, "started_at": now()}
        with self.connect() as db:
            exists = db.execute(
                "SELECT 1 FROM experiences e JOIN predictions p ON p.id=e.prediction_id WHERE e.id=? AND p.resident_id=?",
                (experience_id, resident_id),
            ).fetchone()
            if not exists:
                raise KeyError("Experience does not belong to this resident")
            db.execute("INSERT INTO sessions(id,experience_id,resident_id,started_at) VALUES (?,?,?,?)", tuple(session.values()))
        return session

    def add_event(self, session_id: str, sequence: int, event_type: str, payload: dict, client_time: str | None) -> dict:
        event = {"id": uuid.uuid4().hex, "recorded_at": now()}
        with self.connect() as db:
            db.execute(
                "INSERT INTO events VALUES (?,?,?,?,?,?,?)",
                (event["id"], session_id, sequence, event_type, dumps(payload), client_time, event["recorded_at"]),
            )
        return event

    def complete_session(self, session_id: str) -> dict:
        with self.connect() as db:
            row = db.execute(
                """SELECT s.id, s.resident_id, p.id AS prediction_id, p.target_option,
                          p.operator, p.expected_value, e.config_json
                   FROM sessions s JOIN experiences e ON e.id=s.experience_id
                   JOIN predictions p ON p.id=e.prediction_id WHERE s.id=?""", (session_id,),
            ).fetchone()
            if not row:
                raise KeyError("Session not found")
            events = db.execute(
                "SELECT payload_json FROM events WHERE session_id=? AND event_type='choice' ORDER BY sequence", (session_id,),
            ).fetchall()
            config = loads(row["config_json"])
            expected_rounds = int(config.get("rounds", 5))
            choices = [loads(event[0]) for event in events]
            target_count = sum(choice.get("option") == row["target_option"] for choice in choices)
            observed = target_count / len(choices) if choices else 0.0
            enough = len(choices) >= expected_rounds
            comparisons = {">=": observed >= row["expected_value"], "<=": observed <= row["expected_value"], "==": observed == row["expected_value"]}
            status = comparisons.get(row["operator"], False) if enough else None
            status = "inconclusive" if status is None else ("supported" if status else "contradicted")
            summary = f"{target_count} of {len(choices)} choices matched {row['target_option']}; observed proportion {observed:.3f}."
            outcome = {"id": uuid.uuid4().hex, "prediction_id": row["prediction_id"], "session_id": session_id,
                       "observed_value": observed, "status": status, "summary": summary, "created_at": now()}
            db.execute("UPDATE sessions SET completed_at=? WHERE id=?", (outcome["created_at"], session_id))
            db.execute("INSERT INTO outcomes VALUES (?,?,?,?,?,?,?)", tuple(outcome.values()))
        return outcome

    def cultivation_profile(self, resident_id: str) -> dict | None:
        with self.connect() as db:
            row = db.execute("SELECT * FROM cultivation_profiles WHERE resident_id=?", (resident_id,)).fetchone()
        if not row:
            return None
        result = dict(row)
        result["enabled"] = bool(result["enabled"])
        return result

    def save_cultivation_profile(self, resident_id: str, profile: dict) -> dict:
        self.get_resident(resident_id)
        value = {
            "resident_id": resident_id,
            "enabled": int(bool(profile.get("enabled", False))),
            "initial_layer": max(1, min(6, int(profile.get("initial_layer", 2)))),
            "north_star": str(profile.get("north_star", "")).strip(),
            "quarter_goal": str(profile.get("quarter_goal", "")).strip(),
            "current_pattern": str(profile.get("current_pattern", "")).strip(),
            "risk_signal": str(profile.get("risk_signal", "")).strip(),
            "sounding_board": str(profile.get("sounding_board", "")).strip(),
            "updated_at": now(),
        }
        with self.connect() as db:
            db.execute(
                """INSERT INTO cultivation_profiles VALUES(:resident_id,:enabled,:initial_layer,:north_star,
                   :quarter_goal,:current_pattern,:risk_signal,:sounding_board,:updated_at)
                   ON CONFLICT(resident_id) DO UPDATE SET enabled=:enabled,initial_layer=:initial_layer,
                   north_star=:north_star,quarter_goal=:quarter_goal,current_pattern=:current_pattern,
                   risk_signal=:risk_signal,sounding_board=:sounding_board,updated_at=:updated_at""",
                value,
            )
        return self.cultivation_profile(resident_id)

    def create_cultivation_cycle(self, resident_id: str, trigger_source: str, status: str,
                                 decision: dict, prediction_id: str | None = None) -> dict:
        cycle = {
            "id": uuid.uuid4().hex, "resident_id": resident_id, "trigger_source": trigger_source,
            "status": status, "layer": decision.get("layer"), "dose": decision.get("dose"),
            "prediction_id": prediction_id, "decision": decision, "created_at": now(),
        }
        with self.connect() as db:
            db.execute(
                "INSERT INTO cultivation_cycles VALUES(?,?,?,?,?,?,?,?,?)",
                (cycle["id"], resident_id, trigger_source, status, cycle["layer"], cycle["dose"],
                 prediction_id, dumps(decision), cycle["created_at"]),
            )
        return cycle

    def list_cultivation_cycles(self, resident_id: str, limit: int = 30) -> list[dict]:
        with self.connect() as db:
            rows = db.execute("SELECT * FROM cultivation_cycles WHERE resident_id=? ORDER BY created_at DESC LIMIT ?",
                              (resident_id, limit)).fetchall()
        results = []
        for row in rows:
            item = dict(row)
            item["decision"] = loads(item.pop("decision_json"))
            results.append(item)
        return results

    def save_daily_log(self, resident_id: str, value: dict) -> dict:
        self.get_resident(resident_id)
        log_date = str(value["log_date"])
        date.fromisoformat(log_date)
        resonance = int(value["resonance_score"])
        mood = int(value["mood_score"])
        if not 0 <= resonance <= 4 or not 0 <= mood <= 4:
            raise ValueError("Daily-log scores must be between 0 and 4")
        tags = list(dict.fromkeys(str(tag).strip() for tag in value.get("selected_tags", []) if str(tag).strip()))
        timestamp = now()
        with self.connect() as db:
            existing = db.execute(
                "SELECT id,created_at FROM daily_logs WHERE resident_id=? AND log_date=?",
                (resident_id, log_date),
            ).fetchone()
            log_id = existing["id"] if existing else uuid.uuid4().hex
            created_at = existing["created_at"] if existing else timestamp
            db.execute(
                """INSERT INTO daily_logs(id,resident_id,log_date,resonance_score,mood_score,note,
                   selected_tags_json,created_at,updated_at)
                   VALUES(:id,:resident_id,:log_date,:resonance_score,:mood_score,:note,
                   :selected_tags_json,:created_at,:updated_at)
                   ON CONFLICT(resident_id,log_date) DO UPDATE SET resonance_score=:resonance_score,
                   mood_score=:mood_score,note=:note,selected_tags_json=:selected_tags_json,updated_at=:updated_at""",
                {
                    "id": log_id, "resident_id": resident_id, "log_date": log_date,
                    "resonance_score": resonance, "mood_score": mood,
                    "note": str(value.get("note", "")).strip(), "selected_tags_json": dumps(tags),
                    "created_at": created_at, "updated_at": timestamp,
                },
            )
        return next(log for log in self.list_daily_logs(resident_id) if log["id"] == log_id)

    def list_daily_logs(self, resident_id: str) -> list[dict]:
        self.get_resident(resident_id)
        with self.connect() as db:
            rows = db.execute(
                "SELECT * FROM daily_logs WHERE resident_id=? ORDER BY log_date DESC", (resident_id,)
            ).fetchall()
        results = []
        for row in rows:
            item = dict(row)
            item["selected_tags"] = loads(item.pop("selected_tags_json"))
            results.append(item)
        return results

    def create_pod(self, resident_id: str, value: dict) -> dict:
        self.get_resident(resident_id)
        pod = {
            "id": uuid.uuid4().hex, "name": str(value["name"]).strip(),
            "description": str(value["description"]).strip(),
            "resonance_theme": str(value["resonance_theme"]).strip(),
            "guidance": str(value.get("guidance", "")).strip(), "status": "active",
            "created_by": resident_id, "created_at": now(),
        }
        if not all(pod[key] for key in ("name", "description", "resonance_theme")):
            raise ValueError("Pod name, description, and resonance theme are required")
        with self.connect() as db:
            db.execute(
                "INSERT INTO pods VALUES(?,?,?,?,?,?,?,?)",
                (pod["id"], pod["name"], pod["description"], pod["resonance_theme"],
                 pod["guidance"], pod["status"], resident_id, pod["created_at"]),
            )
            db.execute(
                "INSERT INTO pod_members(id,pod_id,resident_id,joined_at,left_at) VALUES(?,?,?,?,NULL)",
                (uuid.uuid4().hex, pod["id"], resident_id, pod["created_at"]),
            )
        return next(item for item in self.list_pods() if item["id"] == pod["id"])

    def list_pods(self) -> list[dict]:
        with self.connect() as db:
            rows = db.execute("SELECT * FROM pods ORDER BY created_at DESC").fetchall()
            results = []
            for row in rows:
                item = dict(row)
                item["member_count"] = db.execute(
                    "SELECT COUNT(*) FROM pod_members WHERE pod_id=? AND left_at IS NULL", (item["id"],)
                ).fetchone()[0]
                item["message_count"] = db.execute(
                    "SELECT COUNT(*) FROM pod_messages WHERE pod_id=?", (item["id"],)
                ).fetchone()[0]
                item["members"] = [dict(member) for member in db.execute(
                    """SELECT pm.resident_id,r.name,pm.joined_at FROM pod_members pm
                       JOIN residents r ON r.id=pm.resident_id
                       WHERE pm.pod_id=? AND pm.left_at IS NULL ORDER BY pm.joined_at""", (item["id"],)
                ).fetchall()]
                results.append(item)
        return results

    def join_pod(self, pod_id: str, resident_id: str) -> dict:
        self.get_resident(resident_id)
        with self.connect() as db:
            pod = db.execute("SELECT id FROM pods WHERE id=?", (pod_id,)).fetchone()
            if not pod:
                raise KeyError("Pod not found")
            existing = db.execute(
                "SELECT * FROM pod_members WHERE pod_id=? AND resident_id=?", (pod_id, resident_id)
            ).fetchone()
            if existing and existing["left_at"] is None:
                return next(item for item in self.list_pods() if item["id"] == pod_id)
            if existing:
                db.execute("UPDATE pod_members SET left_at=NULL,joined_at=? WHERE id=?", (now(), existing["id"]))
            else:
                db.execute(
                    "INSERT INTO pod_members(id,pod_id,resident_id,joined_at,left_at) VALUES(?,?,?,?,NULL)",
                    (uuid.uuid4().hex, pod_id, resident_id, now()),
                )
        return next(item for item in self.list_pods() if item["id"] == pod_id)

    def list_pod_messages(self, pod_id: str) -> list[dict]:
        with self.connect() as db:
            if not db.execute("SELECT id FROM pods WHERE id=?", (pod_id,)).fetchone():
                raise KeyError("Pod not found")
            rows = db.execute(
                """SELECT m.*,r.name AS resident_name FROM pod_messages m
                   JOIN residents r ON r.id=m.resident_id WHERE m.pod_id=? ORDER BY m.created_at""",
                (pod_id,),
            ).fetchall()
        return [dict(row) for row in rows]

    def create_pod_message(self, pod_id: str, resident_id: str, message: str) -> dict:
        self.get_resident(resident_id)
        text = message.strip()
        if not text:
            raise ValueError("A pod message cannot be empty")
        with self.connect() as db:
            member = db.execute(
                "SELECT id FROM pod_members WHERE pod_id=? AND resident_id=? AND left_at IS NULL",
                (pod_id, resident_id),
            ).fetchone()
            if not member:
                raise PermissionError("Join this pod before sending a message")
            value = {
                "id": uuid.uuid4().hex, "pod_id": pod_id, "resident_id": resident_id,
                "message": text, "created_at": now(),
            }
            db.execute(
                "INSERT INTO pod_messages VALUES(?,?,?,?,?)",
                (value["id"], pod_id, resident_id, text, value["created_at"]),
            )
        return next(item for item in self.list_pod_messages(pod_id) if item["id"] == value["id"])

    def personal_profile(self, resident_id: str) -> dict:
        self.get_resident(resident_id)
        with self.connect() as db:
            row = db.execute("SELECT * FROM personal_profiles WHERE resident_id=?", (resident_id,)).fetchone()
        return loads(row["payload_json"]) if row else {}

    def save_personal_profile(self, resident_id: str, payload: dict) -> dict:
        self.get_resident(resident_id)
        timestamp = now()
        with self.connect() as db:
            db.execute("INSERT INTO personal_profiles VALUES(?,?,?) ON CONFLICT(resident_id) DO UPDATE SET payload_json=excluded.payload_json,updated_at=excluded.updated_at",
                       (resident_id, dumps(payload), timestamp))
        return {"profile": payload, "updated_at": timestamp}

    def create_endeavor(self, resident_id: str, value: dict) -> dict:
        self.get_resident(resident_id)
        timestamp = now()
        item = {"id": uuid.uuid4().hex, "resident_id": resident_id,
                "title": str(value.get("title", "")).strip(), "domain": str(value.get("domain", "project")).strip(),
                "status": str(value.get("status", "exploring")).strip(), "purpose": str(value.get("purpose", "")).strip(),
                "next_action": str(value.get("next_action", "")).strip(), "milestone": str(value.get("milestone", "")).strip(),
                "collaborators": str(value.get("collaborators", "")).strip(), "review_date": str(value.get("review_date", "")).strip(),
                "created_at": timestamp, "updated_at": timestamp}
        if not item["title"]:
            raise ValueError("Endeavor title is required")
        with self.connect() as db:
            db.execute("INSERT INTO endeavors VALUES(?,?,?,?,?,?,?,?)", (item["id"], resident_id, item["title"], item["domain"], item["status"], dumps(item), timestamp, timestamp))
        return item

    def list_endeavors(self, resident_id: str) -> list[dict]:
        self.get_resident(resident_id)
        with self.connect() as db:
            rows = db.execute("SELECT payload_json FROM endeavors WHERE resident_id=? ORDER BY updated_at DESC", (resident_id,)).fetchall()
        return [loads(row[0]) for row in rows]

    def update_endeavor(self, endeavor_id: str, value: dict) -> dict:
        with self.connect() as db:
            row = db.execute("SELECT payload_json FROM endeavors WHERE id=?", (endeavor_id,)).fetchone()
            if not row:
                raise KeyError("Endeavor not found")
            item = loads(row[0]); item.update({key: str(val).strip() for key, val in value.items() if key in {"status", "next_action", "milestone", "review_date", "purpose", "collaborators"}})
            item["updated_at"] = now()
            db.execute("UPDATE endeavors SET status=?,payload_json=?,updated_at=? WHERE id=?", (item["status"], dumps(item), item["updated_at"], endeavor_id))
        return item

    def create_knowledge_document(self, resident_id: str, title: str, source_name: str, media_type: str,
                                  sha256: str, text: str, pieces: list[str], extraction: dict) -> dict:
        document_id = uuid.uuid4().hex
        with self.connect() as db:
            db.execute("INSERT INTO knowledge_documents VALUES(?,?,?,?,?,?,?,?,?)",
                       (document_id, resident_id, title, source_name, media_type, sha256, text, dumps(extraction), now()))
            for index, piece in enumerate(pieces):
                db.execute("INSERT INTO knowledge_chunks VALUES(?,?,?,?)", (uuid.uuid4().hex, document_id, index, piece))
        return self.get_knowledge_document(document_id)

    def get_knowledge_document(self, document_id: str) -> dict:
        with self.connect() as db:
            row = db.execute("SELECT * FROM knowledge_documents WHERE id=?", (document_id,)).fetchone()
            if not row:
                raise KeyError("Knowledge document not found")
            item = dict(row); item["extraction"] = loads(item.pop("extraction_json")); item["text"] = ""
            item["chunk_count"] = db.execute("SELECT COUNT(*) FROM knowledge_chunks WHERE document_id=?", (document_id,)).fetchone()[0]
            return item

    def list_knowledge_documents(self, resident_id: str) -> list[dict]:
        self.get_resident(resident_id)
        with self.connect() as db:
            rows = db.execute("SELECT id FROM knowledge_documents WHERE resident_id=? ORDER BY created_at DESC", (resident_id,)).fetchall()
        return [self.get_knowledge_document(row[0]) for row in rows]

    def list_knowledge_chunks(self, document_id: str) -> list[dict]:
        with self.connect() as db:
            return [dict(row) for row in db.execute("SELECT * FROM knowledge_chunks WHERE document_id=? ORDER BY sequence", (document_id,)).fetchall()]

    def save_coach_session(self, resident_id: str, skill: str, answers: dict) -> dict:
        self.get_resident(resident_id)
        timestamp = now(); session_id = uuid.uuid4().hex
        with self.connect() as db:
            db.execute("INSERT INTO coach_sessions VALUES(?,?,?,?,?,?)", (session_id, resident_id, skill, dumps(answers), timestamp, timestamp))
        return {"id": session_id, "resident_id": resident_id, "skill": skill, "answers": answers, "created_at": timestamp, "updated_at": timestamp}

    def list_coach_sessions(self, resident_id: str) -> list[dict]:
        self.get_resident(resident_id)
        with self.connect() as db:
            rows = db.execute("SELECT * FROM coach_sessions WHERE resident_id=? ORDER BY updated_at DESC", (resident_id,)).fetchall()
        result = []
        for row in rows:
            item = dict(row); item["answers"] = loads(item.pop("answers_json")); result.append(item)
        return result

    def network(self) -> dict:
        residents = self.list_residents()
        nodes = [{"id": r["id"], "name": r["name"], "place": r["chart"]["location"]["resolved"]} for r in residents]
        edges = []
        for left_index, left in enumerate(residents):
            left_gates = {p["gate"] for p in left["chart"]["personality"].values()}
            left_gates |= {p["gate"] for p in left["chart"]["design"].values()}
            for right in residents[left_index + 1:]:
                right_gates = {p["gate"] for p in right["chart"]["personality"].values()}
                right_gates |= {p["gate"] for p in right["chart"]["design"].values()}
                shared = sorted(left_gates & right_gates)
                union = left_gates | right_gates
                from .human_design import relationship
                composite = relationship(left["chart"], right["chart"])
                left_profile = self.personal_profile(left["id"])
                right_profile = self.personal_profile(right["id"])
                left_endeavors = self.list_endeavors(left["id"])
                right_endeavors = self.list_endeavors(right["id"])
                left_skills = set(__import__("re").findall(r"[\w-]+", left_profile.get("skills", "").casefold()))
                right_skills = set(__import__("re").findall(r"[\w-]+", right_profile.get("skills", "").casefold()))
                def opportunities(skills, endeavors):
                    found = []
                    for endeavor in endeavors:
                        text = " ".join(str(endeavor.get(key, "")) for key in ("title", "purpose", "next_action")).casefold()
                        terms = sorted(term for term in skills if len(term) > 2 and term in text)
                        if terms:
                            found.append({"endeavor_id": endeavor["id"], "endeavor_title": endeavor["title"], "matching_skill_terms": terms})
                    return found
                edges.append({
                    "source": left["id"], "target": right["id"], "shared_gates": shared,
                    "overlap": round(len(shared) / len(union), 6) if union else 0,
                    "electromagnetic_channels": composite["electromagnetic_channels"],
                    "new_composite_channels": composite["new_composite_channels"],
                    "combined_defined_centers": composite["combined_defined_centers"],
                    "collaboration_opportunities": {
                        left["name"]: opportunities(left_skills, right_endeavors),
                        right["name"]: opportunities(right_skills, left_endeavors),
                    },
                    "interpretation_boundary": composite["interpretation_boundary"] + " Skill/endeavor links are lexical prompts for resident review, not compatibility or suitability judgments.",
                })
        return {"nodes": nodes, "edges": edges}

    @staticmethod
    def _builtin_extension() -> dict:
        return {
            "id": "stellar-lab", "name": "Stellar Proximology Lab", "kind": "lab",
            "description": "Native experiments, observations, findings, evidence states, and ecosystem registry.",
            "launch_url": "", "assessment_prompt": "What did you observe in Stellar Lab today, and what evidence supports it?",
            "enabled": True, "builtin": True,
        }

    def list_extensions(self, resident_id: str) -> list[dict]:
        self.get_resident(resident_id)
        with self.connect() as db:
            rows = db.execute("SELECT * FROM resident_extensions WHERE resident_id=? ORDER BY created_at", (resident_id,)).fetchall()
        custom = []
        for row in rows:
            item = dict(row); item["enabled"] = bool(item["enabled"]); item["builtin"] = False; custom.append(item)
        return [self._builtin_extension(), *custom]

    def get_extension(self, resident_id: str, extension_id: str) -> dict:
        extension = next((item for item in self.list_extensions(resident_id) if item["id"] == extension_id), None)
        if not extension:
            raise KeyError("App, game, or functionality extension not found")
        return extension

    def create_extension(self, resident_id: str, value: dict) -> dict:
        self.get_resident(resident_id)
        name = value["name"].strip(); kind = value["kind"].strip().lower()
        if kind not in {"app", "game", "functionality", "activity"}:
            raise ValueError("Extension kind must be app, game, functionality, or activity")
        launch_url = value.get("launch_url", "").strip()
        if launch_url:
            from urllib.parse import urlparse
            parsed = urlparse(launch_url)
            if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                raise ValueError("Launch URL must be a complete http:// or https:// address")
        prompt = value.get("assessment_prompt", "").strip() or f"What did you notice while using {name}?"
        item = {
            "id": uuid.uuid4().hex, "resident_id": resident_id, "name": name, "kind": kind,
            "description": value.get("description", "").strip(), "launch_url": launch_url,
            "assessment_prompt": prompt, "enabled": 1, "created_at": now(), "updated_at": now(),
        }
        with self.connect() as db:
            db.execute("INSERT INTO resident_extensions VALUES(?,?,?,?,?,?,?,?,?,?)", tuple(item.values()))
        return self.get_extension(resident_id, item["id"])

    def set_extension_enabled(self, resident_id: str, extension_id: str, enabled: bool) -> dict:
        self.get_extension(resident_id, extension_id)
        if extension_id == "stellar-lab":
            raise ValueError("The built-in Stellar Lab remains available; its timed assessment can be switched off in Settings")
        with self.connect() as db:
            db.execute("UPDATE resident_extensions SET enabled=?,updated_at=? WHERE id=? AND resident_id=?",
                       (1 if enabled else 0, now(), extension_id, resident_id))
        return self.get_extension(resident_id, extension_id)

    def settings(self, resident_id: str) -> dict:
        self.get_resident(resident_id)
        with self.connect() as db:
            row = db.execute("SELECT * FROM resident_settings WHERE resident_id=?", (resident_id,)).fetchone()
        if not row:
            return {"resident_id": resident_id, "assessment_enabled": False, "assessment_time": "18:00",
                    "assessment_app_id": "stellar-lab", "updated_at": None,
                    "scheduling_boundary": "Checked from the browser's local date/time while the app is open; no push notification or closed-app alarm is claimed."}
        item = dict(row); item["assessment_enabled"] = bool(item["assessment_enabled"])
        item["scheduling_boundary"] = "Checked from the browser's local date/time while the app is open; no push notification or closed-app alarm is claimed."
        return item

    def save_settings(self, resident_id: str, value: dict) -> dict:
        self.get_resident(resident_id)
        assessment_time = value["assessment_time"]
        try:
            datetime.strptime(assessment_time, "%H:%M")
        except ValueError as error:
            raise ValueError("Assessment time must use 24-hour HH:MM format") from error
        self.get_extension(resident_id, value["assessment_app_id"])
        timestamp = now()
        with self.connect() as db:
            db.execute("""INSERT INTO resident_settings(resident_id,assessment_enabled,assessment_time,assessment_app_id,updated_at)
                          VALUES(?,?,?,?,?) ON CONFLICT(resident_id) DO UPDATE SET assessment_enabled=excluded.assessment_enabled,
                          assessment_time=excluded.assessment_time,assessment_app_id=excluded.assessment_app_id,updated_at=excluded.updated_at""",
                       (resident_id, 1 if value["assessment_enabled"] else 0, assessment_time, value["assessment_app_id"], timestamp))
        return self.settings(resident_id)

    def due_assessment(self, resident_id: str, local_date: str, local_time: str) -> dict:
        settings = self.settings(resident_id)
        try:
            datetime.strptime(local_date, "%Y-%m-%d"); datetime.strptime(local_time, "%H:%M")
        except ValueError as error:
            raise ValueError("Local date/time must use YYYY-MM-DD and HH:MM") from error
        extension = self.get_extension(resident_id, settings["assessment_app_id"])
        due = bool(settings["assessment_enabled"] and extension["enabled"] and local_time >= settings["assessment_time"])
        if due:
            with self.connect() as db:
                recorded = db.execute("SELECT 1 FROM assessment_records WHERE resident_id=? AND extension_id=? AND scheduled_date=?",
                                      (resident_id, extension["id"], local_date)).fetchone()
            due = not recorded
        return {"due": due, "settings": settings, "extension": extension, "scheduled_date": local_date,
                "prompt": extension["assessment_prompt"] if due else "",
                "reason": "Ready for your independent response." if due else "No assessment is due, the selected extension is off, or today's response is already recorded."}

    def record_assessment(self, resident_id: str, extension_id: str, scheduled_date: str, response: str) -> dict:
        self.get_extension(resident_id, extension_id)
        try:
            datetime.strptime(scheduled_date, "%Y-%m-%d")
        except ValueError as error:
            raise ValueError("Scheduled date must use YYYY-MM-DD") from error
        item = {"id": uuid.uuid4().hex, "resident_id": resident_id, "extension_id": extension_id,
                "scheduled_date": scheduled_date, "response": response.strip(), "created_at": now()}
        try:
            with self.connect() as db:
                db.execute("INSERT INTO assessment_records VALUES(?,?,?,?,?,?)", tuple(item.values()))
        except sqlite3.IntegrityError as error:
            raise ValueError("This app assessment is already recorded for that date") from error
        return item

    def list_assessments(self, resident_id: str) -> list[dict]:
        self.get_resident(resident_id)
        with self.connect() as db:
            rows = db.execute("SELECT * FROM assessment_records WHERE resident_id=? ORDER BY created_at DESC", (resident_id,)).fetchall()
        return [dict(row) for row in rows]
