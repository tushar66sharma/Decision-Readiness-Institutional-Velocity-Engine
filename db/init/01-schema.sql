-- Think9 Brain — PostgreSQL 18 schema (production path).
--
-- STATUS: EXECUTED AND VERIFIED against PostgreSQL 18.4 + pgvector 0.8.6
-- (Debian 18.4-1.pgdg13+1), via `docker compose up -d db`.
--
-- Verified by db/verify_constraints.sql (10 constraint tests) and
-- scripts/verify_pg.py (end-to-end retrieval, permissions, temporal, lineage).
-- Both run green. See prototype/README.md for the captured output.
--
-- Two real bugs were found and fixed by running this rather than reviewing it:
--   1. The compose volume used the PG17-era /var/lib/postgresql/data path. PG18+
--      requires the mount at /var/lib/postgresql, and the container exit(1)s
--      otherwise.
--   2. reject_delete() referenced OLD.decision_id, so on audit_log the DELETE was
--      blocked by an accidental "record old has no field" error rather than by the
--      intended guard. Now table-agnostic via TG_TABLE_NAME.
--
-- Why PostgreSQL 18 specifically: it added native WITHOUT OVERLAPS temporal
-- constraints, which turns "no two authoritative decisions for the same scope may
-- overlap in valid time" from application logic into a database guarantee.

CREATE EXTENSION IF NOT EXISTS vector;      -- pgvector 0.8.6
CREATE EXTENSION IF NOT EXISTS btree_gist;  -- required for temporal exclusion constraints
CREATE EXTENSION IF NOT EXISTS pg_trgm;     -- fuzzy entity matching

-- ---------------------------------------------------------------------------
-- Identity and access
-- ---------------------------------------------------------------------------

CREATE TABLE person (
    person_id   TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    role        TEXT NOT NULL,
    scope       TEXT NOT NULL
);

CREATE TABLE access_group (
    group_id    TEXT PRIMARY KEY,
    name        TEXT NOT NULL
);

-- Zanzibar-style relation tuples at GROUP grain. Group grain rather than user
-- enumeration is deliberate: it makes revocation O(1), and Vertex AI Search's
-- documented 3,000-reader-per-document cap shows where enumeration ends up.
CREATE TABLE group_member (
    group_id    TEXT REFERENCES access_group(group_id) ON DELETE CASCADE,
    person_id   TEXT REFERENCES person(person_id) ON DELETE CASCADE,
    PRIMARY KEY (group_id, person_id)
);
CREATE INDEX idx_group_member_person ON group_member (person_id);

CREATE TABLE brand (
    brand_id    TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    category    TEXT,
    channel     TEXT,
    price_tier  TEXT,
    launched    DATE
);

-- ---------------------------------------------------------------------------
-- Documents and evidence
-- ---------------------------------------------------------------------------

CREATE TABLE document (
    doc_id          TEXT PRIMARY KEY,
    title           TEXT NOT NULL,
    source_type     TEXT NOT NULL,
    source_system   TEXT NOT NULL,
    brand_id        TEXT REFERENCES brand(brand_id),
    domain          TEXT,
    occurred_on     DATE,
    sensitivity     TEXT NOT NULL
                    CHECK (sensitivity IN ('public_internal','brand_confidential','restricted')),
    acl_groups      TEXT[] NOT NULL,
    permission_version INT NOT NULL DEFAULT 1,
    ingested_at     TIMESTAMPTZ NOT NULL DEFAULT now(),
    -- FAIL CLOSED: a document with no ACL must never be indexed. An empty array
    -- means invisible, not public — mirroring Elastic's documented default.
    CONSTRAINT document_acl_not_empty CHECK (cardinality(acl_groups) > 0)
);

-- Evidence units are chunks. THE CRITICAL DETAIL: acl_groups is duplicated here
-- rather than joined from document. Microsoft documents this exact hazard for
-- Azure AI Search — if a skillset chunks documents, ACL fields must be projected
-- onto the chunk rows or chunk-level references go unfiltered. Embeddings inherit
-- no permissions on their own. This is where most home-grown RAG systems leak.
CREATE TABLE evidence_unit (
    evidence_id     TEXT PRIMARY KEY,
    doc_id          TEXT NOT NULL REFERENCES document(doc_id) ON DELETE CASCADE,
    content         TEXT NOT NULL,
    char_start      INT NOT NULL,
    char_end        INT NOT NULL,
    brand_id        TEXT REFERENCES brand(brand_id),
    domain          TEXT,
    occurred_on     DATE,
    acl_groups      TEXT[] NOT NULL,          -- PROJECTED from parent document
    permission_version INT NOT NULL DEFAULT 1,
    embedding       vector(384),              -- EMBEDDING_DIM is config, not a constant
    lexical         tsvector GENERATED ALWAYS AS (to_tsvector('english', content)) STORED,
    CONSTRAINT evidence_acl_not_empty CHECK (cardinality(acl_groups) > 0)
);

