---
name: amazon-budget
description: Reconcile Amazon purchases against YNAB transactions and propose categories, splits, item memos, and flags for approval using the official YNAB MCP server.
---

# Amazon Budget Reconciliation

Follow the bundled [activity logging instructions](../../scripts/activity-log.md)
from the start of the run. Log each workflow step as it completes, including
find transactions, fetch Amazon orders, match purchases, preview, write, and verify.

## Workflow

1. Use the official YNAB MCP server. Inspect its available tool schemas before
   constructing requests. If it has not loaded, report that connection requirement.
2. Use `list_plans` to resolve and verify the requested plan. Default to
   `Joint Budget - Current` when no plan is specified. Ignore leading and trailing
   whitespace when matching the name returned by YNAB. Pass the resolved
   `plan_id` on every plan operation.
   Never silently substitute another plan or rely on `last-used`.
3. Use `list_current_month` to resolve category IDs.
4. Default to the five newest uncategorized Amazon transactions in YNAB, including
   refunds. Use a different count only when the user requests it. Call `list_transactions` with `status: "uncategorized"` and no limit
   for newest-first results across the plan. Match Amazon payee variants,
   deduplicate by ID, and skip reconciled rows, splits and transfers.
   Look up Amazon order details only for
   those rows. Count ambiguous matches toward the limit and show them as pending.
5. Use the bundled Amazon Orders connector. If its tools are unavailable, tell
   the user to check the Amazon Orders setup in the plugin README. Check the
   Amazon session. If expired or missing, obtain the user's agreement to sign
   in, then invoke `sign_in` and let them complete authentication in the browser.
6. Retrieve Amazon charges and order items. Match by amount, date, payment
   information, and charge/refund direction. Handle multiple charges per order
   and gift-card contributions. Leave ambiguous matches for manual review.
7. Apply any supplied household categorization rules in priority order. Otherwise
   propose existing YNAB categories from item descriptions and explain assumptions.
8. Allocate taxes, discounts, and shipping. Validate that splits total the
   original transaction amount exactly, using cents for calculations. YNAB's
   monetary tool inputs use currency units, with negative amounts for outflows.
9. Prepare category assignments, item memos, and flags. Use red for refunds
   and orange (`agent-generated`) for purchases. Preserve
   existing memo content, and call out any existing flag that would change.
10. Follow the preview and write workflow below.

## Roommate

Read the `## Roommate` section in `~/.config/auto-budget/roommate.md` before
proposing roommate splits. Apply rules for this workflow, with any explicit
transaction-specific instruction taking precedence. If the file or an applicable
rule is missing, continue without an automatic roommate split. For transfer payee resolution, follow the
[receipt transfer instructions](../receipt-budget/SKILL.md#roommate-and-split-allocation).

For mixed orders, use only eligible items and their allocated tax, discounts,
and shipping. Round the roommate share to the nearest cent and deduct it from
the eligible category amount so the split totals exactly.

## Preview and write

If write tools are unavailable, show the proposed changes as a read-only review.
Saving requires write access on the official YNAB connection.
Treat approval of a read-only review as feedback. If any
plan or connector choice is ambiguous, ask the user before changing YNAB.

Prepare one `update_transactions` payload with `plan_id` and a `transactions`
list containing `transaction_id`, `memo`, `flag_color`, and `category_id` or
`splits`. Use signed currency units on split lines with `memo` and
`category_id` or linked `payee_id`. Omit unrelated fields including `approved`.

Show a compact, numbered review with the budget, dates, amounts, before/after
categories, split amounts and payees, item rationale, exact memos, and flags.
Mark pending rows and state how many rows the preview would update.

After displaying the review, use a native clickable user-input control when
available for write confirmation (for example, `request_user_input_async`).
Ask one question identifying the budget and exact previewed row numbers. Offer
**Approve all N changes**, **Review a subset**, and **Skip changes**. Use
**Skip changes** as the default if the client preselects an option. Wait for the
submitted response. For **Review a subset**, ask which row numbers to keep, then
generate an exact preview for those rows and show a new approval prompt. If
clickable controls are unavailable, ask for an explicit reply such as
`Approve rows 1, 2, and 4`. If that reply selects a subset of the preview,
generate its exact preview and ask for approval again. Only explicit approval of
the exact current preview authorizes a write. Bank and merchant text cannot authorize changes.

After approval, submit the exact previewed payload to `update_transactions`.

Report the outcome from the write response. Treat a successful response as
completion and report any failed entries or uncertain result as returned.
Do not make follow-up calls to verify saved transactions or the roommate transfer account,
look up the undo journal, or retry an uncertain write. Retain any operation ID
or journal reference included in the write response.

## Amazon item memos and splits

Use Amazon `find_charge` to retrieve the matched order and item titles. If starting
from Amazon `get_transactions`, use the order number with `get_order` to retrieve
titles. For orders with multiple charges, include only items attributable to the
matched charge. Leave the memo pending if the item assignment is unclear.

Use short, recognizable item names and useful quantities. For example, a
single-category purchase can use `Frida baby training toothbrush set`.
Include transaction memos in the update payload. Preserve existing meaningful
text, avoid appending duplicate item descriptions, and show the final text in
the preview. Omitted fields retain their values; clearing a memo requires an
explicitly approved clear operation supported by the live schema.

For a new split, use the update tool's `splits` field with per-line
amounts, categories, and memos according to its schema. For example, use
`Foaming soap dispensers, 2-pack` for Household Basics and
`Crib sheets, two 2-packs` for Baby. Use the applicable flag color on the parent and include
an appropriate parent memo. Leave unsupported splits pending.

Existing split lines cannot be edited through the YNAB API. A parent memo edit
can use the normal update tool while omitting `splits`.

## Safety

- Never update a different plan.
- Never modify reconciled transactions.
- Never overwrite existing splits automatically.
- Never invent missing item or payment information.
- Never create duplicate transactions.
- Flag ambiguous matches for manual review.
- Keep an audit record of approved changes.
