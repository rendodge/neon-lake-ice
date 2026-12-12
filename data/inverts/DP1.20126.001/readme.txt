This data package was produced by and downloaded from the National Ecological Observatory Network (NEON). NEON is
funded by the National Science Foundation (Awards 0653461, 0752017, 1029808, 1138160, 1246537, 1638695, 1638696,
1724433) and managed cooperatively by Battelle. These data are provided under the terms of the NEON data policy at
https://www.neonscience.org/data-policy.

DATA PRODUCT INFORMATION
------------------------

ID: NEON.DOM.SITE.DP1.20126.001

Name: Macroinvertebrate metabarcoding

Description: CO1 DNA sequences of the aquatic macroinvertebrate community

NEON Science Team Supplier: Aquatic Observation System

Abstract: This data product contains the quality-controlled, native sampling resolution data from NEON's aquatic Macroinvertebrate metabarcoding sampling protocol, as well as associated metadata provided by a contracted lab. Benthic field samples are collected in wadeable streams, rivers, and lakes, three times per year during the growing season using the type of sampler most suitable to the habitat types present at the site. Samples are preserved in ethanol in the field and shipped to a contracting lab for analysis. For additional details, see the user guide, protocols, and science design listed in the Documentation section in this data product's details webpage.

Queries for this data product return a downloadable data package with laboratory methods and DNA extraction, PCR amplification, and sequencing metadata for samples from the queried sites and date range. Queries for the expanded package will also include a table containing links to the raw sequence data files.

Latency:
The expected time from data and/or sample collection in the field to data publication is as follows, for each of the data tables (in days) in the downloaded data package. See the Data Product User Guide for more information.

inv_fieldData:  30

inv_dnaExtraction:  240

inv_markerGeneSequencing:  240

inv_pcrAmplification:  240

inv_dnaRawDataFiles:  240

inv_metabarcodeTaxonomy:  240

inv_metabarcodeTaxonList:  240

inv_metabarcodeSummary:  240

inv_dnaStandardTaxon:  240

inv_dnaExtractionStandard:  240

inv_markerGeneSequencingStandard:  240

inv_pcrAmplificationStandard:  240

inv_dnaRawDataFilesStandard:  240

inv_metabarcodeTaxonomyStandard: 240

Brief Design Description: Benthic macroinvertebrate metabarcoding samples are collected three times per year at wadeable stream, river, and lake sites during aquatic biology bout windows, roughly in spring, summer, and fall, at the same time and location as morphological taxonomy samples. Samples are collected using the most appropriate sampler for the habitat type, including Surber, Hess, hand corer, modified kicknet, D-frame sweep, and petite ponar samplers using field-sterile methods. In wadeable streams, samples are collected in the most dominant habitat type (e.g. riffles, runs, pools, step pools). In lakes and rivers, samples are collected in littoral areas using a D-frame sweep. Samples collected during the mid-summer sampling bout (Bout 2) are sent to an external facility for homogenization and high-throughput sequencing. Samples collected during the spring and fall (Bout 1 and Bout 3) are preserved in ethanol and shipped to the NEON Biorepository for archiving.

Brief Study Area Description: Measured at all NEON aquatic sites (wadeable streams, lakes, and rivers).


Keywords: DNA metabarcoding, DNA sequences, INV, aquatic, archived samples, benthic, biodiversity, community, community composition, high-throughput, identification, invertebrates, macroinvertebrates, material samples, metabarcoding, polymerase chain reaction (PCR), population, sequencing, species composition, taxonomy


QUERY INFORMATION
-----------------

Date-Time for Data Publication: 2025-12-04 22:18 (UTC)
Start Date-Time for Queried Data: 2015-07-16 16:00 (UTC)
End Date-Time for Queried Data: 2015-07-16 16:00 (UTC)

Site: CRAM
Geographic coordinates (lat/long datum): 
Domain: D05


DATA PACKAGE CONTENTS
---------------------

This folder contains the following documentation files:
- This readme file: NEON.D05.CRAM.DP1.20126.001.readme.20260123T000749Z.txt
- Machine-readable metadata file describing the data package: NEON.D05.CRAM.DP1.20126.001.EML.20150716-20150716.20260123T000749Z.xml.
This file uses the Ecological Metadata Language (EML) schema. Learn more about this specification and tools to parse
it at https://www.neonscience.org/about/faq.
- Other related documents are available such as engineering specifications, field protocols, and data processing 
documentation. Please visit https://data.neonscience.org/data-products/DP1.20126.001 for more information.


This folder also contains 1 data files:
NEON.D05.CRAM.DP1.20126.001.inv_fieldData.2015-07.basic.20251204T221857Z.csv - Aquatic macroinvertebrate field data

Basic download package definition: The basic package includes basic sample information and sample identifiers for table merging and forming sequence data queries, as well as non-essential but potentially informative metadata, such as sample processing and analytical methods, equipment used, QA data and sampling personnel.



FILE NAMING CONVENTIONS
-----------------------

