# Police-reported crime series

Statistics Canada released the incident and severity series on July 22, 2026. The official Statistics Canada tables are [35-10-0183-01, Alberta violations by service](https://doi.org/10.25318/3510018301-eng) and [35-10-0190-01, Alberta severity indexes by service](https://doi.org/10.25318/3510019001-eng). The repository includes their source metadata, notes and verified extraction instructions. The geographic extracts are rebuilt from the official sources when required. These are annual UCR administrative records.

## Main table

Each row of `data/clean/crime_service_year.csv` represents a geography and a calendar year, with no missing cells. It contains 84 rows covering 1998–2025.

| Field | Interpretation |
|---|---|
| `city` | Edmonton municipal police service [48033], Calgary municipal police service [48014], or the whole province of Alberta [48]. The province contains both cities and other police jurisdictions. The municipal series exclude surrounding police services. |
| `year` | Calendar year of police reporting. Later revisions can change past data. |
| `population`, `population_low`, `population_high` | Compatible July 1 police-jurisdiction resident population and lowest and highest integer denominators consistent with all available UCR count/rate pairs in this vintage. If several integers fit, the main estimate uses the lower integer midpoint. Every Edmonton denominator is uniquely determined. |
| `total_count`, `total_rate` | All Criminal Code excluding traffic, code [50]. |
| `violent_count`, `violent_rate` | Total violent Criminal Code [100]. The UCR category includes assault, robbery, threats, sexual offences and other violent offences. |
| `robbery_count`, `robbery_rate` | Total robbery [160], a subset of violent crime that includes robbery to steal a firearm. Burglary, shoplifting and other theft without violence are separate categories. |
| `property_count`, `property_rate` | Total property crime [200], including theft and breaking and entering. |
| `other_count`, `other_rate` | Other Criminal Code [300], including administration-of-justice offences. |
| `nonviolent_count`, `nonviolent_rate` | Count equals [50] minus [100], independently checked against [200] plus [300]. Rate equals that count divided by the population times 100,000, rounded to two decimal places. Excludes traffic, drug offences and other federal statutes. |
| `csi`, `violent_csi`, `nonviolent_csi` | Severity-weighted indices from the second table. Canada in 2006 equals 100. They are in index points. The nonviolent CSI includes Criminal Code traffic offences, federal drug offences and other federal statutes, which the nonviolent incident rate here excludes. |

Published count columns are whole incidents. All incident rate fields are per 100,000 residents. Index values are drawn directly from the source and are distinct from incident rates. Data dictionary, licensing and footnotes can also be found in the embedded original `*_table_metadata.csv` files. The latest violent subcategory and property trends are sensitive to reporting and classification changes.

## Supporting tables

- `crime_selected_offences.csv` preserves 16 named measures across the same 84 area-years. `ucr_code` gives the Canadian UCR violation code. `count_vector` and `rate_vector` are original Statistics Canada identifiers. `source_status` preserves the official symbol. A blank numeric value, if present, stays missing. `comparability_note` flags specially documented breaks. Codes can be parent or child categories. Do not sum this selection.
- `crime_violent_composition.csv` contains each of the 23 nonoverlapping child categories of UCR [100], for all three areas, 2019–25. The 23 counts sum exactly to the area-year violent total. Source rates are rounded independently, so a sum of the printed rates may differ from the official violent rate by hundredths.
- `population_rounding_audit.csv` records lower and upper integer population bounds, count of eligible positive count/rate pairs, and maximum absolute rounding discrepancy per 100,000.
- `source_archives.json` records official archive URLs, vintage, retrieval date, file sizes, and SHA-256 hashes of archives, extracted rows and original metadata.
