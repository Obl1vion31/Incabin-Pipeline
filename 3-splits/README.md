# 3-splits

This folder stores split indexes and candidate pools.

```text
candidate_pool/   candidate records before final split assignment
train/            training split indexes
val_dev/          validation/development split indexes
frozen_test/      fixed evaluation split indexes and per-use-case views
```

Frozen-test files should be treated as stable once generated. If a frozen test set must be changed, record the reason in `6-docs/` or a report file and avoid silently overwriting evaluation references.
