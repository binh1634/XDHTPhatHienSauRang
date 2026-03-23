"""
Image processing utilities
"""

import cv2
import numpy as np
from .config import ALLOWED_EXTENSIONS


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def normalize_image(image):
    """
    Normalize image to [0, 1] range
    """
    if image is None:
        return None
    
    if image.dtype == np.uint8:
        return image.astype(np.float32) / 255.0
    return image.astype(np.float32)


def denormalize_image(image):
    """
    Denormalize image from [0, 1] to [0, 255]
    """
    if image is None:
        return None
    
    if image.dtype == np.float32 or image.dtype == np.float64:
        image = np.clip(image * 255, 0, 255)
    
    return image.astype(np.uint8)
