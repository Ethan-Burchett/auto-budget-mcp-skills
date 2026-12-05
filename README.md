# Eth YNAB Tools for Codex

Use a receipt photo or PDF to match a charge in **Joint Budget - Current**.
Codex proposes categories, item notes, and any roommate share, then asks you to
approve the exact change before saving it. The plugin also handles Amazon
purchases and helps review recent uncategorized transactions.

## First-time setup on a Mac

1. **Check the shared plan.** Sign in to YNAB with your own account and confirm
   you can open **Joint Budget - Current**. If it isn't there, have the plan
   owner share it with you through [YNAB Together][together].
2. For Amazon Orders, install [uv][uv].
3. Eth YNAB Tools includes the [official hosted YNAB MCP server](https://api.ynab.com/#mcp).
   After installation, authorize the plugin’s YNAB connection through OAuth
   with the account that owns or shares the selected plan. Grant write access
   to save approved previews.
4. **Install the plugin.** Open this repository folder as a project in
   Codex desktop. Restart the app if needed. In **Plugins**, choose the
   **Household Tools** source, then install **Eth YNAB Tools**. Start a new
   Codex chat in the project.
5. **Check access.** In that chat, ask: “Using Eth YNAB Tools, check whether
   my YNAB connection can see Joint Budget - Current. List only the matching
   plan name.” Opening the plan in YNAB checks sharing. Seeing it here checks
   the API access your connection has.

   If the marketplace is missing, use the Codex CLI if installed. From this
   repository's folder, run these commands and restart the desktop app:

   ```sh
   codex plugin marketplace add .
   codex plugin add eth-ynab-tools@household-tools
   ```

   When installing from GitHub, use
   `Ethan-Burchett/auto-budget-mcp-skills` in place of `.` once your computer
   has access to the repo. See the
   [Codex marketplace documentation][marketplace] for details.

Use `eth-ynab-tools:auto-budget` to run the plugin's uncategorized transaction review.

## Configure roommate rules

To use automatic roommate splits, copy [roommate.example.md](roommate.example.md)
to your local rules file and edit it for your household.

```sh
mkdir -p ~/.config/auto-budget
cp roommate.example.md ~/.config/auto-budget/roommate.md
```

Receipt, grocery, Amazon, and auto-budget all use this file. Without it, the
skills still propose categories and memos. You can still request a split for
a specific transaction.

## Reconcile a receipt

Add a clear receipt photo or PDF in a Codex chat and send:

> Use `$receipt-budget` to reconcile this receipt in Joint Budget - Current.
> Show me the match and proposed split.

Use `$grocery-budget` if you prefer a grocery-specific entry point. If the
receipt date and the posted date differ, Codex asks you to confirm the match.
If the charge has not imported, wait for it to show up in YNAB and try again.

After you approve the exact receipt preview, Codex saves and verifies the
change, including any linked roommate transfer. Saving requires write access
on the official YNAB connection.

## Review Amazon purchases or uncategorized charges

- For Amazon, ask Codex to sign you in to the bundled Amazon Orders connector.
  Complete the sign-in on Amazon's page in the browser. Then say “Use
  `$amazon-budget` to review my latest Amazon charges in Joint Budget -
  Current.” If Amazon expires your session, repeat the browser sign-in.
- For other transactions, say “Use `$auto-budget` to review my ten latest
  eligible uncategorized charges.”

## Troubleshooting and maintenance

- For missing plans or expired access, reconnect the plugin’s YNAB account.
- Receipt categorization lives in [receipt-budget](plugins/auto-budget/skills/receipt-budget/SKILL.md).
  The household split example lives in [roommate.example.md](roommate.example.md).
  Pantry and grocery receipts use the same rules. Amazon and auto-budget have
  workflow-specific instructions in their own skill folders.
- Keep the repository private if publishing to GitHub. It contains household
  category and split rules. Commit the plugin files and documentation, and
  keep tokens, Amazon sessions, and receipt photos outside Git.

[together]: https://support.ynab.com/en_us/ynab-together-B1nS78Cki
[uv]: https://docs.astral.sh/uv/getting-started/installation/
[marketplace]: https://developers.openai.com/plugins/build/plugins#add-a-marketplace-from-the-cli
