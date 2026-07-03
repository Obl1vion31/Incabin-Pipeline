# SVIRO Raw Data / SVIRO 原始数据

This folder keeps the raw SVIRO files and their extracted working copies.

本目录保存 SVIRO 原始文件和对应的解压工作副本。

## Layout / 目录结构

```text
bmw_x5_random/
  archives/   original zip files, kept as backup
  extracted/  files extracted for direct pipeline use
```

```text
bmw_x5_random/
  archives/   原始 zip 压缩包，作为备份保留
  extracted/  已解压文件，供 pipeline 直接读取
```

## Current Data / 当前数据

```text
RGB images: 2000 PNG
bbox files: 2000 TXT
pose files: 2000 JSON
```

## Why This Layout / 为什么这样放

- `archives/` preserves the original downloaded packages.
- `extracted/` avoids repeatedly opening large zip files during parsing and inspection.
- Detailed content and label meanings are documented in `../manifests/schema_notes.md`.

- `archives/` 保留原始下载包。
- `extracted/` 方便解析和检查时直接读取文件，不必反复打开大 zip。
- 数据内容和标签含义见 `../manifests/schema_notes.md`。