NEON data files are named using a series of component abbreviations separated by periods. File naming conventions
for NEON data files differ between NEON science teams. A file will have the same name whether it is accessed via
NEON's data portal or API. Please visit https://www.neonscience.org/data-formats-conventions for a full description
of the naming conventions.

ISSUE LOG
----------

This log provides a list of issues identified during data collection or processing, prior to publication
of this data package. For a more recent log, please visit this data product's detail page at
https://data.neonscience.org/data-products/DP1.20126.001.

Issue Date: 2024-01-11
Issue: Inefficient detection of target taxa: The extraction protocol changed, resulting in extractions that appear to optimize bacterial DNA, rather than macroinvertebrate DNA, resulting in inefficient detection of the target taxa.
    Date Range: 2022-04-01 to 2022-12-31
    Location(s) Affected: All
Resolution Date: 2024-01-26
Resolution: Records affected by this issue have been flagged with the dataQF = "low extraction efficiency". See the lab SOPs for more details on extraction and sequencing methods.

Issue Date: 2025-08-07
Issue: Change in metabarcode primers: From 2017 to 2022, two COI target primers were used for metabarcoding analysis as recommended by the technical working group and existing literature.
    Date Range: 2018-01-01 to 2023-01-01
    Location(s) Affected: All
Resolution Date: 2023-01-01
Resolution: As a result of optimization analysis, technical working group recommendations, updated literature, and a pilot study at the Rush GCMF lab, the F230 (Folmer et al. 1994 and Gibson et al. 2015) primer was retained, the BE (Hajibabaei et al. 2012) primer was replaced by the BR5 (Hajibabaei et al. 2012 and Gibson et al. 2014), and MLJG (Leray et al. 2013 and Geller et al. 2013) was added for a total of 3 primers starting in the 2023 data. This results in better coverage of arthropod taxa.

Issue Date: 2022-09-15
Issue: Toolik Field Station required a quarantine period prior to starting work in the 2020, 2021, and 2022 field seasons to protect all personnel during the COVID-19 pandemic. This complicated NEON field scheduling logistics, which typically involves repeated travel across the state on short time frames. Consequently, NEON reduced staff traveling to Toolik and was thus unable to complete all planned sampling efforts. Missed data collection events are indicated in data records via the samplingImpractical field.
    Date Range: 2020-03-23 to 2022-12-31
    Location(s) Affected: OKSR, TOOK
Resolution Date: 2022-10-31
Resolution: The quarantine policy at Toolik Field Station ended after the 2022 field season.

Issue Date: 2022-09-15
Issue: Severe flooding destroyed several roads into Yellowstone National Park in June 2022, making the YELL and BLDE sites inaccessible to NEON staff. Observational data collection was halted during this time. Canceled data collection events are indicated in data records via the samplingImpractical field.
    Date Range: 2022-06-12 to 2022-10-31
    Location(s) Affected: BLDE
Resolution Date: 2022-10-31
Resolution: Normal operations resumed on October 31, 2022, when the National Park Service opened a newly constructed road from Gardiner, MT to Mammoth, WY with minimal restrictions. For more details about data impacts, see Data Notification https://www.neonscience.org/impact/observatory-blog/data-impacts-neons-yellowstone-sites-yell-blde-due-catastrophic-flooding-0

Issue Date: 2022-11-15
Issue: Incorrect namedlocation: The incorrect named location was published for littoral surface water, biological, and sediment sampling at Toolik Lake.
    Date Range: 2017-01-01 to 2022-10-20
    Location(s) Affected: TOOK
Resolution Date: 2022-10-20
Resolution: Data collected in this data product through the resolution date with **namedLocation** equal to TOOK.AOS.littoral1 was edited to equal TOOK.AOS.littoral3.

Issue Date: 2022-09-15
Issue: Direct URLs to data in large file storage are different in RELEASE-2021 and RELEASE-2022 than in later releases and provisional data.
    Date Range: 2013-01-01 to 2020-12-31
    Location(s) Affected: All
Resolution Date: 2022-04-12
Resolution: NEON data storage was migrated to a new system in early 2022. URLs in the rawDataFilePath field begin with https://s3.data.neonscience.org in RELEASE-2021 and RELEASE-2022. In subsequent releases and provisional data, URLs begin with https://storage.neonscience.org . The earlier URLs remain usable and automatically redirect to the current data location. Data contents are identical between the old and new storage system for files with the same name; if data and file names have been updated in subsequent releases, it is due to specific data corrections and quality improvements, not to the storage system.

Issue Date: 2021-05-26
Issue: COI-BE vs COI-F230 primers: All records in inv_metabarcodeTaxonomy labeled as coming from the COI-BE primer. 11737 records from 2018 are actually from the COI-F230 primer. Data may be used as a whole community without distinguishing between primers without issue. F230 records will be properly labeled after the 2022 data release.
    Date Range: 2018-04-01 to 2018-09-01
    Location(s) Affected: All
Resolution Date: 2022-01-20
Resolution: Records were updated with the correct primer and republished as part of the 2022 data release.

