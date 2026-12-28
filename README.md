# claude-usage-dashboard

A Claude Code plugin that shows how many tokens you've used and what they would cost at API prices.

![The dashboard, showing a running total over time](screenshot.png)

*Made-up numbers.*

## Install

In Claude Code:

```
/plugin marketplace add PonchoCodes/claude-usage-dashboard
/plugin install usage-dashboard@usage-dashboard
/reload-plugins
```

You need Python 3.

## Use

```
/usage-dashboard:dashboard
```

Or ask Claude, "how many tokens have I used?" The page opens in your browser and is saved at `~/claude-usage/index.html`. Run it again whenever you want fresh numbers.

You get your running total, each day, each model, and how much caching saved.

## Good to know

- **The dollar amount isn't your bill.** It's what the same tokens would cost through the Claude API. For your plan's limits, type `/usage`.
- **It covers one computer.** The numbers come from the Claude Code logs on it.
- **Claude Code deletes logs after 30 days by default**, so older days drop off. The plugin offers to keep them longer and asks before changing anything.
- **Prices were checked on December 27, 2026.** They're in [`scripts/prices.json`](scripts/prices.json). Models without a price are left out, and the page says so.

## Privacy

The script reads your logs on your computer and sends nothing anywhere. The page contains daily totals and model names, never your conversations. It loads its fonts from Google.

## Tests

```
python3 tests/test_all.py
```

MIT license. Made by [Alfonso Gonzalez-Cano](https://github.com/PonchoCodes). Not affiliated with Anthropic.
