# -*- coding: utf-8 -*-
"""
image_prep.py —— 图片预处理：EXIF 旋转 / 缩图 1024px / JPEG 压缩
为视觉模型准备输入图片
"""
import base64
import io

try:
    from PIL import Image, ImageOps
except ImportError:
    Image = None
    print("[image_prep] WARNING: Pillow 未安装")


def load_and_preprocess(image_b64, max_side=1024, quality=85):
    """
    完整预处理管线：
    ① EXIF 自动旋转（手机照片方向修正）
    ② 长边缩放到 max_side
    ③ 转 JPEG，质量 quality
    返回：base64 编码的预处理后图片
    """
    if Image is None:
        return image_b64  # 没 Pillow 就原样返回

    try:
        # 解码 base64
        img_data = base64.b64decode(image_b64)
        img = Image.open(io.BytesIO(img_data))

        # ① EXIF 旋转修正
        img = ImageOps.exif_transpose(img)

        # ② 缩图
        w, h = img.size
        long_side = max(w, h)
        if long_side > max_side:
            scale = max_side / long_side
            new_w = int(w * scale)
            new_h = int(h * scale)
            img = img.resize((new_w, new_h), Image.LANCZOS)

        # ③ 转 RGB（去掉 alpha 通道）
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")

        # ④ 编码为 JPEG base64
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=quality)
        out_b64 = base64.b64encode(buf.getvalue()).decode("utf-8")

        return f"data:image/jpeg;base64,{out_b64}"

    except Exception as e:
        print(f"[image_prep] 预处理失败: {e}")
        return image_b64


def prepare_batch(images_b64_list, max_side=1024, quality=85):
    """
    批量预处理
    """
    return [
        load_and_preprocess(img, max_side, quality)
        for img in images_b64_list
    ]
