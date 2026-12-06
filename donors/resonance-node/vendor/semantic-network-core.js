"use strict";
/**
 * ============================================================
 * SEMANTIC NETWORK CORE — MESSY's Heart, Modernized
 * ============================================================
 *
 * Klein's original (1971-1976):
 * "The semantic network consists of objects and relations linking those objects.
 * The object nodes and relations have no names in themselves, only numbers.
 * But they are linked to lexical expression lists that contain lexical variants."
 *
 * Modern: Neural embeddings + symbolic triples + temporal indexing
 */
Object.defineProperty(exports, "__esModule", { value: true });
exports.SemanticNetwork = exports.LexicalExpressionList = exports.SemanticTriple = exports.SemanticRelation = exports.SemanticNode = void 0;
class SemanticNode {
    constructor(id, type) {
        this.id = id;
        this.type = type;
        this.lexicalExpressions = new LexicalExpressionList();
        this.createdAt = Date.now();
        this.modifiedAt = Date.now();
    }
    // Klein: "An atom node may also function as a complex predicate node
    // with status that may vary during a simulation"
    promoteToPredicate(tripleIds) {
        this.type = 'complex_predicate';
        this.pointerToTriples = new Set(tripleIds);
    }
    // Self-referential: "I know that I know that..."
    addSelfReference() {
        if (!this.pointerToTriples)
            this.pointerToTriples = new Set();
        // The node points to triples that include itself
        // This creates the recursive structure Klein used for 2nd-order logic
    }
}
exports.SemanticNode = SemanticNode;
class SemanticRelation {
    constructor(id, pattern) {
        this.id = id;
        this.dependencyPattern = pattern;
        this.lexicalExpressions = new LexicalExpressionList();
        this.createdAt = Date.now();
    }
}
exports.SemanticRelation = SemanticRelation;
class SemanticTriple {
    constructor(id, subject, relation, object, clockTime) {
        this.id = id;
        this.subject = subject;
        this.relation = relation;
        this.object = object;
        this.createdAt = clockTime;
        this.deletedAt = null;
        this.realityValue = 1.0;
        this.hypotheticality = 0.0;
        this.activation = 1.0;
    }
    // Is this triple currently active?
    isActive(clockTime) {
        return this.createdAt <= clockTime &&
            (this.deletedAt === null || this.deletedAt > clockTime);
    }
    // Klein: "The relative time order of the triples is readily computable"
    temporalOrder(other) {
        return this.createdAt - other.createdAt;
    }
}
exports.SemanticTriple = SemanticTriple;
class LexicalExpressionList {
    constructor() {
        this.variants = [];
        this.recursiveTriples = [];
        this.networkPointers = [];
    }
    // Select a variant based on context and probability
    select(context) {
        const candidates = this.variants.filter(v => v.contextMarks.some(cm => context.includes(cm)));
        if (candidates.length === 0) {
            // Default: highest probability
            return this.variants.reduce((a, b) => a.probability > b.probability ? a : b).form;
        }
        // Weighted random selection
        const total = candidates.reduce((sum, v) => sum + v.probability * v.frequency, 0);
        let rand = Math.random() * total;
        for (const v of candidates) {
            rand -= v.probability * v.frequency;
            if (rand <= 0)
                return v.form;
        }
        return candidates[0].form;
    }
}
exports.LexicalExpressionList = LexicalExpressionList;
class SemanticNetwork {
    constructor() {
        this.nodes = new Map();
        this.relations = new Map();
        this.triples = new Map();
        this.nodeEmbeddings = new Map();
        this.relationEmbeddings = new Map();
        this.temporalIndex = new Map();
        this.clock = 0;
    }
    // Advance simulation clock
    tick() {
        this.clock++;
        return this.clock;
    }
    // Assert a triple (add to network)
    assert(subject, relation, object) {
        const id = `${subject.id}-${relation.id}-${object.id}@${this.clock}`;
        const triple = new SemanticTriple(id, subject, relation, object, this.clock);
        this.triples.set(id, triple);
        // Index by time
        if (!this.temporalIndex.has(this.clock)) {
            this.temporalIndex.set(this.clock, new Set());
        }
        this.temporalIndex.get(this.clock).add(id);
        return triple;
    }
    // Negate a triple (mark as deleted)
    negate(tripleId) {
        const triple = this.triples.get(tripleId);
        if (triple) {
            triple.deletedAt = this.clock;
        }
    }
    // Klein: "Compute precisely the relative order of all events"
    getTriplesAtTime(time) {
        const ids = this.temporalIndex.get(time);
        if (!ids)
            return [];
        return Array.from(ids)
            .map(id => this.triples.get(id))
            .filter(t => t.isActive(time));
    }
    // Path finding: "Is there a path between A and B through Rk or Ri and Rj but not Rk?"
    findPath(from, to, allowedRelations, forbiddenRelations) {
        // Breadth-first search through active triples
        const paths = [];
        const visited = new Set();
        const queue = [
            { node: from, path: [] }
        ];
        while (queue.length > 0) {
            const { node, path } = queue.shift();
            if (node.id === to.id) {
                paths.push(path);
                continue;
            }
            if (visited.has(node.id))
                continue;
            visited.add(node.id);
            // Find all active triples where this node is the subject
            for (const triple of this.triples.values()) {
                if (!triple.isActive(this.clock))
                    continue;
                if (triple.subject.id !== node.id)
                    continue;
                // Check relation constraints
                if (allowedRelations && !allowedRelations.has(triple.relation.id))
                    continue;
                if (forbiddenRelations && forbiddenRelations.has(triple.relation.id))
                    continue;
                queue.push({
                    node: triple.object,
                    path: [...path, triple]
                });
            }
        }
        return paths;
    }
    // Modern: semantic similarity search using embeddings
    findSimilar(node, threshold = 0.7) {
        const nodeEmbedding = this.nodeEmbeddings.get(node.id);
        if (!nodeEmbedding)
            return [];
        const similar = [];
        for (const [id, embedding] of this.nodeEmbeddings) {
            if (id === node.id)
                continue;
            const similarity = nodeEmbedding.cosineSimilarity(embedding);
            if (similarity >= threshold) {
                similar.push(this.nodes.get(id));
            }
        }
        return similar.sort((a, b) => {
            const simA = nodeEmbedding.cosineSimilarity(this.nodeEmbeddings.get(a.id));
            const simB = nodeEmbedding.cosineSimilarity(this.nodeEmbeddings.get(b.id));
            return simB - simA;
        });
    }
    // Export network state for persistence or inspection
    toJSON() {
        return {
            clock: this.clock,
            nodes: Array.from(this.nodes.entries()),
            relations: Array.from(this.relations.entries()),
            triples: Array.from(this.triples.values())
                .filter(t => t.isActive(this.clock))
                .map(t => ({
                id: t.id,
                subject: t.subject.id,
                relation: t.relation.id,
                object: t.object.id,
                createdAt: t.createdAt,
                realityValue: t.realityValue,
                hypotheticality: t.hypotheticality
            }))
        };
    }
}
exports.SemanticNetwork = SemanticNetwork;
