# SVIRO BMW X5 Random 阶段评估报告

生成日期：2026-07-10

项目位置：/root/autodl-tmp/.autodl/Incabin

本报告基于当前已经完成的 SVIRO BMW X5 Random 第一版 LoRA 训练与 frozen test 评估结果。报告重点解释 Base 模型和 LoRA 后模型有什么差别、训练曲线说明了什么、目前测试覆盖到了哪些场景，以及为什么 occupancy 细粒度分类仍然是下一步的主要优化点。

## 1. 评估对象与结论摘要

当前训练不是从零训练一个 VLM，而是在 Qwen/Qwen2.5-VL-7B-Instruct 这个已有视觉语言模型上做 LoRA 微调。评估时，Base 和 LoRA 都只接收图像和问题；GT labels 只用于构造训练监督和最终打分，不会作为推理输入。

| 项目 | 当前状态 |
|---|---:|
| GT facts | 2000 条 |
| train / val_dev / frozen_test | 1690 / 150 / 160 |
| 训练用 ShareGPT | 1620 条 |
| frozen test 样本 | 160 张图 |
| frozen test 问题 | 960 个问题 |
| 训练 epoch | 2 |
| 训练 step | 406 |
| LoRA 可训练参数 | 20,185,088，约 0.2428% |

整体结果显示，LoRA 已经明显提升模型对本任务的适配能力：模型更能按指定标签回答，也更会在不可判断问题上拒答。但 occupancy 细粒度分类仍然偏弱，尤其容易混淆空座、空儿童座椅、空婴儿座椅、日常物品、婴儿座椅内是否有人等相近类别。

## 2. Base 与 LoRA 的整体对比

| 指标 | Base | LoRA | 提升 |
|---|---:|---:|---:|
| occupancy | 15.6% | 44.4% | +28.8 |
| count | 93.1% | 98.8% | +5.6 |
| yesno | 65.0% | 83.8% | +18.8 |
| reject | 33.1% | 100.0% | +66.9 |
| ALL | 39.7% | 69.3% | +29.6 |

可以看到，LoRA 后整体准确率从 39.7% 提升到 69.3%。其中 reject 从 33.1% 到 100.0%，说明模型已经学会了当前任务里的不可判断就拒答规则；count 达到 98.8%，说明人数统计这个较粗粒度任务已经比较稳定。

相比之下，occupancy 虽然从 15.6% 提升到 44.4%，但仍然是当前最弱的部分。这说明模型不是完全没有学到，而是还没有稳定掌握项目内部的细粒度占用类别边界。

相关结果文件：

- [Base 预测结果](../5-evaluation/results_base.jsonl)
- [LoRA 预测结果](../5-evaluation/results_lora.jsonl)
- [Frozen benchmark](../5-evaluation/frozen_benchmark.jsonl)

### Base 与 LoRA 同图对比样例

下图选择的是同一张 frozen-test 图像中，Base 原本答错、LoRA 答对的样例。可以看到 LoRA 微调主要带来了两类改善：一是回答更贴近限定标签，二是对部分座位占用类别的判断更稳定。

![Base vs LoRA 同图对比](assets/sviro_x5_random_eval/base_lora_same_image_examples.png)

## 3. LoRA 训练设置与训练曲线

| 项目 | 设置 |
|---|---|
| Base model | Qwen/Qwen2.5-VL-7B-Instruct |
| 微调方式 | LoRA |
| LoRA rank / alpha / dropout | 8 / 16 / 0.05 |
| target modules | all |
| vision tower | frozen |
| learning rate | 1e-4 |
| scheduler | cosine |
| warmup | 0.1 |
| precision | bf16 |
| effective batch size | 8 |
| epoch | 2 |

训练曲线如下：

![Training Loss](../4-training/sviro_lora_v1/training_loss.png)

从日志看，训练 loss 从早期约 2.637 下降到最后约 0.374，最低点约 0.347。第一轮下降最明显，第二轮进入较低区间后趋于平稳，没有看到明显发散。

这说明第一版 LoRA 已经有效学习到了训练数据里的回答格式、标签规则和拒答行为。不过 loss 下降并不等于所有视觉细分类都学好了，因为训练 loss 衡量的是整体生成目标，occupancy 这种细粒度视觉分类仍需要单独看 frozen test 的分类表现。

相关训练文件：

- [LoRA 训练配置](../4-training/sviro_lora_qwen2vl.yaml)
- [训练日志](../4-training/train.log)
- [训练结果 JSON](../4-training/sviro_lora_v1/train_results.json)
- [LoRA adapter 目录](../4-training/sviro_lora_v1/)

## 4. LoRA 正确与错误样例

### LoRA 正确样例

这些样例中，LoRA 对 rear-seat occupancy 的判断与 GT 一致。它们说明模型已经具备一定的车内座位识别、占用状态识别和项目标签映射能力。

![LoRA 正确样例](assets/sviro_x5_random_eval/lora_correct_examples.png)

### LoRA 错误样例

这些样例中，LoRA 仍然会把视觉外观相近的类别混在一起。错误不主要发生在人数统计，而集中在座位上到底是空、空儿童座椅、空婴儿座椅、物品，还是婴儿/儿童在座椅中这类细分类边界。

![LoRA 错误样例](assets/sviro_x5_random_eval/lora_error_examples.png)

## 5. 测试用例覆盖情况

当前 frozen benchmark 覆盖了以下问题类型：

