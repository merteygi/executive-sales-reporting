# Executive sales reporting

**Turnover fell 6.7%, yet profit after advertising rose 4.8%. What changed?**

The executive summary is the first block of the daily sales report. It gives managers a view of the last seven days, identifies the largest commercial drivers and flags comparisons that deserve a second look. All figures below are fictional.

![Executive summary with twelve KPI cards, a Dutch Home Shirt release comparison and three sales highlights](examples/executive-summary.svg)

[Full-size summary](examples/executive-summary.svg) · [Daily figures](data/daily.csv) · [Product results](data/input.csv) · [Selection audit](examples/results.csv)

## What I would bring to the trading meeting

**Profitability.** The business took 1,100 fewer orders. Average order value rose from €56.00 to €61.25, cushioning the turnover decline. Margin rate increased from 32% to 36%, lifting net margin by €6,720. Advertising cost rose by €2,720, leaving **€4,000 more profit after advertising**. This simplified profit measure excludes other operating expenses.

**Traffic and conversion.** Sessions grew 6.7% while analytics transactions fell from 7,020 to 6,048. Conversion fell from 3.90% to 3.15%. Check channel mix and checkout performance before drawing conclusions. Analytics transactions and store-system orders are separate measures.

**Yesterday versus the week.** Football boots generated €18,000 on Sunday, up 50% from the comparable Sunday. The seven-day daily average rose 20%, from €11,429 to €13,714. The final day was stronger than the broader trend. Sprint Pro accounted for the entire €16,000 weekly category increase in this example.

## Release timing · Dutch Home Shirt

The Netherlands collection fell from €70,000 to €30,000. The home shirt explains €38,000 of that €40,000 decrease. The weekly comparison captured a full launch week last year and only a weekend this year.

| Comparison | 2025 | 2026 | Change |
|---|---:|---:|---:|
| Launch date | 22 Dec | 26 Dec | Different weekdays |
| Days on sale in the report | 7 | 2 | −5 days |
| Weekly shirt turnover | €56,000 | €18,000 | −67.9% |
| Average per selling day | €8,000 | €9,000 | +12.5% |
| First two days after launch, including launch day | €15,000 | €18,000 | **+20.0%** |

**What would I check next?** Compare both launches after seven full selling days. The first two days were Monday and Tuesday last year and Saturday and Sunday this year. Weekday mix, availability and promotion can all affect sales. The matched comparison adds context while the reported weekly total stays unchanged.

## How the executive block is built

Production workflow: from performance monitoring to a prioritised executive summary.

![Original analytical workflow](docs/workflow.webp)

The workflow describes the original reporting design. The runnable edition covers three dimensions (category, collection and item), simplified materiality scoring, margin changes and a launch-date comparison. It does not reproduce the full production release-clustering or all business dimensions.

### Runnable example decision logic

```mermaid
flowchart TD
    A["Align seven complete days across three years"] --> B["Reconcile product and daily totals"]
    B --> C["Calculate KPI cards and daily averages"]
    B --> D["Find material changes by category, collection and item"]
    D --> E["Identify leading products and check launch timing"]
    E --> F["Rank findings and remove repeated drivers"]
    C --> G["Executive summary"]
    F --> G
    G --> H["Keep the selection audit for investigation"]
```

### KPI cards and comparisons

The twelve cards show the latest value, year-on-year movement and two historical values. Each period runs Monday through Sunday, ending 27 December 2026, 28 December 2025 or 29 December 2024. The example uses 364-day offsets to preserve weekdays. Holidays can fall on different days.

- **Totals** sum the seven daily observations. Average order value divides weekly turnover excluding VAT by orders. Margin rate divides net margin by turnover. GA conversion divides analytics transactions by sessions. Rate movements use percentage points.
- **Rolling averages** use seven complete days per series, separately within each period. The daily turnover card shows €392,000 ÷ 7 = €56,000. Each sample period supplies one complete window. The rolling function also supports longer daily series.
- **Yesterday** is the final completed day. The detailed product example separates the same-day comparison from the weekly trend.

### Why some findings stay out of the brief

The [selection logic](src/analysis.py) checks absolute revenue impact and relative growth or divergence from overall growth. It scores material changes using capped components and three-year context. The same driver may appear under several dimensions. Only its highest-ranked story enters the shortlist.

The Dutch Home Shirt, Netherlands and National kits all point to the same decline. Counting those changes together would triple-count sales. Laces grew 1,000% but added only €500, below the example threshold. The [audit CSV](examples/results.csv) retains all 18 candidates and records why each was selected or skipped.

## Run locally

Use Python 3.11 or later. No external packages or credentials are required.

```bash
python -m unittest discover -s tests -v
python -m src.run
```

The runner replaces the SVG summary and CSV audit in examples/. The supplied tests compare both files with their generated equivalents. The [configuration](config.example.toml) controls materiality, launch flags and the shortlist length.

[summary.py](src/summary.py) computes aligned metrics and release windows. [preview.py](src/preview.py) formats the report. [validation.py](src/validation.py) checks the product input. The report uses a fixed sports-retail example with named focus products. The KPI values and amounts are calculated from the sample files. The narrative above is an interpretation of that example. Production data connections, private thresholds and email delivery are omitted.
