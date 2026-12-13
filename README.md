# Under-ice conditions at NEON's Crampton and Little Rock lakes

How is changing lake ice affecting lake ecosystems in the Northern Highland Lake District near Land O' Lakes, Wisconsin, and the other way round? This project brings together data from:

- **NEON** (National Ecological Observatory Network) at
  - **CRAM** (Crampton Lake)
  - **LIRO** (Little Rock Lake)
  - **UNDE** (the UNDERC tower)
- **NOAA** weather and climate records
- **Sentinel-2 and Sentinel-1** satellite imagery

and builds an interactive dashboard of winter, ice and climate conditions.

> **Live dashboard: <https://rendodge.github.io/neon-lake-ice/>** (GitHub Pages; served from [`winter_under_ice_dashboard.html`](winter_under_ice_dashboard.html) on `main`, so it updates whenever a rebuilt dashboard is pushed).
> The research background, literature, full findings and a draft **Methods** section (§9) are in [`lake_ice_research_ideas.md`](lake_ice_research_ideas.md).

## Key findings (winters 2016–2026; see §7 of the research doc for details)

- **Ice dates from Sentinel-2 (2017–2026):**
  - Ice-on runs from late October to early December, ice-off from early April to early May, and the ice season lasts 133–184 days.
  - **How ice is detected:** a seasonal reflectance threshold detects bare ice, which Sentinel-2's built-in classifier mislabels as water. It agrees with all 24 NEON field visits where ice was measured.
  - **Winter 2023–24:** the lakes opened in mid-March, refroze, and lost their ice for good in early April.
- **What sets ice timing:**
  - **Ice-on** follows November air temperature (r ≈ 0.8).
  - **Ice-off** follows March–April air temperature (r ≈ −0.8) and, even more closely, the date the snow melts out on land (r = 0.92 at Crampton).
- **Ice thickness:** for the same amount of cold, snowier periods had **thicker** total ice, about 0.4 cm per cm of snow. That points to white (snow) ice forming as snow loads the ice, not to snow insulating it.
- **Black vs white ice (modelled):**
  - A calibrated daily ice model (RMSE 10.5 cm against NEON measurements) estimates **about 20–25% white ice** at peak thickness, ranging from 3% to 52% between winters.
  - White ice comes mainly from snow-load flooding.
  - There's no trend over 2018–2026.
- **Climate context, from NOAA homogenized data:**
  - **Winter warming:** Vilas County winters (Dec–Mar) warmed **+3.2 °C per century since 1951, about +2.4 °C so far**, the same rate as Northern Hemisphere land.
  - **Freeze–thaw days:** up **+1.7 days per decade** (about 29 → 43 per winter).
  - **Raw station records hide both trends.** Raw records from NOAA's volunteer stations show almost none of this, because of an artificial cooling shift in the 1970s–80s, probably when stations changed the time of day they were read.
- **Under-ice biogeochemistry:**
  - Bottom water goes nearly anoxic under the ice.
  - Winter methane rose after 2023, but that coincides with a change of analysing lab, so it can't yet be attributed to the lakes.

Correlations rest on only 9–10 winters, and the black/white split is modelled, not measured. The research doc lists the caveats and the next steps.

## Repository layout

