# Used Chunk/ChunkStore from SynthAi2 synthia-server/rag.py. Caller supplies real text features.
from __future__ import annotations
import json, hashlib, time
from dataclasses import dataclass, asdict, field
from typing import List, Dict

@dataclass
class Chunk:
    id: str
    text: str
    source: str
    head_tag: str
    embedding: List[float] = field(default_factory=list)
    created: float = field(default_factory=time.time)

    @classmethod
    def from_text(cls, text, source='local', head_tag='any'):
        cid = hashlib.sha256(text.encode()).hexdigest()[:12]
        return cls(id=cid, text=text, source=source, head_tag=head_tag)

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, d):
        return cls(**d)

class ChunkStore:
    """Holds this device's portion of the knowledge base."""

    def __init__(self, embed_fn=None):
        self.chunks: Dict[str, Chunk] = {}
        self.embed_fn = embed_fn

    def add(self, text: str, source='local', head_tag='any') -> Chunk:
        chunk = Chunk.from_text(text, source, head_tag)
        chunk.embedding = self.embed_fn(text)
        self.chunks[chunk.id] = chunk
        return chunk

    def add_bulk(self, texts: List[str], **kwargs) -> List[Chunk]:
        return [self.add(t, **kwargs) for t in texts]

    def search(self, query_embedding: List[float], top_k=3, head_tag=None) -> List[Chunk]:
        """Cosine similarity search over local chunks."""
        import numpy as np
        q = np.array(query_embedding)
        results = []
        for chunk in self.chunks.values():
            if head_tag and chunk.head_tag not in ('any', head_tag):
                continue
            e = np.array(chunk.embedding)
            sim = float(np.dot(q, e) / (np.linalg.norm(q) * np.linalg.norm(e) + 1e-09))
            results.append((sim, chunk))
        results.sort(key=lambda x: x[0], reverse=True)
        return [c for _, c in results[:top_k]]

    def export_json(self) -> str:
        return json.dumps([c.to_dict() for c in self.chunks.values()], indent=2)

    def import_json(self, raw: str):
        for d in json.loads(raw):
            c = Chunk.from_dict(d)
            self.chunks[c.id] = c