Issue Date: 2021-05-26
Issue: Missing COI-F230 primer data: Records from the COI-F230 primer for 2019 samples are not included the `inv_metabarcodeTaxonomy` table. Only records from COI-BE were published in the 2021 data release. F230 records will be available on the data portal after the 2022 data release.
    Date Range: 2019-04-01 to 2019-09-01
    Location(s) Affected: All Aquatic Sites
Resolution Date: 2022-01-20
Resolution: Records from both primers for 2019 samples have been updated and included in the `inv_metabarcodeTaxonomy` table as part of the 2022 data release.

Issue Date: 2021-01-06
Issue: Safety measures to protect personnel during the COVID-19 pandemic resulted in reduced or canceled sampling activities for extended periods at NEON sites. Data availability may be reduced during this time.
    Date Range: 2020-03-23 to 2021-12-31
    Location(s) Affected: All
Resolution Date: 2021-12-31
Resolution: The primary impact of the pandemic on observational data was reduced data collection. Training procedures and data quality reviews were maintained throughout the pandemic, although some previously in-person training was conducted virtually.  Scheduled measurements and sampling that were not carried out due to COVID-19 or any other causes are indicated in data records via the samplingImpractical data field.

Issue Date: 2020-10-21
Issue: Inlet Outlet Names: Near-shore sampling locations in all lake sites were named 'inlet' and 'outlet' even if the site was a seepage lake that has no single inlet or outlet.
    Date Range: 2014-07-01 to 2020-12-31
    Location(s) Affected: BARC, CRAM, LIRO, PRLA, PRPO, SUGG, TOOK
Resolution Date: 2020-12-31
Resolution: Near-shore collection sites at seepage lakes are now called 'littoral1' and 'littoral2', where 'littoral1' corresponds to previous site name 'inlet' and 'littoral2' corresponds to previous site name 'outlet'.

Issue Date: 2020-10-21
Issue: Standard control standard sample did not exist.
    Date Range: 2014-07-01 to 2018-12-31
    Location(s) Affected: All
Resolution Date: 2018-12-31
Resolution: A mock macroinvertebrate sample was created as a standard. An aliquot of extracted DNA is included with every sampling run as a standard control.

Issue Date: 2020-10-21
Issue: Pilot study samples for limited sites collected during Bout 3 (autumn).
    Date Range: 2017-07-01 to 2017-12-31
    Location(s) Affected: BARC, POSE
Resolution Date: 2017-12-31
Resolution: Limited samples were collected for a pilot study to test metabarcoding methods and data pipeline. Full sampling and sequencing at all sites commenced in 2018 during Bout 2 (midsummer) sampling.


ADDITIONAL INFORMATION
----------------------


Queries for this data product will return all data for `inv_fieldData`, `inv_dnaExtraction`, `inv_pcrAmplification`, `inv_markerGeneSequencing`, and `inv_metebarcodeTaxonomy` during the date range specified. For each successful collection of a genetic sample in `inv_fieldData`, a unique geneticSampleID is created with one geneticSampleID per location per collect date (day of year, local time). `inv_fieldData.geneticSampleID`s are shipped to an external facility where they are homogenized and DNA is extracted for high-throughput sequencing analysis (`inv_dnaExtraction.geneticSampleID`=`inv_fieldData.geneticSampleID`). The protocol specifies that each `inv_dnaExtraction.geneticSampleID` yields one `inv_dnaExtraction.dnaSampleID`, except where multiple extractions are necessary. Each dnaSampleID from `inv_dnaExtraction` should yield at least one record in each of `inv_pcrAmplification` and `inv_markerGeneSequencing` (one record expected per dnaSampleID/replicate combination). Duplicates may exist where protocol and/or data entry aberrations have occurred; users should check data carefully for anomalies before analyzing data.
The expanded download includes links to raw sequence data in `inv_dnaRawDataFiles`. Bioinformatics taxon tables and reference library information can be found in `inv_metabarcodeTaxonomy`, and summary information for the sequencing and bioinformatics data can be found annually in `inv_metabarcodeSummary`. Data for the community standard invertebrate sample are also available in the expanded package, with a taxon list available in `inv_dnaStandardTaxon`, and sequencing data for each aliquot of the standard sample can be found in `inv_dnaExtractionStandard`, `inv_markerGeneSequencingStandard`, `inv_pcrAmplificationStandard`,`inv_dnaRawDataFilesStandard`, and `inv_metabarcodeTaxonomyStandard`. Records for the standard sample can be compared with sample sequencing data in the tables above through the sequencerRunID field.

NEON DATA POLICY AND CITATION GUIDELINES
----------------------------------------

A citation statement is available in this data product's detail page at
https://data.neonscience.org/data-products/DP1.20126.001. Please visit https://www.neonscience.org/data-policy for
more information about NEON's data policy and citation guidelines.

DATA QUALITY AND VERSIONING
---------------------------

NEON data are initially published with a status of Provisional, in which updates to data and/or processing
algorithms will occur on an as-needed basis, and query reproducibility cannot be guaranteed. Once data are published
as part of a Data Release, they are no longer provisional, and are associated with a stable DOI.

To learn more about provisional versus released data, please visit
https://www.neonscience.org/data-revisions-releases.