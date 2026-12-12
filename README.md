# Police spending and violent crime in Edmonton

**An analysis of annual public records, 2010–2025**  
10 December 2026 · Edmonton Police Service jurisdiction, with Calgary and Alberta comparisons

[Printable report](output/edmonton-police-spending.pdf) · [Clean data](data/clean/) · [Executed Jupyter notebooks](notebooks/) · [Research protocol](docs/study-protocol.md)

## Abstract

We compared Edmonton Police Service (EPS) finances and police-reported crime from 2010 to 2025.

- After **7 of 13** police operating budget increases, the violent-crime rate ended the following year below its pre-increase level. It fell in both years **4 times**. [Annual outcomes](output/tables/increase_outcomes.csv)
- From 2019 to 2025, EPS spent **35.0% more** in current dollars. After inflation, spending **per resident fell 6.3%**. [Spending](output/tables/readme_1_endpoints.csv)
- Over those six years, the violent-crime rate **rose 7.2%** and the nonviolent rate **fell 27.9%**. [Crime rates](output/tables/readme_1_endpoints.csv)
- Faster growth in real spending per resident tended to coincide with slower growth in the violent-crime rate. The same-year correlation weakened from **−0.71 to −0.34** when we excluded the 2022 change. [Sensitivity checks](output/tables/additional_checks.csv)
- Spending growth gave little indication of how the violent-crime rate would change the next year. The correlation was **−0.05** across 14 annual pairs. [Estimates](output/tables/associations.csv)

## Executive summary

**How much less violent crime could Edmonton expect from another budget increase?** These records cannot give a reliable estimate. Edmonton raised its police budget in 13 of the 14 years we could follow for another year. That leaves one budget cut for comparison. We also lack a measure of how many additional patrol hours each increase bought.

From 2019 to 2025, Edmonton’s sworn officer count rose by 177 while the population EPS served grew by nearly 215,000. Officers per 100,000 residents fell from 184 to 167. [Staffing and spending benchmarks](output/tables/eps_benchmarks.csv)

## How to read the numbers

A **budget** is the amount approved. **Spending** is what EPS actually spent on operations. **Real spending per resident** converts those expenses to 2025 Canadian dollars using Edmonton consumer prices, then divides by the population EPS served. We use 2019 as the last full year before the pandemic and 2010–2025 for the longer record.

A **crime rate** counts incidents recorded by police per 100,000 residents. It can fall even when police record more incidents if the population grows faster. A **slowdown** can mean a smaller rise or an outright fall. [Definitions and coverage](data/metadata/crime/data_dictionary.md) · [Financial records](review/spending.md)

## 1. Did police spending keep pace with prices and population growth?

**No. Edmonton spent about $33 less per resident in 2025 than in 2019**, after inflation. Total spending rose 13.4% after inflation, while the population served grew 21.0%. The starting year matters. Over the full 2010–2025 period, real spending per resident rose 3.9%, from $473.05 to $491.58.

![Total spending rose faster than prices but more slowly than prices and population combined. Sworn officers per resident fell 9.6%.](figures/00-spending.png)

