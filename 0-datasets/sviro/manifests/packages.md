# SVIRO Package Manifest / SVIRO 下载包清单

This manifest records selected SVIRO packages, source URLs, expected sizes, and download notes.

本清单记录已选择的 SVIRO 下载包、来源链接、预计大小和下载备注。

## Selected First Vehicle / 第一辆测试车

Vehicle: BMW X5 Random

Reason: it is the smallest whole-scene RGB package among the RGB whole-scene vehicle packages observed on the official download page.

选择原因：在官网 whole-scene RGB 车辆包中，BMW X5 Random 的 RGB 包相对最小。

## Packages / 下载包

| Modality | Official page | Expected size | Target filename |
|---|---:|---:|---|
| Whole-scene RGB | https://sviro.kl.dfki.de/download/bmw-x5-random-3/ | 2,447.14 MB | `bmw_x5_random_whole_rgb.zip` |
| Bounding boxes | https://sviro.kl.dfki.de/download/bmw-x5-random-7/ | 535.19 KB | `bmw_x5_random_bounding_boxes.zip` |
| Keypoints | https://sviro.kl.dfki.de/download/bmw-x5-random-8/ | 1.25 MB | `bmw_x5_random_keypoints.zip` |

## RGB Download Implementation / RGB 下载实施

The official SVIRO RGB link is slow with a single connection. A custom local segmented downloader was created because the server supports Range start offsets but does not behave well with ordinary fixed end-byte ranges.

由于官方 SVIRO RGB 链接单连接较慢，并且普通固定尾字节 Range 表现不稳定，已创建本地自定义分段下载脚本。

Local script:

`D:\SJTU\Capstone\Dataset\Sviro\X5-random\download_bmw_x5_random_rgb.ps1`

Local parts directory:

`D:\SJTU\Capstone\Dataset\Sviro\X5-random\rgb_download_parts\`

Final output:

`D:\SJTU\Capstone\Dataset\Sviro\X5-random\bmw_x5_random_whole_rgb.zip`

Settings:

- Total size: `2,566,017,312` bytes.
- Chunk size: `33,554,432` bytes.
- Parallel connections: `8`.
- Resume behavior: existing complete chunks are skipped.

The downloader was started locally on 2026-06-28. Initial observation showed completed chunks and active progress, so this is the current recommended RGB download route unless a faster mirror is found.

## Current Remote Status / 当前远端状态

Remote raw path:

`/root/autodl-tmp/.autodl/Incabin/datasets/sviro/raw/bmw_x5_random/`

Uploaded and extracted:

- `archives/bmw_x5_random_bounding_boxes.zip`
- `archives/bmw_x5_random_keypoints.zip`
- `extracted/bounding_boxes/random_x5/train/boundingBoxes_wholeImage/`
- `extracted/keypoints/random_x5/train/pose_wholeImage/`

Observed counts:

- Bounding boxes: 2,000 `.txt` files.
- Keypoints: 2,000 `.json` files.

Note: the bbox/keypoint packages observed for BMW X5 Random contain `train` only. The RGB package still needs to be downloaded and inspected separately.

注意：当前 BMW X5 Random 的 bbox/keypoint 包实际只观察到 `train` 目录。RGB 包尚未下载完成，需要后续单独检查。

## Local Download Target / 本地下载目录

`D:\SJTU\Capstone\Dataset\Sviro\X5-random`

After download, keep the three files with the target filenames above. They can later be copied to:

`/root/autodl-tmp/.autodl/Incabin/datasets/sviro/raw/bmw_x5_random/`

## Speed Test / 下载测速

Date: 2026-06-28

Method: command-line `curl.exe` direct download from the SVIRO whole-scene RGB package to the local D drive for up to 60 seconds.

Result:

- HTTP status: 206 partial content.
- Downloaded: 1,212,408 bytes in about 60 seconds.
- Average speed: about 20,204 bytes/s, roughly 20 KB/s.

Conclusion: direct command-line download is too slow. Browser or download-manager download may be faster if it uses a proxy or a better network route.

结论：命令行直连下载速度过慢。如果浏览器或下载器走代理/更优线路，建议优先用本地浏览器下载，再上传到远端。

## Train/Test Note / 训练测试组织说明

The official download page states that images and ground truth data can be downloaded per individual car, and each download contains labels for training and test sceneries.

官网说明每辆车可以单独下载图像和真值数据，每个下载包包含 training 和 test sceneries 的 labels。

According to the data-format page, file names encode the split and three rear-seat labels, for example:

```text
[car_name]_train_imageID_[imageID]_GT_[GT_label_left]_[GT_label_middle]_[GT_label_right].file_extension
```

实际 train/test 组织需要在解压后进一步确认目录结构和文件名。

## OpenDataLab Mirror Check / OpenDataLab 镜像检查

Source page:

`https://opendatalab.com/OpenDataLab/SVIRO/tree/main`

