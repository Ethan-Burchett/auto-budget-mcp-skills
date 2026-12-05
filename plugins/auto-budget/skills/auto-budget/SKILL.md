---
name: auto-budget
description: Review the 4 latest uncategorized transactions in a YNAB budget, recommend categories using transaction history and receipt-budget rules, and apply only user-approved changes.
---

# Categorize recent transactions

At the start of each run, read `version` from the bundled
[plugin manifest](../../plugin.json). Before querying YNAB, show the following
bold line once in chat, replacing `{version}` with the manifest value.

**Eth YNAB Tools {version} · official YNAB · 4 transactions per batch,**

Follow the bundled [activity logging instructions](../../scripts/activity-log.md)
from the start of the run. Log each workflow step as it completes, including
select transactions, check history, preview, write, and verify.

## Select transactions

1. Default to **Joint Budget - Current** unless the user names another plan.
   Ignore surrounding whitespace in returned plan names. Use the official YNAB MCP server. Resolve with `list_plans` the selected
   plan ID once and pass its explicit `plan_id` to every
   plan operation. Inspect only the live tool schemas needed for the current
   step.
2. Call `list_transactions` with `status: "uncategorized"` and no limit
   for newest-first results across the plan. Select
   the 4 latest by transaction date, newest first. If fewer than 4 exist,
   review all available transactions. Use a consistent tie-breaker for equal
   dates.
3. Exclude reconciled and deleted transactions, linked transfers, existing splits, and
   purchases from Target or Amazon. Those merchants are handled by another
   skill. Treat common name variants as the same
   merchant. Continue past excluded transactions until you have 4 eligible
   transactions or have exhausted the uncategorized list. Never create duplicate
   transactions.

## Recommend categories

For each selected transaction, consider its payee,
memo, account, amount, date, and the budget's categorized transaction history.
Look for the same payee's past categories and memos, then compare similar
purchases and recurring spending patterns. Prefer a consistent, recent pattern
supported by transaction details. Resolve category IDs with `list_current_month` before
preparing writes.

Reuse these receipt-budget rules when the transaction details support them:

- Ordinary groceries go to Shared groceries. Clearly identified snacks and
  sweets go to Junk Food, drinks to Beverages, and alcohol to Alcohol.
- Everyday consumables go to Household Basics. Durable household goods such
  as towels, sheets, blankets, and throws go to Household Extras.
- Clothing goes to Clothing - Ethan, India Clothing, or Baby only when the
  wearer is known from transaction details or established history. Ask when
  the wearer is unclear.

A retailer name alone may cover many kinds of purchases. Do not infer item
contents, clothing wearer, or a mixed-purchase split from a broad payee alone.
When evidence is weak, show the transaction as uncertain and ask rather than
guessing. Do not change existing splits or linked transfers.

## Roommate

Read the `## Roommate` section in `~/.config/auto-budget/roommate.md` before
proposing roommate splits. Apply rules for this workflow, with any explicit
transaction-specific instruction taking precedence. If the file or an applicable
rule is missing, continue without an automatic roommate split. For transfer payee resolution, follow the
[receipt transfer instructions](../receipt-budget/SKILL.md#roommate-and-split-allocation).

## Review and approval

If write tools are unavailable, show the proposed changes as a read-only review.
Saving requires write access on the official YNAB connection.
If a write is blocked, report that it did not go through and why. If any plan
or connector choice is ambiguous, ask the user before changing YNAB.

Present one numbered list for the selected transactions. For each, show date,
payee, account, amount, proposed category or split, confidence, and a short
reason based on transaction details or budget history. Clearly mark uncertain
items and state what information is needed.

Treat clear numbered decisions on the current preview as explicit approval for
those edits and save them in the same turn. A separate save request is
unnecessary. For example:

- `1 yes` approves item 1 as shown.
- `2 Sawyer split` applies the applicable Sawyer rule to item 2.
- `3 skip` skips item 3.
- `4 flag` applies only the flag shown for item 4.
- `1 no split with Sawyer` approves the proposed category for the full amount
  when the category is clear.
- `3 India eating out` assigns item 3 to Eating Out - India.

If a reply explicitly requests a preview only, keep it read-only. Ask about
ambiguous items, such as a split whose amount or category cannot be determined.
Proceed with clear decisions in the same reply. Leave omitted, skipped, and
unresolved items untouched.

Prepare one `update_transactions` payload with `plan_id` and a `transactions`
list containing each `transaction_id` and the fields being updated. Use
`category_id` or `splits` to categorize. Use signed currency units on split lines with `memo` and
`category_id` or linked `payee_id`. Omit unrelated fields including `approved`.
Show exact amounts, categories, transfer destination, memos and flags in the
preview. Submit only edits authorized by the reply, including clear corrections
to the preview. For flag-only edits, omit category, split, and memo fields. Use
orange (`agent-generated`) for purchases and red for refunds, and call out
existing flags that would change.

After writing, read back every changed transaction and compare category,
amount, memo, flag, and split lines. Verify linked roommate transfers and their
amounts in the destination account. Report any failed or partial changes and retain
operation or journal references returned by the server.
