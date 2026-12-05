---
name: task-folio-adjustment-idempotency-review
description: Round-1 review 2026-11-11 of Idempotency-Key on folio adjustments: replay/locks verified sound; DB-race path untested; NOT VALID check blocks any UPDATE of legacy adjustment rows (probed)
metadata:
  type: project
---

`task/folio-adjustment-idempotency` (worktree `../castel-adjust-idem`, V16; V15 belongs to
no-preparation-items, which also registers V16 in MIGRATIONS.md). Decisions #1–#7 all "DEV".
Front sends the key only in FE4 (#44) — merge order dependency.

**Verified sound, do not redo unless touched:** same-folio double retry serialized by folio FOR
UPDATE (charges fetched by subselect after the lock, so the retry sees the committed adjustment);
replay before requireOpen (works on closed folio); trim consistent between BoundedText and matches;
Money normalized to scale 2 so amount equality is safe; charges are never UPDATEd by code
(reversedBy is @Transient), so the NOT VALID check is inert today.

**Open in round 1:** no concurrency test for two folios racing the same key (uk_charge_idempotency →
IDEMPOTENCY_KEY_REUSED mapping has zero coverage; payment has one in FolioConcurrencyIntegrationTest);
decision log lacks "Limitações conhecidas e aceitas" section.

**Probe recipe (reusable):** NOT VALID check semantics in a rolled-back temp table:
`docker exec -i castel-postgres-dev sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"'` with
BEGIN/CREATE TEMP TABLE/SAVEPOINT/ROLLBACK. Confirmed: UPDATE of a legacy row fails the NOT VALID
check; ALTER COLUMN TYPE keeps convalidated=f (no revalidation).

**How to apply:** any future migration that UPDATEs `charge` broadly must exclude legacy keyless
ADJUSTMENT rows or backfill a key first, or it fails at deploy.
