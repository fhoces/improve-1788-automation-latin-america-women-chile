# Improvement report: Automation in Latin America, women's risk

| | |
|---|---|
| Study | Automation in Latin America: Are Women at Higher Risk of Losing Their Jobs? |
| Authors | Pablo Egana-delSol, Monserrat Bustelo, Laura Ripani, Nicolas Soler and Mariana Viollaz, 2022 |
| Version used | Technological Forecasting and Social Change 175, article 121333 (online November 2021), https://doi.org/10.1016/j.techfore.2021.121333 |
| Census score before | 2 of 6: method described in detail; no code or data published |
| Census score after | 4 of 6: the chain runs from public files for Chile, a result the paper prints, and misses for men; mark "Chile only, the four-country headline needs survey files behind a sign-in" |
| Date | 29 December 2026 |
| Done by | Claude Opus, under the census project's improvement protocol |
| Cost | 5.66 dollars at API list prices: 2.69 for the searches, the code and its checks and 2.97 for the second check and this repository |

## 1. Summary
The authors published no code and no data, and three of their four surveys sit behind a sign-in. This improvement adds code written from the paper that computes the share of Chilean women and men at high risk of automation from the public OECD survey file for Chile, the Frey and Osborne probabilities and a public occupation crosswalk. It matches the printed share for Chilean women (20.9 against 21.0 percent) and misses the share for men (39.7 against 18.1 percent), so the score is 4.

## 2. What the authors published
The article names its data (the OECD PIAAC survey for Chile, 2014, and the World Bank STEP surveys for Bolivia and Colombia, 2012, and El Salvador, 2013) and describes the method in section 4 and Appendix Table A1. No code, data or supplement was found. Searched on 23 December 2026 at scoring (the article page, GitHub, Zenodo, Hugging Face, Mendeley Data, IDEAS, Crossref; OSF, Harvard Dataverse and openICPSR could not be searched) and again on 29 December 2026 (GitHub repositories and code by title and author, DataCite): nothing. The 2020 working-paper version at the Inter-American Development Bank was not opened, because that site refuses automated requests.

## 3. What was improved
Code of the census project, written from the paper (folder `code/`), runs the chain for Chile: the sample of section 3, the seven task measures of Table A1 built from the PIAAC answers and standardized as the paper says, the link of each worker's 3-digit occupation to the Frey and Osborne probabilities through the crosswalk, the weighted fractional regression of equation 1 fitted separately for women and men, the reweighting of equation 2 until the weights settle, and the shares at a probability of 0.70 or more. The reading of the Frey and Osborne table, of the crosswalk and the reweighting routine come from the census project's public code for "Is Technology Widening the Gender Gap?" (github.com/fhoces/improve-1701-gender-gap-automation-risk), which built on its code for studies of Arntz, Gregory and Zierahn (improve-575 and improve-394).

## 4. How it was checked
Against Table 3, row Chile (`test/check.py`, results in `out/checks.txt`). Rule: within 4 percent and the same direction, and rounding to the whole percent that the text prints.
- Share of women at high risk: ours 20.855, printed 21.024 (text: 21 percent). Passed.
- Share of men at high risk: ours 39.746, printed 18.086 (text: 18 percent). Failed.
- Mean risk: women 0.557 against 0.573, men 0.602 against 0.571. Both failed.
- Gap between women and men: ours -18.9 points, printed +2.9 (women higher). Failed: our reading reverses the direction.
- Sample size: ours 1,659 women and 1,370 men, printed 1,446 and 1,233. Failed. No plain reading of the sample gives the printed counts.
- Four planted errors: probabilities shuffled across occupations (0 and 0 percent), occupation linked at one digit (22.0 and 43.0), one model for both sexes (22.9 and 21.7), farm and mining workers and all ages kept (20.7 and 46.1). The first three move the share of women outside the rule. The fourth leaves it inside (20.7) and fails only because the share of men already misses, so it shows nothing. Since the share of men misses without any planted error, these tests can only be read on the share of women. At the second check, households as employers dropped from the sample (a wrong filter) moved the share of women to 26.3, and the check caught it.
- A run from a clean copy gave identical files.
- Diagnostics after the result, never used for the score (`out/diagnostics.txt`): the share of men stays between 31.8 and 39.7 percent under unweighted shares, no survey weight in the fit, a probit link, one line per occupation pair, and no reweighting. The occupation-based share of men, before any regression, is 36.7 percent (women 27.9). Where the gap lies is not settled. The regression differs too: the coefficients that the paper prints for Chile in Appendix Table A2 differ from ours, most for education (men -0.32 against our -0.89, women -0.19 against -0.94). The numbers of estimation rows printed in Tables 5 and A2 for Chile (3,013 for men, 2,449 for women) fit a link at 4 digits of the occupation code better than the link at 3 digits that section 4 states (about 2.8 and 1.9 rows a worker at 4 digits, 8.6 and 6.1 at 3, printed 2.4 and 1.7). With the 4-digit link both shares miss: women 32.4, men 32.2.

## 5. What it does not do
It does not rebuild the headline of the paper, the four-country shares of 21 percent for women and 19 percent for men, nor the results for Bolivia, Colombia and El Salvador. It does not reproduce the printed sample of Chile. It was never run on the authors' files.

## 6. Choices the paper does not state
All are switches in `code/settings.py` and listed with their place in the paper in `out/choices.tsv`. The main ones: which 4-digit codes of the crosswalk stand for a 3-digit group, and one line per distinct SOC code; non-users of a computer counted as "never" on the computer items; items standardized, averaged and standardized again; education split at 13 years and age groups as in Table 2; a logit link; shares weighted with the survey weight.

## 7. How to get the data
- OECD PIAAC public-use file for Chile, free, no sign-in: webfs.oecd.org/piaac/cy1-puf-data/CSV/prgchlp1.csv.
- Frey and Osborne (2013), "The Future of Employment", Oxford Martin School, appendix table (free PDF).
- US Bureau of Labor Statistics crosswalk ISCO-08 to SOC 2010 (bls.gov/soc/isco_soc_crosswalk.xls). The site refuses automated downloads; open it in a browser.
- World Bank STEP household surveys of Bolivia and Colombia 2012 (microdata.worldbank.org, catalog entries 2011 and 2012): a free account and sign-in are needed. The El Salvador survey of 2013 was not found in the catalog. Not obtained.
The repository holds no data.

## 8. How to run it
Python 3.11 with pandas, numpy, scipy, pymupdf and openpyxl. Put the three input files in one folder (the survey file in a subfolder `piaac/`). From the folder `improved/`:
`python3 code/run_all.py <inputs folder>` for the shares (about ten seconds), `python3 test/check.py <inputs folder> out` for the checks and the planted errors, and `python3 test/diagnostics.py <inputs folder> out` for the diagnostics.

## 9. Files
In `improved/`: `code/` (settings, model, driver), `test/` (checks against the printed values, diagnostics), `out/` (results, checks, diagnostics, choices), `log/frozen.txt` (the choices written before the first run, with lines added later and dated), `inputs/SOURCES.tsv` (each input with its address and checksum; the inputs are not included).

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 4 of 6, does not change.
