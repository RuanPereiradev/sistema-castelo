---
name: task-no-preparation-items-review
description: Task no-preparation-items round-1 review 2026-11-11: every TabItem path verified; KDS front reloads on any station message so topic filtering is cosmetic; test cuts listed
metadata:
  type: project
---

Round 1 of `task/no-preparation-items` (worktree `../castel-no-prep`, 2026-11-11). Ruan-approved:
#1, #2, #3, #11, #12. DEV #4–#9, #13 await him.

**Verified sound, do not redo unless touched:**
- Only two TabItem factories (`soldByUnit`, `soldByWeight`), both via `Tab.addItem`; every route
  (waiter, self-service, QR confirm) goes through `TabService.addItem`, which publishes `TabItemOrdered`.
- `tab_item.requires_preparation` is `updatable=false`; `transferTo` never touches it, so transfer,
  merge and `/move` carry it by construction (the row is moved, not recreated).
- `ck_tab_item_ready` (V10) only requires `ready_at` when READY; `readyAt = orderedAt` satisfies it.
- KDS front (`useKitchenSocket.ts`) invalidates and re-GETs the whole queue on any station message,
  so a stray station message for a no-prep item is harmless; the SQL filter is what matters.
- `TabItem.isOnKitchenQueue()` has no production caller (tests only).

**Recurring:** decision log leaves a DEV row as plain `implementado` (looks approved) and does not
mark a DEV row superseded when a later Ruan decision closes it. Test:prod ran ~2.6:1 on code lines;
cut candidates were in-memory "frozen field" tests, origin-variant duplicates, event getter tests,
information_schema DDL echo, and a class-level 403. `docs/schema-banco-de-dados.md` §3 still stale.

**How to apply:** for a "frozen at order" column, the in-memory domain test cannot fail (no
reference to MenuItem); only the DB-backed test proves it. Ask for that one, cut the domain pair.
