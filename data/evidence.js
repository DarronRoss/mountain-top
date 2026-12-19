/* Mountain Top canonical evidence registry — source-checked observations only. */
window.MT_EVIDENCE = {
  "schemaVersion": 1,
  "reviewDate": "2026-12-10",
  "sources": {
    "bls": {
      "url": "https://www.bls.gov/news.release/archives/cesan_10292026.htm",
      "title": "BLS Consumer Expenditures 2025",
      "release": "2026-10-29",
      "coverage": "US consumer units",
      "limitations": "October and November survey data missing; weight adjustment. Group means, not thresholds or individual incomes."
    },
    "oecd": {
      "url": "https://www.oecd.org/en/publications/pensions-at-a-glance-2025_e40274c1-en/full-report/average-wage_da2c17cc.html",
      "title": "OECD Pensions at a Glance 2025",
      "table": "7.5",
      "coverage": "Gross average adult worker earnings; country coverage varies",
      "limitations": "Not household disposable income; some country definitions differ; non-OECD figures sourced from ILO."
    },
    "censusCities": {
      "title": "U.S. Census Bureau, Second Cities: Keeping Pace with a Booming New York",
      "url": "https://www.census.gov/dataviz/visualizations/036/508.php",
      "coverage": "City population as reported at each decennial census",
      "limitations": "New York boundaries changed, especially the 1898 consolidation; not a constant-boundary series."
    },
    "rappaport1989": {
      "title": "Steve Rappaport, Worlds within Worlds (1989), Appendix 3, pp. 401–407",
      "url": "https://doi.org/10.1017/CBO9780511522772.013",
      "coverage": "London skilled and semi-skilled construction wage series, 1457–1471 base period",
      "limitations": "Period means; not a 1475 observation, percentile, household income or real wage. Original accounts not independently inspected."
    },
    "broadberryGupta2006": {
      "title": "Stephen Broadberry and Bishnupriya Gupta (2006), The early modern great divergence, Economic History Review 59(1), 2–31",
      "url": "https://doi.org/10.1111/j.1468-0289.2005.00331.x",
      "document": "https://inequality.stanford.edu/sites/default/files/media/_media/pdf/Reference%20Media/Broadbery%20and%20Gupta_2006_History%20of%20Inequality.pdf#page=6",
      "locator": "Table 3, printed p. 7, derived from Allen (2001), p. 428; footnote 17",
      "limitations": "50-year periods; index normalized to London 1500–1549 = 100. Commodity-basket-adjusted wages for unskilled building labourers; not household disposable income, observed annual earnings, exact checkpoint year or percentile. Constant paid days assumption limits conclusions."
    },
    "onsRent2025": {
      "title": "ONS, Private rent and house prices, UK: December 2025",
      "url": "https://www.ons.gov.uk/economy/inflationandpriceindices/bulletins/privaterentandhousepricesuk/december2025",
      "coverage": "London English region, new and existing private tenancies, November 2025",
      "limitations": "Published December 2025 vintage; subject to revision. Mean across private rentals, not household expense, bedroom-specific rent, social housing or an income tier."
    }
  },
  "observations": [
    {
      "id": "US-2025-Q1-income_before_tax",
      "geography": "United States",
      "year": 2025,
      "population": "consumer units ranked by pretax income",
      "group": "Q1",
      "percentileBand": [
        0,
        20
      ],
      "statistic": "mean",
      "metric": "income_before_tax",
      "value": 18125,
      "unit": "USD/year",
      "source": "bls",
      "locator": "Table 3",
      "status": "source-checked"
    },
    {
      "id": "US-2025-Q1-annual_expenditure",
      "geography": "United States",
      "year": 2025,
      "population": "consumer units ranked by pretax income",
      "group": "Q1",
      "percentileBand": [
        0,
        20
      ],
      "statistic": "mean",
      "metric": "annual_expenditure",
      "value": 37935,
      "unit": "USD/year",
      "source": "bls",
      "locator": "Table 3",
      "status": "source-checked"
    },
    {
      "id": "US-2025-Q2-income_before_tax",
      "geography": "United States",
      "year": 2025,
      "population": "consumer units ranked by pretax income",
      "group": "Q2",
      "percentileBand": [
        20,
        40
      ],
      "statistic": "mean",
      "metric": "income_before_tax",
      "value": 46080,
      "unit": "USD/year",
      "source": "bls",
      "locator": "Table 3",
      "status": "source-checked"
    },
    {
      "id": "US-2025-Q2-annual_expenditure",
      "geography": "United States",
      "year": 2025,
      "population": "consumer units ranked by pretax income",
      "group": "Q2",
      "percentileBand": [
        20,
        40
      ],
      "statistic": "mean",
      "metric": "annual_expenditure",
      "value": 51405,
      "unit": "USD/year",
      "source": "bls",
      "locator": "Table 3",
      "status": "source-checked"
    },
    {
      "id": "US-2025-Q3-income_before_tax",
      "geography": "United States",
      "year": 2025,
      "population": "consumer units ranked by pretax income",
      "group": "Q3",
      "percentileBand": [
        40,
        60
      ],
      "statistic": "mean",
      "metric": "income_before_tax",
      "value": 78584,
      "unit": "USD/year",
      "source": "bls",
      "locator": "Table 3",
      "status": "source-checked"
    },
    {
      "id": "US-2025-Q3-annual_expenditure",
      "geography": "United States",
      "year": 2025,
      "population": "consumer units ranked by pretax income",
      "group": "Q3",
      "percentileBand": [
        40,
        60
      ],
      "statistic": "mean",
      "metric": "annual_expenditure",
      "value": 68983,
      "unit": "USD/year",
      "source": "bls",
      "locator": "Table 3",
      "status": "source-checked"
    },
    {
      "id": "US-2025-Q4-income_before_tax",
      "geography": "United States",
      "year": 2025,
      "population": "consumer units ranked by pretax income",
      "group": "Q4",
      "percentileBand": [
        60,
        80
      ],
      "statistic": "mean",
      "metric": "income_before_tax",
      "value": 126349,
      "unit": "USD/year",
      "source": "bls",
      "locator": "Table 3",
      "status": "source-checked"
    },
    {
      "id": "US-2025-Q4-annual_expenditure",
      "geography": "United States",
      "year": 2025,
      "population": "consumer units ranked by pretax income",
      "group": "Q4",
      "percentileBand": [
        60,
        80
      ],
      "statistic": "mean",
      "metric": "annual_expenditure",
      "value": 92250,
      "unit": "USD/year",
      "source": "bls",
      "locator": "Table 3",
      "status": "source-checked"
    },
    {
      "id": "US-2025-Q5-income_before_tax",
      "geography": "United States",
      "year": 2025,
      "population": "consumer units ranked by pretax income",
      "group": "Q5",
      "percentileBand": [
        80,
        100
      ],
      "statistic": "mean",
      "metric": "income_before_tax",
      "value": 286188,
      "unit": "USD/year",
      "source": "bls",
      "locator": "Table 3",
      "status": "source-checked"
    },
    {
      "id": "US-2025-Q5-annual_expenditure",
      "geography": "United States",
      "year": 2025,
      "population": "consumer units ranked by pretax income",
      "group": "Q5",
      "percentileBand": [
        80,
        100
      ],
      "statistic": "mean",
      "metric": "annual_expenditure",
      "value": 159512,
      "unit": "USD/year",
      "source": "bls",
      "locator": "Table 3",
      "status": "source-checked"
    },
    {
      "id": "US-2025-all-income_before_tax",
      "geography": "United States",
      "year": 2025,
      "population": "consumer units ranked by pretax income",
      "group": "all",
      "percentileBand": [
        0,
        100
      ],
      "statistic": "mean",
      "metric": "income_before_tax",
      "value": 110847,
      "unit": "USD/year",
      "source": "bls",
      "locator": "Table 3",
      "status": "source-checked"
    },
    {
      "id": "US-2025-all-annual_expenditure",
      "geography": "United States",
      "year": 2025,
      "population": "consumer units ranked by pretax income",
      "group": "all",
      "percentileBand": [
        0,
        100
      ],
      "statistic": "mean",
      "metric": "annual_expenditure",
      "value": 81905,
      "unit": "USD/year",
      "source": "bls",
      "locator": "Table 3",
      "status": "source-checked"
    },
    {
      "id": "US-2025-all-housing",
      "geography": "United States",
      "year": 2025,
      "population": "all consumer units",
      "group": "all",
      "statistic": "mean",
      "metric": "housing",
      "value": 27790,
      "unit": "USD/year",
      "source": "bls",
      "locator": "Table 1",
      "status": "source-checked"
    },
    {
      "id": "US-2025-all-food",
      "geography": "United States",
      "year": 2025,
      "population": "all consumer units",
      "group": "all",
      "statistic": "mean",
      "metric": "food",
      "value": 10633,
      "unit": "USD/year",
      "source": "bls",
      "locator": "Table 1",
      "status": "source-checked"
    },
    {
      "id": "US-2025-all-transportation",
      "geography": "United States",
      "year": 2025,
      "population": "all consumer units",
      "group": "all",
      "statistic": "mean",
      "metric": "transportation",
      "value": 13492,
      "unit": "USD/year",
      "source": "bls",
      "locator": "Table 1",
      "status": "source-checked"
    },
    {
      "id": "US-2025-all-healthcare",
      "geography": "United States",
      "year": 2025,
      "population": "all consumer units",
      "group": "all",
      "statistic": "mean",
      "metric": "healthcare",
      "value": 6470,
      "unit": "USD/year",
      "source": "bls",
      "locator": "Table 1",
      "status": "source-checked"
    },
    {
      "id": "US-2025-all-education",
      "geography": "United States",
      "year": 2025,
      "population": "all consumer units",
      "group": "all",
      "statistic": "mean",
      "metric": "education",
      "value": 1583,
      "unit": "USD/year",
      "source": "bls",
      "locator": "Table 1",
      "status": "source-checked"
    },
    {
      "id": "US-2025-all-utilities",
      "geography": "United States",
      "year": 2025,
      "population": "all consumer units",
      "group": "all",
      "statistic": "mean",
      "metric": "utilities",
      "value": 4931,
      "unit": "USD/year",
      "source": "bls",
      "locator": "Table 1",
      "status": "source-checked"
    },
    {
      "id": "US-2025-all-shelter",
      "geography": "United States",
      "year": 2025,
      "population": "all consumer units",
      "group": "all",
      "statistic": "mean",
      "metric": "shelter",
      "value": 17626,
      "unit": "USD/year",
      "source": "bls",
      "locator": "Table 1",
      "status": "source-checked"
    },
    {
      "id": "US-2025-all-food_at_home",
      "geography": "United States",
      "year": 2025,
      "population": "all consumer units",
      "group": "all",
      "statistic": "mean",
      "metric": "food_at_home",
      "value": 6491,
      "unit": "USD/year",
      "source": "bls",
      "locator": "Table 1",
      "status": "source-checked"
    },
    {
      "id": "United-States-2024-gross_average_wage_ppp",
      "geography": "United States",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_ppp",
      "value": 70627,
      "unit": "USD PPP/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "United-States-2024-gross_average_wage_market",
      "geography": "United States",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_market",
      "value": 70627,
      "unit": "USD/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "United-Kingdom-2024-gross_average_wage_ppp",
      "geography": "United Kingdom",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_ppp",
      "value": 78216,
      "unit": "USD PPP/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "United-Kingdom-2024-gross_average_wage_market",
      "geography": "United Kingdom",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_market",
      "value": 64379,
      "unit": "USD/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "Germany-2024-gross_average_wage_ppp",
      "geography": "Germany",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_ppp",
      "value": 88144,
      "unit": "USD PPP/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "Germany-2024-gross_average_wage_market",
      "geography": "Germany",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_market",
      "value": 65856,
      "unit": "USD/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "Ireland-2024-gross_average_wage_ppp",
      "geography": "Ireland",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_ppp",
      "value": 86235,
      "unit": "USD PPP/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "Ireland-2024-gross_average_wage_market",
      "geography": "Ireland",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_market",
      "value": 66762,
      "unit": "USD/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "Italy-2024-gross_average_wage_ppp",
      "geography": "Italy",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_ppp",
      "value": 58772,
      "unit": "USD PPP/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "Italy-2024-gross_average_wage_market",
      "geography": "Italy",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_market",
      "value": 37061,
      "unit": "USD/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "France-2024-gross_average_wage_ppp",
      "geography": "France",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_ppp",
      "value": 67318,
      "unit": "USD PPP/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "France-2024-gross_average_wage_market",
      "geography": "France",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_market",
      "value": 46793,
      "unit": "USD/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "Sweden-2024-gross_average_wage_ppp",
      "geography": "Sweden",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_ppp",
      "value": 63934,
      "unit": "USD PPP/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "Sweden-2024-gross_average_wage_market",
      "geography": "Sweden",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_market",
      "value": 48819,
      "unit": "USD/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "Spain-2024-gross_average_wage_ppp",
      "geography": "Spain",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_ppp",
      "value": 53185,
      "unit": "USD PPP/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "Spain-2024-gross_average_wage_market",
      "geography": "Spain",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_market",
      "value": 32985,
      "unit": "USD/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "Australia-2024-gross_average_wage_ppp",
      "geography": "Australia",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_ppp",
      "value": 72330,
      "unit": "USD PPP/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "Australia-2024-gross_average_wage_market",
      "geography": "Australia",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_market",
      "value": 64388,
      "unit": "USD/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "Canada-2024-gross_average_wage_ppp",
      "geography": "Canada",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_ppp",
      "value": 75586,
      "unit": "USD PPP/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "Canada-2024-gross_average_wage_market",
      "geography": "Canada",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_market",
      "value": 61446,
      "unit": "USD/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "Denmark-2024-gross_average_wage_ppp",
      "geography": "Denmark",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_ppp",
      "value": 88971,
      "unit": "USD PPP/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "Denmark-2024-gross_average_wage_market",
      "geography": "Denmark",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_market",
      "value": 71003,
      "unit": "USD/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "Netherlands-2024-gross_average_wage_ppp",
      "geography": "Netherlands",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_ppp",
      "value": 85877,
      "unit": "USD PPP/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "Netherlands-2024-gross_average_wage_market",
      "geography": "Netherlands",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_market",
      "value": 68451,
      "unit": "USD/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "Norway-2024-gross_average_wage_ppp",
      "geography": "Norway",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_ppp",
      "value": 82016,
      "unit": "USD PPP/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "Norway-2024-gross_average_wage_market",
      "geography": "Norway",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_market",
      "value": 67456,
      "unit": "USD/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "Poland-2024-gross_average_wage_ppp",
      "geography": "Poland",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_ppp",
      "value": 50089,
      "unit": "USD PPP/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "Poland-2024-gross_average_wage_market",
      "geography": "Poland",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_market",
      "value": 23471,
      "unit": "USD/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "Mexico-2024-gross_average_wage_ppp",
      "geography": "Mexico",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_ppp",
      "value": 19311,
      "unit": "USD PPP/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "Mexico-2024-gross_average_wage_market",
      "geography": "Mexico",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_market",
      "value": 9657,
      "unit": "USD/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "Colombia-2024-gross_average_wage_ppp",
      "geography": "Colombia",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_ppp",
      "value": 20293,
      "unit": "USD PPP/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "Colombia-2024-gross_average_wage_market",
      "geography": "Colombia",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_market",
      "value": 6868,
      "unit": "USD/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "China-2024-gross_average_wage_ppp",
      "geography": "China",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_ppp",
      "value": 34890,
      "unit": "USD PPP/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "China-2024-gross_average_wage_market",
      "geography": "China",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_market",
      "value": 16955,
      "unit": "USD/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "India-2024-gross_average_wage_ppp",
      "geography": "India",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_ppp",
      "value": 12478,
      "unit": "USD PPP/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "India-2024-gross_average_wage_market",
      "geography": "India",
      "year": 2024,
      "population": "national average worker, source-defined coverage",
      "group": "all",
      "statistic": "mean",
      "metric": "gross_average_wage_market",
      "value": 2959,
      "unit": "USD/year",
      "source": "oecd",
      "locator": "Table 7.5",
      "status": "source-checked"
    },
    {
      "id": "NYC-1800-city_population",
      "geography": "New York City",
      "year": 1800,
      "population": "Census-enumerated city residents",
      "group": "all",
      "statistic": "count",
      "metric": "city_population",
      "value": 60515,
      "unit": "persons",
      "source": "censusCities",
      "locator": "New York City row, corresponding census year",
      "boundary": "Historic city, Manhattan-centered",
      "reviewDate": "2026-12-10",
      "status": "source-checked",
      "limitations": "Not a household or class-specific measure; changing boundaries preclude simple like-for-like growth comparison."
    },
    {
      "id": "NYC-1850-city_population",
      "geography": "New York City",
      "year": 1850,
      "population": "Census-enumerated city residents",
      "group": "all",
      "statistic": "count",
      "metric": "city_population",
      "value": 515547,
      "unit": "persons",
      "source": "censusCities",
      "locator": "New York City row, corresponding census year",
      "boundary": "Historic city, before 1898 consolidation",
      "reviewDate": "2026-12-10",
      "status": "source-checked",
      "limitations": "Not a household or class-specific measure; changing boundaries preclude simple like-for-like growth comparison."
    },
    {
      "id": "NYC-1900-city_population",
      "geography": "New York City",
      "year": 1900,
      "population": "Census-enumerated city residents",
      "group": "all",
      "statistic": "count",
      "metric": "city_population",
      "value": 3437202,
      "unit": "persons",
      "source": "censusCities",
      "locator": "New York City row, corresponding census year",
      "boundary": "Consolidated five-borough city",
      "reviewDate": "2026-12-10",
      "status": "source-checked",
      "limitations": "Not a household or class-specific measure; changing boundaries preclude simple like-for-like growth comparison."
    },
    {
      "id": "LON-1457-1471-skilled-nominal_daily_wage",
      "geography": "London",
      "year": 1471,
      "periodStart": 1457,
      "periodEnd": 1471,
      "population": "London construction wage records",
      "group": "skilled",
      "statistic": "period mean",
      "metric": "nominal_daily_wage",
      "value": 8,
      "unit": "historical pence/day",
      "source": "rappaport1989",
      "locator": "Appendix 3 summary; base period 1457–71",
      "status": "source-checked",
      "reviewDate": "2026-12-11",
      "limitations": "Period means; not a 1475 observation, percentile, household income or real wage. Original accounts not independently inspected."
    },
    {
      "id": "LON-1457-1471-semi-skilled-nominal_daily_wage",
      "geography": "London",
      "year": 1471,
      "periodStart": 1457,
      "periodEnd": 1471,
      "population": "London construction wage records",
      "group": "semi-skilled",
      "statistic": "period mean",
      "metric": "nominal_daily_wage",
      "value": 5,
      "unit": "historical pence/day",
      "source": "rappaport1989",
      "locator": "Appendix 3 summary; base period 1457–71",
      "status": "source-checked",
      "reviewDate": "2026-12-11",
      "limitations": "Period means; not a 1475 observation, percentile, household income or real wage. Original accounts not independently inspected."
    },
    {
      "id": "LON-1500-1549-real_consumption_wage_index",
      "geography": "London",
      "year": 1500,
      "periodStart": 1500,
      "periodEnd": 1549,
      "population": "unskilled building labourers",
      "group": "occupation",
      "statistic": "published period index",
      "metric": "real_consumption_wage_index",
      "value": 100,
      "unit": "index (London 1500–1549 = 100)",
      "source": "broadberryGupta2006",
      "locator": "Table 3, p. 7, London row",
      "status": "source-checked",
      "reviewDate": "2026-12-11",
      "limitations": "50-year periods; index normalized to London 1500–1549 = 100. Commodity-basket-adjusted wages for unskilled building labourers; not household disposable income, observed annual earnings, exact checkpoint year or percentile. Constant paid days assumption limits conclusions."
    },
    {
      "id": "LON-1550-1599-real_consumption_wage_index",
      "geography": "London",
      "year": 1550,
      "periodStart": 1550,
      "periodEnd": 1599,
      "population": "unskilled building labourers",
      "group": "occupation",
      "statistic": "published period index",
      "metric": "real_consumption_wage_index",
      "value": 85,
      "unit": "index (London 1500–1549 = 100)",
      "source": "broadberryGupta2006",
      "locator": "Table 3, p. 7, London row",
      "status": "source-checked",
      "reviewDate": "2026-12-11",
      "limitations": "50-year periods; index normalized to London 1500–1549 = 100. Commodity-basket-adjusted wages for unskilled building labourers; not household disposable income, observed annual earnings, exact checkpoint year or percentile. Constant paid days assumption limits conclusions."
    },
    {
      "id": "LON-1600-1649-real_consumption_wage_index",
      "geography": "London",
      "year": 1600,
      "periodStart": 1600,
      "periodEnd": 1649,
      "population": "unskilled building labourers",
      "group": "occupation",
      "statistic": "published period index",
      "metric": "real_consumption_wage_index",
      "value": 80,
      "unit": "index (London 1500–1549 = 100)",
      "source": "broadberryGupta2006",
      "locator": "Table 3, p. 7, London row",
      "status": "source-checked",
      "reviewDate": "2026-12-11",
      "limitations": "50-year periods; index normalized to London 1500–1549 = 100. Commodity-basket-adjusted wages for unskilled building labourers; not household disposable income, observed annual earnings, exact checkpoint year or percentile. Constant paid days assumption limits conclusions."
    },
    {
      "id": "LON-1650-1699-real_consumption_wage_index",
      "geography": "London",
      "year": 1650,
      "periodStart": 1650,
      "periodEnd": 1699,
      "population": "unskilled building labourers",
      "group": "occupation",
      "statistic": "published period index",
      "metric": "real_consumption_wage_index",
      "value": 96,
      "unit": "index (London 1500–1549 = 100)",
      "source": "broadberryGupta2006",
      "locator": "Table 3, p. 7, London row",
      "status": "source-checked",
      "reviewDate": "2026-12-11",
      "limitations": "50-year periods; index normalized to London 1500–1549 = 100. Commodity-basket-adjusted wages for unskilled building labourers; not household disposable income, observed annual earnings, exact checkpoint year or percentile. Constant paid days assumption limits conclusions."
    },
    {
      "id": "LON-1700-1749-real_consumption_wage_index",
      "geography": "London",
      "year": 1700,
      "periodStart": 1700,
      "periodEnd": 1749,
      "population": "unskilled building labourers",
      "group": "occupation",
      "statistic": "published period index",
      "metric": "real_consumption_wage_index",
      "value": 110,
      "unit": "index (London 1500–1549 = 100)",
      "source": "broadberryGupta2006",
      "locator": "Table 3, p. 7, London row",
      "status": "source-checked",
      "reviewDate": "2026-12-11",
      "limitations": "50-year periods; index normalized to London 1500–1549 = 100. Commodity-basket-adjusted wages for unskilled building labourers; not household disposable income, observed annual earnings, exact checkpoint year or percentile. Constant paid days assumption limits conclusions."
    },
    {
      "id": "LON-1750-1799-real_consumption_wage_index",
      "geography": "London",
      "year": 1750,
      "periodStart": 1750,
      "periodEnd": 1799,
      "population": "unskilled building labourers",
      "group": "occupation",
      "statistic": "published period index",
      "metric": "real_consumption_wage_index",
      "value": 99,
      "unit": "index (London 1500–1549 = 100)",
      "source": "broadberryGupta2006",
      "locator": "Table 3, p. 7, London row",
      "status": "source-checked",
      "reviewDate": "2026-12-11",
      "limitations": "50-year periods; index normalized to London 1500–1549 = 100. Commodity-basket-adjusted wages for unskilled building labourers; not household disposable income, observed annual earnings, exact checkpoint year or percentile. Constant paid days assumption limits conclusions."
    },
    {
      "id": "LON-1800-1849-real_consumption_wage_index",
      "geography": "London",
      "year": 1800,
      "periodStart": 1800,
      "periodEnd": 1849,
      "population": "unskilled building labourers",
      "group": "occupation",
      "statistic": "published period index",
      "metric": "real_consumption_wage_index",
      "value": 98,
      "unit": "index (London 1500–1549 = 100)",
      "source": "broadberryGupta2006",
      "locator": "Table 3, p. 7, London row",
      "status": "source-checked",
      "reviewDate": "2026-12-11",
      "limitations": "50-year periods; index normalized to London 1500–1549 = 100. Commodity-basket-adjusted wages for unskilled building labourers; not household disposable income, observed annual earnings, exact checkpoint year or percentile. Constant paid days assumption limits conclusions."
    },
    {
      "id": "LON-2025-11-all-private_rent",
      "geography": "London",
      "year": 2025,
      "month": 11,
      "population": "private rented homes in London region",
      "group": "all",
      "statistic": "mean",
      "metric": "private_rent",
      "value": 2271,
      "unit": "GBP/month",
      "source": "onsRent2025",
      "locator": "English regions; November 2025, London",
      "status": "source-checked",
      "reviewDate": "2026-12-11",
      "limitations": "Published December 2025 vintage; subject to revision. Mean across private rentals, not household expense, bedroom-specific rent, social housing or an income tier."
    }
  ]
};

