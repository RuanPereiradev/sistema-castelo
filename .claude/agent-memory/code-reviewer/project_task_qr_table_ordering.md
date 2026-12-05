---
name: task-qr-table-ordering-review
description: Task qr-table-ordering round-1 backend review 2026-10-21: locks verified sound; EXPIRED vs NOT_PENDING depends on job timing; internal ids leak in public error detail
metadata:
  type: project
---

Round 1 of `task/qr-table-ordering` (worktree `../castel-qr-ordering`, uncommitted, 2026-10-21).
Decisions #1–#36 in `docs/decisions/task-qr-table-ordering.md`; #27 (V13 renumbering), #30 (422),
#35 (names off glossary) still await Ruan.

**Verified sound, do not redo unless touched:**
- Submit = lock overdue PENDING of the table FOR UPDATE (predicate re-evaluated after wait, so a
  row confirmed meanwhile drops out) -> expire + saveAndFlush -> insert + saveAndFlush; partial
  unique index translated to ALREADY_PENDING. Two phones: second waits on the index, gets 409.
- Confirm/reject lock the request FOR UPDATE before loading it; `now` is read after the lock.
  Confirm reads only the tab id (#36), then TabService.open/addItem under FOR KEY SHARE. No lock
  cycle with close (tab FOR UPDATE never touches the request) or with the job (`order by id for update`).
- Two `TaskScheduler` beans: `@Scheduled` falls back to the bean named `taskScheduler`; the broker
  keeps `messageBrokerTaskScheduler` by qualifier. Boot's scheduling auto-config backs off.
- Method-level `@PreAuthorize` on the two GETs of TabController overrides the class rule (Security 7).

**Found (recheck in round 2):** stored-EXPIRED request answers NOT_PENDING, window-EXPIRED answers
EXPIRED (same late confirm, two codes by job timing); public 409 details carry the internal dining
table id (`GlobalExceptionHandler` puts `getMessage()` in `detail`); `expire()` throws a bare
IllegalStateException guarded only by nanos-vs-micros agreement between Java and Postgres; job runs
in every `@SpringBootTest` with no off switch; `docs/schema-banco-de-dados.md` §3 numbering already
stale vs `MIGRATIONS.md`.

**How to apply:** for any public route, grep the exception messages it can raise: the handler
publishes `detail` verbatim, so "no internal id" must hold for exception text too.
