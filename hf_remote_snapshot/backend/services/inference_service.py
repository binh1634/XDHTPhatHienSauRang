"""
Inference service for YOLO and UNet models
Wrapper around DentalCavityInference from src module
"""

import sys
from pathlib import Path

# Add services folder to path so we can import src/ (now located in backend/services/src)
SERVICES_ROOT = Path(__file__).parent
sys.path.insert(0, str(SERVICES_ROOT))

from src.inference import DentalCavityInference
from backend.utils import DEVICE, YOLO_WEIGHTS, UNET_WEIGHTS
import logging

logger = logging.getLogger(__name__)


class InferenceService:
    """Service for running YOLO + UNet inference"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self.inference_system = None
        self.device = DEVICE
        self.model_initialized = False
        
        self._initialized = True
    
    def initialize(self, yolo_path=None, unet_path=None):
        """Initialize models"""
        try:
            yolo_path = yolo_path or str(YOLO_WEIGHTS)
            unet_path = unet_path or str(UNET_WEIGHTS)
            
            self.inference_system = DentalCavityInference(
                yolo_weights=yolo_path,
                unet_weights=unet_path,
                device=self.device
            )
            self.model_initialized = True
            logger.info("Models initialized successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize models: {e}")
            self.model_initialized = False
            return False
    
    def detect_cavities(self, image, mode='both'):
        """
        Detect cavities in image
        
        Args:
            image: CV2 image (numpy array)
            mode: 'yolo', 'unet', or 'both'
        
        Returns:
            dict with detections and segmentations
        """
        if not self.model_initialized or self.inference_system is None:
            raise RuntimeError("Models not initialized")
        
        detections = []
        segmentations = []
        
        if mode in ['yolo', 'both']:
            detections = self.inference_system.detect_cavities_yolo(image)
        
        if mode in ['unet', 'both'] and self.inference_system.unet_model:
            import cv2
            import numpy as np
            from backend.utils import normalize_image
            
            image_normalized = normalize_image(image)
            
            if mode == 'unet' and not detections:
                # Full image segmentation if no detections
                h, w = image_normalized.shape[:2]
                mask = self.inference_system.segment_cavity_unet(
                    image_normalized, 
                    (0, 0, w, h)
                )
                segmentations.append({
                    'detection_idx': 0,
                    'mask': mask.tolist() if isinstance(mask, np.ndarray) else mask
                })
            else:
                # Segment each detection
                for i, detection in enumerate(detections):
                    mask = self.inference_system.segment_cavity_unet(
                        image_normalized,
                        detection['bbox']
                    )
                    segmentations.append({
                        'detection_idx': i,
                        'mask': mask.tolist() if isinstance(mask, np.ndarray) else mask
                    })
        
        return {
            'detections': detections,
            'segmentations': segmentations
        }


# Singleton instance
inference_service = InferenceService()