| File | What it does |
|---|---|
| `neon_download.py` | Command-line tool for the NEON Data API: `list`, `info <product>`, `get <product> <site> <YYYY-MM>` |
| `download_winter.py` | Downloads NEON winter lake data (CRAM, LIRO), UNDE air temperature, NOAA snow/precipitation, the Minocqua temperature history, and NOAA county/global climate series |
| `tidy_winter.py` | Cleans the raw downloads into analysis tables in `data/winter_tidy/` |
| `fetch_nclimgrid.py` | Downloads NOAA nClimGrid-Daily county averages (homogenized daily temperature) from AWS |
| `s2_ice.py` | Sentinel-2 lake outlines, per-scene ice classification and ice-on/off dates → `data/sentinel2/` |
| `s1_ice.py` | Sentinel-1 radar backscatter over the lakes → `data/sentinel1/` |
| `ice_model.py` | Daily black/white ice model, calibrated jointly against NEON total ice and NTL-LTER white/total ice (even winters) → `data/model/` |
| `validate_ice_ntl.py` | Tests the ice model's black/white split on NTL-LTER ice cores, held-out odd winters (needs the EDI knb-lter-ntl.34 folder in `data/`; downloads the Minocqua GHCN-Daily record if missing) |
| `validate_ice_lrl.py` | Tests the ice model on Little Rock Lake ice cores, 1984–2000 (needs the EDI knb-lter-ntl.249 and .419 folders in `data/`) |
| `underice_algae.py` | Under-ice phytoplankton vs white ice, snow and light in South Sparkling Bog, 2019–2021 (needs the EDI knb-lter-ntl.418 and .419 folders in `data/`) |
| `algae_vs_ice.py` | Screens NEON algae chemistry (C:N, δ¹³C, δ¹⁵N, active chlorophyll) against the preceding winter's ice and climate → `data/algae/` |
| `nitrate_vs_algae.py` | Tests nitrate against spring algal C:N, and what drives nitrate under the ice → `data/chemistry/` |
| `download_microbes.py`, `nitrifiers.py` | Bacteria and archaea identified by DNA (NEON DP1.20141.002), and the nitrate-making groups under the ice → `data/microbes_tidy/` |
| `bog_nitrifiers.py` | Looks for *Nitrosospira* in NTL-LTER's bog lake bacteria series, 2005–2009 → `data/ntl_microbes/` |
| `ntl_microbes.py` | NTL-LTER microbes: Lake Mendota nitrifiers by season, bacterial growth under ice, and lake traits vs bacteria → `data/ntl_microbes/`. Needs EDI packages knb-lter-ntl.46, .76 and .81 |
| `download_spring.py` | Downloads spring depth profiles, buoy sensors and zooplankton → `data/spring/`, `data/zooplankton/` |
| `madison_ice.py` | Freeze and thaw dates for Lakes Mendota and Monona, including winters that froze more than once → `data/ntl/madison_ice_periods.csv` |
| `refreeze_ntl.py` | NTL lakes that opened and refroze in March 2024 vs lakes that stayed shut → `data/ntl/refreeze_ntl*`. Needs EDI packages knb-lter-ntl.29, .1, .35 and .37 in `data/` |
| `refreeze_2024.py` | What happened under water when both lakes opened and refroze in March 2024 → `data/spring_tidy/` |
| `camera_ice.py` | Daily ice/open-water classification from NEON's lakeshore cameras (PhenoCam), checked against the Sentinel-2 dates → `data/camera/` |
| `chem_vs_ice.py` | NEON surface water chemistry: under-ice vs open water, links to ice and algal C:N, single-lab trends → `data/chemistry/` |
| `underice_light.py` | Water clarity vs colour at the NEON lakes; under-ice light budget per winter, checked against NEON PAR |
| `ntl_test.py` | Independent test of the Sentinel-2 ice method on 5 NTL-LTER lakes (needs the EDI knb-lter-ntl.32 CSV in `data/ntl/`) |
| `landscape_lakes.py` | District inventory of 1,170 lakes (NHD, NLCD, Sentinel-2 colour) and the winter light-limitation hypothesis index |
| `download_extra.py` | Riparian structure, groundwater and lake water isotopes, surface-water microbe qPCR and sequencing metadata (NEON) |
| `download_inverts.py` | Macroinvertebrate microscope counts and DNA metabarcoding (NEON DP1.20120, DP1.20126) → `data/inverts/` |
| `invert_taxonomy.py` | Checks how detailed and consistent the invertebrate identifications are across labs and against DNA; writes a harmonized genus table → `data/inverts_tidy/` |
| `backbone_match.py` | Checks every invertebrate name against the GBIF Backbone Taxonomy and the Catalogue of Life → `data/inverts_tidy/backbone_names.csv` |
| `download_phytoplankton.py` | Algae cell counts and biovolume (NEON DP1.20166) → `data/phytoplankton/` |
| `phytoplankton_composition.py` | Phytoplankton composition by biovolume, 2015–2020, with lab-change checks → `data/phytoplankton_tidy/` |
| `phytoplankton_backbone.py` | Checks phytoplankton names against the GBIF backbone and the Catalogue of Life → `data/phytoplankton_tidy/` |
| `extra_products.py` | Tidies those products; lake vs groundwater isotopes, protocol-aware under-ice qPCR tests, sequencing inventory |
| `build_ice_fatalities.py` | Lake-ice deaths in MN, WI, MI and ND since 2015 (official DNR tables + news) → `data/ice_fatalities/` |
| `fatality_sites.py`, `point_weather.py`, `fatality_ice.py` | Location and depth of each ice-death site, gridded weather and estimated freeze-up, and modelled white/black ice on the day → `data/ice_fatalities/` |
| `fatality_normals.py`, `fatality_warmth.py`, `plot_fatality_ice.py` | Ice and weather before each ice death vs the same lake and date in other winters, with charts → `data/ice_fatalities/` |
| `make_timelapse.py` | True-colour Sentinel-2 time-lapse videos of each lake → `assets/timelapse_<SITE>.mp4` |
| `make_camera_timelapse.py` | Daily time-lapse videos from NEON's lakeshore cameras → `assets/camera_timelapse_<SITE>.mp4` |
| `study_map.py` | Study-area map for the dashboard: land cover, lake outlines, state line and locator → `assets/study_area_landcover.png`, `data/landscape/study_map.json` |
| `build_dashboard.py` + `dashboard_template.html` | Builds `winter_under_ice_dashboard.html` from all of the above |
| `lake_ice_research_ideas.md` | Literature review, research ideas, findings and next steps |
| `neon_data_products_inventory.csv` | All 204 NEON data products, with sites and date ranges |
| `neon_ice_snow_thickness_CRAM_LIRO.csv` | Ice and snow thickness at every NEON winter field visit |

**Data included in the repo** (about 250 MB, so the analysis can be re-run without downloading anything):

