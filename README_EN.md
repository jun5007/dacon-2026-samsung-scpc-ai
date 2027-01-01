[한국어 / Original README](README.md) | **English overview**

# 2026 Samsung SCPC AI challenge, round 1

Individual DACON entry; [competition](https://dacon.io/competitions/official/236730/overview/) · [data](https://dacon.io/competitions/official/236730/data) · [evaluation](https://dacon.io/competitions/official/236730/overview/evaluation) · [leaderboard](https://dacon.io/competitions/official/236730/leaderboard).

## Method and evaluation
Rule-based Python harness extracts consent, security and ambiguity signals, selects relevant objects and recipients, then generates structured decisions validated against JSON schema. FixedSLMClient does not call an LLM.

Historical Public round-one rank 215/640, 0.8686; Hidden score unavailable; 25 submissions. No round-two qualification or award. Eight variants were rerun on 120 archived official development questions, each reaching 0.96 (the scorer's ceiling); the best Public score on 700 tasks was 0.8686. The development answers informed rule tuning and could not distinguish variants. A new held-out selection strategy is needed.

## Reproduction
[Harness](harness.py), [data setup](data/README.md), [requirements](requirements.txt). With official data locally available, run python run_dev_authority_extension_selector.py. Static checks: python scripts/verify_portfolio.py. The saved submission was reproduced byte-for-byte in the historical recheck, not its leaderboard scoring. GPT/Codex aided development and Claude documentation. Raw data and submission files are excluded.

## Further details
The original README remains the canonical full documentation; this concise English companion preserves the verified scope and limitations. [Portfolio](https://jun5007.github.io/) · [GitHub profile](https://github.com/jun5007)
