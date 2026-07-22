# MagicHub Driver Behaviors Dataset for DMS

Status: rejected/deprioritized for the current benchmark. Raw archive and extracted copy were removed on 2026-07-20 to free space for DAD downloads.

## Reason

The inspected annotations are MagicData-style location/geometry labels for face, head, and seatbelt regions (`??`, `??`, `???`). They tell us where these regions/objects are in the image, but they do not provide reliable behavior or state ground truth.

Do not use this dataset for:

- distracted driving GT
- drowsiness / sleeping GT
- seatbelt worn or not-worn GT
- out-of-position GT
- left-object GT

It can be reconsidered later only as an auxiliary face/head/seatbelt detection dataset, not as a core use-case label source.
