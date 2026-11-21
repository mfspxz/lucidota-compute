# DeepSeek API pricing — verified against official docs (2026-10-09)

Source: https://api-docs.deepseek.com/quick_start/pricing — read 2026-10-09 18:55 PDT.
Corroborated by 6 independent secondary sources (devtk.ai, cabina.ai, yottalabs.ai,
analyticsmadesimple.com [checked Oct 7 2026], media.bigdomain.my citing the DeepSeek
V4.1 release note, github.com/realwof/deepseek-peak-tray-indicator quoting the same
official page). All converge on the same windows and prices.

## Correction vs prior belief (tracking goal_2154de616dc0)

The tracked secondary-source claim was: "off-peak windows (Vancouver: Sun–Thu
18:00–21:00 and 23:00–03:00 reportedly 50% off)". **That is INVERTED.** Those are
the PEAK windows (full price), not off-peak. The old 2025-era off-peak program
(daily 16:30–00:30 UTC, 50% V3 / 75% R1) ENDED 2025-09-05. The current V4
peak/off-peak regime took effect 2026-08-17; weekends-all-off-peak since 2026-08-23.

## Official rate card (USD per 1M tokens)

| Model | Input cache-hit | Input cache-miss | Output |
|---|---|---|---|
| `deepseek-flash` (V4.1-Flash), off-peak | $0.003 | $0.15 | $0.60 |
| `deepseek-flash` (V4.1-Flash), peak | $0.006 | $0.30 | $1.20 |
| `deepseek-v4-pro`, off-peak | $0.022 | $0.66 | $1.98 |
| `deepseek-v4-pro`, peak | $0.044 | $1.32 | $3.96 |

- Off-peak = exactly half of peak. Peak = 2x off-peak.
- Model details: 1M context, 384K max output, thinking + non-thinking modes,
  JSON output, tool calls, Responses API, OpenAI + Anthropic endpoints.
- `deepseek-flash` reads images (Vision); `deepseek-v4-pro` text-only.
- Legacy names `deepseek-v4-flash`, `deepseek-v4-flash-vision-exp` still accepted —
  served by V4.1-Flash, billed at Flash price.
- Concurrency: flash 2500, pro 500.
- Fees deduct from topped-up balance or granted balance (granted first).
- "Product prices may vary and DeepSeek reserves the right to adjust them."
  This check is a snapshot; re-verify before cost-critical automation.

## Windows — official (UTC) and converted to Vancouver (PDT = UTC-7)

- **Peak:** 01:00–04:00 and 06:00–10:00 UTC, **Monday–Friday only**,
  excluding Chinese public holidays.
- **Off-peak:** all other hours, including **all weekends in full** and Chinese
  public holidays in full.
- In PDT (weekdays): peak = **18:00–21:00** and **23:00–02:00** (overnight into
  the next day). Everything else half price.
- Weekend example: Sat Oct 10 + Sun Oct 11 2026 = **100% off-peak, all day**.

## Router recommendation

- Deferrable DeepSeek generation jobs: run outside 18:00–21:00 and 23:00–02:00
  PDT on weekdays, or any time on weekends — half price.
- Cache-hit input is ~2% of the standard rate ($0.003/$0.022 per 1M off-peak) —
  repeat-prompt / long-context workloads should maximize prompt-cache reuse.
- As of 2026-10-09 18:55 PDT: currently IN peak window 1 (until 21:00 PDT).
  Cheap again 21:00–23:00 tonight, then peak 23:00–02:00, then cheap from
  02:00 Saturday onward for the whole weekend.
