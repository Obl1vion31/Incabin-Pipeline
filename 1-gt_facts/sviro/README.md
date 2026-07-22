# SVIRO GT Facts

This folder stores SVIRO-derived facts and use-case views.

SVIRO direct annotations used by the current pipeline:

- seat-state labels,
- bounding boxes,
- keypoints.

Derived fields include person summaries, occupancy summaries, pose flags, and use-case bucket assignments. These derived fields should remain traceable to the direct annotations and source image IDs.

Do not label unsupported cabin facts by assumption. Unsupported or unavailable facts should stay unknown/rejected rather than guessed.
