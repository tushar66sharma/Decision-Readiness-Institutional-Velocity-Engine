-- Verification that the PostgreSQL 18 schema enforces what the proposal claims.
--
-- Each block attempts an ILLEGAL write and expects the database to REJECT it.
-- "Temporal integrity is a database guarantee" is only worth claiming if the
-- guarantee is demonstrated, so this file demonstrates it.
--
-- NOTE ON SAVEPOINTS: in PostgreSQL, one error inside a transaction aborts every
-- subsequent statement until rollback. Each negative test is therefore wrapped in
-- its own SAVEPOINT and rolled back to it, so the tests are independent.
--
-- Run:
--   docker exec -i prototype-db-1 psql -U think9 -d think9 -f - < db/verify_constraints.sql

\set ON_ERROR_STOP off
\pset pager off
\set QUIET on

BEGIN;

INSERT INTO person (person_id, name, role, scope)
VALUES ('p_test', 'Test Approver', 'Head of Sourcing', 'portfolio') ON CONFLICT DO NOTHING;
INSERT INTO brand (brand_id, name) VALUES ('vanya', 'Vanya') ON CONFLICT DO NOTHING;
-- Domain 'ctest' isolates this fixture from any seeded decisions. Using
-- vanya:sourcing here would collide with the real dec_001/dec_002 ranges — which is
-- the constraint working correctly, but it would make this file depend on an empty
-- database. It now runs against a seeded one.

INSERT INTO decision (
    decision_id, brand_id, domain, title, decision, rationale,
    approver_id, decided_on, valid_range, status, sensitivity, acl_groups
) VALUES (
    'test_001', 'vanya', 'ctest',
    'Contract Meridian Botanicals',
    'Contract Meridian as primary extract supplier.',
    'Lowest unit cost of three candidates.',
    'p_test', '2024-11-08',
    tstzrange('2024-11-15', '2025-10-01', '[)'),
    'active', 'brand_confidential', ARRAY['g_sourcing']
);
\set QUIET off

\echo '=================================================================='
\echo ' TEST 1  overlapping valid_range, same scope  -> must be REJECTED'
\echo '=================================================================='
SAVEPOINT s1;
INSERT INTO decision (
    decision_id, brand_id, domain, title, decision, rationale,
    approver_id, decided_on, valid_range, status, sensitivity, acl_groups
) VALUES (
    'test_002', 'vanya', 'ctest', 'Conflicting record',
    'Contract someone else.', 'Overlaps test_001.',
    'p_test', '2025-06-01',
    tstzrange('2025-06-01', '2026-01-01', '[)'),
    'active', 'brand_confidential', ARRAY['g_sourcing']
);
ROLLBACK TO SAVEPOINT s1;

\echo ''
\echo '=================================================================='
\echo ' TEST 2  adjacent range [) , no overlap        -> must be ACCEPTED'
\echo '=================================================================='
SAVEPOINT s2;
INSERT INTO decision (
    decision_id, brand_id, domain, title, decision, rationale,
    approver_id, decided_on, valid_range, status, sensitivity, acl_groups
) VALUES (
    'test_003', 'vanya', 'ctest', 'Contract Kaveri Naturals',
    'Discontinue Meridian; contract Kaveri.',
    'Lead time drifted from 21 to 45 days.',
    'p_test', '2025-09-12',
    tstzrange('2025-10-01', NULL, '[)'),
    'active', 'brand_confidential', ARRAY['g_sourcing']
);
RELEASE SAVEPOINT s2;

\echo ''
\echo '=================================================================='
\echo ' TEST 3  semantic UPDATE (rewrite rationale)   -> must be REJECTED'
\echo '=================================================================='
SAVEPOINT s3;
UPDATE decision SET rationale = 'rewritten history' WHERE decision_id = 'test_001';
ROLLBACK TO SAVEPOINT s3;

\echo ''
\echo '=================================================================='
\echo ' TEST 4  DELETE a decision                     -> must be REJECTED'
\echo '=================================================================='
SAVEPOINT s4;
DELETE FROM decision WHERE decision_id = 'test_001';
ROLLBACK TO SAVEPOINT s4;

\echo ''
\echo '=================================================================='
\echo ' TEST 5  status/outcome UPDATE                 -> must be ALLOWED'
\echo '=================================================================='
SAVEPOINT s5;
UPDATE decision
   SET status = 'superseded', superseded_by = 'test_003',
       actual_outcome = 'Lead time reached 45 days; stockout followed.'
 WHERE decision_id = 'test_001';
RELEASE SAVEPOINT s5;

\echo ''
\echo '=================================================================='
\echo ' TEST 6  empty ACL array (fail closed)         -> must be REJECTED'
\echo '=================================================================='
SAVEPOINT s6;
INSERT INTO decision (
    decision_id, brand_id, domain, title, decision, rationale,
    approver_id, decided_on, valid_range, status, sensitivity, acl_groups
) VALUES (
    'test_004', 'vanya', 'ctest', 'No ACL', 'x', 'y',
    'p_test', '2026-01-01', tstzrange('2026-01-01', NULL, '[)'),
    'active', 'public_internal', ARRAY[]::text[]
);
ROLLBACK TO SAVEPOINT s6;

\echo ''
\echo '=================================================================='
\echo ' TEST 7  DELETE from audit_log                 -> must be REJECTED'
\echo '=================================================================='
SAVEPOINT s7;
INSERT INTO audit_log (person_id, question, scope_applied, outcome)
VALUES ('p_test', 'test question', ARRAY['g_sourcing'], 'ok');
DELETE FROM audit_log WHERE person_id = 'p_test';
ROLLBACK TO SAVEPOINT s7;

\echo ''
\echo '=================================================================='
\echo ' TEST 8  pgvector cosine distance, orthogonal  -> expect 1.0000'
\echo '=================================================================='
SELECT round((('[1,0,0]'::vector) <=> ('[0,1,0]'::vector))::numeric, 4) AS cosine_distance;

\echo ''
\echo '=================================================================='
\echo ' TEST 9  recursive lineage  -> expect test_001 -> test_003'
\echo '=================================================================='
SELECT string_agg(decision_id, ' -> ' ORDER BY depth) AS supersession_chain
FROM supersession_chain('test_001');

\echo ''
\echo '=================================================================='
\echo ' TEST 10 hybrid_search function exists and is callable'
\echo '=================================================================='
SELECT count(*) AS hybrid_search_rows
FROM hybrid_search('supplier lead time'::text, NULL::vector, ARRAY['g_sourcing']::text[]);

ROLLBACK;
