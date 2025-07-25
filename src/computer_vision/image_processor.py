"""
Image preprocessing for Candy Crush AI - Complete Implementation
"""
import cv2
import numpy as np
import logging
from typing import Tuple, Optional, Dict
from pathlib import Path
from datetime import datetime

from utils.config import CANDY_COLORS, SCREENSHOTS_DIR, IMAGE_PROCESSING

logger = logging.getLogger(__name__)

class ImageProcessor:
    """Handles all image preprocessing operations"""

    def __init__(self):
        """Initialize image processor with default settings"""
        self.debug_mode = True
        self.processed_count = 0

        # Get settings from config
        self.blur_kernel_size = IMAGE_PROCESSING.get("blur_kernel_size", (3, 3))
        self.contrast_alpha = IMAGE_PROCESSING.get("contrast_alpha", 1.2)
        self.brightness_beta = IMAGE_PROCESSING.get("brightness_beta", 10)

        logger.info("Image processor initialized")

    def enhance_image(self, image: np.ndarray) -> np.ndarray:
        """Apply image enhancement techniques for better candy detection"""
        try:
            # Convert to LAB color space for better enhancement
            lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
            l_channel, a_channel, b_channel = cv2.split(lab)

            # Apply CLAHE to L channel
            clahe = cv2.createCLAHE(
                clipLimit=IMAGE_PROCESSING.get("clahe_clip_limit", 2.0),
                tileGridSize=IMAGE_PROCESSING.get("clahe_tile_grid", (8, 8))
            )
            l_channel_enhanced = clahe.apply(l_channel)

            # Merge channels back
            enhanced_lab = cv2.merge([l_channel_enhanced, a_channel, b_channel])
            enhanced_bgr = cv2.cvtColor(enhanced_lab, cv2.COLOR_LAB2BGR)

            # Apply brightness and contrast adjustment
            enhanced = cv2.convertScaleAbs(enhanced_bgr,
                                         alpha=self.contrast_alpha,
                                         beta=self.brightness_beta)

            logger.debug("Image enhancement completed")
            return enhanced

        except Exception as e:
            logger.error(f"Error in image enhancement: {e}")
            return image

    def reduce_noise(self, image: np.ndarray) -> np.ndarray:
        """Apply noise reduction techniques"""
        try:
            # Apply bilateral filter
            denoised = cv2.bilateralFilter(
                image,
                d=IMAGE_PROCESSING.get("bilateral_d", 9),
                sigmaColor=IMAGE_PROCESSING.get("bilateral_sigma_color", 75),
                sigmaSpace=IMAGE_PROCESSING.get("bilateral_sigma_space", 75)
            )

            logger.debug("Noise reduction completed")
            return denoised

        except Exception as e:
            logger.error(f"Error in noise reduction: {e}")
            return image

    def normalize_colors(self, image: np.ndarray) -> np.ndarray:
        """Normalize colors for consistent candy detection"""
        try:
            # Convert to HSV for better color processing
            hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
            h, s, v = cv2.split(hsv)

            # Normalize value channel
            v_normalized = cv2.equalizeHist(v)

            # Enhance saturation slightly
            s_enhanced = cv2.multiply(s, 1.1)
            s_enhanced = np.clip(s_enhanced, 0, 255).astype(np.uint8)

            # Merge and convert back to BGR
            hsv_normalized = cv2.merge([h, s_enhanced, v_normalized])
            bgr_normalized = cv2.cvtColor(hsv_normalized, cv2.COLOR_HSV2BGR)

            logger.debug("Color normalization completed")
            return bgr_normalized

        except Exception as e:
            logger.error(f"Error in color normalization: {e}")
            return image

    def apply_sharpening(self, image: np.ndarray) -> np.ndarray:
        """Apply sharpening filter to enhance candy edges"""
        try:
            # Sharpening kernel
            kernel = np.array([[-1, -1, -1],
                             [-1,  9, -1],
                             [-1, -1, -1]], dtype=np.float32)

            # Apply sharpening
            sharpened = cv2.filter2D(image, -1, kernel)

            # Blend with original to avoid over-sharpening
            result = cv2.addWeighted(image, 0.7, sharpened, 0.3, 0)

            logger.debug("Sharpening applied")
            return result

        except Exception as e:
            logger.error(f"Error in sharpening: {e}")
            return image

    def preprocess_game_board(self, image: np.ndarray, save_debug: bool = False) -> np.ndarray:
        """Complete preprocessing pipeline for game board image"""
        try:
            original_shape = image.shape
            logger.info(f"Starting preprocessing - Image shape: {original_shape}")

            # Step 1: Enhance image quality
            enhanced = self.enhance_image(image)

            # Step 2: Reduce noise
            denoised = self.reduce_noise(enhanced)

            # Step 3: Normalize colors
            normalized = self.normalize_colors(denoised)

            # Step 4: Final sharpening
            final_processed = self.apply_sharpening(normalized)

            self.processed_count += 1
            logger.info(f"Preprocessing completed (#{self.processed_count})")

            # Save debug images if requested
            if save_debug and self.debug_mode:
                self._save_debug_images(image, enhanced, denoised, normalized, final_processed)

            return final_processed

        except Exception as e:
            logger.error(f"Error in preprocessing pipeline: {e}")
            return image

    def _save_debug_images(self, original, enhanced, denoised, normalized, final):
        """Save debug images showing preprocessing steps"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

            debug_dir = SCREENSHOTS_DIR / "debug_preprocessing"
            debug_dir.mkdir(exist_ok=True)

            # Save each step
            cv2.imwrite(str(debug_dir / f"{timestamp}_01_original.png"), original)
            cv2.imwrite(str(debug_dir / f"{timestamp}_02_enhanced.png"), enhanced)
            cv2.imwrite(str(debug_dir / f"{timestamp}_03_denoised.png"), denoised)
            cv2.imwrite(str(debug_dir / f"{timestamp}_04_normalized.png"), normalized)
            cv2.imwrite(str(debug_dir / f"{timestamp}_05_final.png"), final)

            logger.debug(f"Debug images saved to {debug_dir}")

        except Exception as e:
            logger.error(f"Error saving debug images: {e}")

    def get_processing_stats(self) -> Dict:
        """Get processing statistics"""
        return {
            "images_processed": self.processed_count,
            "debug_mode": self.debug_mode,
            "contrast_alpha": self.contrast_alpha,
            "brightness_beta": self.brightness_beta
        }
