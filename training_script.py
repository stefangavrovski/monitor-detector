from ultralytics import YOLO
from albumentations import (
    Compose, RandomBrightnessContrast, RandomGamma, GaussNoise,
    MotionBlur, MedianBlur, GaussianBlur,
    RandomShadow, RandomFog, RandomSunFlare,
    MultiplicativeNoise, ShiftScaleRotate,
    Sharpen, Emboss
)
import numpy as np
import cv2

def apply_monitor_specific_augmentations(image):
    
    aug = Compose([
        RandomBrightnessContrast(brightness_limit=0.3, contrast_limit=0.3, p=0.5),
        RandomGamma(gamma_limit=(80, 120), p=0.4),
        GaussNoise(var_limit=(10.0, 40.0), p=0.3),
        
        ShiftScaleRotate(
            shift_limit=0.1,
            scale_limit=0.2,
            rotate_limit=10,
            border_mode=cv2.BORDER_CONSTANT,
            p=0.5
        ),
        
        Emboss(alpha=(0.2, 0.5), strength=(0.2, 0.7), p=0.3),
        Sharpen(alpha=(0.2, 0.5), lightness=(0.5, 1.0), p=0.3),
        
        GaussNoise(var_limit=(2.55, 7.65), p=0.3),
        GaussianBlur(blur_limit=3, p=0.2),
        
        RandomShadow(shadow_roi=(0, 0.2, 1, 1), p=0.3),
        RandomFog(fog_coef_lower=0.1, fog_coef_upper=0.3, p=0.2),
        RandomSunFlare(
            flare_roi=(0, 0, 1, 0.5),
            angle_lower=0,
            angle_upper=1,
            num_flare_circles_lower=1,
            num_flare_circles_upper=3,
            src_radius=100,
            src_color=(255, 255, 255),
            p=0.2
        )
    ])
    augmented = aug(image=image)
    return augmented['image']

def train_yolo():

    model = YOLO('yolov8s.pt')

    model.train(
        data='config.yaml',
        epochs=300,
        imgsz=640,
        batch=8,
        workers=2,
        
        lr0=1e-3,
        lrf=1e-5,
        momentum=0.937,
        weight_decay=0.001,
        
        warmup_epochs=5,
        warmup_momentum=0.8,
        warmup_bias_lr=0.1,
        
        box=8.0,
        cls=0.5,
        dfl=1.5,
        
        mixup=0.1,
        copy_paste=0.1,
        degrees=10.0,
        translate=0.1,
        scale=0.4,
        shear=2.0,
        perspective=0.0015,
        flipud=0.3,
        fliplr=0.5,
        mosaic=0.3,
        
        hsv_h=0.015,
        hsv_s=0.4,
        hsv_v=0.3,
        
        patience=100,
        optimizer='AdamW',
        val=True,
        save_period=10,
        device=0,
        conf=0.35,
        iou=0.5,
    )

if __name__ == "__main__":
    train_yolo()