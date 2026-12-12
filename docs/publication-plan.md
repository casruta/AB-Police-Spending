# Publication plan for the Edmonton report

The root [README](../README.md) is the report. The PDF and offline HTML are renderings of the same Markdown. The primary outcome is the police-reported violent-crime rate in the Edmonton Police Service jurisdiction. The research protocol and its amendments remain in the history.

## Original release

The original release used [study PR #1](https://github.com/casruta/AB-Police-Spending/pull/1). The README, its datasets and its charts depend on the same analysis. Keeping them together lets a reviewer follow a result to its source at one commit, and makes the whole study appear on the repository home page at once. The release applies only to this research repository.

| Stage | Work and evidence | Condition for moving on |
| --- | --- | --- |
| 1. Assemble the study | Keep the protocol history, source records, cleaned data, code and executed notebooks together. Describe exceptions such as Calgary's missing 2022 expense in the report. | Every headline measure has a defined year, geography, spending boundary and denominator. |
| 2. Prepare the README | Apply the [editorial guide](data-analysis-harness.md) and [figure style](DATA_VISUALIZATION_STYLE.md). Pair each of the four tables and three figures with its exact data and sources. | The broad violent outcome leads. The text explains timing, uncertainty, the nonviolent comparison and robbery's place within the total. |
| 3. Verify in a fresh checkout | Follow the [reproduction instructions](reproduction.md). Check the recorded source vintages, rebuild clean data and model outputs, execute all three notebooks, and independently reconstruct the principal spending and crime calculations. Compare the 20 displayed result rows with their source values. | There are no unexplained changes to the clean data, estimates or published table cells. Document corrections to the presentation in the PR. |
| 4. Review the reading experience | Inspect the GitHub-width and mobile views, test source links and notebook links, and open the PDF. Confirm the charts, captions, units, table cells and links survive rendering. | All final figures appear in reading order. Each one has readable axes, alt text, a data link and a source. |
| 5. Merge and verify | Update #1 with the final scope and test record. Mark it ready, verify its head against the reviewed commit, and merge into `main`. Fetch the merged revision and inspect the repository home page, PDF, clean data and notebooks. | The merged tree matches the tested tree, the README renders on GitHub and the verification run for the merged commit passes. |

## Seven-question revision

The follow-up pull request updates the report, seven charts in both palettes, the two analytical notebooks and the exports together. Compare the annual outcomes and staffing benchmarks against the underlying records, then run the full release check in the reproduction guide. Check the mobile and desktop HTML layouts and the PDF, including the 23 offence labels and the overlap between budget years.

## Review coverage

| Reader's question | Evidence in the report | Supporting material |
| --- | --- | --- |
| Did policing dollars buy more per resident? | Spending and population, Table 1 and Figures 1–2 | [Financial reconciliation](../review/spending.md), [price basis and staffing](../review/prices-and-personnel.md) |
| Which offences account for the change in violence? What happened to nonviolent crime? | Violent and nonviolent crime, Figure 3 and Table 1 | [Disjoint violent offence groups](../data/clean/crime_violent_composition.csv), [service totals](../data/clean/crime_service_year.csv) |
| Did spending growth coincide with lower violent-crime growth or precede a slowdown? | Violent crime after a police budget increase, Table 2 and Figures 4–5. Growth after a rise, Table 3 and Figure 6. | [Paired observations](../output/tables/fig3_pairs.csv), [prior-rise cases](../output/tables/prior_rising_crime.csv), [independent audit](../review/independent-audit.md) |
| Did Calgary and Alberta show the same pattern? | Calgary and Alberta comparisons, Table 4 and Figure 7 | [Calgary](../review/comparison.md), [Alberta series definitions](sources.md) |
| What can be attributed to spending? | Evidence from other studies and limits of the annual records | [Scholarly review](../review/literature.md), [local comparison and identification](../review/context.md) |

Fresh official releases can revise historical values. A different source hash, accounting boundary or model specification belongs in a dated update, with the changed source or method checked against the original publication. Keep a human review of those changes separate from automated numerical verification.
