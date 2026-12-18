#!/usr/bin/env python3
# ============================================================
# 车牌识别系统 - 基于 YOLOv8 + PaddleOCR + CUDA GPU加速
# ============================================================

import cv2
import numpy as np
import os
import sys
import time
import threading
import queue
from pathlib import Path
from PIL import Image, ImageTk
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

# ============================================================
# 全局初始化（延迟加载，避免启动卡顿）
# ============================================================

yolo_model = None
paddle_ocr = None
_model_lock = threading.Lock()


def init_yolo():
    """初始化YOLOv8检测模型（启用CUDA）"""
    global yolo_model
    if yolo_model is None:
        from ultralytics import YOLO
        import torch
        device = 'cuda' if torch.cuda.is_available() else 'cpu'
        print(f"[信息] YOLOv8 使用设备: {device}")
        if device == 'cuda':
            print(f"[信息] GPU型号: {torch.cuda.get_device_name(0)}")
            print(f"[信息] CUDA版本: {torch.version.cuda}")
        yolo_model = YOLO("yolov8n.pt")
        yolo_model.to(device)
        yolo_model.fuse()


def init_paddle_ocr():
    """初始化PaddleOCR引擎（启用CUDA GPU加速）"""
    global paddle_ocr
    if paddle_ocr is None:
        try:
            from paddleocr import PaddleOCR
            import torch
            use_gpu = torch.cuda.is_available()

            # 设置模型存储路径到项目目录
            script_dir = os.path.dirname(os.path.abspath(__file__))
            model_storage_dir = os.path.join(script_dir, 'paddleocr_models')
            os.makedirs(model_storage_dir, exist_ok=True)

            print(f"\n{'='*60}")
            print(f"[信息] PaddleOCR 模型路径: {model_storage_dir}")
            print(f"[信息] GPU加速: {'启用' if use_gpu else '禁用'}")
            if use_gpu:
                print(f"[信息] GPU设备: {torch.cuda.get_device_name(0)}")
                print(f"[信息] CUDA版本: {torch.version.cuda}")
                print(f"[信息] 显存总量: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
            print(f"{'='*60}\n")

            # 检查模型文件是否存在
            det_path = os.path.join(model_storage_dir, 'det')
            rec_path = os.path.join(model_storage_dir, 'rec')
            cls_path = os.path.join(model_storage_dir, 'cls')

            models_exist = (
                os.path.exists(det_path) and
                os.path.exists(rec_path) and
                os.path.exists(cls_path)
            )

            if not models_exist:
                print("\n[警告] PaddleOCR模型文件未找到！")
                print("[提示] 正在自动下载模型（首次运行约需1-2分钟）...")
                print("[提示] 或手动运行: python download_paddleocr_models.py\n")

            # 设置环境变量指向项目模型目录
            os.environ['PADDLEOCR_MODEL_DIR'] = model_storage_dir

            # 初始化PaddleOCR（启用角度分类器）
            paddle_ocr = PaddleOCR(
                use_angle_cls=True,           # 启用角度分类
                lang='ch',                     # 中文模式（针对中国车牌优化）
                show_log=False,                # 关闭详细日志
                det=True,                      # 启用文本检测
                rec=True,                      # 启用文本识别
                cls=True,                      # 启用方向分类
                gpu_mem=8000,                  # GPU显存限制(MB)，根据显卡调整
                det_model_dir=os.path.join(model_storage_dir, 'det'),   # 检测模型路径
                rec_model_dir=os.path.join(model_storage_dir, 'rec'),   # 识别模型路径
                cls_model_dir=os.path.join(model_storage_dir, 'cls')    # 分类模型路径
            )

            if use_gpu:
                print(f"[成功] PaddleOCR 初始化完成 (GPU: {torch.cuda.get_device_name(0)})")
            else:
                print("[成功] PaddleOCR 初始化完成 (CPU模式)")

        except Exception as e:
            error_msg = str(e)
            print(f"[错误] PaddleOCR 初始化失败: {e}")

            # 检测是否是模型文件损坏问题
            if "Cannot open file" in error_msg or "inference.pdmodel" in error_msg:
                print("\n" + "="*60)
                print("[检测到模型文件损坏，正在自动修复...]")
                print("="*60)

                # 保留用户的已有缓存，仅报告出错位置。
                raise RuntimeError(f"请检查 OCR 模型目录 {model_storage_dir} 和模型版本") from e
            else:
                print("\n[建议] 请尝试以下解决方案:")
                print("  1. 手动删除缓存目录并重新下载模型")
                print("  2. 运行: python download_paddleocr_models.py")
                print("  3. 检查CUDA是否正确安装")
                raise RuntimeError(f"PaddleOCR 初始化失败: {e}")


# ============================================================
# 模块一：图像预处理：统一缩放至440×140像素→灰度化→CLAHE局部自适应直方图均衡化→拉普拉斯卷积核锐化→高斯加权自适应二值化
# ============================================================

def enhance_plate_image(plate_roi):
    if plate_roi.size == 0 or plate_roi.shape[0] == 0 or plate_roi.shape[1] == 0:
        return None, None

    h, w = plate_roi.shape[:2]
    target_w, target_h = 440, 140
    if w > 0 and h > 0:
        plate_roi = cv2.resize(plate_roi, (target_w, target_h), interpolation=cv2.INTER_CUBIC)

    gray = cv2.cvtColor(plate_roi, cv2.COLOR_BGR2GRAY)

    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(gray)

    kernel_sharpen = np.array([[-1, -1, -1], [-1, 9, -1], [-1, -1, -1]])
    sharpened = cv2.filter2D(enhanced, -1, kernel_sharpen)

    binary = cv2.adaptiveThreshold(
        sharpened, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY, 11, 2
    )
    return sharpened, binary


# ============================================================
# 模块二：车牌检测（YOLOv8 + 色彩分割 + 多尺度滑动窗口）
# ============================================================

def detect_plates_yolo(image):
    init_yolo()
    results = yolo_model.predict(image, conf=0.15, iou=0.45, verbose=False)

    plates = []
    for r in results:
        boxes = r.boxes
        if boxes is None:
            continue
        for box in boxes:
            cls_id = int(box.cls.cpu().numpy()[0])
            label = yolo_model.names[cls_id].lower()
            if label in ("license plate", "plate", "car", "vehicle"):
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                conf = float(box.conf[0].cpu().numpy())
                plates.append((int(x1), int(y1), int(x2), int(y2), conf))
    return plates


def hsv_color_filter(image):
    """
    HSV 色彩空间车牌区域分割
    覆盖蓝色车牌（大型/小型）、黄色车牌、绿色新能源车牌
    """
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    mask_total = np.zeros(h.shape[:2], dtype=np.uint8)

    # 蓝色车牌 H: 100-130
    lower_blue = np.array([100, 40, 40])
    upper_blue = np.array([130, 255, 255])
    mask_blue = cv2.inRange(hsv, lower_blue, upper_blue)

    # 黄色车牌 H: 15-40
    lower_yellow = np.array([15, 30, 40])
    upper_yellow = np.array([40, 255, 255])
    mask_yellow = cv2.inRange(hsv, lower_yellow, upper_yellow)

    # 绿色新能源车牌 H: 50-80
    lower_green = np.array([50, 30, 40])
    upper_green = np.array([80, 255, 255])
    mask_green = cv2.inRange(hsv, lower_green, upper_green)

    # 合并
    mask_total = cv2.bitwise_or(mask_total, mask_blue)
    mask_total = cv2.bitwise_or(mask_total, mask_yellow)
    mask_total = cv2.bitwise_or(mask_total, mask_green)

    # 形态学处理
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (15, 5))
    mask_total = cv2.morphologyEx(mask_total, cv2.MORPH_CLOSE, kernel)
    mask_total = cv2.morphologyEx(mask_total, cv2.MORPH_OPEN, kernel)

    return mask_total