**Figure 1. What changed between 2019 and 2025?** Each bar compares the same measure across the two years. The percentages have different starting values and cannot be added. [Chart data](output/tables/fig0_spending.csv) · [EPS accounts](review/spending.md) · [Consumer prices](https://doi.org/10.25318/1810000501-eng) · [Officer counts](https://doi.org/10.25318/3510007701-eng)

**What would it have taken to match 2019?** At the 2019 spending rate, serving 1,238,295 residents in 2025 would have cost **$649.65 million**, or **$40.93 million** more than actual spending. Matching the 2019 staffing ratio gives about **2,281 sworn officers**, roughly **219 more** than the 2,062 reported. These comparisons hold the 2019 ratios constant. They give no estimate of the optimal staffing level. [Calculations](output/tables/eps_benchmarks.csv) · [Population and staffing definitions](review/prices-and-personnel.md)

**Where did the latest increase go?** Personnel costs accounted for **96.9%** of the 2024–2025 increase in operating spending ($42.96 million of $44.34 million). The payroll totals alone cannot tell us how many additional hours officers spent on patrol. [EPS financial summary](https://2025.epsannualreport.ca/) · [Expense detail](data/clean/spending_operating_details.csv)

## 2. Which crime rates rose or fell from 2019 to 2025?

**Edmonton’s violent-crime rate rose 7.2%, while its nonviolent rate fell 27.9%.** Police recorded 17,156 violent incidents in 2025, up from 13,227 in 2019. That 29.7% increase in incidents translates to a smaller increase per resident because the city grew.

![Edmonton’s violent-crime rate ended 7.2% above its 2019 level. Real spending per resident and nonviolent crime ended below their 2019 levels.](figures/01-edmonton-trends.png)

**Figure 2. How far was each year from 2019?** Zero means the measure equalled its 2019 value. The lines show the full 2010–2025 record. [Chart data](output/tables/fig1_trends.csv) · [EPS accounts](review/spending.md) · [Crime records](https://doi.org/10.25318/3510018301-eng) · [Prices](https://doi.org/10.25318/1810000501-eng)

Nonviolent crime includes property and other Criminal Code offences and excludes traffic, drug and other federal offences. Property crime accounted for about two-thirds of the decline in the nonviolent rate. The decline was uneven. From 2024 to 2025 the nonviolent rate rose 4.8%, while the violent rate fell 2.5%. [Annual rates](data/clean/crime_service_year.csv)

Frequency and severity can also move in opposite directions. Edmonton’s violent Crime Severity Index, which gives more weight to serious offences, rose 3.2% in 2025. [Severity series](https://doi.org/10.25318/3510019001-eng) · [EPS year-end comparison](https://www.edmontonpolice.ca/News/MediaReleases/2025crimedataJul29)

## 3. Which offences contributed most to the rise in the violent-crime rate?

**Level 1 and level 2 assaults together accounted for 85.50 of the net increase of 92.88 incidents per 100,000 residents** from 2019 to 2025. That is 92% of the net change. Other offences moved in both directions, including a 21.1% fall in the robbery rate.

![Changes across all 23 violent offence categories. Level 1 and 2 assaults rose the most and robbery fell the most.](figures/02-violence-mix.png)

**Figure 3. Changes in incidents per 100,000 residents.** Level 2 assault involves a weapon or bodily harm. The 23 rounded changes sum to 92.86, two hundredths below the change in the published total. [Chart data](output/tables/fig2_violence_mix.csv) · [Offence definitions and rates](https://doi.org/10.25318/3510018301-eng)

A recorded increase can also reflect changes in reporting or investigation. For example, referrals from northern Alberta investigations affected Edmonton’s records in 2023 and 2024. [Recording and boundary changes](review/context.md)

## 4. How often was the violent-crime rate lower a year after a budget increase?

**After 7 of 13 budget increases, the rate finished below where it started.** It fell at least once in 12 cases and fell twice in 4. Each comparison starts in the year before Edmonton raised the gross operating budget and ends one year after the increase. [Outcome counts](output/tables/increase_outcomes.csv)

![Thirteen budget increases with annual and cumulative changes in Edmonton’s violent-crime rate. Seven ended lower and four saw two consecutive falls.](figures/03-crime-after-budget-increases.png)

**Figure 4. Each row follows one increase in the approved budget in current dollars.** The rate fell 8 times in the budget year and 8 times the following year. Adjacent rows share years. The 2025 increase has no 2026 follow-up in this study. [Annual data](output/tables/budget_and_crime_by_year.csv) · [Budgets](review/spending.md) · [Crime rates](https://doi.org/10.25318/3510018301-eng)

For example, the rate fell from 1,278 per 100,000 residents in 2010 to 1,212 in 2011, then rose to 1,226 in 2012. It finished lower despite rising in the second year. With only one budget decrease for comparison, these counts cannot establish what the increases achieved.

**What if we count actual spending after inflation and population growth?** Spending per resident rose in 10 eligible years. The rate fell in 7 of those years, fell the next year in 6, fell both years in 4 and finished below its starting point in 6. [Adjusted spending comparison](output/tables/increase_outcomes.csv)

## 5. Did faster spending growth precede slower growth in violent crime?

**There was little relationship the following year.** The correlation was −0.05 across 14 pairs of annual changes. In the same year, faster growth in real spending per resident tended to coincide with slower growth in the violent-crime rate (−0.71 across 15 pairs).

![Faster spending growth tended to coincide with slower growth in the violent-crime rate. The following-year pattern is nearly flat. The 2022 spending change stands out.](figures/04-spending-and-violence.png)

**Figure 5. Each dot represents a spending year.** Compare that year’s spending change with the change in the violent-crime rate that year and then one year later. Shading gives the approximate 95% interval for the average fitted relationship. Individual years can fall well outside it. The axes use differences in natural logarithms multiplied by 100, which approximate percentage changes. The 2025 spending change has no following year in the data. [Plotted pairs](output/tables/fig3_pairs.csv) · [Annual estimates](output/tables/associations.csv) · [EPS records](review/spending.md) · [Crime rates](https://doi.org/10.25318/3510018301-eng)

A correlation close to −1 means two measures tend to move in opposite directions. A value near zero means little linear relationship. **One year makes a large difference.** In 2022, spending per resident fell 8.9% and the violent-crime rate rose 14.4% in ordinary percentage terms. Removing that spending year changes the same-year correlation to −0.34 and the following-year correlation to +0.07. [Sensitivity checks](output/tables/additional_checks.csv)

**How precise is the estimate?** For roughly one percentage point more spending growth, the model’s approximate 95% interval spans about one percentage point less to 0.8 points more growth in next year’s violent-crime rate. With only 14 pairs and shared influences across years, the estimate leaves room for changes in either direction. [Calculation and uncertainty](docs/reproduction.md#crime-and-spending-correlations)

## 6. When violence was rising, was a slowdown more common if spending rose?

**No difference appeared in these six cases.** The violent-crime rate grew more slowly or fell the next year in **3 of 3** cases when real spending per resident rose and **3 of 3** when it fell. In each group the rate actually declined twice.

![Six years of rising violent-crime rates grouped by spending direction. In each group two rates fell the following year and one continued to rise more slowly.](figures/05-slowdowns.png)

**Figure 6. How to distinguish a slowdown from a decline.** In 2017 the rate rose 7.18%. In 2018 it rose another 1.22%. Growth slowed, but the rate still went up. [All six cases](output/tables/readme_3_slowdowns.csv) · [EPS accounts](review/spending.md) · [Crime rates](https://doi.org/10.25318/3510018301-eng)

We selected years when violence was already rising. Unusually large increases often give way to more typical changes the next year, a pattern called **regression to the mean**. With just three cases per group, equal counts tell us little about whether spending changed the outcome. [All eligible years](output/tables/growth_episodes.csv)

## 7. Did Calgary see the same changes as Edmonton?

**Real police spending per resident fell in both cities from 2019 to 2025. The violent-crime rate rose 7.2% in Edmonton and fell 2.7% in Calgary.** Nonviolent crime rates fell by roughly 30% in both cities.

![Real spending per resident fell 6.3% in Edmonton and 9.6% in Calgary. Violent-crime rates moved in opposite directions.](figures/06-city-comparison.png)

**Figure 7. Each city compared with its own 2019 starting point.** We use each service’s population and local consumer prices. Calgary lacks a comparable 2022 expense figure, so annual spending comparisons skip changes that require it. Both endpoint years are available. [Chart data](output/tables/readme_4_geographies.csv) · [City accounts](review/comparison.md) · [Crime rates](https://doi.org/10.25318/3510018301-eng)

Calgary had different crime trends going into 2019. Between 2010 and 2019 its violent-crime rate rose 29.1%, compared with 1.1% in Edmonton. This makes Calgary a useful comparison but a poor guide to what would have happened under a different Edmonton budget. [Comparison evidence](review/comparison.md)

**How did Alberta compare?** The provincial violent-crime rate rose 5.3% from 2019 to 2025. Over the same period, combined provincial and local police spending per resident fell 13.8% in real terms, while the provincial government’s narrower contract policing and oversight program rose 9.3%. The two measures cover different services. [Provincial accounts](data/clean/province_annual.csv) · [Contract program](data/clean/province_contract_actual.csv)

## What can council learn before the next budget vote?

The 2019 benchmarks show the spending and number of sworn officers needed to match the earlier per-resident figures in 2025. Neither tells council how many incidents another dollar would prevent. To evaluate a proposal, three questions connect the requested dollars to outcomes residents can check.

- **What will the increase buy?** Separate pay and benefit increases for existing staff from new positions. Record when those positions are filled and how many additional patrol or investigative hours they provide.
- **Which outcome should change, and by when?** State the offence, area, starting rate and follow-up period in advance. Track incident counts alongside rates, especially where the population is growing.
- **What would have happened without the change?** Where a program starts in stages, compare similar areas with similar prior trends and different start dates. Check for changes in reporting and for displacement to nearby areas.

The records in this study cannot identify a citywide cost per crime prevented. [Local evaluation evidence](review/context.md) · [Study design](docs/study-protocol.md)

## Detailed results and checks

### Spending, staffing and incident rates

**Table 1. Edmonton police operating spending, population and recorded crime rates, 2019 and 2025.**

| Edmonton measure | 2019 | 2025 | Change |
| --- | ---: | ---: | ---: |
| Actual gross operating spending, current CAD | $450.90m | $608.72m | +35.0% |
| Actual gross operating spending, 2025 CAD | $536.86m | $608.72m | +13.4% |
| Police-service population | 1,023,307 | 1,238,295 | +21.0% |
| Real operating spending per resident, 2025 CAD | $524.63 | $491.58 | **−6.3%** |
| Violent incidents per 100,000 residents | 1,292.57 | 1,385.45 | **+7.2%** |
| Nonviolent incidents per 100,000 residents | 8,942.67 | 6,447.25 | **−27.9%** |

[Table 1 data](output/tables/readme_1_endpoints.csv). Sources include the [Police Budgeting Review, historical appendix](https://edmontonpolicecommission.com/wp-content/uploads/2024/08/Police-Budgeting-Final-Report_June-2022-002.pdf#page=75), [EPS annual financials](https://2025.epsannualreport.ca/), the [Edmonton all-items CPI](https://doi.org/10.25318/1810000501-eng) and [service-level crime records](https://doi.org/10.25318/3510018301-eng). The [annual panel](data/clean/matched_annual_panel.csv) and [period comparisons](output/tables/period_changes.csv) retain the figures before rounding.

Homicide illustrates the instability of rare offences. The count rose from 26 to 30 while the annual rate fell from 2.54 to 2.42. Pooling three years on either side gives 96 incidents and 3.19 per 100,000 person-years in 2017–2019, versus 103 and 2.89 in 2023–2025. These are descriptive counts with different population exposure. [Selected offences](data/clean/crime_selected_offences.csv)

### Budget increases and annual declines

**Table 2. How often Edmonton’s crime rate fell after a police operating budget increase.** Each row includes only increases with two years of crime data.

| Crime rate and budget measure | Budget increases | Fell in budget year | Fell in following year | Fell in both years |
| --- | ---: | ---: | ---: | ---: |
| **Violent crime, total budget in current dollars** | **13** | **8** | **8** | **4** |
| Violent crime, inflation-adjusted budget per resident | 9 | 6 | 7 | 4 |
| Nonviolent crime, total budget in current dollars | 13 | 6 | 4 | 3 |

[Table 2 data](output/tables/readme_2_budget_declines.csv) · [EPS budget records](review/spending.md) · [Statistics Canada crime rates](https://doi.org/10.25318/3510018301-eng) and [consumer prices](https://doi.org/10.25318/1810000501-eng)

### Years when the violent-crime rate rose

**Table 3. All eligible Edmonton years with a rising violent-crime rate, grouped by the direction of spending growth.** All percentages are changes from the previous year.

| Year | Real spending per resident | Violent rate that year | Violent rate the following year | What happened next |
| --- | ---: | ---: | ---: | --- |
| 2012 | +2.26% | +1.15% | −3.01% | Fell |
| 2015 | +0.74% | +7.10% | −3.48% | Fell |
| 2017 | +1.29% | +7.18% | +1.22% | Still rose, more slowly |
| 2018 | −1.06% | +1.22% | −1.50% | Fell |
| 2022 | −8.88% | +14.37% | +2.93% | Still rose, more slowly |
| 2023 | −2.28% | +2.93% | −2.37% | Fell |

[Table 3 data](output/tables/readme_3_slowdowns.csv) · [EPS accounts](review/spending.md) · [Statistics Canada crime rates](https://doi.org/10.25318/3510018301-eng) and [consumer prices](https://doi.org/10.25318/1810000501-eng)

Selecting years in which the violent rate rose favours apparent slowdowns because unusually high growth often moves back toward its usual range. Across **all** eligible years, larger spending increases did not track larger next-year slowdowns. The correlation between spending growth and the **change in violent-crime growth** the following year was **+0.46** across 14 pairs. A positive sign here means faster subsequent growth relative to the initial year. It can arise mechanically when spending growth coincides with unusually low crime growth in the initial year. [Every eligible episode](output/tables/growth_episodes.csv)

An additional timing check requires the violence increase to come **before** the year spending rises. Among the four eligible Edmonton years with that ordering, growth slowed in the spending year in all four, and remained below the preceding growth rate one year later in three. In the two eligible years where spending fell after a rise in violence, growth slowed in the spending year and remained below the preceding growth rate the following year in both. Neither comparison establishes what would have happened under a different budget. [Prior-rise cases](output/tables/prior_rising_crime.csv)

For nonviolent crime, five of five rising-rate episodes with rising spending slowed the next year, compared with two of three rising-rate episodes without rising spending. For robbery the counts were two of two and three of three, respectively. The groups are small, and adjacent years share some of the same observations.

## Calgary and Alberta comparisons

**Table 4. Spending and recorded crime by geography. Changes use 2019 and 2025 endpoints. Correlations use the available annual record.**

| Geography and spending measure | 2019–2025 real spending per resident | 2019–2025 violent rate | 2019–2025 nonviolent rate | Same-year / next-year violent-growth correlation |
| --- | ---: | ---: | ---: | ---: |
| Edmonton, EPS gross operating expense | −6.3% | +7.2% | −27.9% | −0.71 / −0.05 |
| Calgary, CPS gross operating expense | −9.6% | −2.7% | −30.0% | +0.04 / +0.19 |
| Alberta, consolidated provincial and local police-services expense | −13.8% | +5.3% | −25.8% | +0.20 / −0.19 |
| Alberta government, regular contract policing and oversight expense | **+9.3%** | +5.3% | −25.8% | +0.11 / −0.25 |
| Alberta government, municipal policing grant payments only | −24.1% | +5.3% | −25.8% | +0.07 / +0.13 |

[Table 4 data](output/tables/readme_4_geographies.csv) · [Municipal accounts](review/comparison.md) · [Provincial and local accounts](https://doi.org/10.25318/1010000501-eng) · [Provincial contract and grant sources](docs/sources.md) · [Statistics Canada crime rates](https://doi.org/10.25318/3510018301-eng) and [consumer prices](https://doi.org/10.25318/1810000501-eng)

Correlations cover the available annual changes from 2010–2025, except for the grant series, which starts in fiscal 2014/15. Same-year / next-year pair counts are 15/14 for Edmonton, 13/12 for Calgary, 15/14 each for the consolidated and contract programs, and 11/10 for the grant. The three Alberta rows share the same crime outcome. The grant is a component of financing. Adding it to consolidated expense would double-count flows. [Provincial financial series](data/clean/province_annual.csv) · [Calgary records](review/comparison.md) · [Correlation table](output/tables/associations.csv)

Nominal spending in the consolidated police-services category rose from **1.574 billion to 1.885 billion Canadian dollars** between 2019 and 2025. In 2025 dollars per resident it fell from **434.88 to 374.80**. It combines provincial and local governments and excludes the federal government's own spending. The 2025 observation is preliminary and 2024 is revised. The published 2018–2019 increase is unusually large. Removing that one annual spending change switches the same-year violent correlation from +0.20 to −0.56. Its next-year correlation remains weak at −0.21. [Statistics Canada, function 7031](https://doi.org/10.25318/1010000501-eng) · [Additional checks](output/tables/additional_checks.csv)

A directly observed provincial-government expense moved in the opposite direction from the consolidated per-resident measure. The ordinary **Contract Policing and Policing Oversight** program rose from **265.69 million CAD in 2019/20 to 403.48 million in 2025/26**, or from **73.41 to 80.22 Canadian dollars per Alberta resident** in 2025 dollars. Its same-year and following-year violent-growth correlations were +0.11 and −0.25. The line covers a specific set of functions. The provincial crime rate includes residents outside the program's direct service footprint. The main series excludes separately voted contingencies. Adding the identifiable 81.371 million CAD contingency in 2021/22 alone shifts the next-year correlation to −0.14. Assigning regular expense to the fiscal ending calendar year instead gives −0.50 (13 pairs). [Provincial annual report cells](data/clean/province_contract_actual.csv) · [Accounting scope and original pages](docs/sources.md)

The provincial-government grant series includes **cash payments under the named municipal policing program**. Nominal grant payments rose from 88.21 million Canadian dollars in 2019/20 to 93.01 million in 2025/26. It excludes other provincial policing commitments such as the province's RCMP contract. We map April–March grant years to their starting calendar year because nine months overlap. Using the ending year instead gives +0.36 for the following-year correlation (nine pairs). The consolidated series uses Statistics Canada's own fiscal-year convention. These records cannot support a single figure for the effect of all Alberta government policing dollars. [Government grant disclosures](https://www.alberta.ca/grant-payments-disclosure) · [Policing grants](https://www.alberta.ca/policing-grants) · [RCMP agreement costs](https://rcmp.ca/en/alberta/corporate-information/publications-and-manuals/understanding-alberta-rcmp-policing-costs-and-agreements)

## Evidence from other studies

The closest study is [Seabrook et al. (2023)](https://doi.org/10.3138/cpp.2022-050), which compared spending in 20 Canadian municipalities. Its Edmonton correlation between spending **levels** and the **overall Crime Severity Index** in 2010–2019 was +0.777. The correlation between spending changes and the following year's severity change was −0.047 across eight Edmonton pairs. Across 17 cities, the mean within-city lagged correlation was −0.206 (95% interval −0.395 to −0.016). Only Winnipeg met the paper's individual significance threshold. The Canadian study and this one both find weak Edmonton next-year relationships, but they measure different outcomes and periods. [Open article](https://static1.squarespace.com/static/5b7ea2794cde7a79e7c00582/t/65c2d03a2124da663037e915/1707266107516/seabrook-et-al-2023-police-funding-and-crime-rates-in-20-of-canada-s-largest-municipalities-a-longitudinal-study.pdf) · [Authors' data](https://doi.org/10.5683/SP3/T1J6EZ)

**Meta-analyses of staffing.** [Lee, Eck and Corsaro (2016)](https://doi.org/10.1007/s11292-016-9269-8) summarized 229 estimates from 62 nonexperimental US studies. The mean standardized coefficient was −0.030 (95% interval −0.078 to +0.019). [Carriaga and Worrall (2015)](https://doi.org/10.1177/0032258X15612702) found a small inverse association in a smaller pool of longitudinal studies. A [Washington State Institute for Public Policy synthesis](https://wsipp.wa.gov/TechnicalDocumentation/WsippBenefitCostTechnicalDocumentation.pdf#page=166) narrowed the question to officer numbers and studies that addressed the possibility that crime affects hiring. Seven studies per outcome yielded estimated elasticities of −0.763 for violent crime and −0.351 for property crime. The first estimate means about 0.76% less violent crime per 1% more officers under the studies' assumptions. Applying that estimate to Edmonton would require knowing how much additional spending increased staffing and how comparable the settings were.

**Hiring and officer strength.** [Mello (2019)](https://doi.org/10.1016/j.jpubeco.2018.12.003) compared US cities just above and below a federal hiring-grant cutoff. Funded jurisdictions had about 3.2% more officers and 3.5% less victimization-cost-weighted crime. The [author's offence-level estimates](https://mello.github.io/files/cops.pdf#page=48) imply roughly four fewer violent index crimes per additional officer-year. The robbery estimate was more precise than the aggravated-assault estimate. [Chalfin and McCrary (2018)](https://doi.org/10.1162/REST_a_00694) used independent staffing measures to correct measurement error. They estimated that a 1% increase in officer strength was associated with 0.34% less violent index crime, with a larger estimate for robbery than aggravated assault. US index crime, Canadian UCR violence and Canada's wider nonviolent category have different definitions.

**Officer deployment.** [Braga et al. (2019)](https://doi.org/10.1002/cl2.1046) reviewed 65 eligible studies of policing high-crime places. Sixty-two contributed 73 estimable main tests. The pooled standardized difference was 0.132 in favour of targeted locations (95% interval 0.097 to 0.165). A small average effect at selected places does not establish a citywide effect from general spending. The [full evidence review](review/literature.md) assesses five quantitative syntheses and eight primary studies or evaluations, including Canadian foot-patrol work. It documents uncertainty, overlapping studies, measurement differences, detection and the limits of transferring estimates. [Open Campbell review](https://pmc.ncbi.nlm.nih.gov/articles/PMC8356500/) · [Evidence matrix](data/metadata/literature.csv) · [Search and screening](review/literature-screening.md)

## Limits of the annual records

**Reporting can change without an equivalent change in victimization.** The founded-incident recording standard changed beginning in 2018. EPS took over an annexed area in 2019. In 2023 and 2024, northern Alberta investigations generated referrals recorded by EPS in a specific offence category. The pandemic changed opportunities for some offences and disrupted the time series. Victims, witnesses and officers differ in whether and when they report events. A national victimization survey found that only 29% of the experiences it covered in 2019 reached police. That percentage cannot be used to correct Edmonton's rate. [Reporting and boundary records](review/context.md) · [Canadian victimization survey](https://www150.statcan.gc.ca/n1/pub/85-002-x/2021001/article/00014-eng.htm)

**A local spending effect requires a credible comparison.** Rising crime can trigger additional appropriations. A funding announcement can precede hiring or deployment by a year. The Edmonton funding formula accounts for population and inflation. Calgary received the same provincial 50-officer commitment as Edmonton, and their pre-2019 trends were substantially different. From 2010 to 2019 the violent rate rose 1.1% in Edmonton and 29.1% in Calgary. A targeted Edmonton transit initiative also selected high-risk locations and published calls and occurrences over a short window. Neither comparison identifies how many citywide violent incidents a dollar of spending prevented. [EPS business plan](https://edmontonpolicecommission.com/wp-content/uploads/2024/11/6.2.1.1-EPS-2023-2026-Business-Plan-Updated-April-08-2025.pdf) · [Calgary comparison and grant evidence](review/comparison.md) · [Local evaluations](review/context.md)

**Accounting and statistical limits.** EPS gross operating expense includes revenue-funded work. In 2025, EPS reported 608.72 million Canadian dollars in actual gross operating expense, an approved gross operating budget of 598.30 million and a tax levy of 501.06 million. Calgary's comparable 2022 gross service expense remains missing, so no annual spending change crosses that gap. Using the separate, standardized provincial municipal financial returns for both cities gives same-year / next-year violent correlations of −0.65 / −0.10 in Edmonton and +0.08 / +0.14 in Calgary. The municipal returns include a broader expense boundary. An alternate 2019–2020 EPS financial vintage gives −0.70 / −0.02. A change in general purchasing power may differ from a change in police wages, equipment or hours. [Municipal returns](data/clean/spending_fir_comparator.csv) · [Financial reconciliations](data/clean/spending_reconciliations.csv) · [Independent audit](review/independent-audit.md)

Annual observations share economic shocks and population denominators. Three outcomes overlap in part, and neighbouring lags reuse observations. The intervals are descriptive and unadjusted for multiple comparisons. This short record cannot distinguish a genuinely small effect from opposing influences or a delayed effect. Estimating the local effect would require spending variation independent of prior crime trends, a credible comparison, and records showing when resources reached the officers or activities under study. The available records establish none of those conditions.

## Sources and replication

The primary data publishers are the City of Edmonton, Edmonton Police Service and Commission, Calgary Police Service, the Government of Alberta and Statistics Canada. The individual source cells, release dates, definitions and reconciliation notes are linked below. The study uses official data available by **10 December 2026**. No 2026 partial-year crime observations or budget projections enter the models.

- [Annual analysis data](data/clean/matched_annual_panel.csv), [clean datasets](data/clean/) and [source register](docs/sources.md).
- [Notebook 1, source cleaning and validation](notebooks/01-source-cleaning.ipynb), [Notebook 2, trends and offence composition](notebooks/02-levels-and-offences.ipynb) and [Notebook 3, correlations and slowdowns](notebooks/03-associations-and-slowdowns.ipynb).
- [Reproduction instructions](docs/reproduction.md), [complete results tables](output/tables/), [model code](scripts/analyse.py) and [protocol with dated amendments](docs/study-protocol.md).
- [Publication and verification plan](docs/publication-plan.md), [independent numerical audit](review/independent-audit.md), [literature verification](review/literature-verification.md) and [Calgary replication](review/comparison.md). AI-assisted research teams prepared the data and evidence review. A separate implementation checked the core calculations against source records. The report has not undergone external peer review.