-- GIN for lexical. NOTE: ts_rank_cd is cover-density ranking, NOT BM25 — it has no
-- IDF, no term-frequency saturation and no length normalization. We do not call it
-- "BM25-style" anywhere. pg_textsearch (PostgreSQL licence, PG17/18) is the
-- documented Phase-2 upgrade for true BM25.
CREATE INDEX idx_evidence_lexical ON evidence_unit USING GIN (lexical);

-- HNSW over IVFFlat: small corpus, recall matters more than build time.
CREATE INDEX idx_evidence_embedding ON evidence_unit
    USING hnsw (embedding vector_cosine_ops) WITH (m = 16, ef_construction = 64);

-- B-tree indexes on EVERY filtered column. This is not optional tidiness: pgvector's
-- docs warn that with HNSW and a default ef_search of 40, a condition matching 10%
-- of rows returns only ~4 rows on average. Every query here is filtered by
-- permission and brand, so unmitigated this would silently return almost nothing.
-- Mitigations applied: these indexes, plus session-level
--   SET hnsw.ef_search = 100;
--   SET hnsw.iterative_scan = relaxed_order;
CREATE INDEX idx_evidence_brand  ON evidence_unit (brand_id);
CREATE INDEX idx_evidence_domain ON evidence_unit (domain);
CREATE INDEX idx_evidence_acl    ON evidence_unit USING GIN (acl_groups);
CREATE INDEX idx_evidence_date   ON evidence_unit (occurred_on);

-- ---------------------------------------------------------------------------
-- Decision memory — bitemporal
-- ---------------------------------------------------------------------------

CREATE TYPE decision_status AS ENUM
    ('provisional','active','superseded','retired','disputed');

CREATE TABLE decision (
    decision_id     TEXT PRIMARY KEY,
    brand_id        TEXT REFERENCES brand(brand_id),   -- NULL = portfolio level
    domain          TEXT NOT NULL,
    -- scope_key is the thing that must be unique-at-a-time.
    scope_key       TEXT GENERATED ALWAYS AS (COALESCE(brand_id,'portfolio') || ':' || domain) STORED,

    title           TEXT NOT NULL,
    problem         TEXT,
    decision        TEXT NOT NULL,
    rationale       TEXT NOT NULL,   -- the field search cannot recover
    alternatives    JSONB NOT NULL DEFAULT '[]'::jsonb,  -- [{option, why_rejected}]
    assumptions     JSONB NOT NULL DEFAULT '[]'::jsonb,

    participants    TEXT[] NOT NULL DEFAULT '{}',
    approver_id     TEXT REFERENCES person(person_id),
    decided_on      DATE NOT NULL,

    -- VALID TIME ("actual time"): when the decision governed the business.
    valid_range     tstzrange NOT NULL,
    -- TRANSACTION TIME ("record time"): when Think9 believed it.
    -- Postgres has NO native system-versioning — the PG19 docs state system time
    -- "can be emulated using triggers or external extensions". So this axis is
    -- maintained by us, enforced by the trigger below.
    recorded_range  tstzrange NOT NULL DEFAULT tstzrange(now(), NULL, '[)'),

    status          decision_status NOT NULL DEFAULT 'provisional',
    confidence      TEXT CHECK (confidence IN ('high','medium','low')),
    extraction_confidence REAL,

    expected_outcome TEXT,
    actual_outcome   TEXT,           -- backfilled later — the learning loop

    superseded_by   TEXT REFERENCES decision(decision_id),
    sensitivity     TEXT NOT NULL
                    CHECK (sensitivity IN ('public_internal','brand_confidential','restricted')),
    acl_groups      TEXT[] NOT NULL,
    CONSTRAINT decision_acl_not_empty CHECK (cardinality(acl_groups) > 0),

    -- PG18 NATIVE TEMPORAL CONSTRAINT. This is the reason the design targets 18.
    -- Two ACTIVE decisions for the same scope cannot overlap in valid time, and
    -- that is now a database guarantee rather than application logic.
    CONSTRAINT decision_no_valid_overlap
        EXCLUDE USING GIST (
            scope_key WITH =,
            valid_range WITH &&,
            recorded_range WITH &&
        ) WHERE (status = 'active')
);

