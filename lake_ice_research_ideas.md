# Lake ice quality and ecology near Land O' Lakes, WI: literature and research ideas

*Drafted 2026-12-10, updated the same day with analysis results (see **§7 Findings so far** and **§8 Revised next steps**). The literature came from a Consensus search, and the NEON product list came from the NEON API inventory (`neon_data_products_inventory.csv`). The charts are in `winter_under_ice_dashboard.html`.*

## 1. Study area: NEON sites near Land O' Lakes

| NEON site | Type | Notes |
|---|---|---|
| **CRAM**, Crampton Lake | Aquatic (lake) | 52 data products. Buoy, sensors at multiple depths, biological and chemical sampling |
| **LIRO**, Little Rock Lake | Aquatic (lake) | 84 data products (it also has groundwater wells) |
| **UNDE**, UNDERC | Terrestrial | 92 data products. Flux tower, snow, precipitation, phenology cameras, soils |

All three are in the Northern Highland Lake District, close to the **NTL-LTER** lakes (Trout, Sparkling, Allequash and others). The NTL-LTER program has long records of ice on/off dates and ice and snow thickness, which complement NEON well. *(The NTL-LTER details are from my general knowledge, not this search. Check their data catalog.)*

## 2. Key literature

### Ice loss and phenology trends
- **Sharma et al. 2019, *Nature Climate Change*.** [Widespread loss of lake ice around the Northern Hemisphere in a warming world](https://consensus.app/papers/details/w:c6f82adf-92bc-43cf-8df4-34327eac4e49/?utm_source=claude_desktop). Uses 513 lakes. Finds that air temperature, lake depth, elevation and shoreline complexity control ice cover, and projects large increases in lakes with intermittent ice.
- **Sharma et al. 2021, *JGR Biogeosciences*.** [Loss of Ice Cover, Shifting Phenology, and More Extreme Events in Northern Hemisphere Lakes](https://consensus.app/papers/details/w:cceed3a2-6e10-4925-9e6e-88baf16cd6b5/?utm_source=claude_desktop). Uses 60 long records. Ice duration is about 17 days shorter per century, and the trend since 1992 is about six times faster than earlier periods.
- **Woolway et al. 2020, *Nature Reviews Earth & Environment*.** [Global lake responses to climate change](https://consensus.app/papers/details/w:52348893-27e1-44d2-981a-5a5a0a328ce6/?utm_source=claude_desktop). The standard review of lake physical responses to warming: ice, surface temperature, mixing and evaporation.
- **Li et al. 2022, *Nature Communications*.** [Earlier ice loss accelerates lake warming in the Northern Hemisphere](https://consensus.app/papers/details/w:ecab4c32-8296-434a-bd1a-84787875c975/?utm_source=claude_desktop). Warming in the ice-off months is about 1.4 times the open-water rate.
- **Zhou et al. 2026, *PNAS*.** [Rapid acceleration of ice-cover loss … above critical air temperature thresholds](https://consensus.app/papers/details/w:299d61fd-6a13-472a-8325-7c8dd59f81f6/?utm_source=claude_desktop). Ice loss becomes much more sensitive once winter air temperature passes a threshold.
- **Basu et al. 2024, *Water Resources Research*.** [Phenological Shifts in Lake Ice Cover Across the Northern Hemisphere](https://consensus.app/papers/details/w:c2b90c4b-e3f2-41b1-90d0-43f62ffd3b31/?utm_source=claude_desktop). Uses 2,499 lakes from community-science records.

### Ice quality: black ice vs white ice
- **Weyhenmeyer et al. 2022, *Nature Communications*.** [Towards critical white ice conditions in lakes under global warming](https://consensus.app/papers/details/w:3ffdbfed-8d21-4a92-b955-2ace4e9ae4e4/?utm_source=claude_desktop). A hemisphere-wide sampling campaign found that the share of white ice grows through the winter. They attribute this to air temperatures moving back and forth around 0 °C. **This is the central paper for your question.**
- **Culpepper et al. 2024, *Nature Reviews Earth & Environment*.** [Lake ice quality in a warming world](https://consensus.app/papers/details/w:087c3217-2d81-47ff-8480-92c3bc8edb6f/?utm_source=claude_desktop). A review of declining ice quality and its effects on light, primary production, mixotrophs and food webs. It calls for better methods to measure ice quality.
- **Donini et al. 2026, *GRL*.** [Bayesian Estimates of Ice Optical Properties for Lake Ice Modeling](https://consensus.app/papers/details/w:58c76870-d966-4bc9-b6a3-31329a77f13a/?utm_source=claude_desktop). Gives albedo and attenuation coefficients for black ice, white ice and snow, which you can use to model under-ice light.

### Under-ice ecology
- **Hampton et al. 2017, *Ecology Letters*.** [Ecology under lake ice](https://consensus.app/papers/details/w:b2d6ef49-f1fc-48e8-a586-0cea1a7f37b5/?utm_source=claude_desktop). A synthesis of 101 lakes: winter chlorophyll a averages about 43% of summer levels, and winter conditions carry over into the following summer.
- **Socha et al. 2023, *L&O*.** [Under-ice plankton community response to snow removal experiment in bog lake](https://consensus.app/papers/details/w:25203841-bc7a-447d-a3d4-8693e3037270/?utm_source=claude_desktop). **A whole-lake experiment in northern Wisconsin (South Sparkling Bog).** The white-ice vs black-ice ratio drove the size of the plankton response.
- **Hrycik et al. 2020, *L&O*.** [Under-ice mesocosms reveal the primacy of light…](https://consensus.app/papers/details/w:3a9023e4-34d4-40b3-9679-33f4c30e636c/?utm_source=claude_desktop). Light is the main control on winter phytoplankton, but zooplankton grazing also matters.
- **Cavaliere et al. 2021, *JGR-B*.** [The Lake Ice Continuum Concept](https://consensus.app/papers/details/w:ce3f6ded-cb1f-4ae6-8d8c-19e4e1266c04/?utm_source=claude_desktop). A conceptual framework running from snow-covered ice, to clear ice, to no ice.
- **Jansen et al. 2021, *JGR-B*.** [Winter Limnology: How do Hydrodynamics and Biogeochemistry Shape Ecosystems Under Ice?](https://consensus.app/papers/details/w:4d61f781-297c-4b89-b5d6-1d3899d57a25/?utm_source=claude_desktop). Covers oxygen depletion, convection, and the open questions where physics and biology interact.
- **Jakobsson et al. 2025, *Freshwater Biology*.** [Effects of Changing Snow and Ice Cover Conditions on Phytoplankton…](https://consensus.app/papers/details/w:26cf3a55-6cb8-4868-9c35-377d70db704a/?utm_source=claude_desktop). Uses 22 years of data from Lake Erken. Snow on ice lowers chlorophyll exponentially and shifts the community toward mixotrophs. Longer ice cover leads to more spring chlorophyll.
- **Meyer et al. 2026, *Ecosphere*.** [Nutritional content of phytoplankton communities under ice](https://consensus.app/papers/details/w:475173a4-ebf4-41ab-8719-58e76f3ad9f7/?utm_source=claude_desktop). Under-ice communities are rich in polyunsaturated fatty acids (PUFAs), so changes in ice can change food quality for consumers.

### Remote sensing of lake ice
- **Wang et al. 2021, *GRL*.** [High-Resolution Mapping of Ice Cover Changes in Over 33,000 Lakes Across the North Temperate Zone](https://consensus.app/papers/details/w:ba7c726f-7a6a-49c3-8ea2-61c413f981f8/?utm_source=claude_desktop). Uses 0.55 million Landsat scenes from 1985–2020 and explicitly covers the northern US.
- **He et al. 2025, *GRL*.** [Modeling Daily Ice Cover … With a Long Short-Term Memory Neural Network](https://consensus.app/papers/details/w:5dd1e1a8-39c7-415f-a795-1d72bbb3b967/?utm_source=claude_desktop). Fills gaps between Landsat observations to produce daily ice cover.
- **Zhang et al. 2019, *Remote Sensing*.** [Remote Sensing of Lake Ice Phenology across a Range of Lakes Sizes, ME, USA](https://consensus.app/papers/details/w:e0933809-1e55-4330-986a-3825946c99eb/?utm_source=claude_desktop). Combines MODIS and Landsat and works for lakes as small as 0.13 km². Relevant because CRAM and LIRO are small lakes.
- **Vandevort et al. 2026, *Glacies*.** [Characterizing Ice Phenology Variability of Small Lakes … Harmonized Landsat-Sentinel-2](https://consensus.app/papers/details/w:18646ca8-9370-449b-b293-2295f0366fa1/?utm_source=claude_desktop). Uses HLS plus a probability model to fill in the days without imagery.
- **Murfitt et al. 2020** ([Sentinel-1 time-series methods](https://consensus.app/papers/details/w:879867de-5aeb-4489-8a23-7b42879875ec/?utm_source=claude_desktop)), **Nguyen et al. 2026** ([Sentinel-1 classified with a Random Forest trained on Sentinel-2 labels, 31,000 lakes](https://consensus.app/papers/details/w:19e913d0-1bfb-4652-91ed-10e399fba4af/?utm_source=claude_desktop)) and **Tom et al. 2020** ([Sentinel-1 deep learning](https://consensus.app/papers/details/w:86ba8e4d-034f-43ec-aa83-577e7aea0d22/?utm_source=claude_desktop)). These are SAR methods that work through clouds and in darkness.

**Gap:** nearly all satellite work maps ice *presence* (on/off dates). Mapping ice *quality*, meaning black vs white ice, from space is mostly untested. Culpepper et al. say outright that better ways to measure ice quality are needed. That makes it an opening for your project.

## 3. NEON products to use (at CRAM, LIRO and UNDE)

**Lake physics and chemistry (CRAM, LIRO)**
- `DP1.20055.001`: water temperature and conductivity from the subsurface moored array. *This is the under-ice record: check whether it is deployed in winter.*
- `DP1.20264.001`: temperature at specific depths. `DP1.20054.001`: surface water temperature.
- `DP1.20288.001`: water quality sonde (dissolved oxygen, chlorophyll and phycocyanin fluorescence, fDOM, turbidity).
- `DP1.20261.001`: PAR below the water surface. `DP1.20042.001`: PAR at the water surface.
- `DP1.20097.001`: dissolved CO₂, CH₄ and N₂O. `DP1.20093.001`: surface water chemistry (DOC, nutrients, color).
- `DP1.20252.001`: Secchi depth. `DP1.20254.001`: depth profiles.
- `DP1.20002.001`: **land-water interface images**. These are camera photos of the lake and could serve as ground truth for ice on/off dates and possibly ice surface type.
- `DP4.00132.001`: bathymetry, to get lake depth and volume.

**Biology (CRAM, LIRO)**
- `DP1.20163/20166.001`: periphyton, seston and phytoplankton. `DP1.20219.001`: zooplankton. `DP1.20221.001`: zooplankton metabarcoding.
- `DP1.20107.001`: fish. `DP1.20120.001`: macroinvertebrates. `DP1.20138/20141.002/20282.001`: microbes.

**Weather and snow (UNDE, plus the lake buoys)**
- `DP1.00002.001`: air temperature (already downloaded). `DP1.20271.001`: air temperature and humidity on the buoy.
- `DP1.00042.001`: **snow depth and understory phenology images**. *Checked: these are photos of a snow stake only (PhenoCam), with no numeric snow depth in the API. Snow depth was taken from NOAA stations instead; see §7.* `DP1.00044/45.001`: precipitation.
- `DP1.00023.001`: net radiation. `DP1.20032.001`: net radiation above water on the buoy.
- `DP3.30015.001` and `DP3.30024.001`: LiDAR canopy height and elevation. Useful for estimating how sheltered each lake is from wind.

## 4. Research ideas

### Idea 1: A satellite ice record for the lake district, checked against NEON
**Question:** How have ice-on, ice-off and ice duration changed across hundreds of Vilas and Oneida County lakes, and which lake traits explain the differences?
- Build a record of ice on/off for each lake from **Landsat 5/7/8/9 (1984 onward)** combined with **Sentinel-2 (2017 onward)**, using HLS (Harmonized Landsat-Sentinel) where possible. Add **Sentinel-1 SAR (2015 onward)** to fill cloudy weeks.
- **Check the satellite dates** against NEON's land-water interface camera images (CRAM, LIRO) and NTL-LTER ice records.
- Predictors: lake area and depth (NEON bathymetry and public lake datasets), water color and DOC, how sheltered the lake is (LiDAR canopy), and air temperature.
- *Feasibility:* CRAM and LIRO are small, so use 10 m Sentinel-2 and Sentinel-1 data plus a buffer inward from the shoreline. MODIS pixels are too coarse for these lakes.
- **Status: done for CRAM and LIRO, 2017–2026** (`s2_ice.py`; §7.2). The next step is to scale it up to the whole lake district.

### Idea 2: Mapping ice *quality* from satellites (the gap in the literature)
**Question:** Can Sentinel-1 backscatter together with Sentinel-2 or Landsat reflectance tell apart black ice, white ice and snow-covered ice?
- Bare black ice is dark in optical imagery, while white ice and snow are bright, but they differ in near-infrared and shortwave-infrared reflectance and in albedo. C-band SAR backscatter reacts to bubbles, the ice-water boundary and wet snow.
- **Training data:** ice cores or auger holes you measure yourself (black vs white ice thickness and snow depth) on several lakes on dates with satellite passes. NTL-LTER ice and snow measurements would add more.
- **Process link:** use UNDE air temperature, precipitation and snow depth to count winter thaw–refreeze cycles and rain-on-snow events. Weyhenmeyer et al. 2022 identify this as the mechanism that forms white ice. Test whether winters with many such cycles show a white-ice signature in satellite data.
- **Status (§7.2, §7.5, §7.6):** Sentinel-1 radar **can't see new black ice**: it's as dark as calm water. Radar also has **no coverage over these lakes in 2023–2024**. Sentinel-2 *reflectance* does separate bare ice (green ≈ 0.03) from water (≤ 0.011) and from white ice or snow (≈ 0.2–1), which makes optical ice-quality mapping on snow-free dates the most promising route. Freeze–thaw days **have increased** (+1.7 days per decade since 1952, homogenized data), so this hypothesis is very much alive. Ground-truth cores remain the critical missing piece.

### Idea 3: Ice → ecology (how ice conditions affect the lake ecosystem)
**Question:** Do winters with more white ice, more snow or shorter ice cover change under-ice light, oxygen and plankton, and do those effects carry into the following open-water season?
- **Winter predictors:** ice duration (Idea 1), a white-ice or snow index (Idea 2, or estimated from weather), and modeled under-ice light using the optical coefficients from Donini et al. 2026.
- **Responses at CRAM and LIRO:** under-ice temperature and conductivity (moored array), dissolved oxygen and chlorophyll from the sonde, dissolved CO₂ and CH₄ built up at ice-off, spring phytoplankton biomass and composition, zooplankton, and microbial communities.
- Compare the two lakes, which differ in clarity and groundwater connection, using roughly ten winters of NEON data (about 2016–2026).

### Idea 4: Ecology → ice (the reverse direction)
**Question:** Do lake color and DOC, productivity and fall heat storage change when and how ice forms?
- Browner (high-DOC) lakes absorb more heat near the surface and stratify differently. Test whether they freeze earlier or later, and lose ice earlier, across many lakes.
- Use **Landsat and Sentinel-2 water color** (for example dominant wavelength or CDOM proxies) and **Landsat thermal band 10/11 surface temperature** in the fall as predictors of ice-on date. Check these against NEON's DOC, fDOM, Secchi depth and temperature profiles.
- Within a lake: does a late-fall algal bloom or a DOC pulse (NEON sonde and chemistry) come before a later freeze or different ice quality?

### Idea 5: Landscape and snow controls
**Question:** How do the surrounding forest and snowfall control snow on the ice and the black/white ice ratio?
- Combine UNDE snow depth images, precipitation and LiDAR canopy height around each lake's shoreline with satellite snow and ice reflectance. Sheltered lakes keep their snow, while windswept lakes get scoured, which changes light and ice quality.

## 5. Suggested first steps
1. Download NEON winter data (December–April, all years) for CRAM and LIRO: `DP1.20055.001`, `DP1.20288.001`, `DP1.20264.001` and `DP1.20002.001` (camera images). Check how much winter coverage there actually is, since lake buoys are often taken out over winter.
2. Download UNDE air temperature, snow depth and precipitation for the same winters, and count thaw cycles around 0 °C.
3. Prototype Idea 1 in Google Earth Engine (Sentinel-2, Sentinel-1 and Landsat collections) for CRAM and LIRO, and compare against the camera images.
4. Get the NTL-LTER ice and snow records for nearby lakes to validate against and to extend the record back in time.

## 6. Update: under-ice data actually in NEON (checked 2026-12-10)

| Data | Winter coverage at CRAM and LIRO | Notes |
|---|---|---|
| `DP1.20055.001` moored temperature chain | Dec–Mar, winters 2022–2026 | About 10 depths, 30-min data. Feb 2025 at LIRO: 8 of 10 sensors complete, 2 empty |
| `DP1.20054.001` littoral surface water temp | Dec–Mar, 2018–2026 | Near-shore sensors, mostly complete |
| `DP1.20261.001` **PAR under water** | Dec–Mar, 2018–2026 | Under-ice light. The two sensors differ a lot (one reads about 0, so it is probably buried under snow or ice). Read the QF and science-review flags |
| `DP1.20254.001` depth profiles | 2–3 visits per winter, 2016–2026 | Temperature and DO by depth, **plus `iceThickness` and `snowThickness`**. Total ice only, no black/white split |
| `DP1.20097.001` dissolved CO₂, CH₄, N₂O | 2–3 visits per winter | Under-ice gas build-up |
| `DP1.20093.001` water chemistry, `DP1.20252.001` Secchi | 2–3 visits per winter | |
| `DP1.20138` / `DP1.20282.001` microbes | February each year | |
| `DP1.20002.001` lakeshore camera images | Every winter | Ground truth for ice on/off and snow on ice |
| Water quality sonde (DO, chlorophyll, fDOM) `DP1.20288`, phytoplankton, zooplankton, nitrate, buoy weather | **No winter data** | The buoy and sonde are removed in winter |

All the ice and snow thickness records are in `neon_ice_snow_thickness_CRAM_LIRO.csv` (42 visits). LIRO 2024-01 shows snow = 6.50 m, which is almost certainly a units or entry error.

## 7. Findings so far (analysis of 2026-12-10)

All numbers below come from the scripts in this folder. The charts are in `winter_under_ice_dashboard.html`.

### 7.1 Data assembled
| Source | What | Script / file |
|---|---|---|
| NEON (CRAM, LIRO) | Winter temperature chain, under-water PAR, littoral temperature, DO profiles with ice and snow thickness, dissolved gases | `download_winter.py` → `data/winter/`, `tidy_winter.py` → `data/winter_tidy/` |
| NEON (UNDE) | Tower air temperature, Oct–May | same |
| NOAA GHCN-Daily | Snow depth, snowfall and precipitation: LAND O LAKES 11.7 W (CRAM, 2 km) and MINOCQUA (LIRO, 13 km). Minocqua daily max/min since 1903 | `download_winter.py` → `data/noaa/` |
| NOAA nClimDiv / Climate at a Glance | Homogenized Dec–Mar county means (Vilas, Oneida, Iron, Gogebic); global and Northern Hemisphere Dec–Feb anomalies | `download_winter.py` |
| NOAA nClimGrid-Daily ("scaled") | Homogenized daily county averages, Dec–Mar 1951–2026 | `fetch_nclimgrid.py` |
| Sentinel-2 L2A (Earth Search) | 1,327 Oct–May scenes over the two lakes | `s2_ice.py` → `data/sentinel2/` |
| Sentinel-1 RTC (Planetary Computer) | 123 scenes per lake | `s1_ice.py` → `data/sentinel1/` |

### 7.2 Ice-on and ice-off from satellites (2017–2026)
- **Method that works:** a seasonal threshold on lake-median green and NIR **reflectance**. Sentinel-2's built-in scene classifier mislabels bare and wet ice as water (e.g., CRAM 6 Mar 2024: green 0.23, NEON measured 19 cm ice, classifier said water). The reflectance method agrees with **all 24 NEON ice visits** that had a clear image within 3 days.
- **Dates:** ice-on 9 Nov–5 Dec (CRAM) and 31 Oct–29 Nov (LIRO); ice-off 7 Apr–6 May; duration 135–169 days (CRAM, mean 154) and 133–184 days (LIRO, mean 155). The uncertainty is the half-gap between clear images, ±1 to ±22 days.
- **Winter 2023–24:** ice formed about 23–25 Nov. Both lakes **opened about 13 March and refroze** in the 17–28 March cold snap, with final ice-off 7–8 April.
- **Sentinel-1 radar:** about 80% agreement with Sentinel-2 (threshold about −18 dB VV). New black ice is as dark as calm water, and there are **no scenes in 2023–2024**, because Sentinel-1B failed in Dec 2021. It's useful only as a cross-check.

### 7.3 Ice timing vs climate (9–10 winters; treat as indicative)
| Relationship | CRAM | LIRO |
|---|---|---|
| Ice-on vs November air temperature (UNDE) | r = 0.81, p = 0.008, +2.6 days/°C | r = 0.79, p = 0.010, +3.7 days/°C |
| Ice-off vs March–April air temperature | r = −0.76, p = 0.011, −4.7 days/°C | r = −0.83, p = 0.003, −5.9 days/°C |
| Ice duration vs Nov–Apr air temperature | r = −0.56, p = 0.12 | r = −0.56, p = 0.12 |
| Ice duration vs Dec–Mar snow depth (land) | r = 0.65, p = 0.056 (partial r given temperature = 0.46) | r = 0.70, p = 0.036 (partial 0.55) |
| Ice-off vs March–April snow depth | r = 0.85, p = 0.002 (partial 0.60) | r = 0.79, p = 0.006 (partial 0.60) |
| Ice-off vs snow melt-out date on land | **r = 0.92, p < 0.001**, ice-off ≈ 8 days later | r = 0.85, p = 0.002, ≈ 25 days later (station is 13 km away) |

Ice timing follows the temperature of the months when it happens, not the whole-winter mean. Snow lingering into spring delays ice-off beyond what temperature alone explains (partial r ≈ 0.6), but snow and cold are correlated (r ≈ −0.6 to −0.7), so they can't be fully separated with 10 winters.

### 7.4 Ice thickness (41 NEON visits, 18 lake-winters)
- Thickness follows Stefan's law against freezing degree-days since ice-on: **1.48 × √FDD cm** (r = 0.78).
- **For the same cold, snowier periods had *thicker* total ice:** about **+0.38 cm of ice per cm of land snow** (95% CI 0.17–0.53, bootstrap over lake-winters; robust to dropping 2024 and to using one visit per winter). Insulation alone would predict the opposite, so **snow-load flooding (white ice) is the likely cause**. NEON doesn't record the black/white split, so this is inferred.

### 7.5 Black vs white ice (modelled; `ice_model.py`)
- A daily model has black-ice growth with snow insulation, white ice from snow-load flooding, rain and meltwater refreezing as slush, and water heat flux. It's driven by UNDE temperature and NOAA snow and precipitation, and runs from the Sentinel-2 ice-on date. Snow on ice = 0.30× (CRAM) and 0.52× (LIRO) land snow, from NEON visits.
- Calibrated against NEON total thickness: **RMSE 10.5 cm, bias +3.4 cm, r = 0.69** (15 parameter sets within 15% of the best are kept as the uncertainty ensemble).
- **White share at peak thickness:** CRAM 3–37% (median 20%), LIRO 9–52% (median 24%). Whitest: LIRO 2022–23 (52%) and 2019–20. Least white: 2023–24 and 2024–25. **No trend 2018–2026.** The ranking of winters is robust across the ensemble (Spearman ≥ 0.95).
- **Flooding dominates.** Refrozen rain and meltwater adds only 0–4 cm, because in these winters rain mostly fell in warm spells that also melted ice, or on bare ice that drained. Modelled white share tracks total snowfall (r = 0.54 and 0.70), but only weakly tracks the *share* of freeze–thaw days (r = 0.30 and 0.41, not significant).
- **Limits:** the refreeze rate and drainage are poorly constrained, and the model under-melts and over-thins in some warm spells (Dec 2023). Only measured black/white layers can confirm the split.

### 7.6 Climate context: raw vs homogenized records (important correction)
- **Winter warming, Dec–Mar 1951–2026:** NOAA's homogenized Vilas County series shows **+3.2 °C per century (95% CI 1.3–5.2, p < 0.001), about +2.4 °C since 1951**. Oneida, Iron and Gogebic show +3.4 to +3.5. This matches Northern Hemisphere land (+3.2, Dec–Feb) and is about twice the global land+ocean rate (+1.5).
- **Raw NOAA cooperative stations understate it:** 9 stations including Minocqua and Rhinelander give a median of about +0.9 °C per century. Minocqua's raw record steps about 1.5 °C cooler relative to the county series in the 1970s–80s, consistent with stations switching from afternoon to morning observation times.
- **Freeze–thaw days (Dec–Mar), homogenized nClimGrid-Daily, Vilas County:** **+1.7 days per decade since 1952 (95% CI 0.9–2.6, p < 0.001)**, from about 29 days per winter in the 1950s to about 43 in the 2020s. Neighbouring counties show +2.0 to +2.3. Winter 2023–24 had 59, the most since 1952. *The raw Minocqua record shows no trend, so earlier "no trend" statements were an artifact.* Note that these counts use county-average daily max/min.
- **Other NEON regions (nearest long NOAA station, Dec–Mar 1951–2026):** Toolik/Bettles AK +5.3 °C per century (p = 0.0001); Prairie Lake/Jamestown Airport ND +3.2 (p = 0.02); Harvard Forest/Amherst MA +1.2 (raw, not significant). See `data/noaa/other_sites/winter_trends_1951_2026.csv`.

### 7.7 Under-ice conditions in NEON data
- **Oxygen:** CRAM bottom water goes nearly anoxic under ice (e.g., 0.4–0.5 mg/L at 18 m in Feb–Mar). LIRO 8.5 m was at 0.4 mg/L in Feb 2025.
- **Methane:** surface winter CH₄ was higher in 2023–2026 (median 3.2 → 7.4 ppmv headspace; Kendall p = 0.001). However, the **analysing lab changed** (Kansas → Utah State in 2024 → Boston University in 2026), and both lakes' March 2023 values are an identical-looking 55.0 ppmv, so this is **not yet attributable to lake change**. Values are headspace ppmv, not dissolved concentrations.
- **Under-ice light:** the littoral PAR sensors were replaced in winter 2024 (130/140 → 170/180), so levels across that change aren't comparable. Winter 2024, with little snow and thin ice, had the most under-ice light.

### 7.8 Algae chemistry vs the preceding winter (exploratory; `algae_vs_ice.py`)
- **Data:** NEON periphyton, seston and phytoplankton chemistry (`DP1.20163.001`), 2015–2025, open water only: spring (Apr–Jun), July and September. Sample types are phytoplankton (pelagic) and epixylon (periphyton on submerged wood). Values come from the per-sample lab table (2015–2023) and NEON's new composite tables (2024+). The lab was the University of Utah SIRFER from 2017 on.
- **Responses:** measured on the same filter, so they need no volume conversion: molar C:N, δ¹³C, δ¹⁵N, and the active chlorophyll fraction chl a/(chl a + pheophytin).
- **Screen:** 352 Spearman tests (lake × sample type × season × response × winter predictor). 12 had p < 0.05 against about 18 expected by chance, and **none survived Benjamini–Hochberg FDR correction**.
- **The one cross-lake pattern:** **spring phytoplankton C:N is lower after whiter, snowier winters**. CRAM ρ = −0.86 (p = 0.014, n = 7); LIRO ρ = −0.82 (p = 0.023, n = 7). Pooled after removing lake means: ρ = −0.86 (p < 0.001, n = 14), robust to leaving out any one year. Snow depth gives ρ = −0.83. It fits the **light–nutrient hypothesis**: less under-ice light means lower C:N in algae.
- **Caveats:** without 2024–25 the pooled correlation drops to ρ = −0.59 (p = 0.07, n = 10). Those two low-snow, high-C:N years are the first under NEON's **composite sampling protocol** (same lab). Phytoplankton C:N has also drifted up since 2018 (about 8 → 21). Seston includes detritus, and white ice is modelled. **Treat this as a hypothesis, not a result.**

### 7.9 Lakeshore cameras check the satellite ice dates (`camera_ice.py`)
- **Data:** NEON land–water interface images (`DP1.20002.001`). These aren't in the NEON API; they're distributed by **PhenoCam** (`NEON.D05.CRAM.DP1.20002`, `NEON.D05.LIRO.DP1.20002`). There's a midday RGB and an infrared image every day since 30 Oct 2017, about 2,180 October–May days per lake. Crampton's camera looks across open lake; Little Rock's looks past the NEON sensor post.
- **Method:** features computed over a fixed lake-surface box: colour, brightness, texture and near-infrared, normalised by a forest box to cancel auto-exposure. A random forest is trained on Sentinel-2 clear-sky labels and gets **92% leave-one-winter-out agreement** (461 days). Daily probabilities are smoothed over 5 days; ice-on is the first 7-day iced run from 1 Nov, and ice-off is the last iced day before a 7-day open run.
- **Agreement with Sentinel-2 (18 lake-winters):** ice-on median **3 days** apart (15/18 within a week); ice-off median **4 days** (15/18 within a week). **This validates the Sentinel-2 record.**
- **What the images show for the disagreements:**
  - **Messy freeze-ups:** Crampton froze 24–26 Nov 2023 (matching Sentinel-2), then partly reopened on 2, 8 and 14 Dec before freezing for good about 16 Dec.
  - **Classifier errors:** calm, grey, reflective water in May can be mistaken for ice (Little Rock 2023).
  - **Break-ups:** the camera's ice-off can catch a temporary break-up, as in Little Rock's early-March 2024 opening before it refroze.
- **Use next:** daily ice and snow-surface state for the ice model, and possibly visual black vs white ice on snow-free days (Crampton, Feb 2024, shows grey bare ice).

### 7.10 Surface water chemistry under the ice (`chem_vs_ice.py`)
- **Data:** NEON surface water chemistry (`DP1.20093.001`), 2015–2026. Under-ice samples are taken through the ice at the buoy station (0.5 m, Dec–Mar, 2–3 per winter); open-water samples at 0.5 m (C1) and the deep station (C2).
- **Strong result:** **inorganic nitrogen and CO₂ build up under the ice.** Ammonium is about 6–10× and nitrate about 4–13× the open-water medians, and DIC is 30–40% higher at both lakes (Mann–Whitney, FDR q < 0.01). That fits continued decomposition and nitrogen recycling while photosynthesis and gas exchange are limited.
- **No link to ice severity:** late-winter chemistry did **not** track that winter's ice duration, white ice or snow (72 tests, none p < 0.05).
- **Algal C:N, light vs nutrients:** spring total P is negatively related to spring phytoplankton C:N (ρ = −0.60, p = 0.02, not FDR-significant). In a joint model, though, **white ice stays (t = −3.6) and P drops out (t = 0.1)**. That supports the light explanation in §7.8 over a nutrient one.
- **Long-term change (open water, annual medians), checked within single-lab periods because labs changed:** **Little Rock DOC fell** (about −0.1 mg/L per year, 2015–2023, p = 0.03), and **total P fell at both lakes 2021–2026** (p = 0.056 each). Declining P supply is a possible alternative cause of the rising phytoplankton C:N since 2018. Apparent SUVA, iron and Crampton DOC trends weaken within single labs.
- **Lab changes to keep in mind:** DOC, UV and Fe moved from Colorado State to the Illinois State Water Survey (2023–24); P moved from Colorado State to Florida International (2019–21).

## 8. Revised next steps (priority order)
1. **Measure black vs white ice directly.** Take ice cores or auger holes at CRAM and LIRO on NEON visit dates and log black, white and slush layers plus snow depth. This is the single most valuable addition: it tests the white-ice model, the snow → thicker-ice result (§7.4), and the freeze–thaw hypothesis (§7.6), and it provides training data for optical ice-quality mapping. Check whether NTL-LTER already logs ice layers on its lakes.
2. **Optical ice quality (Idea 2, revised):** on snow-free, cloud-free dates, use Sentinel-2 green/NIR/SWIR reflectance to separate bare black ice (green ≈ 0.03) from white ice (≈ 0.2+). Calibrate against the cores. Skip Sentinel-1 for black ice.
3. **Scale up Idea 1:** run `s2_ice.py` (with Landsat for 1984–2016) over all Vilas and Oneida lakes, and validate against NTL-LTER ice records to extend the record back in time.
4. **Use homogenized daily climate at the lakes:** take nClimGrid-Daily grid cells (not county averages) at CRAM and LIRO to drive the ice model and count freeze–thaw days at each lake; rerun the white-ice model back to 1951 to estimate long-term white-ice change.
5. **Under-ice light → ecology (Idea 3):** model under-ice PAR from black/white ice and snow (Donini et al. 2026 coefficients), compare with NEON PAR sensors, and relate it to DO depletion, CH₄ build-up and spring plankton.
6. **CH₄:** ask NEON about inter-lab comparisons at the 2024 and 2026 lab changes and the March 2023 55.0 ppmv values; convert to dissolved concentrations (`neonUtilities::def.calc.sdg`).
7. **Algal C:N and under-ice light (§7.8):** test the white-ice → lower spring C:N hypothesis.
   - **More years:** add 2026 and later springs as NEON releases them.
   - **Protocol change:** ask NEON whether the 2024 composite protocol shifts C:N.
   - **Measured light:** use NEON's under-water PAR in the late-winter weeks as a direct light measure instead of modelled white ice.
   - **Cores:** with the black/white ice cores (step 1) this becomes a direct test.
   - **Detritus:** separate algal from detrital seston, for example with chlorophyll : carbon ratios.
