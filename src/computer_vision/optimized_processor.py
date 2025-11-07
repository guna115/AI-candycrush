"""
Optimized image processing pipeline with performance improvements
"""
import cv2
import numpy as np
import logging
from typing import Tuple, Optional, Dict
from concurrent.futures import ThreadPoolExecutor
import time

from computer_vision.image_processor import ImageProcessor

logger = logging.getLogger(__name__)

class OptimizedImageProcessor(ImageProcessor):
    """High-performance optimized image processor"""

    def __init__(self, performance_monitor=None):
        """Initialize optimized processor"""
        super().__init__()
        self.perf_monitor = performance_monitor

        # Pre-allocate reusable objects
        self.clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        self.blur_kernel = np.array([[1, 1, 1], [1, 1, 1], [1, 1, 1]], dtype=np.float32) / 9
        self.sharpen_kernel = np.array([[-1, -1, -1], [-1, 9, -1], [-1, -1, -1]], dtype=np.float32)

        # Cache for processed images
        self.cache_size = 5
        self.image_cache = {}

        # Thread pool for parallel processing
        self.thread_pool = ThreadPoolExecutor(max_workers=2)

        logger.info("Optimized image processor initialized")

    def _time_operation(self, operation_name: str, func, *args, **kwargs):
        """Helper to time operations if monitor is available"""
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            if self.perf_monitor:
                execution_time = time.time() - start_time
                self.perf_monitor.record_execution_time(operation_name, execution_time)
            return result
        except Exception as e:
            if self.perf_monitor:
                execution_time = time.time() - start_time
                self.perf_monitor.record_execution_time(f"{operation_name}_error", execution_time)
            raise e

    def preprocess_game_board_optimized(self, image: np.ndarray, save_debug: bool = False) -> np.ndarray:
        """Optimized preprocessing pipeline"""
        if self.perf_monitor:
            self.perf_monitor.start_frame_timing()

        # Check cache first
        image_hash = hash(image.tobytes())
        if image_hash in self.image_cache:
            return self.image_cache[image_hash]

        # Process with optimizations
        result = self._time_operation("preprocessing_total", self._process_with_optimizations, image)

        # Cache result
        if len(self.image_cache) >= self.cache_size:
            # Remove oldest entry
            oldest_key = next(iter(self.image_cache))
            del self.image_cache[oldest_key]

        self.image_cache[image_hash] = result

        if save_debug and self.debug_mode:
            self._save_debug_images_async(image, result)

        return result

    def _process_with_optimizations(self, image: np.ndarray) -> np.ndarray:
        """Core optimized processing pipeline"""

        # Step 1: Resize if too large (improves processing speed)
        original_shape = image.shape
        if original_shape[0] > 800 or original_shape[1] > 800:
            scale_factor = min(800 / original_shape[0], 800 / original_shape[1])
            new_size = (int(original_shape[1] * scale_factor), int(original_shape[0] * scale_factor))
            image = cv2.resize(image, new_size, interpolation=cv2.INTER_AREA)

        # Step 2: Enhanced processing with vectorized operations
        enhanced = self._time_operation("image_enhancement", self._enhance_image_vectorized, image)

        # Step 3: Noise reduction with optimized bilateral filter
        denoised = self._time_operation("noise_reduction", self._reduce_noise_optimized, enhanced)

        # Step 4: Color normalization
        normalized = self._time_operation("color_normalization", self._normalize_colors_fast, denoised)

        # Step 5: Resize back to original if needed
        if image.shape != original_shape[:2]:
            normalized = cv2.resize(normalized, (original_shape[1], original_shape[0]),
                                  interpolation=cv2.INTER_CUBIC)

        return normalized

    def _enhance_image_vectorized(self, image: np.ndarray) -> np.ndarray:
        """Vectorized image enhancement"""
        try:
            # Convert to LAB (faster than individual channel operations)
            lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
            l, a, b = cv2.split(lab)

            # Apply CLAHE to L channel (reuse pre-allocated CLAHE object)
            l_enhanced = self.clahe.apply(l)

            # Merge and convert back using pre-allocated operations
            enhanced_lab = cv2.merge([l_enhanced, a, b])
            enhanced_bgr = cv2.cvtColor(enhanced_lab, cv2.COLOR_LAB2BGR)

            # Vectorized brightness/contrast adjustment
            enhanced = cv2.convertScaleAbs(enhanced_bgr, alpha=1.2, beta=10)

            return enhanced
        except Exception as e:
            logger.error(f"Error in vectorized enhancement: {e}")
            return image

    def _reduce_noise_optimized(self, image: np.ndarray) -> np.ndarray:
        """Optimized noise reduction"""
        try:
            # Use faster bilateral filter parameters
            denoised = cv2.bilateralFilter(image, 5, 50, 50)  # Reduced parameters for speed
            return denoised
        except Exception as e:
            logger.error(f"Error in optimized noise reduction: {e}")
            return image

    def _normalize_colors_fast(self, image: np.ndarray) -> np.ndarray:
        """Fast color normalization"""
        try:
            # Faster HSV conversion and processing
            hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
            h, s, v = cv2.split(hsv)

            # Vectorized histogram equalization
            v_normalized = cv2.equalizeHist(v)

            # Vectorized saturation enhancement
            s_enhanced = np.clip(s.astype(np.float32) * 1.1, 0, 255).astype(np.uint8)

            # Fast merge and conversion
            hsv_normalized = cv2.merge([h, s_enhanced, v_normalized])
            bgr_normalized = cv2.cvtColor(hsv_normalized, cv2.COLOR_HSV2BGR)

            return bgr_normalized
        except Exception as e:
            logger.error(f"Error in fast color normalization: {e}")
            return image

    def _save_debug_images_async(self, original: np.ndarray, processed: np.ndarray):
        """Save debug images asynchronously"""
        if self.thread_pool:
            self.thread_pool.submit(self._save_debug_images_worker, original, processed)

    def _save_debug_images_worker(self, original: np.ndarray, processed: np.ndarray):
        """Worker function for async debug image saving"""
        try:
            from datetime import datetime
            from pathlib import Path
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]

            debug_dir = Path("data/screenshots/debug_optimized")
            debug_dir.mkdir(parents=True, exist_ok=True)

            cv2.imwrite(str(debug_dir / f"{timestamp}_original.png"), original)
            cv2.imwrite(str(debug_dir / f"{timestamp}_processed.png"), processed)

        except Exception as e:
            logger.error(f"Error saving debug images: {e}")

    def get_cache_stats(self) -> Dict:
        """Get image cache statistics"""
        return {
            'cache_size': len(self.image_cache),
            'max_cache_size': self.cache_size,
            'cache_hit_rate': getattr(self, '_cache_hits', 0) / max(getattr(self, '_cache_requests', 1), 1)
        }

    def clear_cache(self):
        """Clear image processing cache"""
        self.image_cache.clear()
        logger.info("Image processing cache cleared")

    def cleanup(self):
        """Cleanup resources"""
        if self.thread_pool:
            self.thread_pool.shutdown(wait=True)
        self.clear_cache()
        logger.info("Optimized image processor cleaned up")
