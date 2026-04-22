"""
OVERWATCH — Multi-Spectral Image Processing Pipeline
Preprocessing, normalization, tiling, cloud masking, and band alignment.
"""

import numpy as np
import cv2
from pathlib import Path
from skimage import exposure, filters
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import TILE_SIZE, SPECTRAL_BANDS, SUPER_RES_SCALE


class ImagePipeline:
    """Complete satellite image preprocessing pipeline."""

    def __init__(self):
        self.processing_log = []

    def preprocess(self, image, spectral_data=None):
        """Full preprocessing pipeline for a single tile."""
        result = {
            "original": image.copy(),
            "processed": None,
            "spectral": spectral_data,
            "cloud_mask": None,
            "quality_score": 0.0
        }

        # Step 1: Radiometric normalization
        normalized = self.radiometric_normalize(image)

        # Step 2: Cloud masking
        cloud_mask = self.detect_clouds(normalized)
        result["cloud_mask"] = cloud_mask

        # Step 3: Cloud removal via inpainting
        if np.sum(cloud_mask) > 0:
            normalized = self.remove_clouds(normalized, cloud_mask)

        # Step 4: Histogram equalization
        enhanced = self.enhance_contrast(normalized)

        # Step 5: Noise reduction
        denoised = self.denoise(enhanced)

        # Step 6: Sharpening
        sharpened = self.sharpen(denoised)

        result["processed"] = sharpened
        result["quality_score"] = self.assess_quality(sharpened)

        return result

    def radiometric_normalize(self, image):
        """Normalize pixel values for consistent radiometry."""
        img_float = image.astype(np.float32)

        for c in range(image.shape[2]):
            channel = img_float[:, :, c]
            p2, p98 = np.percentile(channel, (2, 98))
            if p98 > p2:
                channel = np.clip((channel - p2) / (p98 - p2) * 255, 0, 255)
            img_float[:, :, c] = channel

        return img_float.astype(np.uint8)

    def detect_clouds(self, image):
        """Detect clouds using brightness and whiteness criteria."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

        # High brightness
        bright_mask = gray > 220

        # Low saturation (clouds are white/gray)
        low_sat_mask = hsv[:, :, 1] < 30

        # Combined cloud mask
        cloud_mask = (bright_mask & low_sat_mask).astype(np.uint8) * 255

        # Morphological cleanup
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        cloud_mask = cv2.morphologyEx(cloud_mask, cv2.MORPH_OPEN, kernel)
        cloud_mask = cv2.morphologyEx(cloud_mask, cv2.MORPH_CLOSE, kernel)

        return cloud_mask

    def remove_clouds(self, image, cloud_mask):
        """Remove clouds using inpainting."""
        inpainted = cv2.inpaint(image, cloud_mask, 10, cv2.INPAINT_TELEA)
        return inpainted

    def enhance_contrast(self, image):
        """Apply CLAHE for adaptive contrast enhancement."""
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        lab[:, :, 0] = clahe.apply(lab[:, :, 0])
        enhanced = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
        return enhanced

    def denoise(self, image):
        """Apply non-local means denoising."""
        denoised = cv2.fastNlMeansDenoisingColored(image, None, 5, 5, 7, 21)
        return denoised

    def sharpen(self, image):
        """Apply unsharp masking for sharpening."""
        gaussian = cv2.GaussianBlur(image, (0, 0), 2.0)
        sharpened = cv2.addWeighted(image, 1.5, gaussian, -0.5, 0)
        return sharpened

    def assess_quality(self, image):
        """Assess image quality score (0-1)."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Sharpness via Laplacian variance
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        sharpness_score = min(laplacian_var / 500, 1.0)

        # Contrast via standard deviation
        contrast_score = min(gray.std() / 80, 1.0)

        # Dynamic range
        dr_score = min((gray.max() - gray.min()) / 200, 1.0)

        quality = (sharpness_score * 0.4 + contrast_score * 0.3 +
                   dr_score * 0.3)

        return round(quality, 3)

    def tile_image(self, image, tile_size=TILE_SIZE, overlap=32):
        """Split large image into overlapping tiles."""
        h, w = image.shape[:2]
        tiles = []
        step = tile_size - overlap

        for y in range(0, h - tile_size + 1, step):
            for x in range(0, w - tile_size + 1, step):
                tile = image[y:y + tile_size, x:x + tile_size]
                tiles.append({
                    "tile": tile,
                    "position": (x, y),
                    "size": tile_size
                })

        return tiles

    def stitch_tiles(self, tiles, output_size, tile_size=TILE_SIZE, overlap=32):
        """Stitch tiles back into a full image with blending."""
        output = np.zeros((*output_size, 3), dtype=np.float32)
        weight_map = np.zeros(output_size, dtype=np.float32)

        for tile_info in tiles:
            tile = tile_info["tile"].astype(np.float32)
            x, y = tile_info["position"]
            h, w = tile.shape[:2]

            # Create weight mask (higher in center, lower at edges)
            weight = np.ones((h, w), dtype=np.float32)
            if overlap > 0:
                ramp = np.linspace(0, 1, overlap)
                weight[:overlap, :] *= ramp.reshape(-1, 1)
                weight[-overlap:, :] *= ramp[::-1].reshape(-1, 1)
                weight[:, :overlap] *= ramp.reshape(1, -1)
                weight[:, -overlap:] *= ramp[::-1].reshape(1, -1)

            output[y:y + h, x:x + w] += tile * weight[:, :, np.newaxis]
            weight_map[y:y + h, x:x + w] += weight

        # Normalize by weights
        weight_map = np.maximum(weight_map, 1e-8)
        output = output / weight_map[:, :, np.newaxis]

        return output.astype(np.uint8)

    def compute_vegetation_indices(self, spectral_data):
        """Compute vegetation and spectral indices from multi-spectral data."""
        r = spectral_data[:, :, 0].astype(np.float32)
        g = spectral_data[:, :, 1].astype(np.float32)
        b = spectral_data[:, :, 2].astype(np.float32)
        nir = spectral_data[:, :, 3].astype(np.float32)
        swir1 = spectral_data[:, :, 4].astype(np.float32)
        swir2 = spectral_data[:, :, 5].astype(np.float32)

        # NDVI - Normalized Difference Vegetation Index
        ndvi = np.where((nir + r) > 0, (nir - r) / (nir + r + 1e-8), 0)

        # NDWI - Normalized Difference Water Index
        ndwi = np.where((g + nir) > 0, (g - nir) / (g + nir + 1e-8), 0)

        # NDBI - Normalized Difference Built-up Index
        ndbi = np.where((swir1 + nir) > 0,
                        (swir1 - nir) / (swir1 + nir + 1e-8), 0)

        # SAVI - Soil Adjusted Vegetation Index
        L = 0.5
        savi = np.where((nir + r + L) > 0,
                        ((nir - r) / (nir + r + L)) * (1 + L), 0)

        # EVI - Enhanced Vegetation Index
        evi = np.where((nir + 6 * r - 7.5 * b + 1) > 0,
                       2.5 * (nir - r) / (nir + 6 * r - 7.5 * b + 1 + 1e-8), 0)

        # BSI - Bare Soil Index
        bsi = np.where((swir1 + r + nir + b) > 0,
                       ((swir1 + r) - (nir + b)) / ((swir1 + r) + (nir + b) + 1e-8), 0)

        # Moisture Index
        moisture = np.where((nir + swir2) > 0,
                           (nir - swir2) / (nir + swir2 + 1e-8), 0)

        return {
            "ndvi": ndvi,
            "ndwi": ndwi,
            "ndbi": ndbi,
            "savi": savi,
            "evi": evi,
            "bsi": bsi,
            "moisture": moisture
        }

    def create_false_color_composite(self, spectral_data, combination="nir_r_g"):
        """Create false color composites from multi-spectral data."""
        bands = {
            "r": spectral_data[:, :, 0],
            "g": spectral_data[:, :, 1],
            "b": spectral_data[:, :, 2],
            "nir": spectral_data[:, :, 3],
            "swir1": spectral_data[:, :, 4],
            "swir2": spectral_data[:, :, 5]
        }

        composites = {
            "nir_r_g": ("nir", "r", "g"),          # Vegetation analysis
            "swir_nir_r": ("swir1", "nir", "r"),    # Urban/geological
            "nir_swir_r": ("nir", "swir1", "r"),    # Moisture analysis
            "swir2_nir_g": ("swir2", "nir", "g"),   # Fire detection
        }

        combo = composites.get(combination, composites["nir_r_g"])
        composite = np.stack([
            self._normalize_band(bands[combo[0]]),
            self._normalize_band(bands[combo[1]]),
            self._normalize_band(bands[combo[2]])
        ], axis=-1)

        return composite.astype(np.uint8)

    def _normalize_band(self, band):
        """Normalize a single band to 0-255."""
        band = band.astype(np.float32)
        p2, p98 = np.percentile(band, (2, 98))
        if p98 > p2:
            band = np.clip((band - p2) / (p98 - p2) * 255, 0, 255)
        return band

    def generate_low_resolution(self, image, scale_factor=SUPER_RES_SCALE):
        """Generate a low-resolution version for super-resolution training."""
        h, w = image.shape[:2]
        small = cv2.resize(image, (w // scale_factor, h // scale_factor),
                          interpolation=cv2.INTER_AREA)
        # Add slight blur to simulate sensor limitations
        small = cv2.GaussianBlur(small, (3, 3), 0.5)
        return small