def detect_by_color(image):
    """
    基于色彩分割的车牌检测
    """
    mask = hsv_color_filter(image)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    plates = []
    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        area = w * h
        ar = w / float(h) if h > 0 else 0
        if 2.0 <= ar <= 6.0 and area >= 800 and w >= 40 and h >= 10:
            plates.append((x, y, x + w, y + h, 0.6))
    return plates


def detect_by_gradient(image):
    """
    基于边缘梯度的备用车牌检测
    """
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    equalized = cv2.equalizeHist(blurred)
    sobel_x = cv2.Sobel(equalized, cv2.CV_64F, 1, 0, ksize=3)
    sobel_x = cv2.convertScaleAbs(sobel_x)
    _, binary = cv2.threshold(sobel_x, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (17, 3))
    closed = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)

    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    plates = []
    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        ar = w / float(h) if h > 0 else 0
        if 2.0 <= ar <= 6.0 and w * h >= 1500 and w >= 60 and h >= 15:
            plates.append((x, y, x + w, y + h, 0.4))
    return plates


def merge_overlapping_boxes(boxes, iou_thresh=0.3):
    """合并重叠的检测框（NMS-like 合并策略）"""
    if not boxes:
        return []
    boxes = sorted(boxes, key=lambda b: b[4], reverse=True)
    merged = []
    for box in boxes:
        x1, y1, x2, y2, conf = box
        overlapped = False
        for i, m_box in enumerate(merged):
            mx1, my1, mx2, my2, _ = m_box
            inter_x1, inter_y1 = max(x1, mx1), max(y1, my1)
            inter_x2, inter_y2 = min(x2, mx2), min(y2, my2)
            if inter_x2 > inter_x1 and inter_y2 > inter_y1:
                inter_area = (inter_x2 - inter_x1) * (inter_y2 - inter_y1)
                union_area = (x2 - x1) * (y2 - y1) + (mx2 - mx1) * (my2 - my1) - inter_area
                iou = inter_area / float(union_area) if union_area > 0 else 0
                if iou > iou_thresh:
                    # 合并框
                    nx1, ny1 = min(x1, mx1), min(y1, my1)
                    nx2, ny2 = max(x2, mx2), max(y2, my2)
                    merged[i] = (nx1, ny1, nx2, ny2, max(conf, m_box[4]))
                    overlapped = True
                    break
        if not overlapped:
            merged.append(box)
    return merged


