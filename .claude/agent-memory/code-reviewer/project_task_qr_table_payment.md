---
name: task-qr-table-payment-review
description: Task qr-table-payment reviews 2026-10-22 (rounds 1-2): folio invariant verified on every path incl. partial units; expiry job multi-tab lock still open; counter refund desyncs request; split groups break with frozen shares
metadata:
  type: project
---

`task/qr-table-payment` (worktree `../castel-qr-ordering`, uncommitted, base 1ff5aa9). Decisions
#1–#47 in `docs/decisions/task-qr-table-payment.md`; #24/#25/#29 approved by Ruan ("pode seguir com
suas recomendações"). Build: copy to `target/review-copy` and `./mvnw -o verify` (never install;
never stop Ruan's 8080). Test agent works in parallel and its `clean` can wipe the root `target/`.

**Verified sound, do not redo unless touched:** live folio charges = Σ confirmed parts + one closing
charge = amountDue, by construction (amountDue derived, closing reposted on confirm/refund in CLOSING);
holds for partial units (valueOf = lineTotal ÷ qty exact, UNNECESSARY safe since lineTotal =
(unit+modifiers)×qty) and includeServiceCharge=false (service on those units is dropped for good —
by design #38). With nothing paid the bill equals 3.2. Lock order request → tab FOR UPDATE → folio
consistent with KDS/cancel (KEY SHARE + item FOR UPDATE), ordering, closing, counter payment.
Billing reverse does not refuse a transiently negative balance; receive checks balance after repost.

**Still open after round 2:** `expireOverdue` locks many tabs in one tx in `findAllById` order
(round-1 finding, unfixed); Pix key stored as typed; name/city normalising to empty pass `of`;
TAB_NOT_OPEN detail leaks tab id on public submit race.
**New in round 2:** counter refund (`/api/billing/folios/{id}/payments/{pid}/refund`, no
`requireManagedByCounter`) of a phone Pix leaves request CONFIRMED + units paid forever, and the
restaurant refund then fails PaymentAlreadyRefunded; `TabBill.of` shares the whole service charge by
full-line bases, so frozen paid shares vanish from groups when bases are zero (waived/removed charge
after payment) — groups no longer add up to the total (F4); MIGRATIONS.md/schema doc still say #24
pending; scope list lacks #38–#47.

**How to apply:** any new money path on a TAB folio — check every *other* module route that can
touch the same folio (billing counter refund/reverse/close) for desync with restaurant state.
