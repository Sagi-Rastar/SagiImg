# SagiImg
 
## 主站响应式图片

原图作为灯箱和旧文章的稳定地址。上传后在仓库根目录运行以下命令（Python 3.12，Pillow 13.0.0），确认检查通过后一起提交原图、清单与新增 WebP。

```sh
python3 -m pip install Pillow==13.0.0
python3 scripts/variants.py
python3 scripts/check_variants.py
```

`variants/v1.json` 的键为解码后的原图路径，区分大小写。每项记录方向校正后的宽高、原文件 SHA-256 和宽度到文件名的映射。候选地址为 `variants/<文件名>`，文件名取编码结果 SHA-256 的前 24 位。消费者可以固定图床提交版本，找不到记录或候选加载失败时回退原地址。

处理 img/picwall、img/memos 和 img/copy 下的静态 JPEG、PNG 和 WebP。目标宽度 480、960，个人介绍图片另生成 96 像素头像。小图按原宽封顶，跳过不节省字节的候选。保留历史派生文件供旧页面使用。涉及隐私删除时需同时检查历史派生文件及 CDN 缓存。