def detect_plates(image):
    """
    融合三种检测策略：YOLO + 色彩分割 + 边缘梯度
    """
    all_boxes = []

    # 1. YOLOv8 检测
    yolo_boxes = detect_plates_yolo(image)
    all_boxes.extend(yolo_boxes)

    # 2. 色彩分割检测
    color_boxes = detect_by_color(image)
    all_boxes.extend(color_boxes)

    # 3. 边缘梯度检测
    grad_boxes = detect_by_gradient(image)
    all_boxes.extend(grad_boxes)

    # 合并重叠框
    merged = merge_overlapping_boxes(all_boxes)
    return merged


# ============================================================
# 模块三：OCR 识别
# ============================================================

PROVINCE_CODES = [
    "京", "津", "沪", "渝", "冀", "豫", "云", "辽", "黑", "湘", "皖", "鲁",
    "新", "苏", "浙", "赣", "鄂", "桂", "甘", "晋", "蒙", "陕", "吉", "闽",
    "贵", "粤", "川", "青", "琼", "宁", "藏",
]

OCR_FIX_MAP = {
    "0": "O", "1": "I", "8": "B",
    "５": "5", "３": "3", "２": "2", "０": "0",
    "１": "1", "４": "4", "６": "6", "７": "7", "８": "8", "９": "9",
    "O": "0", "I": "1", "B": "8",
    "D": "0", "Q": "0",
    "：": "", "．": ".", "▪": "", "●": "",
}


def post_process_plate(text):
    if not text:
        return text
    text = "".join(text.split())
    for char in ["·", "-", "—", "|", "/", "\\", " ", ":", "：", "．", ".", "▪", "●"]:
        text = text.replace(char, "")
    for wrong, correct in OCR_FIX_MAP.items():
        text = text.replace(wrong, correct)

    # 长度修正
    if len(text) < 5:
        return text
    if len(text) > 8:
        for i, ch in enumerate(text):
            if ch in PROVINCE_CODES:
                text = text[i : i + 8]
                break
        else:
            text = text[:8]

    # 车牌格式校验与自动修复
    if len(text) >= 7:
        # 省份简称必须是 PROVINCE_CODES 中的字符
        if text[0] not in PROVINCE_CODES:
            for i, ch in enumerate(text):
                if ch in PROVINCE_CODES:
                    text = text[i:] + text[:i]
                    break

        # 尝试确定车牌格式
        # 7位：普通蓝牌/黄牌  8位：新能源
        if len(text) == 7:
            # 如果第2位是数字，说明省简称后面漏了字母
            if text[1].isdigit() and len(text) > 1:
                # 尝试修正
                pass
        elif len(text) == 8:
            # 新能源车牌第3位通常是 D 或 F
            if text[2] not in "ABCDEF0123456789":
                pass

    if len(text) >= 2 and text[0] in PROVINCE_CODES:
        # 正确格式：省份+城市代码+间隔点+号码（如：苏A·66556）
        text = text[:2] + "·" + text[2:]
    return text


def rotate_image(img, angle):
    """绕中心旋转图像"""
    # 确保输入是有效的numpy数组
    if img is None or not isinstance(img, np.ndarray):
        print(f"[警告] rotate_image收到无效输入: {type(img)}")
        return img

    if angle == 0:
        return img

    try:
        h, w = img.shape[:2]
        M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
        rotated = cv2.warpAffine(img, M, (w, h), borderValue=(255, 255, 255))
        # 确保返回值是numpy数组
        if rotated is None or not isinstance(rotated, np.ndarray):
            print(f"[警告] warpAffine返回无效结果: {type(rotated)}")
            return img
        return rotated
    except Exception as e:
        print(f"[警告] 旋转图像失败: {e}")
        return img