| Folder | Contents |
|---|---|
| `data/winter/` | Raw NEON winter files (Dec–Mar) for CRAM and LIRO: temperature chain, under-water PAR, littoral temperature, depth/DO profiles with ice and snow thickness, dissolved gases. Also UNDE air temperature (Oct–May). These are NEON's original files, including the field-staff `recordedBy`/`measuredBy` fields NEON publishes. |
| `data/DP1.00002.001/` | First test download: Harvard Forest (HARV) air temperature, October 2026. |
| `data/noaa/` | NOAA GHCN-Daily station files (snow, precipitation, Minocqua temperature since 1903; regional and other-NEON-site stations), nClimGrid-Daily county averages, Climate at a Glance county and global series, and trend tables (`regional/results/`, `other_sites/`). |
| `data/winter_tidy/`, `data/sentinel2/`, `data/sentinel1/`, `data/model/` | Derived tables: tidy NEON/NOAA data, satellite ice results, ice-model output. |

The download scripts refresh all of these from the original sources.

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

**NEON API token:** NEON's data downloads need a free token. Create one under *My Account* at <https://data.neonscience.org/myaccount>, then save it outside the repo:

```bash
pbpaste > ~/.neon_token && chmod 600 ~/.neon_token     # or: export NEON_TOKEN=...
```

The scripts read `~/.neon_token` or `NEON_TOKEN`. **Never commit the token.**

## Running the full pipeline

```bash
.venv/bin/python download_winter.py      # NEON + NOAA downloads (a few hundred MB)
.venv/bin/python fetch_nclimgrid.py      # NOAA nClimGrid-Daily county averages
.venv/bin/python tidy_winter.py          # tidy tables
.venv/bin/python s2_ice.py               # Sentinel-2 ice dates (slow on first run; cached afterwards)
.venv/bin/python s1_ice.py               # Sentinel-1 backscatter
.venv/bin/python ice_model.py            # black/white ice model + calibration (needs data/knb-lter-ntl.34.35/)
.venv/bin/python validate_ice_ntl.py     # held-out test against NTL-LTER white/black ice cores
.venv/bin/python validate_ice_lrl.py     # test on Little Rock Lake ice cores
.venv/bin/python underice_algae.py       # under-ice algae vs white ice and light
.venv/bin/python algae_vs_ice.py         # algae chemistry vs winter conditions
.venv/bin/python nitrate_vs_algae.py     # nitrate vs algal C:N
.venv/bin/python download_microbes.py    # bacteria and archaea by DNA
.venv/bin/python nitrifiers.py           # nitrate-making microbes
.venv/bin/python make_camera_timelapse.py   # lakeshore camera videos
.venv/bin/python chem_vs_ice.py          # water chemistry under ice vs open water
.venv/bin/python camera_ice.py           # lakeshore camera ice dates (downloads ~9,000 PhenoCam images; slow first run)
.venv/bin/python underice_light.py       # clarity vs colour; under-ice light budget
.venv/bin/python ntl_test.py             # independent test on NTL-LTER lakes (after adding the EDI CSV)
.venv/bin/python landscape_lakes.py      # district lake inventory + hypothesis map
.venv/bin/python download_extra.py       # riparian, isotopes, microbes
.venv/bin/python download_inverts.py     # macroinvertebrate counts and DNA
.venv/bin/python invert_taxonomy.py      # taxonomy evaluation and harmonized table
.venv/bin/python backbone_match.py       # names vs GBIF backbone and Catalogue of Life
.venv/bin/python download_phytoplankton.py        # algae counts
.venv/bin/python phytoplankton_composition.py     # composition by date
.venv/bin/python phytoplankton_backbone.py        # names vs GBIF backbone and Catalogue of Life
.venv/bin/python extra_products.py       # tidy + stats -> data/extra_tidy/
.venv/bin/python make_timelapse.py       # Sentinel-2 time-lapse videos
.venv/bin/python study_map.py            # study-area map
.venv/bin/python build_dashboard.py      # → winter_under_ice_dashboard.html
```

The satellite steps read small windows of cloud-hosted imagery and need no account. Sentinel-2 comes from [Earth Search](https://earth-search.aws.element84.com/v1) and Sentinel-1 RTC from [Microsoft Planetary Computer](https://planetarycomputer.microsoft.com/).

## Data sources and credits

- **NEON:** data products listed in the dashboard footer, from the [NEON Data Portal](https://data.neonscience.org). NEON is a project of the U.S. National Science Foundation, operated by Battelle. Please cite the NEON data products you use (see each product's page for its DOI and citation).
- **NOAA NCEI:**
  - [GHCN-Daily](https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily) station data
  - [nClimDiv / Climate at a Glance](https://www.ncei.noaa.gov/access/monitoring/climate-at-a-glance/)
  - [nClimGrid-Daily](https://www.ncei.noaa.gov/products/land-based-station/nclimgrid-daily) (Durre et al. 2022)
  - [NOAAGlobalTemp](https://www.ncei.noaa.gov/products/land-based-station/noaa-global-temp)
- **Copernicus Sentinel-2 and Sentinel-1 data** (ESA), accessed through Element 84 Earth Search and Microsoft Planetary Computer.
- **Literature:** listed with links in [`lake_ice_research_ideas.md`](lake_ice_research_ideas.md).
