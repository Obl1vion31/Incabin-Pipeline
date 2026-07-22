# DAD Candidate Notes

Source: `https://www.ce.cit.tum.de/en/mmk/dad/`

DAD is distributed as a multi-volume RAR archive: `DAD.part01.rar` through `DAD.part10.rar`, plus a separate test annotation CSV.

For a complete usable extraction, download all parts. `part01` is only useful for testing network access, checking archive metadata, or attempting a quick listing. It is not a reliable standalone subset because files in multi-volume RAR archives can span later parts.

Recommended workflow:

1. Download `DAD.part01.rar` and the annotation CSV first to test access and inspect metadata.
2. Download all ten parts only when DAD is selected for real ingestion.
3. Extract only after all parts are present in the same directory.