def recognize_plate_text(plate_image, allow_low_conf=False):
    """使用PaddleOCR识别车牌（支持CUDA GPU加速）"""
    init_paddle_ocr()
    try:
        candidates = []

        # 准备多个版本的图像
        enhanced = enhance_plate_image(plate_image) if plate_image.size > 0 else None

        images_to_check = []
        if plate_image is not None and plate_image.size > 0:
            images_to_check.append(("原图", plate_image))
        if enhanced is not None:
            images_to_check.append(("增强", enhanced))

        # 多角度旋转识别（倾斜校正）
        for name, img in images_to_check:
            # 确保img是有效的numpy数组
            if img is None or not isinstance(img, np.ndarray) or img.size == 0:
                print(f"[警告] 跳过无效的{name}图像")
                continue

            for angle in [0, 5, -5, 10, -10]:
                rotated = rotate_image(img, angle)

                # 再次检查rotated的有效性
                if rotated is None or not isinstance(rotated, np.ndarray) or rotated.size == 0:
                    print(f"[警告] 旋转后的图像无效，角度: {angle}")
                    continue

                # PaddleOCR返回格式: [[box], [text, confidence]]
                try:
                    result = paddle_ocr.ocr(rotated, cls=True)
                except Exception as e1:
                    try:
                        result = paddle_ocr.ocr(rotated, cls=False)
                    except Exception as e2:
                        print(f"[警告] OCR失败 (cls=True: {e1}, cls=False: {e2})")
                        continue

                if not result or not result[0]:
                    continue

                # 提取文本和置信度
                texts = []
                confs = []
                for line in result[0]:
                    if line and len(line) >= 2:
                        text_info = line[1]  # [text, confidence]
                        if len(text_info) >= 2:
                            text = text_info[0]
                            conf = text_info[1]
                            min_conf = 0.25 if allow_low_conf else 0.35
                            if text and conf > min_conf:
                                texts.append(text)
                                confs.append(conf)

                if texts:
                    full_text = "".join(texts)
                    avg_conf = sum(confs) / len(confs)
                    candidates.append((full_text, avg_conf))

        if not candidates:
            return "未识别到文字", 0.0

        # 选择置信度最高的结果
        candidates.sort(key=lambda x: x[1], reverse=True)
        best_text, best_conf = candidates[0]

        # 后处理
        processed = post_process_plate(best_text)
        return processed, best_conf

    except Exception as e:
        print(f"[OCR错误] {e}")
        import traceback
        traceback.print_exc()
        return f"识别错误: {e}", 0.0


# ============================================================
# 模块四：车牌信息分析
# ============================================================

def analyze_plate_info(plate_text):
    province_map = {
        "京": ("北京市", "北京"),       "津": ("天津市", "天津"),
        "沪": ("上海市", "上海"),       "渝": ("重庆市", "重庆"),
        "冀": ("河北省", "石家庄"),     "豫": ("河南省", "郑州"),
        "云": ("云南省", "昆明"),       "辽": ("辽宁省", "沈阳"),
        "黑": ("黑龙江省", "哈尔滨"),    "湘": ("湖南省", "长沙"),
        "皖": ("安徽省", "合肥"),       "鲁": ("山东省", "济南"),
        "新": ("新疆", "乌鲁木齐"),     "苏": ("江苏省", "南京"),
        "浙": ("浙江省", "杭州"),       "赣": ("江西省", "南昌"),
        "鄂": ("湖北省", "武汉"),       "桂": ("广西", "南宁"),
        "甘": ("甘肃省", "兰州"),       "晋": ("山西省", "太原"),
        "蒙": ("内蒙古", "呼和浩特"),   "陕": ("陕西省", "西安"),
        "吉": ("吉林省", "长春"),       "闽": ("福建省", "福州"),
        "贵": ("贵州省", "贵阳"),       "粤": ("广东省", "广州"),
        "川": ("四川省", "成都"),       "青": ("青海省", "西宁"),
        "琼": ("海南省", "海口"),       "宁": ("宁夏", "银川"),
        "藏": ("西藏", "拉萨"),
    }

    info = {
        "province": "未知", "city": "未知",
        "plate_type": "普通蓝牌", "color": "蓝色",
    }

    clean_text = plate_text.replace("·", "").strip()
    if not clean_text:
        return info

    first_char = clean_text[0] if clean_text else ""
    if first_char in province_map:
        info["province"], capital = province_map[first_char]
        info["city"] = capital

    if len(clean_text) >= 7:
        if len(clean_text) == 8 and clean_text[2] in ("D", "F"):
            info["plate_type"] = "新能源车牌"
            info["color"] = "绿色"
        elif len(clean_text) == 7 and clean_text[1].upper() in "ABCDEF":
            info["plate_type"] = "普通蓝牌"
            info["color"] = "蓝色"

    return info


# ============================================================
# 模块五：主处理流程
# ============================================================

def process_single_image(image_path):
    print(f"\n[处理] 开始处理图像: {os.path.basename(image_path)}")
    t0 = time.time()

    image = cv2.imread(image_path)
    if image is None:
        print(f"[错误] 无法读取图像: {image_path}")
        return [], image

    h, w = image.shape[:2]
    print(f"[信息] 图像尺寸: {w}x{h}")

    if max(h, w) > 1920:
        scale = 1920 / max(h, w)
        image = cv2.resize(image, (int(w * scale), int(h * scale)))

    plates = detect_plates(image)
    print(f"[信息] 共检测到 {len(plates)} 个候选区域")

    results = []
    for i, (x1, y1, x2, y2, conf) in enumerate(plates):
        margin = 5
        x1m = max(0, x1 - margin)
        y1m = max(0, y1 - margin)
        x2m = min(image.shape[1], x2 + margin)
        y2m = min(image.shape[0], y2 + margin)
        plate_roi = image[y1m:y2m, x1m:x2m]

        if plate_roi.size == 0:
            continue

        best_text, best_conf = "", 0.0

        # 第一次识别（正常阈值）
        text1, conf1 = recognize_plate_text(plate_roi)
        if conf1 > best_conf:
            best_text, best_conf = text1, conf1

        # 如果第一次识别结果不理想（置信度低或格式异常），降低阈值重试
        if best_conf < 0.3 or len(best_text.replace("·", "")) < 6:
            text2, conf2 = recognize_plate_text(plate_roi, allow_low_conf=True)
            if conf2 > best_conf * 0.8:  # 允许略微低置信度的结果
                best_text, best_conf = text2, conf2

        info = analyze_plate_info(best_text)
        results.append({
            "plate": best_text,
            "confidence": round(best_conf * 100, 1),
            "bbox": (x1, y1, x2 - x1, y2 - y1),
            "yolo_conf": round(conf * 100, 1),
            "info": info,
        })
        print(f"[结果] 车牌 #{i+1}: {best_text} (置信度: {best_conf*100:.1f}%)")

    print(f"[完成] 处理耗时: {time.time()-t0:.2f}秒")
    return results, image


