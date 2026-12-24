# Every figure on screen, and where it comes from

"Primary" means it was read on Anthropic's own page. "Secondary" means Anthropic published it in a chart image or system card
that could not be opened from the build machine, so it was confirmed through independent reports.

| On screen | Claim | Type | Confirmed by |
|---|---|---|---|
| Mar 14, 2023 | Claude released | date | primary: anthropic.com/news/introducing-claude |
| 9,000 → 100,000, "a whole novel" | context window, May 11, 2023; Anthropic's example was The Great Gatsby | capability | primary: anthropic.com/news/100k-context-windows |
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
| Beats Opus 5.5 on all 11 tests; same price | Opus 5.6 is higher on every one of the 11 rows of the launch table | benchmark, price | primary: anthropic.com/news/claude-opus-5-6 (Dec 21, 2026) |
| Working computer in 10 minutes, 3 of 5 tries | "managed to build a working (if slow) virtual computer in three out of five attempts" | Anthropic's own test | primary: same page |
| $4 vs $8 | input price per million tokens, Opus 5.6 vs GPT-6.3 Astra (output $20 vs $40) | price | Opus: Anthropic; Astra: several price trackers quoting OpenAI, whose own page could not be opened from the build machine. Astra costs more above 272K input tokens |

## Opus 5.6 vs GPT-6.3 Astra (all primary: Anthropic's launch table)

| On screen | Test | Opus 5.6 | GPT-6.3 Astra |
|---|---|---|---|
| Coding | FrontierCode 2.0 Main (Opus at xhigh effort) | 57.6% | 44.1% |
| Terminal work | Terminal-Bench 4.1 | 73.0% | 67.3% |
| Science research | Terminal-Bench-Science 0.1 | 79.3% | 78.9% |
| Legal work | Harvey LAB 2.0 (Elo) | 2219 | 1996 |
| Overall intelligence | Artificial Analysis Intelligence Index v5.1 | 65 | 61 |
| Business workflows | AutomationBench 1.5 | 63.0% | 45.0% |
| Healthcare | HealthBench Professional | 76.7% | 72.0% |
| Robotics | RoboDojo Sim (Anthropic's own runs) | 82.2% | 75.5% |

"8 out of 8" means these eight rows, the ones in Anthropic's table with a score for both models. It is not a claim about every
benchmark: outside reports have Astra ahead on some others (ARC-AGI-3 at maximum effort, for example), and a narrower coding gap in
Artificial Analysis's own FrontierCode run. Gemini 4 Neon, not shown, leads AutomationBench with 71.0%.

## Quotes and the song

| On screen | What it is | Where it was checked |
|---|---|---|
| "Defenders finally have a chance to win, decisively." Bobby Holley, Firefox CTO, on Claude Mythos Preview, April 2026 | From Mozilla's post "The zero-days are numbered" (Firefox 150) | Mozilla's blog could not be opened from the build machine; same wording in PC Gamer's headline and on simonwillison.net (search results) |
| 271 security bugs found, all fixed | Firefox 150 "includes fixes for 271 vulnerabilities identified during this initial evaluation" with an early Claude Mythos Preview | Same post, reported by SecurityWeek, Help Net Security and others. Few were given their own CVE, and Holley also said a top human researcher could have found each of them |
| "Claude Opus 5.6 found new security bugs in Firefox code we had already extensively scanned." Christian Holler, Principal Engineer, Mozilla | Customer quote, first sentence, unedited | primary: anthropic.com/news/claude-opus-5-6 |
| 3,466,260 numbers | samples in the 78.6 seconds used, at 44,100 a second, both channels mixed to one | measured from the track |
| the opening bars, the landscape, the twelve closing rays | loudness and frequency content of the track itself (`song_data.npz`) | measured from the track |

The people quoted did not take part in this film and have not endorsed it.

Notes
- The dial, staircase, towers, price stacks and the globe's 271 panels are drawn to scale from these numbers (true zero baselines, true tile counts, true dates).
- SWE-bench Verified scores were published over two years with differing scaffolds and settings, so read them as reported results, not one controlled run.
- The Harvey LAB towers are drawn from an Elo of zero, which is a drawing choice: Elo has no natural zero.
- The drum shows general releases from April to November 2026; restricted Mythos models are left out.
