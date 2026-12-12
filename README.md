# Police spending and violent crime in Edmonton

**An analysis of annual public records, 2010–2025**  
10 December 2026 · Edmonton Police Service jurisdiction, with Calgary and Alberta comparisons

[Printable report](output/edmonton-police-spending.pdf) · [Clean data](data/clean/) · [Executed Jupyter notebooks](notebooks/) · [Research protocol](docs/study-protocol.md)

## Abstract

Using annual records from 2010 to 2025, we compared Edmonton’s police budgets and actual spending with police-reported crime rates.

- The violent-crime rate fell in both the budget year and the following year after **4 of 13** increases in the gross police operating budget with two years of crime data. [Budget and crime counts](output/tables/readme_2_budget_declines.csv)
- Actual gross police operating spending rose **35.0% in current dollars** from 2019 to 2025, while inflation-adjusted spending per resident fell **6.3%**, from $524.63 to $491.58 in 2025 dollars. [Spending and crime rates](output/tables/readme_1_endpoints.csv)
- From 2019 to 2025, police-reported violent incidents per 100,000 residents rose **7.2%**, and nonviolent incidents per 100,000 residents fell **27.9%**. [Spending and crime rates](output/tables/readme_1_endpoints.csv)
- Faster growth in inflation-adjusted spending per resident coincided with slower violent-crime rate growth that year (**r = −0.71**, 15 annual changes). Excluding 2022 weakened the correlation to **−0.34**. [Annual estimates](output/tables/associations.csv) · [Sensitivity checks](output/tables/additional_checks.csv)
- Growth in inflation-adjusted spending per resident showed little correlation with violent-crime rate growth the following year (**r = −0.05**, 14 pairs). [Annual estimates](output/tables/associations.csv)

The annual records show when spending and crime moved together. They cannot tell us how much violent crime a spending increase caused or prevented.

## Executive summary

Edmonton Police Service (EPS) spent 35.0% more in 2025 than in 2019. Inflation and a growing population changed what that increase meant for residents. Total operating spending rose 13.4% after inflation, while real spending per resident fell 6.3%. Over the same six years the recorded violent-crime rate rose 7.2% and the nonviolent rate fell 27.9%. Robbery became less frequent per resident even as violence overall became more frequent. Increases in level 1 and level 2 assault accounted for most of the net rise in the violent-crime rate.

The order of events matters. Over the full 16-year record, years with faster spending growth generally had lower violent-crime growth in the same year. Spending growth gave little indication of whether the rate would rise or fall a year later. A slower rise is a different outcome from a decline in the number of incidents per resident. In all six eligible years when the violent rate rose, its growth slowed the following year. Three of those slowdowns followed an increase in real spending per resident and three followed a decrease.

Provincial and municipal spending also moved differently. Alberta's regular contract-policing and oversight expense rose per resident after inflation, while consolidated provincial and local police-services expense fell. The two measures cover different activities. Across Edmonton, Calgary and Alberta, the available records support comparisons of rates and timing. They offer no reliable estimate of the share of crime attributable to spending.

## Research questions and measures

We asked how often the violent-crime rate fell in the budget year, in the following year and in both. We also examined actual spending. How did Edmonton's police operating spending and its recorded violent and nonviolent crime rates change? Did higher spending growth coincide with lower violent-crime growth that year or precede it the next year? When the violent rate was already rising, did the pace slow more often after spending rose than after spending fell?