def draw_results(image, results):
    output = image.copy()
    colors = [(0, 255, 0), (255, 0, 0), (0, 200, 255), (255, 100, 0)]

    # 转换为PIL图像以支持中文
    pil_img = Image.fromarray(cv2.cvtColor(output, cv2.COLOR_BGR2RGB))
    from PIL import ImageDraw, ImageFont
    draw = ImageDraw.Draw(pil_img)

    # 尝试加载中文字体
    try:
        # Windows系统常见中文字体路径
        font_paths = [
            "C:/Windows/Fonts/simhei.ttf",      # 黑体
            "C:/Windows/Fonts/msyh.ttc",         # 微软雅黑
            "C:/Windows/Fonts/simsun.ttc",       # 宋体
        ]
        font_loaded = False
        for font_path in font_paths:
            if os.path.exists(font_path):
                chinese_font = ImageFont.truetype(font_path, 24)
                font_loaded = True
                break
        if not font_loaded:
            chinese_font = ImageFont.load_default()
    except Exception as e:
        print(f"[警告] 加载字体失败: {e}，使用默认字体")
        chinese_font = ImageFont.load_default()

    for i, r in enumerate(results):
        x, y, w, h = r["bbox"]
        color = colors[i % len(colors)]
        color_rgb = tuple(int(c) for c in color)  # BGR转RGB

        # 使用PIL绘制矩形框（替代OpenCV）
        draw.rectangle([x, y, x + w, y + h], outline=color_rgb, width=2)

        label = f"{r['plate']} {r['confidence']}%"

        # 使用PIL绘制中文文本
        # 计算文本位置
        text_x = x + 2
        text_y = max(y - 28, 0)

        # 绘制背景矩形
        bbox = draw.textbbox((text_x, text_y), label, font=chinese_font)
        draw.rectangle(bbox, fill=color_rgb)

        # 绘制白色文本
        draw.text((text_x, text_y), label, fill=(255, 255, 255), font=chinese_font)

    # 转换回OpenCV格式
    output = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
    return output


# ============================================================
# 模块六：GUI（现代简洁风格，字体更大）
# ============================================================

