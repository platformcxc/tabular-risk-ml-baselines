-- Generic data-quality checks for a risk-label table.
-- Replace table/column names in an authorized analytics environment.
-- These queries contain no real data.

-- 1. Duplicate primary keys
SELECT id, COUNT(*) AS cnt
FROM risk_records
GROUP BY id
HAVING COUNT(*) > 1;

-- 2. Missing required fields
SELECT
    SUM(CASE WHEN id IS NULL OR id = '' THEN 1 ELSE 0 END) AS missing_id,
    SUM(CASE WHEN label IS NULL OR label = '' THEN 1 ELSE 0 END) AS missing_label,
    SUM(CASE WHEN split IS NULL OR split = '' THEN 1 ELSE 0 END) AS missing_split,
    SUM(CASE WHEN note IS NULL THEN 1 ELSE 0 END) AS missing_note
FROM risk_records;

-- 3. Label and split distribution
SELECT split, label, COUNT(*) AS cnt
FROM risk_records
GROUP BY split, label
ORDER BY split, label;

-- 4. Lexicon overlap among positive-labeled notes.
-- This is note/term lexical overlap, NOT model recall.
WITH positive_notes AS (
    SELECT id, LOWER(note) AS note_text
    FROM risk_records
    WHERE label = 'risk'
)
SELECT COUNT(*) AS positive_rows,
       SUM(CASE WHEN note_text LIKE '%example-term%' THEN 1 ELSE 0 END) AS term_matched_rows,
       1.0 * SUM(CASE WHEN note_text LIKE '%example-term%' THEN 1 ELSE 0 END)
           / NULLIF(COUNT(*), 0) AS note_overlap_rate
FROM positive_notes;
