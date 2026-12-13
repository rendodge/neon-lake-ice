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
- **Socha et al. 2023, *L&O*.** [Under-ice plankton community response to snow removal experiment in bog lake](https://consensus.app/papers/details/w:25203841-bc7a-447d-a3d4-8693e3037270/?utm_source=claude_desktop). **A whole-lake experiment in northern Wisconsin (South Sparkling Bog).** The abstract names white vs black ice as a major driver of the size of the plankton response; in the paper's permutation tests only light was significant. Reanalysed in §7.16.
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
- A daily model has black-ice growth with snow insulation, white ice from snow-load flooding, rain and meltwater refreezing as slush, and water heat flux. It's driven by UNDE temperature and NOAA snowfall and precipitation, and runs from the Sentinel-2 ice-on date. **Snow on the ice is its own snowpack, built from daily snowfall** (revised Dec 2026, §7.13).
- Calibrated jointly on NEON total thickness and half of the NTL-LTER ice cores (even winters): **NEON total ice RMSE 5.6 cm, bias +1.6 cm, r = 0.89** (was 10.5 cm, r = 0.69 before the revision). The 92 parameter sets within 15% of the best score form the uncertainty ensemble.
- **White share at peak thickness:** CRAM 11–100% (median 60%), LIRO 13–100% (median 66%). Whitest: 2022–23 at both lakes and CRAM 2019–20. Least white: 2023–24 at both, and LIRO 2024–25. **No trend 2018–2026.** The ranking of winters is robust across the ensemble (Spearman ≥ 0.87, median 0.96). The 100% values are an artifact: the large calibrated water heat flux melts all the black ice by late season (§9.7).
- **These shares are about 2.5× the pre-revision estimates (median 20–24%)** and somewhat above what NTL-LTER measured on nearby lakes in the same winters (late-winter white share 0.19–0.66, mean 0.40; the model gives 0.46 on those cores). Treat CRAM/LIRO values above ~0.7 with caution.
- **Flooding dominates.** Refrozen rain and meltwater adds 1–15 cm. Modelled white share tracks snowfall since ice-on closely (r = 0.94 at both lakes) and now also the *share* of freeze–thaw days (r = 0.79, p = 0.01 CRAM; r = 0.59, p = 0.10 LIRO; before the revision 0.30 and 0.41, not significant). Both are model-internal relationships, since the model is driven by the same weather.
- **Limits:** the refreeze rate and drainage are poorly constrained, and modelled snow on the ice is still about half of what NEON measures (8 vs 15 cm). The split is now tested against measured layers on nearby lakes (§7.13), and on 1984–2000 cores from Little Rock itself (§7.15), but not at Crampton.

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
- **The one cross-lake pattern:** **spring phytoplankton C:N is lower after whiter, snowier winters**. With the revised ice model (§7.13): CRAM ρ = −0.58 (p = 0.18, n = 7); LIRO ρ = −0.86 (p = 0.014, n = 7). Pooled after removing lake means: ρ = −0.71 (p = 0.005, n = 14); leaving out any one year gives ρ −0.52 to −0.80 (p ≤ 0.08). Before the revision it was ρ = −0.86 at both lakes and pooled. Snow depth, which doesn't depend on the model, gives ρ = −0.83. It fits the **light–nutrient hypothesis**: less under-ice light means lower C:N in algae.
- **Caveats:** without 2024–25 the pooled correlation **disappears** (ρ = −0.16, p = 0.66, n = 10; −0.59 with the old model). Those two low-snow, high-C:N years are the first under NEON's **composite sampling protocol** (same lab). Phytoplankton C:N has also drifted up since 2018 (about 8 → 21). Seston includes detritus, and white ice is modelled. **Treat this as a hypothesis, not a result.** Two more cautions (§7.17): counting each year once leaves 7 points (snow ρ = −0.71, p = 0.07), and calendar year alone correlates with C:N at ρ = +0.76.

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
- **Strong result:** **inorganic nitrogen and CO₂ build up under the ice.** Ammonium is about 8–11× and nitrate about 5–14× the open-water medians (nitrate 8–22× using only the newer, more sensitive lab; corrected for non-detects, §7.17), all q < 0.01 (Mann–Whitney, FDR). DIC is about 30–40% higher, clearly at Little Rock (q = 0.001) but not at Crampton after correction (p = 0.02, q = 0.14). That fits continued decomposition and nitrogen recycling while photosynthesis and gas exchange are limited.
- **No link to ice severity:** late-winter chemistry did **not** track that winter's ice duration, white ice or snow (72 tests, none p < 0.05).
- **Algal C:N, light vs nutrients:** spring total P is negatively related to spring phytoplankton C:N (ρ = −0.60, p = 0.02, not FDR-significant). In a joint model, though, **white ice stays (t = −2.9 with the revised ice model; −3.6 before) and P drops out (t = −0.6)**. That supports the light explanation in §7.8 over a nutrient one.
- **Long-term change (open water, annual medians), checked within single-lab periods because labs changed:** **Little Rock DOC fell** (about −0.1 mg/L per year, 2015–2023, p = 0.03), and **total P fell at both lakes 2021–2026** (p = 0.056 each). Declining P supply is a possible alternative cause of the rising phytoplankton C:N since 2018. Apparent SUVA, iron and Crampton DOC trends weaken within single labs.
- **Lab changes to keep in mind:** DOC, UV and Fe moved from Colorado State to the Illinois State Water Survey (2023–24); P moved from Colorado State to Florida International (2019–21).

### 7.11 Independent test of the Sentinel-2 method on NTL-LTER lakes (`ntl_test.py`)
- **Set-up:** the reflectance rules, tuned only on Crampton and Little Rock, were applied **unchanged** to 5 NTL-LTER lakes: Allequash, Big Muskellunge, Crystal, Sparkling and Trout (0.3–15 km²). Lake outlines came from OpenStreetMap; Trout Bog and Crystal Bog are too small for 20 m pixels. They were compared with the NTL ice records (EDI knb-lter-ntl.32; winters 2017–2025, 45 lake-winters), alongside dates from Sentinel-2's built-in snow/ice label under the same date rules.
- **Ice-off:** mean error 7.3 days vs 10.0 for the built-in label. The reflectance method was closer in 14 lake-winters and the label in 3 (Wilcoxon p = 0.016). The label calls ice-off early (bias −7.6 days), because it reads wet, rotten ice as water.
- **Ice-on:** no difference overall (9.4 vs 10.3 days, p = 0.96). In the bare-ice winter 2023–24 the reflectance method was within 2–7 days at Allequash, Big Muskellunge and Crystal, while the label was **35–40 days late**.
- **Weak spots:** on large lakes the method gives early ice-on dates, because bays freeze before NTL's "whole lake covered" ice-on. In 2024 it dated the mid-March break-up rather than the final ice-off at two lakes. Overall accuracy (7–9 days mean error) is lower than the camera agreement at the NEON lakes. A whole-lake-coverage rule should be designed on the NEON lakes and then re-tested here.

### 7.12 Land–water coupling: water colour, shelter and winter light (`underice_light.py`, `landscape_lakes.py`)
- **Colour vs clarity at the NEON lakes:** both lakes are clear and low in colour (median DOC 4.6 mg/L at CRAM, 3.7 at LIRO; Kd ≈ 0.41–0.45 m⁻¹). DOC and UV₂₅₄ explain only 2–8% of the variation in clarity across 207 paired dates, with no relationship within either lake, and the two clarity measures don't even agree on the sign. **Colour effects need the browner lakes elsewhere in the district.**
- **Under-ice light budget:** using Donini et al. (2026) albedo and attenuation with the modelled snow, white ice and black ice, late-winter transmission ranges from about **0.4% (LIRO 2023, CRAM 2020) to 20–22% (2024)** with the revised ice model (was 3–38%). **Correction:** 2024 first read 24–26% because both lakes were mostly open about 13–22 March 2024 (§7.2) while the model kept 9–14 cm of ice; those days are now left out. 2024 is still the brightest winter: NEON measured 19 cm of bare ice at Crampton on 4 March, and under-ice PAR rose sharply from 21 February, before the opening. The link with spring C:N is unchanged (ρ = +0.71). Day to day it tracks NEON's newer under-ice PAR sensors (ρ = 0.45–0.81) but **not the older ones (ρ = −0.05 to 0.21)**; the pre-revision model did better on both (0.43–0.57 and 0.71–0.86). The revised model keeps more snow and white ice, which flattens its day-to-day light curve; light depends on the optical coefficients as well as the layers, so this is a weaker test than the direct layer measurements in §7.13.
- **Light vs algal C:N:** with the revised model, modelled light predicts spring phytoplankton C:N **as well as** the white-ice share does (ρ = +0.71 vs −0.71, n = 14; before: +0.53 vs −0.86). For 2019–2023 alone both are weak (light +0.28, white share −0.16). **The light explanation of §7.8 stands or falls with the 2024–25 low-snow winters.**
- **District inventory:** 1,170 lakes of 5 ha or more (USGS NHD). For each lake: area, shoreline development, fetch, tree cover within 100 m of shore and wetland within 500 m (NLCD 2021), and a Sentinel-2 summer blue:green colour index (lower = browner).
  - **The colour index ranks the known lakes sensibly:** Crystal and Sparkling clearest, Allequash browner, and Crampton browner than Little Rock, matching NEON DOC.
  - **It's only weakly related to wetland cover** within 500 m (ρ = −0.09). The index is also affected by algae, and a buffer isn't a true watershed.
- **Hypothesis map:** an unweighted index of colour + shoreline shelter + small fetch marks where winter under-ice light limitation is *expected* to be strongest. It's on the dashboard as a **sampling plan**: pick contrasting lakes, then measure ice quality and under-ice light there.

### 7.13 Black/white ice model tested against measured ice layers (`validate_ice_ntl.py`)
- **Data:** NTL-LTER Snow and Ice Depth (EDI knb-lter-ntl.34, revision 35): white ice, blue (black) ice, total ice and snow, measured about every 6 weeks under ice on the seven Trout Lake–area lakes (20–30 km from CRAM/LIRO), 1982–2026. 861 cores in 44 winters have the model's inputs.
- **Forcing:** NTL observed ice-on/ice-off dates; NOAA GHCN-Daily Minocqua (USC00475516) snowfall, precipitation and temperature. Temperature is shifted +1.08 °C, the mean winter difference between UNDE (the calibration forcing) and Minocqua.
- **First test (original model, NEON-only calibration):** total ice was right (bias −0.4 cm, RMSE 10.5 cm) and the model ranked white-ice winters well (Feb–Mar means, r = 0.69, p < 0.001). But it **under-predicted white ice by ~40% (8 vs 14 cm) and over-predicted black ice (+5.6 cm)**, errors that cancel in total ice. The cause was the snow bookkeeping: snow on ice was a fraction of land snow depth minus snow already used, which fell to zero when the land pack settled, so in 169 of 596 cores with >5 cm measured snow the model had bare ice.
- **Revision (Dec 2026):** snow on the ice is now its own snowpack built from daily snowfall (precipitation is snow on days with recorded snowfall or mean temperature below 0 °C), reduced only by melt, flooding and slush. The model was recalibrated jointly on NEON total ice and the **even** NTL winters; the **odd** winters (22 winters, 456 cores) are held out.
- **Held-out test, old vs revised model:**

| | Measured | Old model | Revised model |
|---|---|---|---|
| White ice: mean / bias / RMSE / r | 12.5 cm | 7.2 / −5.3 / 10.8 / 0.60 | 12.9 / +0.4 / 9.2 / 0.64 |
| Black ice: mean / bias / RMSE / r | 28.9 cm | 33.0 / +4.2 / 14.5 / 0.39 | 25.8 / −3.0 / 12.8 / 0.50 |
| Total ice: RMSE / r | 41.3 cm | 10.7 / 0.54 | 8.9 / 0.68 |
| Snow on ice: mean / r | 10.8 cm | 2.8 / 0.66 | 6.0 / 0.69 |
| White share | 0.30 | — | 0.32 |

- **Measured trend in the same cores:** Sandrock (2025) reports white ice increasing by 1.0 cm per decade on average in the northern NTL lakes, 1982–2023, with only Trout Bog significant on its own (+2.0 cm per decade).
- **Winter-to-winter:** revised model vs measured Feb–Mar white ice across the held-out winters, r = 0.81 (p < 0.001); white share r = 0.66.
- **Still wrong:** snow on the ice is about half of what's measured (NTL and NEON), and the bog lakes, which are small and sheltered, are the hardest. The calibration puts the share of gauge snowfall kept on the ice at its maximum (1), and the water heat flux and surface transfer coefficient at the edges of their ranges, so the model is compensating for missing processes. It also tracks NEON's older under-ice PAR sensors worse than before (§7.12).

### 7.14 Ice safety: ice and weather when people died through lake ice (`build_ice_fatalities.py`, `fatality_ice.py`, `fatality_normals.py`, `fatality_warmth.py`)
- **Data:** 106 incidents, 120 deaths in Minnesota (39), Michigan (47), Wisconsin (31) and North Dakota (3), January 2015 to spring 2026, from state DNR records, news and LakeIce.org. Victims' names are not published. Complete only for Minnesota's official list and some Wisconsin vehicle years; Michigan and North Dakota are partial, and no Michigan deaths were found for 2021–22.
- **Ice on the day:** the ice model (§7.13) was run at 99 sites (52 usable, 47 approximate estimates). Median total ice was 23 cm per death; 63% of deaths were on lakes with under 5 cm of white ice. This is the lake's typical ice, **not the ice that broke**. Where rescuers reported a thickness (10 incidents), five were clearly thinner than the modelled lake ice.
- **Typical ice was not clearly unusual.** Against the same lake and date in other winters since 2005–06, the day of the death sat at the 45th percentile for white-ice share (95% CI 37–55, p = 0.28) and the 42nd for total ice (29–54, p = 0.19). Few deaths on white ice mostly reflects what is normal for those lakes and dates.
- **Deaths tend to follow a thaw.** On ice at least 15 days old (79 incidents):

| In the 14 days before | Before a death | Normal for the lake and date | p |
|---|---|---|---|
| A day averaging above 0 °C | 84% | 60% | 0.002 |
| 5+ °C-days of thaw | 56% | 31% | < 0.001 |
| Rain over 1 mm | 52% | 32% | 0.002 |

- **How firm that is:** the test chosen in advance (mean temperature over the 7 days before) leaned warm, +1.7 °C on average, but was not conclusive by rank (p = 0.14). The thaw and rain measures were picked after seeing the secondary results, so they are a lead to confirm. They hold against winters since 2014–15 only (all p < 0.02). There was no warm signal in the first 30 days of ice.
- **Earlier studies:** Sharma et al. (2020) found, across 10 countries and more than 4,000 winter drownings, a sharp rise as winter air temperatures near 0 °C. In Michigan death records for 2006–2024, two weeks of sustained freezing was associated with lower winter drowning risk (Larson et al. 2026a), which fits the 14-day thaw result here. The same group counts fewer than four ice-related drownings a year in Michigan (Larson et al. 2026b); the 47 found here over about 12 winters is close to that rate, so the Michigan list may be more complete than it looked, though definitions and years differ. No study was found that models the ice at individual death sites, but that was not searched for exhaustively.
- **Interpretation:** deaths look tied to recent weather more than to the lake's overall ice thickness or type, which fits thaws opening or weakening local weak spots. The lake-scale model can't show that directly. More people may go out in mild weather, so this is timing, not risk per person.

### 7.15 Ice model tested on Little Rock Lake's own cores, 1984–2000 (`validate_ice_lrl.py`)
- **Data:** Little Rock Lake Experiment, Snow and Ice Depth (EDI knb-lter-ntl.249, revision 5): white, black and total ice in both basins. 54 visits in 16 winters after averaging stations; 1994 is left out because only about half the season has temperature data. The cores were never used to tune the model, and no parameter was changed.

| | Measured | Model | Bias (95% CI) | RMSE | r |
|---|---|---|---|---|---|
| Total ice | 34.0 cm | 35.7 cm | +1.7 (−0.2 to +3.6) | 6.3 | 0.87 |
| White ice | 18.1 cm | 15.2 cm | −2.9 (−5.6 to −0.3) | 7.8 | 0.79 |
| Black ice | 15.9 cm | 20.5 cm | +4.6 (+1.7 to +7.4) | 9.5 | 0.46 |

- **Ranking winters:** Feb–Mar mean white ice, model vs measured, r = 0.71 (p = 0.002, n = 16).
- **Too low in some of the whitest winters:** 1986, 1988, 1990 and 1996 were 10–17 cm short. The late-winter white share was 0.54 measured and 0.44 modelled, so high white-ice estimates at Little Rock may be too low. This is the opposite of the slight overestimate on the other NTL lakes (§7.13).
- **Skill:** on the 43 visits with neighbour cores, white-ice RMSE is 8.1 cm for the model, 7.9 cm for cores from Crystal Bog, Trout Bog and Allequash within 10 days, and 11.1 cm for Little Rock's average from other winters. The model is about as good as a neighbour's core and better than assuming a normal winter. The two basins of Little Rock differ by 6.3 cm (SD) on the same visit, so part of the error is spatial.
- **Independence:** even NTL winters, with the same weather, were used in calibration. On odd winters alone white-ice bias is −0.1 cm, RMSE 5.5 cm, r = 0.87 (28 visits, 8 winters).
- **Main uncertainty:** ice-on was not recorded and is estimated to within about 8 days. Shifting it a week earlier or later changes mean white ice by +3.3 or −2.1 cm.
- **South Sparkling Bog, winter 2018–19** (0.7 km away, the one winter without snow clearing): on the same days white ice was 12, 19, 48 and 21 cm measured vs 17, 31, 42 and 51 cm for the Little Rock run (Jan, Feb, Mar, Apr). Mixed: good in March, poor in February and during April melt.

### 7.16 Under-ice algae and white ice in South Sparkling Bog, 2019–2021 (`underice_algae.py`)
- **Data:** snow-removal experiment of Socha et al. (2023): phytoplankton (EDI knb-lter-ntl.418) and snow, ice and Secchi depth (knb-lter-ntl.419). 12 dates have both. Snow was left in 2019 and cleared in 2020 and 2021.
- **By winter:** mean white ice 26, 14 and 7 cm; mean algal biovolume 0.9, 1.8 and 6.6 mm³/L.
- **Across dates:** more white ice goes with less algae (Spearman ρ = −0.71, p = 0.01, n = 12). **Within winters it mostly disappears** (ρ = −0.27, p = 0.40 after removing winter means).
- **Reading:** consistent with white ice and snow limiting algae through light, but the evidence is three winters, one lake, and snow clearing confounded with year. The dates are not independent, so the p-value across dates is too optimistic. The light values are calculated from layer thickness with the §9.15 coefficients, not measured.
- **Composition:** green algae (*Chlorogonium*, *Chlamydomonas*) made up most of the volume on 10 of 12 dates.

### 7.17 Nitrate and the spring C:N result (`nitrate_vs_algae.py`)
- **Why test it:** no published study was found that links white ice or snow to the next spring's algal C:N (three Consensus searches, abstracts only, so not exhaustive). Two mechanisms are published separately:
  - **Light:** algal C:N rose with light in experiments on three lakes (Dickman et al. 2006), and the light:nutrient ratio predicts seston C:P across lakes (Sterner et al. 1997). It failed in a boreal lake rich in mixotrophs (Faithfull et al. 2011), and Crampton has many of the same kinds of algae.
  - **Nitrogen:** nitrate builds up with time under ice in five Trout Lake-area lakes (Powers et al. 2017). More spring nitrate could also lower C:N. That last step is an inference, not a published result.
- **Data correction:** the lab used until 2019–20 (Colorado State) flagged nitrate below about 25 µg N/L as undetectable. `chem_vs_ice.py` used to drop non-detects, which lost the low values. Nitrate and ammonium non-detects are now kept at half the detection limit there too. The §7.10 conclusions were rechecked and hold. The same lab could not detect a third of open-water iron and silica, so their under-ice comparison now uses only the newer lab (2023 on).
- **Result (Spearman, lake means removed):**

| Spring C:N against | ρ (p), n | After removing each lake's linear trend |
|---|---|---|
| Spring nitrate | +0.22 (0.47), 13 | −0.01 (0.97) |
| Late-winter nitrate | −0.30 (0.30), 14 | −0.40 (0.16) |
| White-ice share | −0.71 (0.005), 14 | −0.58 (0.03) |
| Ice duration | −0.60 (0.02), 14 | −0.40 (0.16) |
| Snow on land, Dec–Mar | −0.83 (<0.001), 14 | −0.57 (0.03) |

- **Reading:** nitrate does not explain the pattern, and white ice and snow survive detrending. The newer lab's years alone (2021–2025, n = 10) agree for nitrate and white ice.
- **Not settled:** nitrate can fall from about 70 to under 1 µg N/L within a month, so one spring sample can miss the supply. White ice, snow and ice duration vary together. The two lakes share winters, so these p-values are too small. Without 2024–25 the snow link is ρ = −0.59 (p = 0.07, 2019–2023), and adding 2017 weakens it to −0.68. In 2020, the snowiest year, algae were sampled 45–59 days after ice-off instead of 2–38.

### 7.18 Where the winter nitrate comes from: nitrifiers under the ice (`nitrifiers.py`)
- **Literature:** winter nitrate in these lakes is mostly made in the lake by nitrification; outside inputs were under 3% of the build-up in four of five lakes (Powers et al. 2017). Rates rise with ammonium (Cavaliere et al. 2019; Massé et al. 2019) and peaked under ice in a small Canadian shield lake. Snowmelt can add atmospheric and soil nitrate (Ohte et al. 2004).
- **Nitrate here:** surface nitrate rose during all nine winters at Little Rock (2018–2026, median 0.5 µg N/L per day; published range 0.15–2.7), but in only six of nine at Crampton, with a median near zero.
- **Microbes (NEON 16S, 110 samples, Nov 2018–Nov 2025, 16 under ice):** *Nitrosospira*, an ammonia oxidizer, is a winter group at Little Rock: median 0.24% of reads under ice vs 0% in open surface water (p < 0.001). Mid-winter shares at Little Rock vs Crampton were 1.34 vs 0.18% (2020), 0.14 vs 0.06% (2021), 0.34 vs 0.02% (2022), 0.80 vs 0% (2023), 0.36 vs 0% (2024) and 0.005 vs 0% (2025). Little Rock was higher in all six (paired Wilcoxon p = 0.03).
- **Link to nitrate:** the highest share came with the highest nitrate (Feb 2020), but across those six Little Rock samples ρ = +0.54 (p = 0.27).
- **Limits:** one sample per winter; 16S shows presence, not activity; shares are relative, not cell counts. Nitrite oxidizers (*Nitrospira*) were almost absent under ice, so the second step is unexplained. In 2025 nitrate was typical with almost no *Nitrosospira*. The 2019 samples had few reads and showed none.

### 7.19 *Nitrosospira* in NTL-LTER bog lakes, 2005–2009 (`bog_nitrifiers.py`)
- **Data:** Linz et al. (2017, mSphere, doi:10.1128/mSphere.00169-17): 1,387 samples from eight bog lakes, 2,500 reads each (one read = 0.04%). Their "*Nitrosovibrio tenuis*" is *Nitrosospira* (99.3% to type strains over 148 bases; 98.6% to the main NEON sequence, so not the same strain).
- **Result:** 47 of 3.47 million reads, in 29 samples. Found in deep water on 7 of 20 days at Hell's Kitchen and 14 of 76 at Mary Lake, the two deepest lakes, and on a few days in Forestry Bog. Never in the other five, including South Sparkling Bog, 0.7 km from Little Rock.
- **Winter:** none in 37 under-ice samples, from only three bogs (Trout, North Sparkling, South Sparkling), mostly near freeze-up or ice-off. At Little Rock's usual winter share each would hold about 9 reads, so those bogs do not share its winter pattern. The lakes where it was found were never sampled under ice.

### 7.20 NTL-LTER microbes: winter, lake traits, nitrogen (`ntl_microbes.py`)
- **Lake Mendota, 2000–2019** (Rohwer & McMahon 2022, bioRxiv, doi:10.1101/2022.08.04.502869, "limony" data; 475 days, 25 under ice in 10 winters). *Nitrosospira* averaged 0.91% of reads under ice vs 0.03% the rest of the year; higher under ice in 8 of 10 years (paired p = 0.014). *Nitrotoga* (nitrite → nitrate): 0.73 vs 0.02%, 7 of 10 years (p = 0.027), and rising with time since freeze-up (ρ = +0.54, p = 0.006; *Corrected: 28 February 2002 is labelled "ice-on" in the source data but was open water (§7.22), so it is left out;* days within a winter are not independent). Its main *Nitrosospira* sequence is 98.7% identical over 372 bases to Little Rock's.
- **Reading:** the winter peak at Little Rock (§7.18) also occurs in a large, nutrient-rich lake, but not in the bogs (§7.19). Shares of reads are not cell numbers or activity: if other bacteria decline in winter, a share can rise without growth.
- **NEON's *Nitrotoga*:** NEON otu.3121, labelled *Sideroxydans*, is 98.4% identical to Mendota's *Nitrotoga*. This gene region may not separate the two, so §7.18 could be missing a nitrite oxidizer.
- **Bacterial growth, 2000–2002** (knb-lter-ntl.46): in Mendota, 1.0 and 11.8 on the only two days under ice (January and March 2001) vs a median of 17.5 in summer (13 days). Growth tracks temperature (ρ = +0.70, n = 27). *Corrected: an earlier version counted 28 February 2002, which was open water, as under ice and gave a much lower winter figure.* Crystal Lake and Crystal Bog have only two winter days each: too few to judge.
- **29 lakes, 2002** (knb-lter-ntl.76 and .81; fingerprints, not DNA sequences; May–October only): eight of twelve traits go with community make-up, led by lake type, region, total nitrogen, phosphorus and clarity. North/south is confounded with nutrients and pH. Among the 18 northern lakes only lake type holds (R² 0.23 vs 0.12 expected by chance, p = 0.004).

### 7.21 The March 2024 opening and refreeze (`refreeze_2024.py`)
**Question:** what happens to life below when ice opens and refreezes mid-winter? **Short answer:** the physical reset is well measured; the effect on life is not, because no biological samples were taken between 4 March and 9 April.
- **Event:** satellite images show both lakes open on 21 March (Little Rock about 75% open on 13 March) and iced again on 23 March, until about 7–8 April. NEON put its summer buoys in on about 15 March (Little Rock) and 21 March (Crampton), and the lakes froze around them. 18 cm of snow fell on 25 March.
- **Mixing:** from 15–16 to 20–21 March, Little Rock cooled 1.2–1.7 °C at every depth from 1.5 to 7.5 m, with little change at 8.5 m. Crampton cooled 1.2–1.6 °C down to 4.8 m and 0.3–0.4 °C at 9–15 m. The water then warmed slowly under the new ice.
- **Light (corrected for clouds):** light in the water was divided by light at the shore station, leaving out days under 30 µmol/m²/s. Median share before → opening → refrozen: Crampton 35 → 54 → 20% and 18 → 31 → 17%; Little Rock 3 → 49 → 7% and 70 → 60 → 49%. So light rose at three of four sensors, beginning around 8–12 March as thin, snow-free ice melted, and fell at all four after the refreeze and snow. The raw fall (62 → 29 at Little Rock, 42 → 13 µmol/m²/s at Crampton, sensor 180) overstates the effect of ice, because light above the lakes also fell by about 45%.
- **Oxygen:** two days after final ice-off the bottom was still low (1.2 mg/L at Little Rock, 2.1 at Crampton), so the March mixing did not leave the bottom oxygenated. By mid to late April it was 8.6 and 7.9, the highest among profiles taken 5–22 days after ice-off (6 years at Crampton, 9 at Little Rock). Little Rock reached 8.2 in 2025 with no refreeze, and its deep water was already unusually oxygen-rich in February 2024, so the refreeze can't be credited.
- **Nitrogen:** surface ammonium + nitrate fell from 148 (6 Feb) to 5 µg N/L (9 Apr) at Little Rock and from 129 (4 Mar) to 43 (10 Apr) at Crampton. Uptake by algae or mixing could both do this. April 2021 was similarly low. Whether mixing brought nutrients up is untested: no deep water was sampled that winter. Deep water did hold far more ammonium in autumn (Crampton 405 µg N/L deep vs 3 at the surface, 16 October 2023), but the lake had probably mixed by November.
- **Algae:** Crampton's buoy read about 14 µg/L chlorophyll under the refrozen ice (1–5 April) and 6 in late April; Little Rock's read about 7 (1–4 April) and 4. There is no reading from before or during the opening to compare with. Weak evidence at Crampton: two-thirds of the early readings were flagged and left out, and the sensor was not calibrated until 18 April. Spring algal C:N was high in 2024 (17 and 21), but higher still in 2025, and the sampling method changed in 2024.
- **Zooplankton:** spring counts were within the range of other years at both lakes. Sampling dates vary from April to June, so only a very large change would show.
- **Nitrifiers:** *Nitrosospira* at Little Rock was 0.36% of reads on 6 February and absent on 9 April; it is usually absent in open water.
- **Literature:** one study tracked plankton in a winter when ice broke up and refroze: [Hrycik et al. 2022](https://consensus.app/papers/details/w:cc80c54d-5684-439e-9252-f8ede535c8e9/?utm_source=claude_desktop), a shallow, nutrient-rich lake followed for four years. The refreeze winter was the warmest; the water mixed and became colder than under ice, and that spring's *Daphnia* bloom came late, a possible mismatch with the algae. One winter, so weather and refreeze can't be separated. (An earlier version of this note said no such study was found.) Related: [Oleksy et al. 2024](https://consensus.app/papers/details/w:362a8b1e-1a5c-4098-a0d5-ab0b7f1c9583/?utm_source=claude_desktop) (under-ice temperature in a winter with intermittent ice), [Cavaliere et al. 2021](https://consensus.app/papers/details/w:ce3f6ded-cb1f-4ae6-8d8c-19e4e1266c04/?utm_source=claude_desktop) (framework from full to intermittent to no ice), [Rounds et al. 2025](https://consensus.app/papers/details/w:d71d7ffc-4b83-428f-8082-57de5df48f0f/?utm_source=claude_desktop) (after very early ice-off, algae kept pace but zooplankton and walleye spawning did not; 22% fewer young walleye), [Jakobsson et al. 2025](https://consensus.app/papers/details/w:26cf3a55-6cb8-4868-9c35-377d70db704a/?utm_source=claude_desktop) (snow on ice cuts algae), [Hrycik et al. 2020](https://consensus.app/papers/details/w:3a9023e4-34d4-40b3-9679-33f4c30e636c/?utm_source=claude_desktop) (light outweighs grazing under ice).
- **What of the simple story holds up?** "Algae got a short burst of light and stirred-up nutrients, then the refreeze cut the light": mixing is measured; more light is measured at three of four sensors; less light after the refreeze is measured at all four; stirred-up nutrients and any gain or loss of algae are not measured.
- **Limits:** one event, two lakes under the same weather, no control. Next: sample within days of an opening and a refreeze, or leave buoys in all winter.

### 7.22 Openings and refreezes at the NTL lakes (`madison_ice.py`, `ntl_microbes.py`)
**Short answer:** yes, the ice did the same thing at other NTL lakes, and March 2024 gives a natural comparison. Whether the water and life responded is tested in §7.23.
- **Northern lakes, March 2024** (observer comments in knb-lter-ntl.32): four lakes opened and refroze: Allequash (open 14–20 March), Big Muskellunge (16–20), Crystal (14–20) and Sparkling (15–23). No opening is noted for Crystal Bog, Trout Bog or Trout Lake. In the file back to 1982, the only other comment like this is Sparkling in spring 1997.
- **The comparison:** four lakes that opened vs three that stayed shut, under the same weather, each against its own earlier years. The groups are not alike (two small bogs and one large, deep lake vs four mid-sized lakes), so compare changes within lakes, not raw values.
- **Lake Mendota** (State Climatology Office, 174 winters): froze more than once in 8. Seven were short early-winter ice periods (1–23 days) before the main freeze. The exception is 2001–02: ice 2–12 January, open 51 days, ice again 4–15 March. In 2024 Mendota thawed on 28 February and did not refreeze. Monona froze more than once in 9 of 175 winters, 7 of them since 1997.
- **One biological sample from an opening:** Mendota, 28 February 2002. *Nitrosospira* was 0.03% of reads and *Nitrotoga* 0.04%, against means of 0.91% and 0.73% under ice. But some iced days are just as low (none to 0.04% in 2013, January 2011 and January 2018), and the whole community was not clearly more like winter or open water. Suggestive at most.
- **Early refreezes may not matter:** in 2018–19 Mendota froze 15–21 December, opened, and refroze 10 January. *Nitrosospira* was still 1.2–2.2% from mid-February to early March.

### 7.23 Opened lakes vs lakes that stayed shut, March 2024 (`refreeze_ntl.py`)
**Short answer:** the refreeze left the opened lakes colder than in any other spring on record. It left no clear mark on oxygen, nitrogen, algae or zooplankton: where the opened lakes were unusual, Trout Lake, which stayed shut, was unusual too.
- **Data:** knb-lter-ntl.29 (temperature, oxygen), .1 (nutrients), .35 (chlorophyll), .37 (zooplankton). Last winter visit 5–12 February 2024; next visit 5–15 April, 0–8 days after final ice-off. **Nothing was sampled during the opening or the refreeze.**
- **Method:** each lake's first visit 0–14 days after ice-off is compared with the same visit in its other years since 1982 (z-scores). The mean of the four opened lakes is then compared with Trout Lake, because the other two shut lakes are small bogs that behave differently. p is the share of all years at least as extreme as 2024, so its floor is about 0.02.

| First visit after ice-off | Opened lakes, mean z (p) | Trout Lake z | Opened minus Trout (p) |
|---|---|---|---|
| Deep-water temperature | −2.4 (0.02) | −0.6 | −1.8 (0.05) |
| Deep oxygen | +1.1 (0.22) | +0.1 | +1.0 (0.20) |
| Ammonium + nitrate | −2.1 (0.03) | −2.0 | −0.1 (0.90) |
| Chlorophyll | −1.0 (0.08) | −0.7 | −0.3 (0.62) |
| *Daphnia* | +1.8 (0.02) | +1.9 | −0.1 (0.95) |

- **Temperature:** deep water was the coldest on record at all four opened lakes (37–42 springs each), 3.2–4.2 °C; Trout Lake was 9th coldest of 41. Holds after adjusting for days since ice-off and for length of ice season, though Allequash and Big Muskellunge are then only mildly cold (−0.8, −1.3). Crystal and Sparkling drive it. Gone from deep water at the next visits (18–50 days after ice-off).
- **Nitrogen:** low in Allequash and Big Muskellunge already in February, before the opening, and equally low in Trout Lake in April. So the low April nitrogen at Little Rock and Crampton (§7.21) probably reflects the mild winter, not the refreeze.
- **Algae:** no sign of a gain from the opening. A short burst between visits would have been missed.
- ***Daphnia*:** high, not late as in Hrycik et al. 2022, but equally high at Trout Lake, so not evidence of a refreeze effect.
- **Limits:** Trout Lake is effectively one control, is larger and deeper, and froze only on 17 January. Nine measures were tested in five ways, so some low p-values are expected by chance. 
- **Kinds of algae, not testable for 2024:** NTL's northern phytoplankton counts (knb-lter-ntl.238, revision 20) run 1984–2006, open water only. NEON collected at both lakes in April 2024 but has released no identifications.
- **Lake Mendota after its 2002 refreeze** (knb-lter-ntl.29 and .1; first visit 28 March, 13 days after ice-off): water at 1.3 °C, the second coldest of 53 visits made within 30 days of ice-off (1996–2025); oxygen about 128% of saturation down to 21 m; no detectable ammonium. All three fit algae already growing in cold water, but similar oxygen followed ice-off in 1998, 2004, 2008 and 2021–2023 without a refreeze, so it can't be credited to one. Madison chlorophyll (knb-lter-ntl.38) and phytoplankton (.88), from 1995, could show which algae were there.

## 8. Revised next steps (priority order)
1. **Measure black vs white ice directly.** Take ice cores or auger holes at CRAM and LIRO on NEON visit dates and log black, white and slush layers plus snow depth. NTL-LTER cores now test the model on nearby lakes (§7.13) and on Little Rock in 1984–2000 (§7.15), but there are none from Crampton and none from either lake in the NEON years. This is the single most valuable addition: it tests the white-ice model, the snow → thicker-ice result (§7.4), and the freeze–thaw hypothesis (§7.6), and it provides training data for optical ice-quality mapping.
2. **Optical ice quality (Idea 2, revised):** on snow-free, cloud-free dates, use Sentinel-2 green/NIR/SWIR reflectance to separate bare black ice (green ≈ 0.03) from white ice (≈ 0.2+). Calibrate against the cores. Skip Sentinel-1 for black ice.
3. **Scale up Idea 1:** run `s2_ice.py` (with Landsat for 1984–2016) over all Vilas and Oneida lakes, and validate against NTL-LTER ice records to extend the record back in time.
4. **Use homogenized daily climate at the lakes:** take nClimGrid-Daily grid cells (not county averages) at CRAM and LIRO to drive the ice model and count freeze–thaw days at each lake; rerun the white-ice model back to 1951 to estimate long-term white-ice change.
5. **Under-ice light → ecology (Idea 3):** model under-ice PAR from black/white ice and snow (Donini et al. 2026 coefficients), compare with NEON PAR sensors, and relate it to DO depletion, CH₄ build-up and spring plankton.
6. **CH₄:** ask NEON about inter-lab comparisons at the 2024 and 2026 lab changes and the March 2023 55.0 ppmv values; convert to dissolved concentrations (`neonUtilities::def.calc.sdg`).
8. **Landscape test of winter light limitation (§7.12):** choose about 10–15 lakes spanning the hypothesis map (colour × shelter × fetch). At each, measure ice and snow layers and under-ice PAR on one or two late-winter dates, and take a DOC/colour sample. This tests whether landscape features predict ice quality and under-ice light, and then refines the index weights. Improve the colour index with true watersheds (NHDPlus catchments) and calibrate it against DOC from Wisconsin DNR or NTL lakes.
9. **Sentinel-2 method v2 (§7.11):** add a whole-lake-coverage ice-on rule and a refreeze-aware ice-off rule. Design them on the NEON lakes and camera data, then re-test on the NTL lakes without further tuning.
10. **Ice deaths and thaws (§7.14):** confirm the thaw result on data not used here, such as deaths before 2015 (Minnesota's DNR list goes back to 1976) or other states, with the thaw measure fixed in advance. Add a measure of how many people are on the ice (for example fishing-pressure surveys) to separate risk from exposure, and fill the Michigan gaps.
11. **Compare with an established model on Crystal Lake:** run this model over 1989–2011 against the same cores used by Hamilton et al. (2018), ideally next to DYRESM-WQ-I or the General Lake Model (GLM), to show what the simpler model loses, especially in heat flux from the water and snow depth.
12. **Why the model misses the whitest winters (§7.15):** compare 1986, 1988, 1990 and 1996 at Little Rock for snowfall, snow density and slush events. Don't retune on these cores without holding some out.
13. **Under-ice algae beyond one bog (§7.16):** test NTL-LTER chlorophyll (EDI knb-lter-ntl.35, about every six weeks under ice on seven lakes since 1981) against measured white ice in the same winters. It has far more winters than the bog experiment.
14. **Separate light from nitrogen (§7.17):** measure under-ice PAR, nitrate and algal C:N every 2–3 weeks from February to May, ideally with snow cleared from part of the same lake, so that treatment is not confounded with year.
15. **Who makes the nitrate (§7.18):** sample DNA and nitrate at several depths through one winter at both lakes, with ammonia-oxidation genes (*amoA*) or ¹⁵N rates to show activity.
7. **Algal C:N and under-ice light (§7.8):** test the white-ice → lower spring C:N hypothesis.
   - **More years:** add 2026 and later springs as NEON releases them.
   - **Protocol change:** ask NEON whether the 2024 composite protocol shifts C:N.
   - **Measured light:** use NEON's under-water PAR in the late-winter weeks as a direct light measure instead of modelled white ice.
   - **Cores:** with the black/white ice cores (step 1) this becomes a direct test.
   - **Detritus:** separate algal from detrital seston, for example with chlorophyll : carbon ratios.

## 9. Methods

*Written as a draft methods section for a report or paper. Each subsection names the script that does the work. All analysis is in Python 3.10 (pandas 2.3, NumPy 2.2, SciPy 1.15, scikit-learn 1.7, rasterio 1.4 / GDAL 3.10; full list in `requirements.txt`). Data were accessed on 10–11 December 2026.*

### 9.1 Study sites
Crampton Lake (NEON site CRAM; 46.21° N, 89.47° W; maximum depth about 18 m) and Little Rock Lake (LIRO; 46.00° N, 89.70° W; about 9 m, a two-basin seepage lake) are NEON aquatic sites in the Northern Highland Lake District, Vilas County, Wisconsin. The University of Notre Dame Environmental Research Center tower (UNDE; 46.23° N, 89.54° W), a NEON terrestrial site about 6 km from Crampton and 29 km from Little Rock, supplies meteorology. A "winter" is labelled by its January year (e.g. Oct 2023 – May 2024 = winter 2024).

### 9.2 NEON data and processing (`neon_download.py`, `download_winter.py`, `tidy_winter.py`)
NEON data were retrieved through the NEON Data API (v0) with a personal API token.

| Product | Use | Processing |
|---|---|---|
| DP1.20055.001 Water temperature (moored temperature chain) | Under-ice temperature by depth, winters 2022–2026 | 30-min values with `waterTempFinalQF = 0`; daily means from ≥ 24 half-hours |
| DP1.20261.001 PAR below water surface (littoral) | Under-ice light | `uPARFinalQF = 0`, negatives set to 0; daily mean/max from ≥ 24 half-hours. Sensors replaced in winter 2024 (130/140 → 170/180), so levels across the change aren't compared |
| DP1.20054.001 Littoral surface water temperature | Near-shore temperature | `sWatTempFinalQF = 0`; daily means |
| DP1.20254.001 Depth profiles | DO and temperature profiles; **ice and snow thickness** at 2–3 winter visits | One LIRO value (Jan 2024 snow = 6.50 m) removed as an entry error |
| DP1.20097.001 Dissolved gases | Under-ice CO₂, CH₄ | Headspace ppmv (not converted to dissolved), water samples, mean of replicates |
| DP1.00002.001 Single-aspirated air temperature (UNDE, top level about 26 m) | Air temperature, Oct–May | `finalQF = 0`; daily mean/min/max from ≥ 36 of 48 half-hours |
| DP1.20163.001 Periphyton, seston and phytoplankton chemistry | Algal C:N, δ¹³C, δ¹⁵N, active chlorophyll | Same-filter ratios only (see 9.9); lab-wide QA tables not used |
| DP1.20093.001 Surface water chemistry | Nutrients, DOC, DIC, UV₂₅₄ | Lab-flagged values removed; replicates averaged; see 9.10 |
| DP1.20002.001 Land-water interface images | Daily camera ice state | Via PhenoCam (9.6) |

NEON field and lab methods are documented in each product's user guide. Lab changes affect long-term comparisons: CH₄ was analysed in Kansas (2017–2023), Utah State (2024–2025) and Boston University (2026). DOC, UV and Fe moved from Colorado State to the Illinois State Water Survey (2023–24), and P from Colorado State to Florida International (2019–21). Algal chemistry was analysed by the University of Utah SIRFER lab from 2017 on, and NEON moved to composite algae sampling in 2024.

### 9.3 Other weather and climate data (`download_winter.py`, `fetch_nclimgrid.py`)
- **Snow depth, snowfall and precipitation:** NOAA GHCN-Daily stations **LAND O LAKES 11.7 W** (US1WIVL0009, CoCoRaHS, about 2 km from Crampton) and **MINOCQUA** (USC00475516, NOAA COOP, about 13 km from Little Rock). One-day spikes were removed: a value more than 2.5× the 7-day centred median and more than 300 mm above it (e.g. 1,778 mm between two 178 mm days). These are *land* values; on-ice snow is estimated as a fixed fraction of them (9.7).
- **Long raw temperature records:** GHCN-Daily TMAX/TMIN at Minocqua (since 1903) and 13 other regional stations. Winters need ≥ 110 (station trends) or ≥ 90 (composite) December–March days with data.
- **Missing values:** NOAA's preliminary nClimGrid-Daily files use −999.99 for missing days (late February 2026); these are set to missing before any analysis.
- **Homogenized climate:** NOAA nClimDiv county December–March mean temperature (Climate at a Glance) for Vilas, Oneida and Iron (WI) and Gogebic (MI). Global and Northern Hemisphere December–February anomalies come from NOAAGlobalTemp. Daily homogenized temperature comes from **nClimGrid-Daily**, using county area-averages of the "scaled" product, whose monthly means match the homogenized monthly nClimGrid. These were read from NOAA's public AWS bucket (EpiNOAA v1.0.0 parquet).
- **Freeze–thaw day:** a day with minimum < 0 °C and maximum > 0 °C, counted over December–March and scaled to a 121-day season. From nClimGrid-Daily this uses the *county-average* daily max/min.

### 9.4 Satellite lake-ice dates from Sentinel-2 (`s2_ice.py`)
- **Imagery:** Sentinel-2 L2A (ESA Copernicus) Cloud-Optimized GeoTIFFs from the Element 84 Earth Search STAC (v1), October–May 2016/17–2025/26. A 1.8 × 1.8 km window is read around each lake on a single MGRS tile per lake (CRAM 16TCS, LIRO 15TYM). In total 656 (CRAM) and 671 (LIRO) scenes were read.
- **Lake mask:** the scene-classification layer (SCL, 20 m) from clear July–August scenes 2018–2025. A pixel counts as lake if it was classified water in ≥ 70% of those scenes and is connected to the lake point. The mask is eroded by one pixel to remove mixed shoreline pixels (365 pixels at CRAM, 167 at LIRO).
- **Valid pixels:** SCL classes 0, 1, 3, 8, 9 and 10 (no data, saturated, cloud shadow, clouds, cirrus) are excluded. A scene is used if ≥ 60% of lake pixels are valid.
- **Ice classification:** a scene is iced when ≥ 50% of valid lake pixels have green (B03) > 0.02 and NIR (B8A) > 0.012 reflectance, **and** the lake-median green reflectance exceeds a seasonal threshold: 0.02 (Oct–Jan), 0.05 (Feb–Mar) or 0.10 (Apr–May).
  - *Why the seasonal threshold:* open water is darkest in early winter and brightens in spring, while spring ice is bright (≥ 0.11 at every NEON-confirmed visit). Bare black ice measured about 0.03.
  - *Isolated spring scenes:* a single iced scene between open scenes in April–May with green < 0.15 is treated as a false alarm.
  - *Why not SCL's snow/ice class:* it labels bare and wet ice as water (e.g. CRAM, 6 Mar 2024).
- **Dates:** ice-on is the midpoint between the last open scene and the first iced scene that isn't followed by an open scene before 1 February. Ice-off is the midpoint between the last iced scene and the next open scene. The uncertainty is ± half that gap. Open scenes inside the ice season are recorded (e.g. the March 2024 opening and refreeze).
- **Validation:** 24 of 24 NEON visits with measured ice had an iced Sentinel-2 scene within 3 days.

### 9.5 Sentinel-1 radar (`s1_ice.py`)
Sentinel-1 radiometrically terrain-corrected backscatter (γ⁰ VV/VH) was read from Microsoft Planetary Computer and sampled at the Sentinel-2 lake-mask pixel centres, using the lake median in dB. It agreed with Sentinel-2 states about 80% of the time (best threshold about −18 dB VV). New smooth black ice reads as dark as calm water, and there are no scenes in 2023–2024 after the loss of Sentinel-1B. The radar data are shown for reference only and **not used to set dates**.

### 9.6 Lakeshore camera ice state (`camera_ice.py`)
- **Images:** NEON DP1.20002.001 midday RGB and infrared images from the PhenoCam Network archive (sites `NEON.D05.CRAM.DP1.20002` and `NEON.D05.LIRO.DP1.20002`), every October–May day since 30 Oct 2017: 2,183 days per lake.
- **Features:** computed over a fixed lake-surface box (CRAM x 300–1200, y 300–480; LIRO x 500–1150, y 560–900 on 1296 × 960 frames). They are mean R, G and B, brightness, texture (standard deviation and edge energy), share of bright pixels, a blue/red ratio, and brightness and infrared relative to a fixed forest box (to cancel auto-exposure), plus infrared/visible.
- **Classifier:** a random forest (300 trees, minimum leaf size 3) trained on days with a Sentinel-2 ice label. Leave-one-winter-out accuracy is 92% (461 days). Daily probabilities are smoothed with a 5-day centred rolling median and thresholded at 0.5.
- **Camera dates:** ice-on is the first day from 1 November that starts 7 consecutive iced days. Ice-off is the last iced day before 7 consecutive open days. Disagreements over 7 days were checked by eye from image sequences.

### 9.7 Black/white ice model (`ice_model.py`, validation `validate_ice_ntl.py`)
A daily one-dimensional thermodynamic model of snow, white (snow) ice and black (congelation) ice, run for each lake and winter from the Sentinel-2 ice-on date (initial ice 2 cm) to ice-off. Its structure follows the black ice / snow ice / snow growth model of Leppäranta (1983) and the snow-ice flooding approach used in lake-ice models such as CLIMo (Duguay et al. 2003). The snow, slush and melt treatments are deliberate simplifications made for this project. Revised in Dec 2026 after the NTL-LTER test (§7.13).

1. **Snow on ice:** an on-ice snowpack in water equivalent, SWE, starting at zero on the ice-on date. Each day SWE += *f*_keep · *P*_snow, and *h*ₛ = SWE · ρ_w/ρₛ. Precipitation *P* counts as snow on days with recorded snowfall or *T*ₐ < 0 °C (if the gauge recorded snowfall but no water, SWE = snowfall/10). Melt, flooding and slush formation remove snow from the pack. *f*_keep, the share of gauge snowfall that stays on the ice, is calibrated (≤ 1). *(Before Dec 2026: h*ₛ = *f* · *S*_land − *h*_used, with *f* the NEON on-ice/land depth ratio, 0.30 CRAM and 0.52 LIRO.)*
2. **Black-ice growth** on days with *T*ₐ < 0 °C, using resistances in series and a quasi-steady temperature profile (Stefan's law generalised):
   d*h*_b/d*t* = (*q* − *F*_w)/(ρᵢ *L*), with *q* = *k*ᵢ(*T*_f − *T*ₐ) / (*h* + (*k*ᵢ/*k*ₛ)*h*ₛ + *k*ᵢ/*H*) and *h* = *h*_b + *h*_w.
   Snow conductivity is *k*ₛ = 2.85 × 10⁻⁶ ρₛ² W m⁻¹ K⁻¹, a density relation usually attributed to Abels (1892).
3. **Heat from the water,** *F*_w, is applied every day, slowing growth or melting from below.
4. **Snow-load flooding (Archimedes):** if ρₛ*h*ₛ > (ρ_w − ρᵢ)*h*, then a snow thickness Δ*h* = [ρₛ*h*ₛ − (ρ_w − ρᵢ)*h*]/(ρₛ + ρ_w − ρᵢ) becomes white ice.
5. **Rain and meltwater slush:** all non-snow precipitation is rain. Rain plus snowmelt (in water equivalent) is stored as liquid water *W* in the snow. On bare ice a fraction *d* drains and at most 2 cm water equivalent is retained. On cold days *r* = min(*W*, *a*ᵣ(−*T*ₐ)) refreezes, saturating up to *r*/φ of the snow (φ = 1 − ρₛ/ρᵢ) as slush ice; any excess forms superimposed ice (*r*·ρ_w/ρᵢ). Both count as white ice.
6. **Melt** on days with *T*ₐ ≥ 0 °C (degree-day): snow first at *a*ₛ*T*ₐ, then slush ice, flood ice and black ice at *a*ᵢ*T*ₐ.

**Constants:** *k*ᵢ = 2.2 W m⁻¹ K⁻¹, ρᵢ = 917 and ρ_w = 1000 kg m⁻³, *L* = 3.34 × 10⁵ J kg⁻¹, *T*_f = 0 °C, *a*ᵢ = 1.5 mm °C⁻¹ d⁻¹ (chosen, not fitted).

**Calibration (joint):** a grid search over ρₛ ∈ {300, 350} kg m⁻³, *H* ∈ {5, 10} W m⁻² K⁻¹, *F*_w ∈ {8, 12, 16} W m⁻², *d* ∈ {0.25, 0.5}, *f*_keep ∈ {0.6, 0.8, 1.0}, *a*ᵣ ∈ {2, 4} and *a*ₛ ∈ {2, 4} mm °C⁻¹ d⁻¹ (288 runs) minimised RMSE(NEON total ice, 41 visits) + RMSE(NTL total ice) + RMSE(NTL white ice), with the NTL terms on the even winters only (431 cores). NTL lakes are forced with Minocqua temperature + 1.08 °C (mean winter UNDE − Minocqua difference) and Minocqua snowfall and precipitation; NEON lakes with UNDE temperature and their NOAA stations.
- **Best fit:** ρₛ = 350, *H* = 10, *F*_w = 16, *d* = 0.25, *f*_keep = 1.0, *a*ᵣ = 2, *a*ₛ = 4. NEON total ice RMSE 5.6 cm, bias +1.6 cm, r = 0.89. NTL (even winters) total RMSE 9.1 cm, white RMSE 10.3 cm.
- **Validation:** the held-out odd NTL winters (§7.13) and Little Rock cores (§7.15).
- **Uncertainty:** the 92 parameter sets within 15% of the best score form an ensemble, and its min–max gives the white-fraction range. The year-to-year ranking of white ice is stable across the ensemble (Spearman ≥ 0.87, median 0.96).

**Limitations:**
- The black/white split is validated on nearby NTL-LTER lakes (§7.13) and on Little Rock cores from 1984–2000 (§7.15), not at Crampton; NEON measures only total ice at both.
- *F*_w = 16 W m⁻² (top of the grid) is well above typical measured water-to-ice heat fluxes (about 1–2 W m⁻² at the ice base; Bogdanov et al. 2023). It probably compensates for missing processes such as snow compaction, no radiation balance and no drifting, and it melts all black ice in some late seasons, giving 100% white shares. *f*_keep = 1 and *H* = 10 are also at grid edges.
- Modelled snow on the ice is about half of measured snow.
- **One ice season per winter:** the model runs from a single ice-on to a single ice-off date, so it can't show a lake opening and refreezing. In March 2024 it kept 9–14 cm of ice on open lakes, and its ice after the refreeze (about 23 March) is too thick. This affects 2024 values after 13 March only; the seasonal peak (22 January) is earlier.
- Comparable models report good total thickness but poor snow-ice fractions (Kallel et al. 2024; Strötz et al. 2026).

**How it compares with published models.** Models that grow black ice from below and turn flooded snow into white ice are well established; this one is a simplified member of that family, not a new type of model. The comparison rests on abstracts, except for the two theses, which were opened. Errors come from different lakes, periods and tests, so they are only roughly comparable.

| Model | Where | What it shows | This model |
|---|---|---|---|
| Leppäranta 1983 | subarctic basins | original black ice, snow ice and snow model | source of the structure |
| CLIMo (Duguay et al. 2003; Robinson et al. 2021) | Arctic to central Ontario | needs wind, humidity and cloud; total ice about 3 cm mean error after adjusting albedo to field data | needs only temperature, precipitation and snowfall |
| **DYRESM-WQ-I on Crystal Lake (Hamilton et al. 2018)** | **one of our seven NTL test lakes**, 1989–2011 | blue ice, white ice and snow, coupled to the water column; total ice differs from measured by 10–20% | Crystal Lake total ice mean error 14% (5.5 cm) on held-out winters, 15% for 1989–2011 |
| DYRESM-WQ-I on Madison lakes (Magee et al. 2016a, b; Magee 2016) | Mendota, Fish and Wingra, 1911–2014 | compares modelled white and blue ice with NTL-LTER cores on three lakes | different NTL lakes, same core program |
| air2water with ice (Fregona et al. 2026) | three Finnish lakes, 1960–2023 | closest in inputs (temperature and precipitation); separates black and white ice; total ice RMSE about 10 cm | total ice RMSE 9 cm on held-out winters |
| Ohata et al. 2016 | Lake Abashiri, Japan | snowy mid-latitude lake, snow ice 29–73% of thickness; snow compression tuned to match | snow density calibrated |
| Strötz et al. 2026; Kallel et al. 2024 | small Arctic lakes; boreal Quebec | total ice RMSE ≤ 5.8 cm and average error 15 cm; snow-ice share too low in one, too high in the other | white ice nearly unbiased on average, but single values RMSE 9 cm |

- **Support for the snow fix (§7.13):** without snow-ice formation, Mackay et al. (2017) had to remove 62% of the snowfall to simulate a small sheltered lake. Here too, calibration keeps all the recorded snowfall and turns part of it into white ice.
- **Warning sign:** Yang et al. (2012) tuned the water-to-ice heat flux to 0.5 W m⁻² in Finland; ours calibrates to 16. That points to missing processes in this model rather than real heat from the water.
- **What may be useful here:** a low-input model whose black/white split is tested on 456 held-out cores from seven lakes. Testing against NTL white-ice cores is not itself new (Magee 2016; Hamilton et al. 2018 includes white ice), so any claim of novelty needs a fuller literature search.

**Sensitivity to the temperature record:** CRAM/LIRO are driven by NEON's automated UNDE tower (2016–2026), so the observation-time bias in raw cooperative stations (§7.6) doesn't apply. UNDE runs about 1.0–1.1 °C warmer than NOAA's homogenized nClimGrid-Daily (Vilas County) and the Minocqua station in winter, as expected for a single tower point above the canopy. Re-running CRAM/LIRO with Minocqua station temperature (best-fit parameters unchanged) gives NEON total ice RMSE 8.5 cm (6.2 cm with the +1.08 °C shift) vs 5.6 cm, and a mean white share of 58.7% (53.3% shifted) vs 58.9%. The **ranking of winters is nearly identical** (Spearman 0.96–0.98). On the NTL lakes the unshifted and shifted runs give the same white-ice error (§7.13 data). **The white-ice results don't depend on the temperature source.** UNDE does record fewer freeze–thaw days than the county grid (359 vs 420 over the same days; 78% day-by-day agreement), likely because a sensor 26 m up has a smaller daily temperature range. So the freeze–thaw *trend* comes from the homogenized grid, and UNDE counts are used only within the 2016–2026 analyses.

### 9.8 Ice thickness analysis (`build_dashboard.py`)
Freezing degree-days (FDD) were summed from the Sentinel-2 ice-on date to each NEON visit using UNDE daily mean temperature (scaled for missing days; ≥ 70% coverage required). A Stefan-type fit through the origin (thickness = *k*√FDD) gave *k* = 1.48 cm (°C d)^−½. Residuals were related to mean land snow depth since ice-on. The pooled snow coefficient comes from ordinary least squares, ice ~ √FDD + snow + lake, with a 95% CI from 1,000 bootstrap resamples of whole lake-winters.

### 9.9 Algal chemistry (`algae_vs_ice.py`)
Ratios use values measured on the same filter: molar C:N = (C/12.011)/(N/14.007), δ¹³C and δ¹⁵N, and the active chlorophyll fraction chl *a*/(chl *a* + pheophytin). This avoids volume and area conversions. Samples were linked to sample type (phytoplankton or epixylon) through NEON's domain-lab and field tables (2015–2023) or composite sample IDs (2024+). Results were averaged by lake × type × year × season (spring Apr–Jun, summer Jul–Aug, fall Sep–Oct). Each response was screened against each winter predictor (Sentinel-2 ice-off and duration, modelled white fraction and white thickness, NOAA snow, nClimGrid winter temperature and freeze–thaw days, days since ice-off) with Spearman correlation and Benjamini–Hochberg false-discovery-rate (FDR) correction across all 352 tests. Cross-lake patterns were tested with lake-mean-centred values. Robustness checks were leave-one-out, excluding 2024–25 (protocol change), and a joint regression with spring total P.

### 9.10 Water chemistry (`chem_vs_ice.py`)
Surface samples at 0.5 m: buoy station C0 (through the ice, December–March) and C1 (open water, May–October). Units: N and P in µg L⁻¹; DIN = NO₃+NO₂ + NH₄; SUVA₂₅₄ = UV₂₅₄/DOC × 100. Tests:
- **Under ice vs open water:** Mann–Whitney.
- **Late-winter (Feb–Mar) chemistry vs that winter's ice duration, white fraction and snow:** Spearman.
- **Spring nutrients vs spring algal C:N:** Spearman on lake-centred values.
- **Long-term change:** Kendall τ with Theil–Sen slopes on annual open-water medians, repeated within single-lab periods.

FDR correction was applied across all chemistry tests.

### 9.11 Climate statistics (`build_dashboard.py`)
- **Trends:** Theil–Sen slopes with 95% CIs and Mann–Kendall (Kendall τ) p-values.
- **Ice timing vs temperature and snow:** ordinary least-squares lines with Pearson r and p (SciPy `linregress`).
- **Partial correlations:** Pearson correlation of residuals after regressing both variables on the relevant air temperature (Nov–Apr for duration, Mar–Apr for ice-off).
- **Snow melt-out:** the first day from 1 March with zero land snow on 3 consecutive reported days.
- **Long-term counts:** 11-winter centred running means need ≥ 8 winters.

### 9.12 Figures (`build_dashboard.py`, `make_timelapse.py`)
- **Dashboard:** a single self-contained HTML file with inline SVG charts and native MathML equations, published with GitHub Pages.
- **Time-lapse videos:**
  - *Frames:* every October–May Sentinel-2 date with ≥ 90% of the lake cloud-free, as 1.8 km true-colour chips (B04/B03/B02, 10 m).
  - *Stretch:* log, (ln(1 + 40ρ)/ln 41).
  - *Labels:* the Sentinel-2 ice state.
  - *Encoding:* H.264 at 6 frames per second.

### 9.14 NTL-LTER validation (`ntl_test.py`)
NTL-LTER ice records: EDI knb-lter-ntl.32 (downloaded manually, as EDI now requires a login). The file has lake ID, year (ice-off year), last open date, ice-on, last ice date and ice-off. Lake outlines from OpenStreetMap (Nominatim) were rasterised onto the Sentinel-2 20 m grid and eroded by one pixel. The read window is half the lake extent + 300 m (900 m–4.2 km). Rules are identical to 9.4. The built-in label used SCL class 11 with ≥ 80% (iced) / < 20% (open) of the snow/ice + water pixels and the same date rules. Errors are satellite minus observed date; the paired comparison used a Wilcoxon signed-rank test on absolute errors.

### 9.15 Water clarity and under-ice light (`underice_light.py`)
Secchi and euphotic depth (DP1.20252.001; excluding "clear to bottom") were converted to Kd = 1.7/Secchi and 4.605/z_eu, and paired with same-day surface DOC and UV₂₅₄. Daily transmission through the modelled snow, white ice and black ice is T = (1 − α_top)·exp(−κₛhₛ − κ_w h_w − κ_b h_b), with Donini et al. (2026) median coefficients (α = 0.94 / 0.60 / 0.55; κ = 8.96 / 4.35 / 0.79 m⁻¹). Days when a lake was observed mostly open are left out (13–22 March 2024 at both lakes; dates approximate, from Sentinel-2, lakeshore photos and NTL-LTER records). It was summarised over 15 Feb – 31 Mar, compared daily with NEON under-water PAR (Spearman), and compared with lake-centred spring phytoplankton C:N.

### 9.16 District lake inventory (`landscape_lakes.py`)
- **Lakes:** USGS NHD "Waterbody – Large Scale" (ftype 390/436, ≥ 5 ha; bounding box 45.55–46.30° N, 88.90–90.05° W), projected to EPSG:5070.
- **Shape:** shoreline development P/(2√(πA)); fetch = long side of the minimum rotated rectangle.
- **Land cover:** NLCD 2021 (30 m; MRLC WCS, downloaded in four parts). Rings exclude all lake water. Tree cover within 100 m = classes 41/42/43/90; wetland within 500 m = 90/95.
- **Colour:** the 4 clearest (< 3% cloud) July – mid-September 2022–2024 Sentinel-2 scenes per MGRS tile. Lake polygons are eroded by 20 m, and only SCL-water pixels are used, with lake-median B02/B03/B04 across scenes. The blue:green ratio B02/B03 is the colour index.
- **Hypothesis index:** the mean of z-scores of −(blue:green), tree cover within 100 m, and −ln(fetch). The weights are not calibrated.

### 9.17 Ice deaths (`build_ice_fatalities.py`, `fatality_sites.py`, `point_weather.py`, `fatality_ice.py`, `fatality_normals.py`, `fatality_warmth.py`)
- **Inclusion:** deaths from breaking through ice, or entering open water while travelling on ice, on any water body; collisions on the ice are excluded. One row per incident, with sources and a confidence rating. Seven incidents are not modelled (rivers, shelf ice, a power-plant outflow, a manure pit, an unlocated pond).
- **Sites:** outlines from OpenStreetMap; maximum depth from the Minnesota and Wisconsin DNR and Michigan's inland lake contours, sampled over 3–18 m where unknown and assumed for Great Lakes bays.
- **Weather:** PRISM 4 km daily temperature and precipitation through ACIS, using the nearest cell with data for sites over the Great Lakes. Precipitation is snow when nearby stations report snowfall or the daily mean is below 0 °C.
- **Freeze-up:** the Minnesota DNR ice-in record where one exists (9 sites); otherwise the first day after 1 October when exponentially smoothed air temperature reaches −0.5 °C, with lag τ = 4 + 4 ln(maximum depth in m) + ln(area in acres / 300) days. Fitted to 2,460 lake-winters on 334 Minnesota lakes (2012–2025); mean absolute error 5.8 days on lakes left out.
- **Ice:** `ice_model.py` with the calibration of §9.7, unchanged. The whole recipe on held-out (odd) NTL-LTER winters, 456 cores: white ice bias −0.2 cm, RMSE 9.5 cm, r = 0.61; total ice bias −0.4 cm, RMSE 8.5 cm, r = 0.69. White share: RMSE 25 percentage points, r = 0.46. Ranges are the 5th–95th percentile of measured ice in the 40 most similar cores and contain 82% of held-out white-ice values. Under 15 cm of modelled ice there are only 10 cores, so those estimates are flagged approximate.
- **Comparison with normal:** the same model and date in the other winters 2005–06 to 2025–26, counting only winters when the lake had ice, with freeze-up estimated the same way every time. P-values come from moving each winter's incidents together into a random other winter; confidence intervals resample whole winters, because deaths in one winter share their weather.
- **Thaw measures:** computed over the 14 days to the incident, on ice at least 15 days old so that the window can't reach back to before freeze-up.

### 9.18 Little Rock core test and under-ice algae (`validate_ice_lrl.py`, `underice_algae.py`)
- **Ice dates:** the median of Crystal Bog, Trout Bog and Allequash observed dates (knb-lter-ntl.32), each shifted by its median difference from Little Rock's Sentinel-2 dates in 2018–2025. Leaving out one winter at a time gives RMSE 7.8 days for ice-on and 4.5 for ice-off. The three lakes were chosen for their close match to Little Rock before the model was compared with the cores.
- **Forcing:** Minocqua station, temperature + 1.08 °C, as in §7.13. Winters need at least 90% of daily temperatures. Stations sampled on one visit are averaged, joining two visits split over 1–2 days. Confidence intervals resample whole winters.
- **Algae:** only dates with both algae and ice are paired. Spearman correlations are given across all dates and after subtracting winter means. Calculated light uses §9.15, counting snow under 1 cm as bare ice.

### 9.19 Nitrate and nitrifiers (`nitrate_vs_algae.py`, `download_microbes.py`, `nitrifiers.py`)
- **Nitrate:** NO₃+NO₂-N from the raw NEON lab table. Non-detects are set to half the limit (25 µg N/L for Colorado State, 1 for Florida International); where both labs ran a sample, Florida International is used. Spring nitrate is the surface sample nearest the algae sample, within 21 days. Detrending removes a linear year trend within each lake.
- **Microbes:** NEON surface water microbe community taxonomy (DP1.20141.002), per-sample 16S tables, one NEON pipeline. Sequence names change between releases (the provisional 2025 tables are numbered differently), so samples are matched by DNA sequence.
- **Identification check:** abundant candidates were aligned to NCBI type-strain 16S sequences (about 373 bases). Kept: *Nitrosospira multiformis* (99.7%), *Nitrosotalea devaniterrae* (99.7%; NEON labels it *Nitrosarchaeum*) and *Nitrospira* (95.4%). A third *Nitrosospira*-labelled sequence (otu.427531) was removed later: its first 150 bases are identical to an abundant methylotroph, so it is probably a PCR hybrid; no conclusion changed. Two sequences NEON labels *Nitrosospira* were dropped because they match *Sulfurimicrobium*, *Sulfuricella* or *Gallionella* better, and two more (about 94%) are reported separately as uncertain.

### 9.13 References
*Papers marked † were located and checked in this project's literature searches (Consensus); others are standard references cited from background knowledge and should be verified before publication.*
- Abels, G. (1892). Beobachtungen der täglichen Periode der Temperatur im Schnee und Bestimmung des Wärmeleitungsvermögens des Schnees als Function seiner Dichtigkeit. *Repertorium für Meteorologie* 16. (snow conductivity relation)
- Benjamini, Y. & Hochberg, Y. (1995). Controlling the false discovery rate. *J. R. Stat. Soc. B* 57, 289–300.
- † Bogdanov, S. R. et al. (2023). [Calculation of black ice thickness and heat fluxes inside the ice and at the water–ice boundary in a boreal lake](https://consensus.app/papers/details/w:bd4fae0b-a954-4424-b155-d34ef9cace60/?utm_source=claude_desktop). *Limnological Review*.
- Breiman, L. (2001). Random forests. *Machine Learning* 45, 5–32.
- † Cavaliere, E. et al. (2019). [Winter nitrification in ice-covered lakes](https://consensus.app/papers/details/w:eab7be4c-38c2-4c05-ad78-dadc6f501e92/?utm_source=claude_desktop). *PLoS ONE*.
- † Culpepper, J. A. et al. (2024). [Lake ice quality in a warming world](https://consensus.app/papers/details/w:087c3217-2d81-47ff-8480-92c3bc8edb6f/?utm_source=claude_desktop). *Nature Reviews Earth & Environment*.
- † Dickman, E. M. et al. (2006). [Interactive effects of light and nutrients on phytoplankton stoichiometry](https://consensus.app/papers/details/w:e882d861-64a5-4a9b-8f49-322ba90e9410/?utm_source=claude_desktop). *Oecologia*.
- † Donini, G. et al. (2026). [Bayesian estimates of ice optical properties for lake ice modeling](https://consensus.app/papers/details/w:58c76870-d966-4bc9-b6a3-31329a77f13a/?utm_source=claude_desktop). *Geophysical Research Letters*.
- † Duguay, C. et al. (2003). [Ice-cover variability on shallow lakes at high latitudes: model simulations and observations](https://consensus.app/papers/details/w:163963e1-40ef-4f7c-af82-cdc553ddfdc6/?utm_source=claude_desktop). *Hydrological Processes*. (CLIMo)
- Durre, I. et al. (2022). Introducing the nClimGrid-Daily dataset. NOAA NCEI. (nClimGrid-Daily)
- † Faithfull, C. L. et al. (2011). [Testing the light : nutrient hypothesis in an oligotrophic boreal lake](https://consensus.app/papers/details/w:9adafb7c-9060-4ebb-93a1-33d31cac6d9d/?utm_source=claude_desktop). *Ecosphere*.
- † Fregona, M. et al. (2026). [Extending the air2water model to simulate lake ice phenology, thickness, and composition using minimal inputs](https://consensus.app/papers/details/w:dd5d65c8-ff57-4958-8b4a-aa62e3d1e042/?utm_source=claude_desktop). *JAMES*.
- † Hamilton, D. P. et al. (2018). [Ice cover and thermal regime in a dimictic seepage lake under climate change](https://consensus.app/papers/details/w:109a5eff-6ab3-4d1b-8a3f-c19887676059/?utm_source=claude_desktop). *Inland Waters*. (DYRESM-WQ-I on Crystal Lake)
- † Kallel, H. et al. (2024). [Modeling seasonal ice and its impact on the thermal regime of a shallow boreal lake using the Canadian Small Lake Model](https://consensus.app/papers/details/w:8f908d75-1108-4afb-918d-5db1ff754f37/?utm_source=claude_desktop). *Frontiers in Environmental Science*.
- † Larson, P. S. et al. (2026a). [Patterns and determinants of intentional and unintentional drowning mortality in Michigan: 2006–2024](https://consensus.app/papers/details/w:32e9a71e-8bd5-42a2-9a3e-a73a9db9d25f/?utm_source=claude_desktop). *Injury Prevention*.
- † Larson, P. S. et al. (2026b). [Ice-related winter drowning: an area for evidence-informed injury prevention](https://consensus.app/papers/details/w:8004378c-d792-45cf-89cf-e869d5934fca/?utm_source=claude_desktop). *Injury Prevention*.
- † Leppäranta, M. (1983). [A growth model for black ice, snow ice and snow thickness in subarctic basins](https://consensus.app/papers/details/w:2ffef518-e313-46d1-8659-e203385a2ba1/?utm_source=claude_desktop). *Hydrology Research (Nordic Hydrology)*.
- † Mackay, M. et al. (2017). [Wintertime simulations of a boreal lake with the Canadian Small Lake Model](https://consensus.app/papers/details/w:23e7825b-7ec8-49c9-9656-674942bad61a/?utm_source=claude_desktop). *Journal of Hydrometeorology*.
- Magee, M. R. (2016). [Simulation of lake thermal structure, ice cover, and fish habitat in response to changing climate](https://asset.library.wisc.edu/1711.dl/KBWZPZCHJBXC29A/R/file-6e1ae.pdf). PhD dissertation, University of Wisconsin–Madison.
- † Magee, M. R. et al. (2016a). [Effects of changing climate on ice cover in three morphometrically different lakes](https://consensus.app/papers/details/w:fa9ee764-0aff-4b11-823a-17392a7b0726/?utm_source=claude_desktop). *Hydrological Processes*.
- † Magee, M. R. et al. (2016b). [Trends and abrupt changes in 104 years of ice cover and water temperature in a dimictic lake](https://consensus.app/papers/details/w:37b5c87c-90d4-422a-a968-f6070b68ae8e/?utm_source=claude_desktop). *Hydrology and Earth System Sciences*.
- † Massé, S. et al. (2019). [Annual nitrification dynamics in a seasonally ice-covered lake](https://consensus.app/papers/details/w:50c05109-21ac-4723-90ea-b8e01b0bc558/?utm_source=claude_desktop). *PLoS ONE*.
- Menne, M. J. & Williams, C. N. (2009). Homogenization of temperature series via pairwise comparisons. *J. Climate* 22, 1700–1717. (pairwise homogenization used by NOAA)
- † Ohata, Y. et al. (2016). [Lake ice formation processes and thickness evolution at Lake Abashiri, Hokkaido, Japan](https://consensus.app/papers/details/w:cd864b82-a8c6-4d5b-afc2-51b4a9354cef/?utm_source=claude_desktop). *Journal of Glaciology*.
- † Ohte, N. et al. (2004). [Tracing sources of nitrate in snowmelt runoff using a high-resolution isotopic technique](https://consensus.app/papers/details/w:7aadcc62-12b4-4d66-9633-3371c1b3badb/?utm_source=claude_desktop). *Geophysical Research Letters*.
- † Powers, S. M. et al. (2017). [Ice duration drives winter nitrate accumulation in north temperate lakes](https://consensus.app/papers/details/w:f0a90289-38b5-4454-9dae-cac5914e17d6/?utm_source=claude_desktop). *Limnology and Oceanography Letters*.
- † Robinson, A. L. et al. (2021). [The influence of snow and ice albedo towards improved lake ice simulations](https://consensus.app/papers/details/w:bb876025-2a3f-4881-9d3d-36739c2450dc/?utm_source=claude_desktop). *Hydrology*.
- Sandrock, P. (2025). [Declining ice duration and changing ice quality drive key under-ice ecological changes in Wisconsin lakes](https://yorkspace.library.yorku.ca/server/api/core/bitstreams/d1400aee-eaeb-4b76-8d07-68ad2b57751f/content). MSc thesis, York University.
- Sen, P. K. (1968). Estimates of the regression coefficient based on Kendall's tau. *JASA* 63, 1379–1389.
- † Sharma, S. et al. (2020). [Increased winter drownings in ice-covered regions with warmer winters](https://consensus.app/papers/details/w:7ce92ef1-227f-48b4-8087-acd435eca73f/?utm_source=claude_desktop). *PLoS ONE*.
- † Socha, E. et al. (2023). [Under-ice plankton community response to snow removal experiment in bog lake](https://doi.org/10.1002/lno.12319). *Limnology and Oceanography*.
- Stefan, J. (1891). Über die Theorie der Eisbildung, insbesondere über die Eisbildung im Polarmeere. *Annalen der Physik* 278, 269–286.
- † Sterner, R. W. et al. (1997). [The light : nutrient ratio in lakes: the balance of energy and materials affects ecosystem structure and process](https://consensus.app/papers/details/w:687f2320-75e5-410b-847e-3b1003cfaa44/?utm_source=claude_desktop). *The American Naturalist*.
- † Strötz, L. et al. (2026). [Ice phenology and thickness in small Arctic lakes: field observations and mechanistic controls](https://consensus.app/papers/details/w:c0eeda7d-d1e0-4fc7-9d8a-d606c3090296/?utm_source=claude_desktop). *Water Resources Research*.
- Vose, R. S. et al. (2014). Improved historical temperature and precipitation time series for U.S. climate divisions. *J. Appl. Meteor. Climatol.* 53, 1232–1251. (nClimDiv)
- † Weyhenmeyer, G. A. et al. (2022). [Towards critical white ice conditions in lakes under global warming](https://consensus.app/papers/details/w:3ffdbfed-8d21-4a92-b955-2ace4e9ae4e4/?utm_source=claude_desktop). *Nature Communications*.
- † Yang, Y. et al. (2012). [Numerical modelling of snow and ice thicknesses in Lake Vanajavesi, Finland](https://consensus.app/papers/details/w:f9473676-ee1e-4a52-a30e-76cef6a86620/?utm_source=claude_desktop). *Tellus A*.
- Data: NTL-LTER (North Temperate Lakes LTER), Ice Duration – Trout Lake Area, EDI knb-lter-ntl.32. NTL-LTER Snow and Ice Depth 1982–current, EDI knb-lter-ntl.34 (revision 35). Little Rock Lake Experiment: Snow and Ice Depth 1984–2000, EDI knb-lter-ntl.249 (revision 5). Lake snow removal experiment, phytoplankton and snow/ice/Secchi 2019–2021, EDI knb-lter-ntl.418 and 419. NOAA GHCN-Daily, Minocqua USC00475516. USGS National Hydrography Dataset. MRLC NLCD 2021. OpenStreetMap contributors (lake outlines, ODbL).
- Data: Minnesota DNR ice fatality table, ice-in records and LakeFinder. Wisconsin DNR snowmobile, ATV/UTV and lake records. Michigan DNR snowmobile fatality summaries and inland lake contours. LakeIce.org fatality pages 2015–2020. PRISM Climate Group (Oregon State University) daily data via the Regional Climate Centers' ACIS. News sources are listed per incident in `data/ice_fatalities/`.
- Data: NEON (National Ecological Observatory Network), data products listed in 9.2, https://data.neonscience.org (cite each product's DOI and release). PhenoCam Network (Richardson et al.). NOAA NCEI GHCN-Daily, nClimDiv, nClimGrid-Daily and NOAAGlobalTemp. Copernicus Sentinel-2 and Sentinel-1 data (ESA).
