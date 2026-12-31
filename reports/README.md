# afm-reports

Public snapshot reports for Armaan FinMitra. **No client data here** — counts, dates and status only.
Every file starts with `last_updated:` so the agent can tell a fresh report from a stale one.

| File | What it holds | Cadence | Source |
|---|---|---|---|
| site-health.md | sitemap, indexing, Core Web Vitals, robots, llms.txt | Weekly | site-audit run |
| search-performance.md | GSC clicks, impressions, top queries + GA4 sessions | Monthly | Search Console, Analytics |
| lead-funnel.md | lead count by product, source and status | Weekly | Lead Sheet (counts only) |
| compliance-register.md | ARN, disclosure versions, consent wording, change log | On change | site pages |
| agent-register.md | which agent is attached to what, last update | On change | agent list |

## Rules
1. No name, phone number, policy number, email or address — ever. A count is fine.
2. Add `last_updated: YYYY-MM-DD` on line 1 of every report, change it when the numbers change.
3. Replace `—` placeholders with real figures; never leave an old figure in a fresh report.
4. One file = one report. Do not merge two reports into one file.
