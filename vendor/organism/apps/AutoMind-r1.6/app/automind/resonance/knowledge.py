"""Persistent local knowledge ingestion, deterministic extraction, and quoted retrieval."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import re
from collections import Counter
from html import unescape
from typing import Any

STOP = set("a an and are as at be been but by for from has have how i in into is it its of on or our that the their this to was we were what when where which who why will with you your".split())


def extract_bytes(filename: str, content: bytes) -> tuple[str, str]:
    suffix = filename.lower().rsplit(".",1)[-1] if "." in filename else "txt"
    if suffix == "pdf":
        try:
            from pypdf import PdfReader
            text = "\n".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(content)).pages)
        except ImportError as error:
            raise ValueError("PDF ingestion requires pypdf in the runtime") from error
    elif suffix == "docx":
        try:
            from docx import Document
            text = "\n".join(p.text for p in Document(io.BytesIO(content)).paragraphs)
        except ImportError as error:
            raise ValueError("DOCX ingestion requires python-docx in the runtime") from error
    else:
        try:
            raw = content.decode("utf-8-sig")
        except UnicodeDecodeError as error:
            raise ValueError("Text uploads must be UTF-8, PDF, or DOCX") from error
        if suffix == "json":
            text = json.dumps(json.loads(raw),ensure_ascii=False,indent=2)
        elif suffix == "csv":
            rows = list(csv.reader(io.StringIO(raw)))
            text = "\n".join(" | ".join(row) for row in rows)
        elif suffix in ("html","htm"):
            text = unescape(re.sub(r"<[^>]+>"," ",re.sub(r"(?is)<(script|style).*?>.*?</\1>"," ",raw)))
        else:
            text = raw
    text = re.sub(r"[\t ]+"," ",text.replace("\x00","")).strip()
    if not text:
        raise ValueError("No extractable text was found")
    if len(text) > 2_000_000:
        raise ValueError("Extracted document exceeds the 2,000,000 character local limit")
    return text, suffix


def tokens(text: str) -> list[str]:
    return [word for word in re.findall(r"[^\W\d_]{2,}|\d+(?:\.\d+)?",text.casefold()) if word not in STOP]


def chunks(text: str, target: int = 1400) -> list[str]:
    paragraphs = [part.strip() for part in re.split(r"\n\s*\n",text) if part.strip()]
    output=[]; current=""
    for paragraph in paragraphs:
        while len(paragraph)>target*1.5:
            cut=paragraph.rfind(" ",0,target)
            if cut<target//2: cut=target
            piece,paragraph=paragraph[:cut].strip(),paragraph[cut:].strip()
            if current: output.append(current);current=""
            output.append(piece)
        if len(current)+len(paragraph)+2>target and current:
            output.append(current);current=paragraph
        else:
            current=(current+"\n\n"+paragraph).strip()
    if current: output.append(current)
    return output


def summarize(text: str) -> dict[str, Any]:
    frequencies=Counter(tokens(text))
    keywords=[{"term":word,"count":count} for word,count in frequencies.most_common(20)]
    sentences=[s.strip() for s in re.split(r"(?<=[.!?。！？])\s+|\n+",text) if len(s.strip())>25]
    ranked=sorted(sentences[:200],key=lambda s:(sum(frequencies[t] for t in tokens(s))/max(1,len(tokens(s))),-len(s)),reverse=True)
    selected=sorted(ranked[:3],key=sentences.index)
    return {"keywords":keywords,"summary":" ".join(selected)[:2400],"sentence_count":len(sentences)}


class KnowledgeService:
    def __init__(self,store): self.store=store

    def ingest(self,resident_id:str,filename:str,content:bytes,title:str|None=None)->dict[str,Any]:
        self.store.get_resident(resident_id)
        text,media_type=extract_bytes(filename,content)
        digest=hashlib.sha256(content).hexdigest()
        pieces=chunks(text); extraction=summarize(text)
        return self.store.create_knowledge_document(resident_id,title or filename,filename,media_type,digest,text,pieces,extraction)

    def search(self,resident_id:str,query:str,limit:int=8)->dict[str,Any]:
        self.store.get_resident(resident_id)
        query_tokens=tokens(query)
        if not query_tokens: raise ValueError("Enter at least one searchable term")
        documents=self.store.list_knowledge_documents(resident_id)
        candidates=[]
        for document in documents:
            for chunk in self.store.list_knowledge_chunks(document["id"]):
                words=tokens(chunk["text"]); counts=Counter(words)
                overlap=set(query_tokens)&set(counts)
                if not overlap: continue
                exact_phrase=query.casefold() in chunk["text"].casefold()
                score=sum((1+math.log(counts[t]))*(1+math.log(1+len(documents))) for t in overlap)
                score/=max(1,math.sqrt(len(words)))
                if exact_phrase: score*=2
                start=min((chunk["text"].casefold().find(t) for t in overlap if chunk["text"].casefold().find(t)>=0),default=0)
                excerpt=chunk["text"][max(0,start-180):start+700].strip()
                candidates.append({"document_id":document["id"],"document_title":document["title"],"chunk_id":chunk["id"],
                    "sequence":chunk["sequence"],"score":round(score,6),"exact_phrase":exact_phrase,"quote":excerpt})
        candidates.sort(key=lambda item:item["score"],reverse=True)
        return {"query":query,"results":candidates[:limit],"documents_searched":len(documents),
                "retrieval":"local lexical ranking with exact source quotes; no generative answer claimed"}