Downloaded local archive:

`D:\SJTU\Capstone\Dataset\Sviro\SVIRO.tar.gz`

Archive size:

- 12,110,151,230 bytes, about 11.28 GiB.

Extraction target:

`D:\SJTU\Capstone\Dataset\Sviro\OpenDataLab_SVIRO_raw\`

Observed tar contents:

- `SVIRO/gsf_grayscale_wholeImage.zip`
- `SVIRO/hilux_grayscale_wholeImage.zip`
- `SVIRO/i3_grayscale_wholeImage.zip`
- `SVIRO/model3_grayscale_wholeImage.zip`
- `SVIRO/random_x5_grayscale_wholeImage.zip`
- `SVIRO/tucson_grayscale_wholeImage.zip`
- `SVIRO/x5_grayscale_wholeImage.zip`
- `SVIRO/zoe_grayscale_wholeImage.zip`

Observed data types:

- Grayscale whole-scene images: present.
- Train split: present, 2,000 images per vehicle zip.
- Test-with-labels split: present for non-random vehicle zips, 500 images each.
- Filename GT labels: present.
- RGB images: not present.
- Bounding boxes: not present.
- Pose/keypoints: not present.
- Depth maps: not present.
- Segmentation masks: not present.

Conclusion:

The OpenDataLab `SVIRO.tar.gz` mirror is useful for grayscale whole-scene images and filename GT labels, but it does not replace the official per-modality downloads needed for RGB, bbox, and keypoints.

结论：

OpenDataLab 的 `SVIRO.tar.gz` 可用于灰度整图和文件名 GT 标签，但不能替代官方分包中的 RGB、bbox、pose/keypoints 等关键数据。
## RGB Download Completed / RGB 下载完成

Date: 2026-06-28

Local completed archive:

`D:\SJTU\Capstone\Dataset\Sviro\X5-random\bmw_x5_random_whole_rgb.zip`

Local size:

- 2,566,017,312 bytes.

Remote uploaded archive:

`/root/autodl-tmp/.autodl/Incabin/datasets/sviro/raw/bmw_x5_random/archives/bmw_x5_random_rgb.zip`

Remote verification:

- Archive contains 2,000 PNG images.
- Internal path pattern: `random_x5/train/RGB_wholeImage/x5_random_train_imageID_[id]_GT_[left]_[middle]_[right].png`.
- Local pixel inspection sampled 3 PNG files. Each file was `960x640`, pixel format `Format32bppArgb`, and R/G/B channels differed across sampled pixels, confirming this is RGB/color data rather than grayscale data.

Note:

- The previous partial remote file at /root/autodl-tmp/.autodl/Incabin/datasets/sviro/raw/bmw_x5_random/bmw_x5_random_whole_rgb.zip was removed on 2026-06-28 after user confirmation.

中文说明：

- RGB 官方包已完成下载并上传远端。
- 远端标准归档文件为 `archives/bmw_x5_random_rgb.zip`。
- 包内有 2,000 张 `RGB_wholeImage` PNG。
- 本地抽样像素检查确认 R/G/B 通道不是灰度复制。
- 远端旧的 7.8MB 残缺文件已在 2026-06-28 清理删除，完整 RGB 归档保留在 archives/bmw_x5_random_rgb.zip。

## First GT Facts Build Plan / 第一版 GT Facts 构建计划

Use the following authoritative sources:

- Seat occupancy states: RGB filename `GT_[left]_[middle]_[right]`.
- Object boxes: bbox txt files.
- Human poses: pose/keypoint JSON files.

First-pass script:

`scripts/build_sviro_gt_facts.py`

Expected output:

- `gt_facts/sviro_bmw_x5_random_train_gt_facts.jsonl`
- `gt_facts/sviro_bmw_x5_random_train_gt_facts_sample20.jsonl`

Important caution:

- Filename seat labels and bbox object labels are different label systems.
- Any bbox `image_region_by_x` value is only a rough image-coordinate helper, not official seat-zone GT.

## Cleanup Log / 清理记录

Date: 2026-06-28

Remote cleanup:

- Removed the previous incomplete remote RGB file:
  `/root/autodl-tmp/.autodl/Incabin/datasets/sviro/raw/bmw_x5_random/bmw_x5_random_whole_rgb.zip`
- Kept the verified complete RGB archive:
  `/root/autodl-tmp/.autodl/Incabin/datasets/sviro/raw/bmw_x5_random/archives/bmw_x5_random_rgb.zip`

Local cleanup policy:

- Keep local compressed archives only as backup.
- Remove local extracted duplicates, download chunks, inspection samples, and downloader logs/scripts after upload and verification.

Expected local backup files:

- `D:\SJTU\Capstone\Dataset\Sviro\X5-random\bmw_x5_random_whole_rgb.zip`
- `D:\SJTU\Capstone\Dataset\Sviro\X5-random\random_x5_boundingBoxes_wholeImage.zip`
- `D:\SJTU\Capstone\Dataset\Sviro\X5-random\random_x5_pose_wholeImage.zip`

## RGB Extraction Completed / RGB 解压完成

Date: 2026-07-03

The verified RGB archive was extracted for direct image access.

已将验证过的 RGB 压缩包解压，方便后续直接读取图片。

Extracted RGB directory:

```text
/root/autodl-tmp/.autodl/Incabin/datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/
```

Extraction counts:

```text
RGB PNG:   2000
bbox txt:  2000
pose json: 2000
```

Disk usage after extraction:

```text
extracted RGB directory: about 2.4G
/root/autodl-tmp: about 4.9G used, 46G available
```

### Concrete Sample / 具体样例

Image:

```text
datasets/sviro/raw/bmw_x5_random/extracted/rgb/random_x5/train/RGB_wholeImage/x5_random_train_imageID_0_GT_1_0_3.png
```

Aligned bbox:

```text
datasets/sviro/raw/bmw_x5_random/extracted/bounding_boxes/random_x5/train/boundingBoxes_wholeImage/x5_random_train_imageID_0_GT_1_0_3.txt
```

Aligned keypoints:

```text
datasets/sviro/raw/bmw_x5_random/extracted/keypoints/random_x5/train/pose_wholeImage/x5_random_train_imageID_0_GT_1_0_3_pose.json
```

Filename GT:

```text
GT_1_0_3 = GT_[left]_[middle]_[right]
left   = 1 = infant_in_infant_seat
middle = 0 = empty
right  = 3 = adult
```

Human-readable label:

```text
Left rear seat: infant in infant seat.
Middle rear seat: empty.
Right rear seat: adult.
```

中文解释：

```text
左后座：婴儿在婴儿座椅中。
中间后座：空。
右后座：成人。
```

The bbox file content for this sample is:

```text
3,156,366,340,551
1,0,352,385,639
3,516,86,819,639
```

Meaning:

```text
class 3 = person, bbox [156,366,340,551]
class 1 = infant_seat, bbox [0,352,385,639]
class 3 = person, bbox [516,86,819,639]
```

The bbox coordinate format is `[x1, y1, x2, y2]`.

The keypoint JSON for this sample contains two person instances:

```text
Babypink: position=left, 52 joints
Mass0019: position=right, 52 joints
```

Visibility values:

```text
0 = outside image
1 = occluded by object or neighboring human
2 = visible or self-occluded but locatable
```

Important interpretation rules:

- Filename GT labels are authoritative for seat occupancy.
- Bbox labels describe object instances in the image, not whole-seat states.
- Bbox class `1` means `infant_seat` object, not "infant is present" by itself.
- Keypoints describe person pose and visibility; they can support pose grounding but should not be used to infer unsupported attributes.
- Do not infer seatbelt status, emotion, identity, exact age, sleeping/crying state, or other unsupported facts.

详细逐行解释见：

```text
datasets/sviro/manifests/gt_facts_row_example.md
```
