# Clean research data

Start with [matched_annual_panel.csv](matched_annual_panel.csv). Its key is **series, city and year**. Each row describes one named spending exposure, matched to crime in that geography. When two expense definitions refer to the same geography and year, the crime observations repeat. Never sum the seven series or treat those repeats as independent.

| Field | Definition |
| --- | --- |
| `series`, `city`, `year` | Separate service budgets, municipal financial returns, the consolidated provincial/local function, or one named provincial program. City means police-service jurisdiction, or the entire province for Alberta. Crime is for the indicated calendar year. |
| `period_basis`, `finance_status` | Calendar or fiscal-year alignment, and actual/revised/preliminary/missing financial status. See the fiscal year-end sensitivity for Alberta programs. |
| `nominal_spending_cad`, `real_total`, `real_pc` | Actual published amount in current CAD, amount in constant 2025 CAD, and constant 2025 CAD per resident. `gross_actual_cad` is an identical internal alias for the nominal amount. Read the named exposure before interpreting grants or expenses. |
| `population`, `population_low`, `population_high` | Resident service population consistent with published incident counts and rates and its integer rounding bounds. Published violent rates are not re-estimated. |
| `violent_*`, `nonviolent_*`, `robbery_*`, `property_*`, `other_*`, `total_*` | Counts and rates per 100,000. Nonviolent is property plus other Criminal Code excluding traffic. Robbery is part of violent crime. |
| `csi`, `violent_csi`, `nonviolent_csi` | Severity indices, Canada 2006 = 100. Their offence coverage differs from the primary rate. |
| `cpi`, `ab_cpi`, `pc_using_ab_cpi`, `nominal_pc`, `real_pc_low`, `real_pc_high` | Local (or province) CPI, alternate province CPI and per-resident sensitivity measures for price and denominator assumptions. |

The [crime panel](crime_service_year.csv) has only one row per geography and calendar year. [Violence composition](crime_violent_composition.csv) gives 23 additive categories for 2019–2025. The [selected offences](crime_selected_offences.csv) include overlapping parents and children, which must not be added together. Missing values, including Calgary's gross service expense in 2022 and survey gaps in staffing, are distinct from zero. See the [sources](../../docs/sources.md) and [reproduction guide](../../docs/reproduction.md).