| 问题类型 | 问题数量 | LoRA 准确率 | 说明 |
|---|---:|---:|---|
| occupancy | 480 | 44.4% | 左/中/右后排座位分别是什么 |
| count | 160 | 98.8% | 后排人数统计 |
| yesno | 160 | 83.8% | 是否有遗留日常物品 |
| reject | 160 | 100.0% | 安全带这类不可由当前标注判断的问题 |

按 use case 统计，当前 frozen test 的直接覆盖情况如下：

| Use Case | 问题数量 | 当前含义 |
|---|---:|---|
| 02_adult_occupant | 160 | 后排人数/成人相关统计 |
| 08_seatbelt | 160 | 安全带不可判断拒答 |
| 12_left_objects | 160 | 遗留日常物品 yes/no |
| occupancy | 480 | 座位占用细分类 |

目前覆盖较明确的是：empty/adult/child/infant/child seat/infant seat/object 的座位占用标签、人数统计、遗留物体、以及不可判断问题的拒答能力。

后续还需要引入或加强的 use case 包括：pet presence、seatbelt worn / not worn、occupant sleeping、out-of-position、vehicle door status，以及更细的儿童座椅朝向/ISOFIX/儿童座椅是否为空等问题。当前数据中有一些 candidate 类别，但还不等于已经有足够可靠的监督和评估覆盖。

## 6. 为什么 occupancy 只有 44.4%

occupancy 当前是 213/480 = 44.4%。这个结论来自 frozen test 的 160 张图，每张图有左/中/右三个 occupancy 问题，所以一共 480 个 occupancy 判断。下面是 LoRA occupancy 的主要混淆分布。

| GT | LoRA 预测 | 次数 |
|---|---|---:|
| empty | empty_child_seat | 115 |
| adult | adult | 83 |
| everyday_object | empty_child_seat | 45 |
| child_in_child_seat | child_in_child_seat | 35 |
| infant_in_infant_seat | infant_in_infant_seat | 31 |
| empty | empty_infant_seat | 28 |
| empty | empty | 25 |
| empty_child_seat | empty_child_seat | 21 |
| everyday_object | empty_infant_seat | 20 |
| infant_in_infant_seat | child_in_child_seat | 13 |
| empty_infant_seat | empty_child_seat | 13 |
| everyday_object | everyday_object | 11 |
| infant_in_infant_seat | empty_infant_seat | 8 |
| empty_infant_seat | empty_infant_seat | 6 |
| infant_in_infant_seat | empty_child_seat | 6 |
| empty_child_seat | empty_infant_seat | 5 |
| adult | child_in_child_seat | 3 |
| empty_child_seat | child_in_child_seat | 2 |

### 典型 occupancy 错分样例

下图集中展示了几类最需要优化的错误：empty -> empty child seat、empty -> empty infant seat、everyday object -> empty child seat、infant in infant seat -> empty infant seat / child in child seat。

![Occupancy 典型错分](assets/sviro_x5_random_eval/occupancy_typical_error_cases.png)

这些错误的主要原因可以分成四点：

1. 视觉相似度高：空座、空儿童座椅、空婴儿座椅和日常物品都可能表现为没有明显人体，但座位区域有结构或物体。模型先学会了没人，但还没有稳定学会没人时具体是什么。
2. 标签边界比自然语言更细：通用 VLM 可能知道 seat、baby seat、object、person，但项目要求输出的是固定标签，例如 empty_infant_seat 和 infant_in_infant_seat，这要求模型同时判断座椅类型和是否有人。
3. 训练样本对比性不足：当前训练数据能教会模型按格式回答，但对 empty seat vs empty child seat、empty infant seat vs infant in infant seat、everyday object vs child seat 这种成对辨析还不够集中。
4. 类别分布和模板偏置：如果某些座椅类标签在训练问答中更常见，模型在不确定时会倾向预测更常见或更像车内标准物的标签，例如把 everyday object 归到 empty child seat。

因此，44.4% 不是说明 LoRA 没有用，而是说明第一版 LoRA 已经解决了部分任务适配问题，但还没解决细粒度视觉类别边界问题。

## 7. 下一步优化方向

1. 针对 occupancy 做 hard-negative 数据增强：重点补 empty、empty child seat、empty infant seat、everyday object、infant in infant seat 之间的对比样本。
2. 增加对比式 QA：不要只问这个座位是什么，还要问这是 empty seat 还是 empty child seat、婴儿座椅里是否真的有 infant。
3. 对错误样本做回流训练：把 frozen/dev 中的典型错分样例整理成 error bucket，但注意 frozen test 本身不应直接进入训练集，避免污染评估。
4. 扩展评估指标：除了总体 accuracy，还应输出 per-label precision/recall、confusion matrix、按座位位置拆分的准确率。
5. 补齐未覆盖 use case：pet、seatbelt 状态、sleeping、out-of-position、door status 等需要新的 GT 或可靠标注来源，否则只能继续作为拒答或 unsupported 类别处理。
6. 复查 prompt 与标签说明：让训练和评估中的标签定义完全一致，尤其明确 empty infant seat、empty child seat、everyday object 的边界。

## 8. 文件位置

- 本报告：6-docs/sviro_x5_random_evaluation_report_zh.md
- 报告图片：6-docs/assets/sviro_x5_random_eval/
- 原始评估结果：5-evaluation/results_base.jsonl、5-evaluation/results_lora.jsonl
- frozen benchmark：5-evaluation/frozen_benchmark.jsonl
- 训练曲线：4-training/sviro_lora_v1/training_loss.png
