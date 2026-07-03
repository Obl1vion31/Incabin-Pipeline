# SVIRO Dataset / SVIRO 数据集

SVIRO, Synthetic Vehicle Interior Rear Seat Occupancy, is the first in-cabin source for this project.

SVIRO 是本项目优先处理的车内数据源，重点用于后排座位占用、儿童座椅、车内物品、bbox 和 keypoints 等任务。

## Official Source / 官方来源

- Download page / 下载页: https://sviro.kl.dfki.de/download/
- Data format / 数据格式: https://sviro.kl.dfki.de/data-format/

Package size is not recorded yet. Confirm the exact selected packages and sizes before download.

暂未记录下载包大小。下载前需要先确认具体选择的包和大小。

## Expected Modalities / 预计数据类型

- RGB images / RGB 图像
- Classification labels / 分类标签
- Bounding boxes / 目标框
- Human keypoints / 人体关键点
- Depth maps, if downloaded / 深度图，如已下载

The exact file names and formats must be verified after download.

具体文件名和格式必须在下载后以实际内容为准。

## Storage Plan / 存储计划

- Raw packages: `raw/`
- File manifests: `manifests/`
- Parsed source summaries: `manifests/`
- Unified GT Facts output: `../../gt_facts/`

Before downloading, record:

- Available disk space.
- Official package size.
- Selected packages.
- Extracted size.

## First Tasks / 首批任务

1. Confirm official SVIRO download URL.
2. Check required packages for RGB, labels, bbox, and keypoints.
3. Estimate download and extracted storage.
4. Download only the selected packages after storage is confirmed.
5. Generate a raw file manifest.
6. Inspect annotation schema.
7. Convert a small sample into GT Facts.

## Current Download Judgment / 当前下载判断

For the first pass, prioritize:

- RGB images: required visual input.
- Bounding boxes: required for object localization and grounded facts.
- Keypoints: required for occupant posture and visibility facts.
- Classification labels: useful but lower priority if labels are reliably encoded in file names.

第一轮优先下载：

- RGB 图像：必要视觉输入。
- Bounding boxes：必要，用于目标定位和接地事实。
- Keypoints：必要，用于乘员姿态和可见性事实。
- Classification labels：如果文件名中的三座位 GT 标签稳定可靠，则优先级低于 bbox/keypoints；但建议保留或至少记录来源，便于校验文件名解析。

Raw data and manifests are different:

- `raw/` stores the original downloaded files and extracted source files.
- `manifests/` stores derived inventories, package records, checksums, counts, sizes, schema notes, and label mappings.

`raw/` 和 `manifests/` 的区别：

- `raw/` 保存原始下载包和解压后的源文件，不直接改动。
- `manifests/` 保存派生清单，如下载包记录、校验、文件数量、大小、格式观察和标签映射。

## Notes / 注意事项

- Do not mix SVIRO raw files with generated outputs.
- Keep package-level metadata even if files are extracted.
- If the label vocabulary differs from project use cases, create an explicit mapping table.