We matched spending by EPS to crime in the area EPS serves. Each observation covers one calendar year. The spending measure is actual gross operating expense in 2025 Canadian dollars per resident. The primary outcome counts all violent Criminal Code incidents recorded by police per 100,000 residents. Robbery and assault are parts of that total. The nonviolent comparison combines property and other Criminal Code offences and excludes traffic, drugs and other federal statutes. The Crime Severity Index weights offences by seriousness and has a different interpretation from an incident rate. [Crime definitions and population](data/metadata/crime/data_dictionary.md) · [Statistics Canada service-level crime table](https://doi.org/10.25318/3510018301-eng) · [Spending sources and definitions](review/spending.md)

## Spending and population

We used 2019 as the last full pre-pandemic year. By 2025, EPS served 21.0% more residents and spent about **33 Canadian dollars less per resident** at 2025 prices. The starting year matters. Over the full 2010–2025 period, real spending rose **3.9%**, from 473.05 to 491.58 Canadian dollars per resident.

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

![Edmonton trends indexed to 2019. Violent crime ends above baseline, while real spending per person and nonviolent crime end below it.](figures/01-edmonton-trends.png)

**Figure 1. Edmonton spending and recorded crime rates, 2010–2025.** Each line equals 100 in 2019. By 2025, only violent crime was above its 2019 rate. [Figure 1 data](output/tables/fig1_trends.csv) · [EPS accounts](review/spending.md) · [Statistics Canada crime rates](https://doi.org/10.25318/3510018301-eng) and [consumer prices](https://doi.org/10.25318/1810000501-eng)

Spending also differs from police presence. Edmonton had 1,885 sworn officers in 2019 and 2,062 in 2025. On the same-year service population used in this report, the number of officers **fell 9.6% per resident**, from 184.2 to 166.5 per 100,000. The published personnel table gives 173.3 officers per 100,000 in 2025 using an earlier population estimate. From 2024 to 2025, personnel accounted for 42.96 million of the 44.34 million Canadian dollar increase in operating expense. The payroll totals do not reveal the number of patrol hours bought. [Police Administration Survey](https://doi.org/10.25318/3510007701-eng) · [Staffing and denominator checks](review/prices-and-personnel.md) · [EPS spending detail](data/clean/spending_operating_details.csv)

## Violent and nonviolent crime

Edmonton recorded **13,227 violent incidents in 2019 and 17,156 in 2025**, a 29.7% increase in count and a 7.2% increase in the rate. Within that rate, level 1 assault rose by 51.17 per 100,000, and level 2 assault with a weapon or bodily harm rose by 34.33. Together these increases account arithmetically for 85.50 of the 92.88 net increase per 100,000. Other increases and decreases offset each other. The robbery rate fell 21.1%, from 145.02 to 114.35, and the aggravated assault rate fell from 37.13 to 27.38. Robbery alone would have given the wrong direction for violence overall. [Full composition across 23 categories](data/clean/crime_violent_composition.csv)

![Signed changes in violent offence rates, showing increases in level 1 and 2 assault, and declines in robbery and aggravated assault.](figures/02-violence-mix.png)

**Figure 2. Changes in Edmonton's violent-crime rate by offence, 2019–2025.** Bars show the change in incidents per 100,000 residents. “All remaining categories” combines every offence outside the seven named categories. Together the bars account for the increase of 92.88 incidents per 100,000. [Figure 2 data](output/tables/fig2_violence_mix.csv) · [Statistics Canada offence counts and rates](https://doi.org/10.25318/3510018301-eng)

Homicide illustrates the instability of rare offences. The count rose from 26 to 30 while the annual rate fell from 2.54 to 2.42. Pooling three years on either side gives 96 incidents and 3.19 per 100,000 person-years in 2017–2019, versus 103 and 2.89 in 2023–2025. These are descriptive counts with different population exposure. [Selected offences](data/clean/crime_selected_offences.csv)

Nonviolent incidents fell from **91,511 to 79,836**. The property-crime rate fell by 1,675.78 per 100,000, about 67% of the 2,495.42 reduction in the nonviolent rate. Other Criminal Code offences accounted for the rest. Break-ins fell from 660.9 to 457.1 per 100,000 and motor vehicle theft fell from 475.5 to 348.1. From 2024 to 2025 the property-crime rate rose 10.1%, the broader nonviolent rate rose 4.8% and the violent rate fell 2.5%. The violent Crime Severity Index rose 3.2% that year even as the frequency of recorded violence fell. [Severity series](https://doi.org/10.25318/3510019001-eng) · [EPS year-end cross-check](https://www.edmontonpolice.ca/News/MediaReleases/2025crimedataJul29)

## Violent crime after a police budget increase

**Edmonton’s violent-crime rate fell two years in a row after 4 of 13 police budget increases.** Those increases came in 2013, 2019, 2020 and 2024. We count the budget year as the first year. A fall means police recorded fewer violent incidents per 100,000 residents than in the previous year.

The rate fell **8 times in the budget year** and **8 times the following year**. Only four increases appear in both groups. For example, Edmonton raised its gross police operating budget from 502.2 million Canadian dollars in 2023 to 560.1 million in 2024. The violent-crime rate fell from 1,456 per 100,000 residents in 2023 to 1,421 in 2024, then to 1,385 in 2025.

**Table 2. How often Edmonton’s crime rate fell after a police operating budget increase.** Each row includes only increases with two years of crime data.

| Crime rate and budget measure | Budget increases | Fell in budget year | Fell in following year | Fell in both years |
| --- | ---: | ---: | ---: | ---: |
| **Violent crime, total budget in current dollars** | **13** | **8** | **8** | **4** |
| Violent crime, inflation-adjusted budget per resident | 9 | 6 | 7 | 4 |
| Nonviolent crime, total budget in current dollars | 13 | 6 | 4 | 3 |

[Table 2 data](output/tables/readme_2_budget_declines.csv) · [EPS budget records](review/spending.md) · [Statistics Canada crime rates](https://doi.org/10.25318/3510018301-eng) and [consumer prices](https://doi.org/10.25318/1810000501-eng)

![Of 13 Edmonton police budget increases, the violent-crime rate fell in both years four times, in the budget year alone four times, in the following year alone four times and in neither year once.](figures/03-crime-after-budget-increases.png)

**Figure 3. What happened in the two years beginning with each police budget increase.** Each of the 13 increases appears in one bar. The 2025 budget also rose and the violent-crime rate fell that year. Including 2025 gives nine same-year declines in 14 increases, but we cannot yet count 2025 as a two-year decline. [Year-by-year figure data](output/tables/budget_and_crime_by_year.csv) · [EPS budget records](review/spending.md) · [Statistics Canada crime rates](https://doi.org/10.25318/3510018301-eng)

**A decline after a budget increase does not tell us what caused it.** The gross operating budget rose in all but one year with follow-up, leaving just one budget decrease for comparison. These counts use the amounts budgeted. The [separate analysis of actual spending](docs/reproduction.md#crime-and-spending-correlations) examines how changes in the dollars EPS spent tracked changes in crime.

## Growth after a rise in violent crime

The table contains **every** 2010–2025 observation in which Edmonton's violent-crime rate rose, the annual spending change was observable and a following year was available. These are ordinary year-over-year percentage changes. They give a direct answer to whether an increase in spending was followed by a slower rise, even if the crime rate itself stayed above its starting point.

**Table 3. All eligible Edmonton years with a rising violent-crime rate, grouped by the direction of spending growth.**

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

Calgary shows why Edmonton's experience should not be generalized to all Alberta cities. Real operating spending per resident fell in both large cities after 2019. Their nonviolent rates both fell, but Edmonton's violent rate rose and Calgary's fell. Each spending series needs a matching population. We paired provincial spending measures with the **province-wide** crime rate. Edmonton and Calgary are included in the provincial outcome.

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
