# Every figure on screen, and where it comes from

"Primary" means it was read on Anthropic's own page. "Secondary" means Anthropic published it in a chart image or system card
that could not be opened from the build machine, so it was confirmed through independent reports.

| On screen | Claim | Type | Confirmed by |
|---|---|---|---|
| Mar 14, 2023 | Claude released | date | primary: anthropic.com/news/introducing-claude |
| 9,000 → 100,000 | context window, May 11, 2023 | capability | primary: anthropic.com/news/100k-context-windows |
| 56.0 → 71.2 % | Codex HumanEval, Claude 2 (Jul 11, 2023) | benchmark | primary: anthropic.com/news/claude-2 |
| 200,000, over 500 pages | Claude 2.1 (Nov 21, 2023) | capability | primary: anthropic.com/news/claude-2-1 |
| Haiku, Sonnet, Opus; vision | Claude 3 (Mar 4, 2024) | capability | primary: anthropic.com/news/claude-3-family |
| > 99 % | Needle in a Haystack recall, Claude 3 Opus ("surpassing 99% accuracy") | benchmark | primary: anthropic.com/news/claude-3-family |
| 33.4 → 49.0 % | SWE-bench Verified, 3.5 Sonnet, June → October 2024 version | benchmark | primary: anthropic.com/news/3-5-models-and-computer-use |
| Computer use, public beta | Oct 22, 2024 | capability | primary: same page |
| First hybrid reasoning model | Claude 3.7 Sonnet (Feb 24, 2025) | Anthropic's description | primary: anthropic.com/news/claude-3-7-sonnet |
| 7 hours | independent refactor run by Rakuten with Opus 4 | customer report, not a benchmark | primary: anthropic.com/news/claude-4 |
| 30+ hours | "we've observed it maintaining focus for more than 30 hours", Sonnet 4.5 | Anthropic observation, not a benchmark | primary: anthropic.com/news/claude-sonnet-4-5 |
| 1,000,000 | Opus 4.6 context window, beta (Feb 5, 2026) | capability | primary: anthropic.com/news/claude-opus-4-6 |
| 62.3 % | SWE-bench Verified, 3.7 Sonnet (standard scaffold) | benchmark | secondary |
| 72.5 % | Opus 4 | benchmark | primary: anthropic.com/news/claude-4 |
| 77.2 % | Sonnet 4.5 | benchmark | primary: anthropic.com/news/claude-sonnet-4-5 |
| 80.9 % | Opus 4.5 | benchmark | secondary |
| 87.6 % | Opus 4.7 | benchmark | secondary |
| 95.0 % | Fable 5 | benchmark | secondary |
| $1.00 → $0.10 | input price per million tokens, Haiku 4.5 → 5.5, prompts up to 100K | price | primary: anthropic.com/news/claude-haiku-5-5 |
| 47.3 → 57.6 | FrontierCode 2.0 Main, Opus 5.5 → 5.6 (xhigh effort) | benchmark | primary: anthropic.com/news/claude-opus-5-6 |
| 27.0 → 63.0 | AutomationBench 1.5 | benchmark | primary: same table |
| 39.4 → 82.2 | RoboDojo Sim (Anthropic's own runs) | benchmark | primary: same table |
| 65.3 → 91.4 | BenchCAD 2.1, with tools | benchmark | primary: same table |
| 58.7 → 79.3 | Terminal-Bench-Science 0.1 | benchmark | primary: same table |
| Dec 21, 2026 | Claude Opus 5.6, newest Opus at time of making | date | primary: same page |

Notes
- The dial, staircase, token field, road and hundred-slab scenes are drawn to scale from these numbers (true zero baselines, true tile counts, true dates).
- SWE-bench Verified scores were published over two years with differing scaffolds and settings, so read them as reported results, not one controlled run.
- The drum and the road show the major releases; restricted Mythos models, Claude Instant and the 3.5 Sonnet upgrade are not separate stones.
