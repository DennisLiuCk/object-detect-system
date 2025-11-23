import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from ultralytics import YOLO
from typing import List, Dict, Tuple, Optional
import time
import os

from app.core.config import settings
from app.core.label_mapper import LabelMapper


class ObjectDetector:
    """物件偵測服務"""

    def __init__(self):
        self.model = None
        self.font = None
        self.label_mapper = LabelMapper()
        self.load_model()
        self.load_font()

    def load_model(self):
        """載入 YOLOv8 模型"""
        try:
            self.model = YOLO(settings.model_path)
            print(f"✓ YOLOv8 模型已載入: {settings.model_path}")
        except Exception as e:
            print(f"✗ 模型載入失敗: {e}")
            raise

    def load_font(self):
        """載入繁體中文字型"""
        try:
            if os.path.exists(settings.font_path):
                self.font = ImageFont.truetype(settings.font_path, settings.font_size)
                print(f"✓ 字型已載入: {settings.font_path}")
            else:
                print(f"⚠ 字型檔案不存在: {settings.font_path}，使用預設字型")
                self.font = ImageFont.load_default()
        except Exception as e:
            print(f"⚠ 字型載入失敗: {e}，使用預設字型")
            self.font = ImageFont.load_default()

    def detect(self, frame: np.ndarray) -> Tuple[np.ndarray, List[Dict]]:
        """
        執行物件偵測

        Args:
            frame: OpenCV 影像 (BGR 格式)

        Returns:
            annotated_frame: 標註後的影像
            detections: 偵測結果列表
        """
        results = self.model(
            frame,
            conf=settings.confidence_threshold,
            iou=settings.iou_threshold,
            verbose=False
        )

        detections = []

        # 解析偵測結果
        for result in results:
            boxes = result.boxes
            for box in boxes:
                # 取得座標與信心度
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                confidence = float(box.conf[0])
                class_id = int(box.cls[0])
                class_name = self.model.names[class_id]

                detections.append({
                    "bbox": [int(x1), int(y1), int(x2), int(y2)],
                    "confidence": confidence,
                    "class": class_name,
                    "class_zh": self.label_mapper.to_chinese(class_name)
                })

        # 繪製標註
        annotated_frame = self.draw_detections(frame, detections)

        return annotated_frame, detections

    def draw_detections(self, frame: np.ndarray, detections: List[Dict]) -> np.ndarray:
        """
        在影像上繪製偵測結果（支援中文）

        Args:
            frame: 原始影像
            detections: 偵測結果

        Returns:
            繪製後的影像
        """
        # 轉換為 PIL Image 以支援中文繪製
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(frame_rgb)
        draw = ImageDraw.Draw(pil_image)

        for det in detections:
            x1, y1, x2, y2 = det["bbox"]
            class_zh = det["class_zh"]
            confidence = det["confidence"]

            # 繪製邊界框（綠色）
            draw.rectangle([x1, y1, x2, y2], outline=(0, 255, 0), width=2)

            # 準備標籤文字
            label = f"{class_zh} {confidence:.2f}"

            # 計算文字背景區域
            bbox = draw.textbbox((x1, y1 - 25), label, font=self.font)

            # 繪製文字背景（綠色半透明）
            draw.rectangle(bbox, fill=(0, 200, 0))

            # 繪製文字（白色）
            draw.text((x1, y1 - 25), label, font=self.font, fill=(255, 255, 255))

        # 轉回 OpenCV 格式
        frame_bgr = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
        return frame_bgr

    def get_stats(self, detections: List[Dict]) -> Dict:
        """
        計算偵測統計資料

        Args:
            detections: 偵測結果列表

        Returns:
            統計資料字典
        """
        stats = {}
        for det in detections:
            class_name = det["class"]
            if class_name not in stats:
                stats[class_name] = {
                    "count": 0,
                    "confidences": []
                }
            stats[class_name]["count"] += 1
            stats[class_name]["confidences"].append(det["confidence"])

        # 計算平均信心度
        for class_name in stats:
            confidences = stats[class_name]["confidences"]
            stats[class_name]["avg_confidence"] = sum(confidences) / len(confidences)

        return stats