class LicensePlateApp:
    def __init__(self, root):
        self.root = root
        self.root.title("车牌识别系统 v5.0 | YOLOv8 + PaddleOCR + CUDA GPU加速")
        self.root.geometry("1200x820")
        self.root.minsize(1000, 700)

        self.current_image_path = None
        self.current_image = None
        self.results = []
        self.history = []
        self.running = True

        self.task_queue = queue.Queue()
        self.bg_thread = threading.Thread(target=self._worker, daemon=True)
        self.bg_thread.start()

        self._build_ui()

    def _build_ui(self):
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        # 顶部标题栏
        top = tk.Frame(self.root, bg="#1a1a2e", height=60)
        top.pack(fill=tk.X)
        top.pack_propagate(False)
        tk.Label(top, text="车牌识别系统 v5.0",
                font=("Arial", 20, "bold"), bg="#1a1a2e", fg="white").pack(side=tk.LEFT, padx=20, pady=14)
        tk.Label(top, text="YOLOv8 + PaddleOCR + CUDA GPU加速 | 高性能识别",
                font=("Arial", 11), bg="#1a1a2e", fg="#7f8c8d").pack(side=tk.LEFT, pady=14)

        # 主体区域
        main = tk.Frame(self.root, bg="#2c3e50")
        main.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 左侧：图像预览
        left = tk.LabelFrame(main, text="图像预览", font=("Arial", 12, "bold"),
                             bg="#ecf0f1", padx=8, pady=8, labelanchor="n")
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(left, bg="#bdc3c7", width=700, height=520)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.create_text(350, 260, text="请打开图片或拖拽图片到此处",
                                font=("Arial", 15), fill="#7f8c8d")

        # 按钮栏
        btn_bar = tk.Frame(left, bg="#ecf0f1")
        btn_bar.pack(fill=tk.X, pady=(8, 0))
        for txt, color, cmd in [
            ("打开图片", "#0984e3", self.open_image),
            ("开始识别", "#00b894", self.start_recognition),
            ("保存结果", "#e17055", self.save_results),
            ("清空",    "#d63031", self.clear_all),
        ]:
            tk.Button(btn_bar, text=txt, command=cmd,
                      bg=color, fg="white", font=("Arial", 12, "bold"),
                      padx=18, pady=6, cursor="hand2", relief=tk.FLAT,
                      activebackground=color).pack(side=tk.LEFT, padx=5, pady=5)

        # 右侧：结果面板
        right = tk.Frame(main, width=420, bg="#2c3e50")
        right.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(8, 0))
        right.pack_propagate(False)

        # 车牌结果显示
        result_panel = tk.LabelFrame(right, text="识别结果", font=("Arial", 12, "bold"),
                                     bg="white", padx=12, pady=10, labelanchor="n")
        result_panel.pack(fill=tk.X, pady=(0, 8))

        # 大号车牌显示
        plate_bg = tk.Frame(result_panel, bg="#2d3436", pady=16, padx=10)
        plate_bg.pack(fill=tk.X, pady=(0, 12))
        self.plate_label = tk.Label(plate_bg, text="等待识别...",
                                    font=("Courier New", 28, "bold"),
                                    bg="#2d3436", fg="#ffeaa7", padx=10, pady=6)
        self.plate_label.pack()

        # 详细信息
        info_grid = tk.Frame(result_panel, bg="white")
        info_grid.pack(fill=tk.X)
        self.info_widgets = {}
        labels = [
            ("省份", "province"),
            ("城市", "city"),
            ("车牌类型", "plate_type"),
            ("颜色", "color"),
            ("检测置信", "detect_conf"),
            ("OCR置信", "ocr_conf"),
        ]
        for label_text, key in labels:
            row = tk.Frame(info_grid, bg="white", pady=3)
            row.pack(fill=tk.X)
            tk.Label(row, text=label_text + ":", font=("Arial", 12),
                     bg="white", anchor="w", width=9, fg="#2d3436").pack(side=tk.LEFT)
            var = tk.StringVar(value="--")
            self.info_widgets[key] = var
            tk.Label(row, textvariable=var, font=("Arial", 12, "bold"),
                     bg="white", fg="#0984e3", anchor="w").pack(side=tk.LEFT)

        # 置信度进度条
        self.conf_label = tk.Label(result_panel, text="识别置信度",
                                    font=("Arial", 10), bg="white", anchor="w")
        self.conf_label.pack(pady=(8, 2))
        self.conf_bar = ttk.Progressbar(result_panel, length=360, mode="determinate",
                                         maximum=100, style="Confidence.Horizontal.TProgressbar")
        self.conf_bar.pack(fill=tk.X)

        # 历史记录
        hist_panel = tk.LabelFrame(right, text="识别历史", font=("Arial", 12, "bold"),
                                    bg="white", padx=8, pady=8, labelanchor="n")
        hist_panel.pack(fill=tk.BOTH, expand=True, pady=(8, 0))

        sb = tk.Scrollbar(hist_panel)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.history_list = tk.Listbox(hist_panel, yscrollcommand=sb.set,
                                        font=("Courier New", 12), bg="#f8f9fa",
                                        selectmode=tk.SINGLE, relief=tk.FLAT,
                                        highlightthickness=0)
        self.history_list.pack(fill=tk.BOTH, expand=True)
        sb.config(command=self.history_list.yview)

        # 底部状态栏
        self.status_var = tk.StringVar(value="就绪 | 请打开图片开始识别")
        tk.Label(self.root, textvariable=self.status_var, bd=1, relief=tk.SUNKEN,
                 anchor=tk.W, font=("Arial", 11), bg="#1a1a2e", fg="white",
                 padx=10, pady=6).pack(side=tk.BOTTOM, fill=tk.X)

    def _on_close(self):
        self.running = False
        self.root.destroy()

    def _worker(self):
        while self.running:
            try:
                task = self.task_queue.get(timeout=0.1)
                task_type, data = task

                if task_type == "image":
                    image_path = data
                    results, orig = process_single_image(image_path)
                    self.root.after(0, self._on_results_ready, results, orig)
                elif task_type == "camera_frame":
                    frame = data
                    plates = detect_plates(frame)
                    annotated = draw_results(frame, [])
                    self.root.after(0, self._on_camera_frame, annotated, len(plates))
            except queue.Empty:
                continue

    def _enqueue(self, task_type, data):
        try:
            self.task_queue.put_nowait((task_type, data))
        except queue.Full:
            pass

    def open_image(self):
        path = filedialog.askopenfilename(
            title="选择车辆图片",
            filetypes=[
                ("图片文件", "*.jpg *.jpeg *.png *.bmp *.webp *.tiff"),
                ("所有文件", "*.*"),
            ],
        )
        if not path:
            return
        self.current_image_path = path
        self._display_image(path)
        self.status_var.set(f"已加载: {os.path.basename(path)} | 点击「开始识别」")

    def _display_image(self, path=None, cv_img=None):
        try:
            if cv_img is not None:
                rgb = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
                pil = Image.fromarray(rgb)
            else:
                pil = Image.open(path)

            cw = self.canvas.winfo_width() or 700
            ch = self.canvas.winfo_height() or 520
            iw, ih = pil.size
            scale = min(cw / iw, ch / ih, 1.0)
            pil = pil.resize((int(iw * scale), int(ih * scale)), Image.Resampling.LANCZOS)
            self.tk_img = ImageTk.PhotoImage(pil)

            self.canvas.delete("all")
            self.canvas.create_image(cw // 2, ch // 2, image=self.tk_img, anchor=tk.CENTER)
        except Exception as e:
            self.status_var.set(f"显示错误: {e}")

    def _display_result(self, results):
        if not results:
            return
        best = self._select_best_plate(results)
        self.results = results
        plate = best["plate"]
        conf = best["confidence"]
        info = best["info"]

        self.plate_label.config(text=plate)
        self.info_widgets["province"].set(info.get("province", "--"))
        self.info_widgets["city"].set(info.get("city", "--"))
        self.info_widgets["plate_type"].set(info.get("plate_type", "--"))
        self.info_widgets["color"].set(info.get("color", "--"))
        self.info_widgets["detect_conf"].set(f"{best.get('yolo_conf', 0):.1f}%")
        self.info_widgets["ocr_conf"].set(f"{conf:.1f}%")
        self.conf_bar["value"] = conf

        annotated = draw_results(self.current_image, results)
        self._display_image(cv_img=annotated)

    def _on_results_ready(self, results, orig_image):
        self.current_image = orig_image
        self.results = results
        if results:
            best = self._select_best_plate(results)
            self._display_result(results)
            self._add_to_history(best)
            self.status_var.set(
                f"识别完成 | 车牌: {best['plate']} | "
                f"检测:{best.get('yolo_conf',0):.1f}% OCR:{best['confidence']:.1f}%"
            )
        else:
            self.status_var.set("未检测到车牌")
            messagebox.showinfo("提示", "未检测到车牌，请尝试其他图片")

    def _on_camera_frame(self, annotated, count):
        self._display_image(cv_img=annotated)
        self.status_var.set(f"摄像头运行中 | 检测到 {count} 个候选区域")

    def _add_to_history(self, result):
        ts = time.strftime("%H:%M:%S")
        plate_str = result['plate'][:12].ljust(12)
        entry = f"[{ts}] {plate_str}  检:{result.get('yolo_conf',0):.0f}% OCR:{result['confidence']:.0f}%"
        self.history.append(result)
        self.history_list.insert(0, entry)

    def start_recognition(self):
        if not self.current_image_path:
            messagebox.showwarning("提示", "请先打开图片！")
            return
        self.status_var.set("识别中，请稍候...")
        self._enqueue("image", self.current_image_path)

    def save_results(self):
        if not self.history:
            messagebox.showinfo("提示", "没有可保存的结果")
            return
        save_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")],
            title="保存识别结果",
        )
        if not save_path:
            return
        with open(save_path, "w", encoding="utf-8") as f:
            f.write("车牌识别结果报告\n")
            f.write("=" * 45 + "\n")
            f.write(f"生成时间: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            for i, r in enumerate(self.history, 1):
                info = r.get("info", {})
                f.write(f"记录 {i}:\n")
                f.write(f"  车牌号码: {r['plate']}\n")
                f.write(f"  检测置信: {r.get('yolo_conf',0):.1f}%\n")
                f.write(f"  OCR置信:  {r['confidence']:.1f}%\n")
                f.write(f"  省份:     {info.get('province','--')}\n")
                f.write(f"  城市:     {info.get('city','--')}\n")
                f.write(f"  类型:     {info.get('plate_type','--')}\n")
                f.write("-" * 35 + "\n")
        messagebox.showinfo("成功", f"结果已保存至:\n{save_path}")
        self.status_var.set(f"已保存: {os.path.basename(save_path)}")

    def _select_best_plate(self, results):
        """
        智能选择最佳车牌结果
        优先级：合法车牌格式 > 高置信度
        """
        if not results:
            return None

        def is_valid_plate(plate_text):
            """检查是否为合法的中国车牌格式"""
            clean = plate_text.replace("·", "").strip()
            if len(clean) < 7 or len(clean) > 8:
                return False

            # 第1位必须是省份简称
            if clean[0] not in PROVINCE_CODES:
                return False

            # 第2位必须是字母（城市代码）
            if not clean[1].isalpha():
                return False

            # 后续位应该是字母或数字
            for ch in clean[2:]:
                if not (ch.isalnum()):
                    return False

            return True

        def get_plate_score(result):
            """计算车牌综合得分"""
            plate = result["plate"]
            conf = result["confidence"] / 100.0

            score = conf

            # 如果是合法车牌格式，给予大幅加分
            if is_valid_plate(plate):
                score += 2.0  # 合法格式权重很高

                # 新能源车牌额外加分
                clean = plate.replace("·", "")
                if len(clean) == 8 and clean[2] in "DF":
                    score += 0.5
            else:
                # 非法格式扣分
                score -= 1.5

            return score

        # 按综合得分排序
        scored_results = [(r, get_plate_score(r)) for r in results]
        scored_results.sort(key=lambda x: x[1], reverse=True)

        # 返回得分最高的结果
        best_result, best_score = scored_results[0]

        # 调试信息：打印所有候选结果的评分
        print(f"\n[筛选] 共{len(results)}个候选结果，评分如下:")
        for i, (r, s) in enumerate(scored_results[:5]):
            valid = "✓合法" if is_valid_plate(r["plate"]) else "✗非法"
            print(f"  #{i+1}: {r['plate']:15s} OCR:{r['confidence']:5.1f}% 得分:{s:.2f} [{valid}]")

        return best_result

    def clear_all(self):
        self.current_image_path = None
        self.current_image = None
        self.results = []
        self.canvas.delete("all")
        self.canvas.create_text(350, 260, text="请打开图片或拖拽图片到此处",
                                font=("Arial", 15), fill="#7f8c8d")
        self.plate_label.config(text="等待识别...")
        for w in self.info_widgets.values():
            w.set("--")
        self.conf_bar["value"] = 0
        self.history_list.delete(0, tk.END)
        self.history = []
        self.status_var.set("已清空 | 请打开图片开始识别")


def parse_args():
    import argparse
    parser = argparse.ArgumentParser(description="YOLOv8 + PaddleOCR 车牌识别系统 (CUDA GPU加速)")
    parser.add_argument("--image", type=str, help="指定输入图片路径")
    parser.add_argument("--demo", action="store_true", help="使用演示模式（生成测试图像）")
    parser.add_argument("--camera", action="store_true", help="摄像头实时识别")
    return parser.parse_args()


def run_demo():
    """生成演示测试图像并处理"""
    print("\n运行演示模式...")
    os.makedirs("output", exist_ok=True)
    demo_img = np.zeros((140, 440, 3), dtype=np.uint8)
    demo_img[:] = (30, 30, 100)
    cv2.rectangle(demo_img, (5, 25), (435, 115), (255, 255, 255), -1)
    plate_text = "京·A12345"
    font = cv2.FONT_HERSHEY_SIMPLEX
    (tw, th), _ = cv2.getTextSize(plate_text, font, 1.0, 2)
    cv2.putText(demo_img, plate_text, ((440 - tw) // 2, 80), font, 1.0, (0, 0, 0), 2)
    demo_path = "output/demo_car.jpg"
    cv2.imwrite(demo_path, demo_img)
    print(f"演示图像已生成: {demo_path}")
    return demo_path


def run_camera():
    """摄像头实时识别"""
    print("\n启动摄像头识别...")
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("[错误] 无法打开摄像头")
        return

    init_yolo()
    init_ocr()
    print("按 'q' 退出")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        plates = detect_plates(frame)
        annotated = frame.copy()
        for i, (x1, y1, x2, y2, conf) in enumerate(plates):
            cv2.rectangle(annotated, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(annotated, f"#{i+1} {conf:.2f}", (x1, max(y1 - 8, 12)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        cv2.imshow("YOLOv8 车牌识别 (按 q 退出)", annotated)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


def run_image(path):
    """处理单张图片"""
    print(f"\n处理图片: {path}")
    results, orig = process_single_image(path)
    if results:
        output = draw_results(orig, results)
        os.makedirs("output", exist_ok=True)
        save_path = "output/result.jpg"
        cv2.imwrite(save_path, output)
        print(f"结果已保存: {save_path}")
        best = max(results, key=lambda x: x["confidence"])
        print(f"\n最终结果: {best['plate']}")
    else:
        print("\n未检测到车牌")


# ============================================================
# 程序入口
# ============================================================

def main():
    args = parse_args()

    print("=" * 60)
    print("  YOLOv8 + PaddleOCR 车牌识别系统 v5.0")
    print("  (CUDA GPU加速 | 专用中文车牌识别)")
    print("=" * 60)

    # 检查CUDA可用性
    try:
        import torch
        if torch.cuda.is_available():
            print(f"\n✓ CUDA可用")
            print(f"  GPU: {torch.cuda.get_device_name(0)}")
            print(f"  CUDA版本: {torch.version.cuda}")
            print(f"  显存: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
        else:
            print("\n⚠ CUDA不可用，将使用CPU模式")
            print("  提示: 安装CUDA可获得更快的识别速度")
    except ImportError:
        print("\n⚠ PyTorch未安装")

    print()

    if args.camera:
        run_camera()
    elif args.image:
        run_image(args.image)
    elif args.demo:
        path = run_demo()
        run_image(path)
    else:
        root = tk.Tk()
        app = LicensePlateApp(root)
        root.mainloop()


if __name__ == "__main__":
    main()
