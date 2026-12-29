# Improvement of "Automation in Latin America: Are Women at Higher Risk of Losing Their Jobs?" (Egana-delSol, Bustelo, Ripani, Soler and Viollaz)

Technological Forecasting and Social Change 175 (2022), article 121333.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, that goes from public files to the paper's shares of Chilean women and men at high risk of automation (Table 3, panel B,
row Chile). It runs from end to end, matches the share for women and misses the share for men. The four-country headline is not rebuilt.
Everything is in `improved/`. It holds none of the authors' materials and no input data.

## Where to get the original materials

- **The paper** (open access): https://doi.org/10.1016/j.techfore.2021.121333. The authors published no code and no data for it. Section 2 of
  the report lists the places searched.
- **OECD PIAAC public-use file for Chile** (free, no sign-in): https://webfs.oecd.org/piaac/cy1-puf-data/CSV/prgchlp1.csv. Save it as
  `piaac/prgchlp1.csv` inside the inputs folder.
- **Frey and Osborne (2013), The Future of Employment**, appendix table of 702 probabilities:
  https://www.oxfordmartin.ox.ac.uk/downloads/academic/The_Future_of_Employment.pdf. Save it as `frey_osborne_2013.pdf`.
- **US Bureau of Labor Statistics, ISCO-08 to 2010 SOC crosswalk**: https://www.bls.gov/soc/isco_soc_crosswalk.xls. The site refuses
  scripted downloads; open it in a browser and save it as `isco_soc_crosswalk.xlsx`.
- **World Bank STEP household surveys** of Bolivia and Colombia (2012) and El Salvador (2013), needed for the other three countries and the
  headline: https://microdata.worldbank.org, after a free sign-in. Not used here.

## Running

Python 3.11 with numpy, pandas, scipy, openpyxl and PyMuPDF. From `improved/`, with the inputs in one folder:

    python3 code/run_all.py <inputs folder>              # shares of Chilean women and men at high risk, about ten seconds
    python3 test/check.py <inputs folder> out            # checks against the printed values and the planted errors
    python3 test/diagnostics.py <inputs folder> out      # diagnostics after the result