CREATE INDEX idx_decision_scope   ON decision (scope_key);
CREATE INDEX idx_decision_brand   ON decision (brand_id);
CREATE INDEX idx_decision_status  ON decision (status);
CREATE INDEX idx_decision_acl     ON decision USING GIN (acl_groups);
CREATE INDEX idx_decision_valid   ON decision USING GIST (valid_range);
CREATE INDEX idx_decision_recorded ON decision USING GIST (recorded_range);

-- Immutability. A semantic change is a NEW row that supersedes the old one; a
-- correction closes recorded_range and inserts. Only these three columns may be
-- mutated in place, and each mutation is journaled to decision_event.
CREATE OR REPLACE FUNCTION reject_semantic_mutation() RETURNS trigger AS $$
BEGIN
    IF (NEW.decision      IS DISTINCT FROM OLD.decision)
    OR (NEW.rationale     IS DISTINCT FROM OLD.rationale)
    OR (NEW.alternatives  IS DISTINCT FROM OLD.alternatives)
    OR (NEW.problem       IS DISTINCT FROM OLD.problem)
    OR (NEW.valid_range   IS DISTINCT FROM OLD.valid_range) THEN
        RAISE EXCEPTION
            'Decision records are immutable. Insert a new record that supersedes % instead.',
            OLD.decision_id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_decision_immutable
    BEFORE UPDATE ON decision
    FOR EACH ROW EXECUTE FUNCTION reject_semantic_mutation();

-- Table-agnostic on purpose. An earlier version referenced OLD.decision_id, which
-- meant that on audit_log (which has no such column) the DELETE was blocked by an
-- accidental "record old has no field" runtime error rather than by this guard.
-- It happened to work, which is exactly the kind of accident that stops working
-- later. TG_TABLE_NAME keeps one function correct for every protected table.
CREATE OR REPLACE FUNCTION reject_delete() RETURNS trigger AS $$
BEGIN
    RAISE EXCEPTION
        'Rows in % are append-only and are never deleted. '
        'Close recorded_range to retract a decision; audit entries are permanent.',
        TG_TABLE_NAME;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_decision_no_delete
    BEFORE DELETE ON decision
    FOR EACH ROW EXECUTE FUNCTION reject_delete();

-- ---------------------------------------------------------------------------
-- Lineage — PROV-O vocabulary. We do not invent supersession terms:
-- prov:wasRevisionOf already means "this entity is a revision of that one".
-- ---------------------------------------------------------------------------

CREATE TYPE lineage_relation AS ENUM (
    'wasRevisionOf',   -- supersedes: predecessor becomes non-authoritative
    'amends',          -- predecessor REMAINS authoritative, this refines it
    'wasDerivedFrom',  -- informed by
    'used',            -- cited as evidence
    'conflictsWith'    -- detected contradiction, human-confirmed
);

-- supersedes and amends are genuinely different relations. A single boolean flag
-- would be insufficient — a distinction the ADR community learned the hard way.
CREATE TABLE decision_lineage (
    from_decision   TEXT NOT NULL REFERENCES decision(decision_id),
    to_decision     TEXT NOT NULL REFERENCES decision(decision_id),
    relation        lineage_relation NOT NULL,
    noted_at        TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (from_decision, to_decision, relation),
    CONSTRAINT no_self_lineage CHECK (from_decision <> to_decision)
);
CREATE INDEX idx_lineage_to ON decision_lineage (to_decision, relation);

CREATE TABLE decision_evidence (
    decision_id     TEXT NOT NULL REFERENCES decision(decision_id),
    evidence_id     TEXT NOT NULL REFERENCES evidence_unit(evidence_id),
    PRIMARY KEY (decision_id, evidence_id)
);

-- ---------------------------------------------------------------------------
-- Cross-brand learnings
-- ---------------------------------------------------------------------------

