---
name: dashboard
description: Build or refresh a dashboard of the user's Claude Code token usage and what it would cost at API prices. Use when they ask how many tokens they have used, what their usage would cost, or to set up, open, update or publish their usage dashboard. Not for plan limits, which /usage shows.
argument-hint: "[folder for the page]"
---

1. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/build.py" --open`. On Windows, use `python` if `python3` is missing. If the user named a folder, add `--out "<folder>/index.html"`. Without it the page goes to `~/claude-usage/index.html`, and a refresh replaces it.
2. If it prints `NO PRICE`, look the model up at https://platform.claude.com/docs/en/about-claude/pricing. If it is listed there, add its prices to `${CLAUDE_PLUGIN_ROOT}/scripts/prices.json`, set `checked` to today, and run step 1 again. Never guess a price. If it isn't listed, say those tokens were left out.
3. Tell the user the total tokens, the API value, the latest day and where the page is. Say that the API value is what the tokens would cost through the API, not what they paid.
4. If `Logs kept for` is 30 days or less, tell them Claude Code deletes older logs, so older days will drop off the dashboard. Offer to set `cleanupPeriodDays` to 3650 in their Claude Code `settings.json`. Change it only after a yes, and keep every other setting as it is.

The page stays on their computer. Put it online only if they ask, and first tell them it shows their daily usage totals. If you have a tool that publishes artifacts, use it, and update the same artifact next time.
