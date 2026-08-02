# 5-evaluation

This folder stores the frozen-test benchmark, prediction files, and evaluation script.

```text
frozen_benchmark.jsonl
results_base.jsonl
results_lora.jsonl
eval_qwen_vl.py
```

For detailed metrics and interpretation, see the evaluation section in `6-docs/HANDOFF_STATUS_zh.md`.

# 5-evaluation / 评估阶段

本目录保存 frozen-test benchmark、预测文件和评估脚本。

```text
frozen_benchmark.jsonl
results_base.jsonl
results_lora.jsonl
eval_qwen_vl.py
```

详细指标和解读见 `6-docs/HANDOFF_STATUS_zh.md` 的评估部分。

## Left-Object Video Trigger / 遗留物视频触发

`run_left_object_trigger.py` adds a lightweight pre-VLM trigger for left-object
demo videos. It does not replace the VLM object judgment. The trigger only finds
the point where an exit-like phase has ended and exports the frame that should be
sent to `run_demo_infer.py`.

```bash
python 5-evaluation/run_left_object_trigger.py \
  --video 5-evaluation/left-object-trigger-demo.mp4 \
  --out 5-evaluation/left_object_trigger_result.json
```

Main outputs:

- `5-evaluation/left_object_trigger_result.json`: trigger status, trigger time,
  frame id, method notes, and sampled timeline scores.
- `5-evaluation/left_object_trigger_frames/left_object_trigger_frame.jpg`:
  annotated frame selected for the VLM check.
- `5-evaluation/demo_manifest_left_object_trigger.json`: manifest that can be
  passed to the existing image-based VLM demo.

The current implementation uses post-exit cabin-reference differencing. This is
appropriate for the supplied short demo video and keeps the trigger independent
from model weights. YOLO-based object/person triggering can replace this module
later when a detector package and weights are available in the runtime.