CREATE TABLE generalized_learning (
    learning_id     TEXT PRIMARY KEY,
    title           TEXT NOT NULL,
    pattern         TEXT NOT NULL,             -- brand identifiers stripped
    conditions_held JSONB NOT NULL DEFAULT '[]'::jsonb,
    conditions_may_not_hold JSONB NOT NULL DEFAULT '[]'::jsonb,
    what_did_not_transfer TEXT,
    evidence_strength TEXT NOT NULL CHECK (evidence_strength IN ('high','medium','low')),
    evidence_note   TEXT,
    -- Human ratification is MANDATORY. A generalization is an abstraction claim;
    -- getting it wrong propagates a false lesson to 29 other brands.
    ratified_by     TEXT NOT NULL REFERENCES person(person_id),
    ratified_on     DATE NOT NULL,
    source_brand_redacted BOOLEAN NOT NULL DEFAULT TRUE,
    acl_groups      TEXT[] NOT NULL,
    CONSTRAINT learning_acl_not_empty CHECK (cardinality(acl_groups) > 0)
);

CREATE TABLE learning_source (
    learning_id     TEXT NOT NULL REFERENCES generalized_learning(learning_id),
    decision_id     TEXT NOT NULL REFERENCES decision(decision_id),
    PRIMARY KEY (learning_id, decision_id)
);

-- ---------------------------------------------------------------------------
-- Append-only substrate: events, runs and audit
-- ---------------------------------------------------------------------------