// Draft context is isolated from accepted observations and rank calculations.
window.MT_EVIDENCE.profileCensus = {
 "title": "U.S. Census Bureau · Demographic Trends in the 20th Century",
 "url": "https://www2.census.gov/prod2/2002pubs/censr-4.pdf",
 "status": "research draft · independent review pending",
 "columns": [
  "Residents",
  "Residents per square mile",
  "Households",
  "One person",
  "Two or more people",
  "Share living alone (% of households)"
 ],
 "locator": [
  "Table 1, A-1 (city: Table 4, A-6)",
  "Table 2, A-2 · Census 2000 land area",
  "Table 14A, A-45",
  "Table 14B, A-46",
  "Table 14C, A-47",
  "Table 14D, A-48"
 ],
 "scope": "Rows as tabulated for each census year. Boston only for route 02. Territorial counts retain table geography. Household data include sample estimates. Null means unavailable or inapplicable. No class or wealth inference.",
 "rows": {
  "26": {
   "1900": [
    2805346,
    357.8,
    604873,
    27725,
    577148,
    4.6
   ],
   "1950": [
    4690514,
    598.3,
    1305194,
    115334,
    1189860,
    8.8
   ],
   "2000": [
    6349097,
    809.8,
    2443580,
    684345,
    1759235,
    28.0
   ]
  },
  "27": {
   "1900": [
    1854184,
    46.8,
    360749,
    17728,
    343021,
    4.9
   ],
   "1950": [
    3318680,
    83.8,
    845259,
    55555,
    789704,
    6.6
   ],
   "2000": [
    7078515,
    178.8,
    2699173,
    676907,
    2022266,
    25.1
   ]
  },
  "28": {
   "1900": [
    908420,
    187.5,
    200640,
    9727,
    190913,
    4.8
   ],
   "1950": [
    2007280,
    414.3,
    569638,
    41609,
    528029,
    7.3
   ],
   "2000": [
    3405565,
    702.9,
    1301670,
    344224,
    957446,
    26.4
   ]
  },
  "29": {
   "1900": [
    6302115,
    140.6,
    1303174,
    42914,
    1260260,
    3.3
   ],
   "1950": [
    10498012,
    234.2,
    2915879,
    229609,
    2686270,
    7.9
   ],
   "2000": [
    12281054,
    274.0,
    4777003,
    1320941,
    3456062,
    27.7
   ]
  },
  "30": {
   "1900": [
    7268894,
    154.0,
    1608170,
    74623,
    1533547,
    4.6
   ],
   "1950": [
    14830192,
    314.1,
    4325139,
    416898,
    3908241,
    9.6
   ],
   "2000": [
    18976457,
    401.9,
    7056860,
    1982742,
    5074118,
    28.1
   ]
  },
  "31": {
   "1900": [
    428556,
    410.1,
    92735,
    4157,
    88578,
    4.5
   ],
   "1950": [
    791896,
    757.8,
    225447,
    20050,
    205397,
    8.9
   ],
   "2000": [
    1048319,
    1003.2,
    408424,
    116678,
    291746,
    28.6
   ]
  },
  "32": {
   "1900": [
    1188044,
    121.6,
    239837,
    9893,
    229944,
    4.1
   ],
   "1950": [
    2343001,
    239.7,
    641222,
    47669,
    593553,
    7.4
   ],
   "2000": [
    5296486,
    541.9,
    1980859,
    495459,
    1485400,
    25.0
   ]
  },
  "33": {
   "1900": [
    184735,
    94.6,
    39007,
    1428,
    37579,
    3.7
   ],
   "1950": [
    318085,
    162.8,
    90390,
    7679,
    82711,
    8.5
   ],
   "2000": [
    783600,
    401.1,
    298736,
    74639,
    224097,
    25.0
   ]
  },
  "34": {
   "1900": [
    1883669,
    254.0,
    408993,
    16111,
    392882,
    3.9
   ],
   "1950": [
    4835329,
    651.9,
    1373637,
    97600,
    1276037,
    7.1
   ],
   "2000": [
    8414350,
    1134.4,
    3064645,
    751287,
    2313358,
    24.5
   ]
  },
  "35": {
   "1900": [
    1893810,
    38.9,
    367565,
    17118,
    350447,
    4.7
   ],
   "1950": [
    4061929,
    83.4,
    994356,
    53394,
    940962,
    5.4
   ],
   "2000": [
    8049313,
    165.2,
    3132013,
    795271,
    2336742,
    25.4
   ]
  },
  "36": {
   "1900": [
    1340316,
    44.5,
    267859,
    16683,
    251176,
    6.2
   ],
   "1950": [
    2117027,
    70.3,
    514638,
    35171,
    479467,
    6.8
   ],
   "2000": [
    4012012,
    133.2,
    1533854,
    383142,
    1150712,
    25.0
   ]
  },
  "37": {
   "1900": [
    2216331,
    38.3,
    450712,
    28666,
    422046,
    6.4
   ],
   "1950": [
    3444578,
    59.5,
    889269,
    61252,
    828017,
    6.9
   ],
   "2000": [
    8186453,
    141.4,
    3006369,
    710523,
    2295846,
    23.6
   ]
  },
  "38": {
   "1900": [
    411588,
    45.9,
    96534,
    6426,
    90108,
    6.7
   ],
   "1950": [
    533242,
    59.5,
    155203,
    16584,
    138619,
    10.7
   ],
   "2000": [
    1235786,
    137.8,
    474606,
    116014,
    358592,
    24.4
   ]
  },
  "39": {
   "1900": [
    343641,
    37.2,
    80559,
    4260,
    76299,
    5.3
   ],
   "1950": [
    377747,
    40.8,
    103496,
    9758,
    93738,
    9.4
   ],
   "2000": [
    608827,
    65.8,
    240634,
    63112,
    177522,
    26.2
   ]
  },
  "40": {
   "1900": [
    694466,
    22.5,
    161588,
    8646,
    152942,
    5.4
   ],
   "1950": [
    913774,
    29.6,
    254443,
    24828,
    229615,
    9.8
   ],
   "2000": [
    1274923,
    41.3,
    518200,
    139969,
    378231,
    27.0
   ]
  },
  "41": {
   "1900": [
    4157545,
    101.5,
    934674,
    41226,
    893448,
    4.4
   ],
   "1950": [
    7946627,
    194.1,
    2313990,
    196419,
    2117571,
    8.5
   ],
   "2000": [
    11353140,
    277.3,
    4445773,
    1215614,
    3230159,
    27.3
   ]
  },
  "42": {
   "1900": [
    2516462,
    70.2,
    567072,
    21281,
    545791,
    3.8
   ],
   "1950": [
    3934224,
    109.7,
    1168916,
    107490,
    1061426,
    9.2
   ],
   "2000": [
    6080485,
    169.5,
    2336306,
    605428,
    1730878,
    25.9
   ]
  },
  "43": {
   "1900": [
    4821550,
    86.7,
    1024189,
    39431,
    984758,
    3.8
   ],
   "1950": [
    8712176,
    156.7,
    2582000,
    252958,
    2329042,
    9.8
   ],
   "2000": [
    12419293,
    223.4,
    4591779,
    1229807,
    3361972,
    26.8
   ]
  },
  "44": {
   "1900": [
    2420982,
    42.6,
    542358,
    24728,
    517630,
    4.6
   ],
   "1950": [
    6371766,
    112.2,
    1790702,
    145009,
    1645693,
    8.1
   ],
   "2000": [
    9938444,
    175.0,
    3785661,
    993607,
    2792054,
    26.2
   ]
  },
  "45": {
   "1900": [
    2069042,
    38.1,
    420327,
    18593,
    401734,
    4.4
   ],
   "1950": [
    3434575,
    63.2,
    967448,
    79175,
    888273,
    8.2
   ],
   "2000": [
    5363675,
    98.8,
    2084544,
    557875,
    1526669,
    26.8
   ]
  },
  "46": {
   "1900": [
    1751394,
    22.0,
    337284,
    19388,
    317896,
    5.7
   ],
   "1950": [
    2982483,
    37.5,
    845265,
    84200,
    761065,
    10.0
   ],
   "2000": [
    4919479,
    61.8,
    1895127,
    509468,
    1385659,
    26.9
   ]
  },
  "47": {
   "1900": [
    2231853,
    39.9,
    476710,
    20242,
    456468,
    4.2
   ],
   "1950": [
    2621073,
    46.9,
    780167,
    79359,
    700808,
    10.2
   ],
   "2000": [
    2926324,
    52.4,
    1149276,
    313083,
    836193,
    27.2
   ]
  },
  "48": {
   "1900": [
    3106665,
    45.1,
    646872,
    25197,
    621675,
    3.9
   ],
   "1950": [
    3954653,
    57.4,
    1197597,
    130367,
    1067230,
    10.9
   ],
   "2000": [
    5595211,
    81.2,
    2194594,
    599808,
    1594786,
    27.3
   ]
  },
  "49": {
   "1900": [
    2147174,
    54.0,
    434228,
    15430,
    418798,
    3.6
   ],
   "1950": [
    2944806,
    74.1,
    778754,
    56902,
    721852,
    7.3
   ],
   "2000": [
    4041769,
    101.7,
    1590647,
    414095,
    1176552,
    26.0
   ]
  },
  "50": {
   "1900": [
    2020616,
    49.0,
    399017,
    14033,
    384984,
    3.5
   ],
   "1950": [
    3291718,
    79.9,
    871474,
    56180,
    815294,
    6.4
   ],
   "2000": [
    5689283,
    138.0,
    2232905,
    576401,
    1656504,
    25.8
   ]
  },
  "51": {
   "1900": [
    1828697,
    36.0,
    370980,
    23436,
    347544,
    6.3
   ],
   "1950": [
    3061743,
    60.3,
    786839,
    52479,
    734360,
    6.7
   ],
   "2000": [
    4447100,
    87.6,
    1737080,
    453898,
    1283182,
    26.1
   ]
  },
  "52": {
   "1900": [
    1551270,
    33.1,
    316114,
    21512,
    294602,
    6.8
   ],
   "1950": [
    2178914,
    46.5,
    554765,
    42681,
    512084,
    7.7
   ],
   "2000": [
    2844658,
    60.6,
    1046434,
    257708,
    788726,
    24.6
   ]
  },
  "53": {
   "1900": [
    1311564,
    25.2,
    262421,
    12002,
    250419,
    4.6
   ],
   "1950": [
    1909511,
    36.7,
    524391,
    45566,
    478825,
    8.7
   ],
   "2000": [
    2673400,
    51.3,
    1042696,
    266585,
    776111,
    25.6
   ]
  },
  "54": {
   "1900": [
    1381625,
    31.7,
    281449,
    20248,
    261201,
    7.2
   ],
   "1950": [
    2683516,
    61.6,
    724945,
    66544,
    658401,
    9.2
   ],
   "2000": [
    4468976,
    102.6,
    1656053,
    419200,
    1236853,
    25.3
   ]
  },
  "55": {
   "1900": [
    790391,
    11.5,
    161946,
    10468,
    151478,
    6.5
   ],
   "1950": [
    2233351,
    32.5,
    663203,
    71031,
    592172,
    10.7
   ],
   "2000": [
    3450654,
    50.3,
    1342293,
    358560,
    983733,
    26.7
   ]
  },
  "56": {
   "1900": [
    3048710,
    11.6,
    582055,
    25376,
    556679,
    4.4
   ],
   "1950": [
    7711194,
    29.5,
    2189178,
    194799,
    1994379,
    8.9
   ],
   "2000": [
    20851820,
    79.6,
    7393354,
    1752141,
    5641213,
    23.7
   ]
  },
  "57": {
   "1900": [
    243329,
    1.7,
    52125,
    10335,
    41790,
    19.8
   ],
   "1950": [
    591024,
    4.1,
    175470,
    25332,
    150138,
    14.4
   ],
   "2000": [
    902195,
    6.2,
    358667,
    98422,
    260245,
    27.4
   ]
  },
  "58": {
   "1900": [
    161772,
    2.0,
    35819,
    6796,
    29023,
    19.0
   ],
   "1950": [
    588637,
    7.1,
    169110,
    18437,
    150673,
    10.9
   ],
   "2000": [
    1293953,
    15.6,
    469645,
    105175,
    364470,
    22.4
   ]
  },
  "59": {
   "1900": [
    92531,
    1.0,
    18632,
    3405,
    15227,
    18.3
   ],
   "1950": [
    290529,
    3.0,
    84185,
    10317,
    73868,
    12.3
   ],
   "2000": [
    493782,
    5.1,
    193608,
    50980,
    142628,
    26.3
   ]
  },
  "60": {
   "1900": [
    539700,
    5.2,
    122349,
    13330,
    109019,
    10.9
   ],
   "1950": [
    1325089,
    12.8,
    391235,
    48844,
    342391,
    12.5
   ],
   "2000": [
    4301261,
    41.5,
    1658238,
    435778,
    1222460,
    26.3
   ]
  },
  "61": {
   "1900": [
    195310,
    1.6,
    45510,
    5134,
    40376,
    11.3
   ],
   "1950": [
    681187,
    5.6,
    176993,
    16056,
    160937,
    9.1
   ],
   "2000": [
    1819046,
    15.0,
    677971,
    172181,
    505790,
    25.4
   ]
  },
  "62": {
   "1900": [
    122931,
    1.1,
    27817,
    5690,
    22127,
    20.5
   ],
   "1950": [
    749587,
    6.6,
    210374,
    25710,
    184664,
    12.2
   ],
   "2000": [
    5130632,
    45.2,
    1901327,
    472006,
    1429321,
    24.8
   ]
  },
  "63": {
   "1900": [
    276749,
    3.4,
    55208,
    4312,
    50896,
    7.8
   ],
   "1950": [
    688862,
    8.4,
    187825,
    17059,
    170766,
    9.1
   ],
   "2000": [
    2233169,
    27.2,
    701281,
    124756,
    576525,
    17.8
   ]
  },
  "64": {
   "1900": [
    42335,
    0.4,
    10472,
    2742,
    7730,
    26.2
   ],
   "1950": [
    160083,
    1.5,
    50241,
    8061,
    42180,
    16.0
   ],
   "2000": [
    1998257,
    18.2,
    751165,
    186745,
    564420,
    24.9
   ]
  },
  "65": {
   "1900": [
    1485053,
    9.5,
    324690,
    41055,
    283635,
    12.6
   ],
   "1950": [
    10586223,
    67.9,
    3333406,
    466018,
    2867388,
    14.0
   ],
   "2000": [
    33871648,
    217.2,
    11502870,
    2708308,
    8794562,
    23.5
   ]
  },
  "66": {
   "1900": [
    413536,
    4.3,
    87545,
    10174,
    77371,
    11.6
   ],
   "1950": [
    1521341,
    15.8,
    479047,
    61608,
    417439,
    12.9
   ],
   "2000": [
    3421399,
    35.6,
    1333723,
    347624,
    986099,
    26.1
   ]
  },
  "67": {
   "1900": [
    518103,
    7.8,
    107171,
    14262,
    92909,
    13.3
   ],
   "1950": [
    2378963,
    35.8,
    735746,
    103607,
    632139,
    14.1
   ],
   "2000": [
    5894121,
    88.6,
    2271398,
    594325,
    1677073,
    26.2
   ]
  },
  "68": {
   "1900": [
    63592,
    0.1,
    null,
    null,
    null,
    null
   ],
   "1950": [
    128643,
    0.2,
    null,
    null,
    null,
    null
   ],
   "2000": [
    626932,
    1.1,
    221600,
    52060,
    169540,
    23.5
   ]
  },
  "69": {
   "1900": [
    154001,
    24.0,
    null,
    null,
    null,
    null
   ],
   "1950": [
    499794,
    77.8,
    null,
    null,
    null,
    null
   ],
   "2000": [
    1211537,
    188.6,
    403240,
    88153,
    315087,
    21.9
   ]
  },
  "70": {
   "1900": [
    958800,
    39.8,
    183780,
    5155,
    178625,
    2.8
   ],
   "1950": [
    2005552,
    83.3,
    518281,
    35450,
    482831,
    6.8
   ],
   "2000": [
    1808344,
    75.1,
    736481,
    199587,
    536894,
    27.1
   ]
  },
  "71": {
   "1900": [
    1470495,
    18.0,
    319422,
    16803,
    302619,
    5.3
   ],
   "1950": [
    1905299,
    23.3,
    586650,
    66178,
    520472,
    11.3
   ],
   "2000": [
    2688418,
    32.9,
    1037891,
    280387,
    757504,
    27.0
   ]
  },
  "72": {
   "1900": [
    1066300,
    13.9,
    217990,
    12437,
    205553,
    5.7
   ],
   "1950": [
    1325510,
    17.2,
    394148,
    41331,
    352817,
    10.5
   ],
   "2000": [
    1711263,
    22.3,
    666184,
    183550,
    482634,
    27.6
   ]
  },
  "73": {
   "1900": [
    319146,
    4.6,
    63360,
    7774,
    55586,
    12.3
   ],
   "1950": [
    619636,
    9.0,
    162105,
    14679,
    147426,
    9.1
   ],
   "2000": [
    642200,
    9.3,
    257152,
    75420,
    181732,
    29.3
   ]
  },
  "74": {
   "1900": [
    401570,
    5.3,
    82290,
    7375,
    74915,
    9.0
   ],
   "1950": [
    652740,
    8.6,
    182978,
    18139,
    164839,
    9.9
   ],
   "2000": [
    754844,
    9.9,
    290245,
    80040,
    210205,
    27.6
   ]
  },
  "75": {
   "1900": [
    528542,
    9.8,
    113629,
    10848,
    102781,
    9.5
   ],
   "1950": [
    2771305,
    51.4,
    821501,
    90401,
    731100,
    11.0
   ],
   "2000": [
    15982378,
    296.4,
    6337929,
    1687303,
    4650626,
    26.6
   ]
  },
  "02": {
   "1900": [
    560892,
    null,
    null,
    null,
    null,
    null
   ],
   "1950": [
    801444,
    null,
    null,
    null,
    null,
    null
   ]
  },
  "06": {
   "1900": [
    1293697,
    null,
    null,
    null,
    null,
    null
   ],
   "1950": [
    2071605,
    null,
    null,
    null,
    null,
    null
   ],
   "2000": [
    1517550,
    null,
    null,
    null,
    null,
    null
   ]
  },
  "07": {
   "1900": [
    3437202,
    null,
    null,
    null,
    null,
    null
   ],
   "1950": [
    7891957,
    null,
    null,
    null,
    null,
    null
   ],
   "2000": [
    8008278,
    null,
    null,
    null,
    null,
    null
   ]
  },
  "10": {
   "1900": [
    1698575,
    null,
    null,
    null,
    null,
    null
   ],
   "1950": [
    3620962,
    null,
    null,
    null,
    null,
    null
   ],
   "2000": [
    2896016,
    null,
    null,
    null,
    null,
    null
   ]
  }
 }
};