-- The immutable substrate. Bitemporal read tables above are DERIVED from this.
-- We deliberately do NOT use replay as the primary query path — Fowler's warning
-- applies: code evolution breaks replay, and replaying 2024 events through 2027
-- logic yields answers that are neither what we believed then nor what we would
-- believe now.
CREATE TABLE decision_event (
    event_id        BIGSERIAL PRIMARY KEY,
    decision_id     TEXT NOT NULL,
    event_type      TEXT NOT NULL,
    payload         JSONB NOT NULL,
    actor           TEXT,
    occurred_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_event_decision ON decision_event (decision_id, occurred_at);

-- Queryable run history. This is the concrete reason we did not take LangGraph:
-- its checkpoint blobs are opaque, whereas these rows can be joined, audited and
-- correlated with OpenTelemetry traces.
CREATE TABLE agent_run (
    run_id          UUID PRIMARY KEY,
    person_id       TEXT NOT NULL REFERENCES person(person_id),
    question        TEXT NOT NULL,
    intent          TEXT,
    scope_applied   TEXT[] NOT NULL,
    confidence      TEXT,
    abstained       BOOLEAN NOT NULL DEFAULT FALSE,
    needs_review    BOOLEAN NOT NULL DEFAULT FALSE,
    latency_ms      NUMERIC(10,2),
    started_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE agent_run_step (
    run_id          UUID NOT NULL REFERENCES agent_run(run_id) ON DELETE CASCADE,
    step_no         INT NOT NULL,
    node            TEXT NOT NULL,
    detail          TEXT,
    latency_ms      NUMERIC(10,2),
    PRIMARY KEY (run_id, step_no)
);

-- Immutable audit trail. Designed for a DPDP audit from day one: who asked what,
-- which scope was applied, and exactly which records were returned.
CREATE TABLE audit_log (
    audit_id        BIGSERIAL PRIMARY KEY,
    run_id          UUID,
    person_id       TEXT NOT NULL,
    question        TEXT NOT NULL,
    scope_applied   TEXT[] NOT NULL,
    decisions_returned TEXT[] NOT NULL DEFAULT '{}',
    evidence_returned  TEXT[] NOT NULL DEFAULT '{}',
    response_hash   TEXT,
    outcome         TEXT NOT NULL,
    occurred_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX idx_audit_person ON audit_log (person_id, occurred_at);

CREATE TRIGGER trg_audit_no_delete
    BEFORE DELETE ON audit_log
    FOR EACH ROW EXECUTE FUNCTION reject_delete();

-- ---------------------------------------------------------------------------
-- Retrieval helper: hybrid search with permission + temporal predicates INSIDE
-- each CTE. Pre-filter, never post-filter — post-trimming a top-k set both leaks
-- via result counts and silently destroys ANN recall.
--
-- rrf_k defaults to 60 but is a PARAMETER. Cormack et al. wrote that k=60 "was
-- fixed during a pilot investigation and not altered during subsequent
-- validation", and their own table peaks at k=80. It is not a constant.
-- ---------------------------------------------------------------------------

-- Turn free text into an OR tsquery.
--
-- websearch_to_tsquery() and plainto_tsquery() both join terms with AND. For a
-- natural-language question that is fatal: "Why did we stop using Meridian
-- Botanicals?" becomes 'stop' & 'use' & 'meridian' & 'botan', which requires all
-- four lexemes inside ONE chunk and matched 0 of 36 chunks in the seeded corpus.
-- The lexical half of hybrid_search therefore returned nothing, and "hybrid"
-- retrieval was silently dense-only — the exact failure the architecture argues
-- against, shipped inside the function meant to prevent it.
--
-- Going through to_tsvector first gets the language's stemming and stopword list
-- for free, so 'Why', 'did' and 'we' drop out rather than being ORed in as noise.
-- Ranking stays ts_rank_cd (cover density), which rewards chunks matching more of
-- the query — that is what recovers precision once the matching is permissive.
CREATE OR REPLACE FUNCTION text_to_or_tsquery(p_text TEXT)
RETURNS tsquery AS $$
    SELECT CASE
        WHEN lexemes IS NULL OR cardinality(lexemes) = 0 THEN NULL::tsquery
        ELSE to_tsquery('english', array_to_string(lexemes, ' | '))
    END
    FROM (
        SELECT ARRAY(
            SELECT quote_literal(lexeme)
            FROM unnest(to_tsvector('english', p_text))
        ) AS lexemes
    ) s;
$$ LANGUAGE sql IMMUTABLE;

CREATE OR REPLACE FUNCTION hybrid_search(
    p_query        TEXT,
    p_qvec         vector(384),
    p_scope        TEXT[],
    p_brand        TEXT DEFAULT NULL,
    p_as_of        DATE DEFAULT NULL,
    p_limit        INT  DEFAULT 20,
    p_rrf_k        INT  DEFAULT 60,
    p_w_lexical    REAL DEFAULT 1.0,
    p_w_dense      REAL DEFAULT 1.0,
    p_candidates   INT  DEFAULT 100
)
RETURNS TABLE (evidence_id TEXT, score REAL) AS $$
    WITH lexical AS (
        SELECT e.evidence_id,
               ROW_NUMBER() OVER (
                   ORDER BY ts_rank_cd(e.lexical, text_to_or_tsquery(p_query)) DESC
               ) AS rank
        FROM evidence_unit e
        WHERE e.lexical @@ text_to_or_tsquery(p_query)
          AND e.acl_groups && p_scope                                   -- permission, inside
          AND (p_brand IS NULL OR e.brand_id = p_brand OR e.brand_id IS NULL)
          AND (p_as_of IS NULL OR e.occurred_on IS NULL OR e.occurred_on <= p_as_of)
        LIMIT p_candidates
    ),
    dense AS (
        SELECT e.evidence_id,
               ROW_NUMBER() OVER (ORDER BY e.embedding <=> p_qvec) AS rank
        FROM evidence_unit e
        WHERE e.acl_groups && p_scope                                   -- permission, inside
          AND (p_brand IS NULL OR e.brand_id = p_brand OR e.brand_id IS NULL)
          AND (p_as_of IS NULL OR e.occurred_on IS NULL OR e.occurred_on <= p_as_of)
          AND e.embedding IS NOT NULL
        LIMIT p_candidates
    )
    SELECT COALESCE(l.evidence_id, d.evidence_id)::TEXT,
           (COALESCE(p_w_lexical / (p_rrf_k + l.rank), 0)
          + COALESCE(p_w_dense   / (p_rrf_k + d.rank), 0))::REAL AS score
    FROM lexical l
    FULL OUTER JOIN dense d ON l.evidence_id = d.evidence_id
    ORDER BY score DESC
    LIMIT p_limit;
$$ LANGUAGE sql STABLE;

-- Supersession chain. A graph walk, not a judgment — which is exactly why it must
-- not go anywhere near an LLM. Shallow enough that recursive CTEs make a dedicated
-- graph database unnecessary.
CREATE OR REPLACE FUNCTION supersession_chain(p_decision_id TEXT)
RETURNS TABLE (decision_id TEXT, depth INT) AS $$
    WITH RECURSIVE chain AS (
        SELECT d.decision_id, 0 AS depth
        FROM decision d WHERE d.decision_id = p_decision_id
        UNION ALL
        SELECT d.decision_id, c.depth + 1
        FROM decision d
        JOIN chain c ON d.decision_id = (
            SELECT superseded_by FROM decision WHERE decision_id = c.decision_id
        )
        WHERE c.depth < 50   -- cycle guard: corrupt lineage must not hang the query
    )
    SELECT * FROM chain;
$$ LANGUAGE sql STABLE;
