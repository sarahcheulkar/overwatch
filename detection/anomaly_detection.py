"""
OVERWATCH — Anomaly Detection Engine
VAE + Isolation Forest ensemble for detecting spatial, temporal,
spectral, thermal, and behavioral anomalies in satellite imagery.
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import numpy as np
import cv2
import json
from pathlib import Path
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import pickle
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import (
    ANOMALY_TYPES, VAE_LATENT_DIM, VAE_RECONSTRUCTION_THRESHOLD,
    ISOLATION_FOREST_CONTAMINATION, ENSEMBLE_ANOMALY_THRESHOLD,
    TILE_SIZE, MODELS_DIR, SYNTHETIC_TILES_DIR
)


# ============================================================
# VARIATIONAL AUTOENCODER
# ============================================================
class VAEEncoder(nn.Module):
    """Convolutional encoder for VAE."""

    def __init__(self, in_channels=3, latent_dim=VAE_LATENT_DIM):
        super().__init__()

        self.encoder = nn.Sequential(
            nn.Conv2d(in_channels, 32, 4, stride=2, padding=1),
            nn.BatchNorm2d(32),
            nn.LeakyReLU(0.2, inplace=True),

            nn.Conv2d(32, 64, 4, stride=2, padding=1),
            nn.BatchNorm2d(64),
            nn.LeakyReLU(0.2, inplace=True),

            nn.Conv2d(64, 128, 4, stride=2, padding=1),
            nn.BatchNorm2d(128),
            nn.LeakyReLU(0.2, inplace=True),

            nn.Conv2d(128, 256, 4, stride=2, padding=1),
            nn.BatchNorm2d(256),
            nn.LeakyReLU(0.2, inplace=True),

            nn.Conv2d(256, 512, 4, stride=2, padding=1),
            nn.BatchNorm2d(512),
            nn.LeakyReLU(0.2, inplace=True),
        )

        # Adaptive pool to handle variable sizes
        self.pool = nn.AdaptiveAvgPool2d(1)
        self.flatten = nn.Flatten()

        self.fc_mu = nn.Linear(512, latent_dim)
        self.fc_logvar = nn.Linear(512, latent_dim)

    def forward(self, x):
        features = self.encoder(x)
        pooled = self.pool(features)
        flat = self.flatten(pooled)
        mu = self.fc_mu(flat)
        logvar = self.fc_logvar(flat)
        return mu, logvar, features


class VAEDecoder(nn.Module):
    """Convolutional decoder for VAE."""

    def __init__(self, latent_dim=VAE_LATENT_DIM, out_channels=3):
        super().__init__()

        self.fc = nn.Linear(latent_dim, 512 * 4 * 4)

        self.decoder = nn.Sequential(
            nn.ConvTranspose2d(512, 256, 4, stride=2, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(inplace=True),

            nn.ConvTranspose2d(256, 128, 4, stride=2, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),

            nn.ConvTranspose2d(128, 64, 4, stride=2, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),

            nn.ConvTranspose2d(64, 32, 4, stride=2, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),

            nn.ConvTranspose2d(32, out_channels, 4, stride=2, padding=1),
            nn.Sigmoid()
        )

    def forward(self, z):
        x = self.fc(z).view(-1, 512, 4, 4)
        return self.decoder(x)


class SatelliteVAE(nn.Module):
    """Variational Autoencoder for satellite anomaly detection."""

    def __init__(self, latent_dim=VAE_LATENT_DIM):
        super().__init__()
        self.encoder = VAEEncoder(latent_dim=latent_dim)
        self.decoder = VAEDecoder(latent_dim=latent_dim)
        self.latent_dim = latent_dim

    def reparameterize(self, mu, logvar):
        std = torch.exp(0.5 * logvar)
        eps = torch.randn_like(std)
        return mu + eps * std

    def forward(self, x):
        mu, logvar, features = self.encoder(x)
        z = self.reparameterize(mu, logvar)
        reconstruction = self.decoder(z)

        # Resize reconstruction to match input
        if reconstruction.shape[-2:] != x.shape[-2:]:
            reconstruction = nn.functional.interpolate(
                reconstruction, size=x.shape[-2:], mode='bilinear',
                align_corners=False)

        return reconstruction, mu, logvar, z

    def compute_loss(self, x, reconstruction, mu, logvar):
        """Compute VAE loss (reconstruction + KL divergence)."""
        recon_loss = nn.functional.mse_loss(reconstruction, x, reduction='sum')
        kl_loss = -0.5 * torch.sum(1 + logvar - mu.pow(2) - logvar.exp())
        return recon_loss + kl_loss * 0.001


# ============================================================
# ANOMALY DETECTION DATASET
# ============================================================
class AnomalyDataset(Dataset):
    """Dataset for VAE training on normal satellite tiles."""

    def __init__(self, image_dir, tile_size=128):
        self.tile_size = tile_size
        self.image_paths = sorted([
            p for p in Path(image_dir).glob("*.png")
            if "night" not in p.name
        ])

    def __len__(self):
        return len(self.image_paths)

    def __getitem__(self, idx):
        img = cv2.imread(str(self.image_paths[idx]))
        if img is None:
            img = np.random.randint(0, 255,
                                     (self.tile_size, self.tile_size, 3), dtype=np.uint8)
        img = cv2.resize(img, (self.tile_size, self.tile_size))
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        tensor = torch.from_numpy(img).permute(2, 0, 1).float() / 255.0
        return tensor


# ============================================================
# ANOMALY DETECTION ENGINE
# ============================================================
class AnomalyDetectionEngine:
    """Ensemble anomaly detection using VAE + Isolation Forest."""

    def __init__(self, device=None):
        self.device = device or torch.device(
            "cuda" if torch.cuda.is_available() else "cpu")

        self.vae = SatelliteVAE().to(self.device)
        self.optimizer = optim.Adam(self.vae.parameters(), lr=1e-3)

        self.isolation_forest = IsolationForest(
            contamination=ISOLATION_FOREST_CONTAMINATION,
            random_state=42,
            n_estimators=100
        )
        self.scaler = StandardScaler()
        self.is_forest_trained = False

        self.training_history = {"vae_loss": []}
        self.anomaly_log = []

    def train(self, image_dir, epochs=20, batch_size=8):
        """Train the VAE and Isolation Forest."""
        dataset = AnomalyDataset(image_dir, tile_size=128)

        if len(dataset) == 0:
            print("  ⚠️ No training images. Using random initialization.")
            self.save_models()
            return

        dataloader = DataLoader(dataset, batch_size=batch_size,
                               shuffle=True, num_workers=0)

        print(f"  Training VAE on {len(dataset)} images for {epochs} epochs")

        # === Train VAE ===
        self.vae.train()
        all_latents = []

        for epoch in range(epochs):
            epoch_losses = []

            for batch in dataloader:
                batch = batch.to(self.device)
                self.optimizer.zero_grad()

                recon, mu, logvar, z = self.vae(batch)
                loss = self.vae.compute_loss(batch, recon, mu, logvar)

                loss.backward()
                self.optimizer.step()

                epoch_losses.append(loss.item() / batch.size(0))

                if epoch == epochs - 1:
                    all_latents.append(z.detach().cpu().numpy())

            avg_loss = np.mean(epoch_losses)
            self.training_history["vae_loss"].append(avg_loss)

            if (epoch + 1) % 5 == 0 or epoch == 0:
                print(f"    Epoch [{epoch + 1}/{epochs}] VAE Loss: {avg_loss:.2f}")

        # === Train Isolation Forest on latent vectors ===
        if all_latents:
            latent_matrix = np.vstack(all_latents)
            self.scaler.fit(latent_matrix)
            scaled = self.scaler.transform(latent_matrix)
            self.isolation_forest.fit(scaled)
            self.is_forest_trained = True
            print(f"  Isolation Forest trained on {len(latent_matrix)} latent vectors")

        self.save_models()
        print("  ✅ Anomaly detection training complete")

    def detect_anomalies(self, image):
        """Detect anomalies in a single image."""
        self.vae.eval()

        # Prepare input
        img = cv2.resize(image, (128, 128))
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        tensor = torch.from_numpy(img_rgb).permute(2, 0, 1).float().unsqueeze(0) / 255.0
        tensor = tensor.to(self.device)

        with torch.no_grad():
            reconstruction, mu, logvar, z = self.vae(tensor)

        # === VAE Reconstruction Error ===
        recon_error = nn.functional.mse_loss(reconstruction, tensor).item()

        # Guard against NaN from untrained model
        if np.isnan(recon_error) or np.isinf(recon_error):
            recon_error = 0.5

        # Per-pixel error map
        error_map = torch.abs(reconstruction - tensor).squeeze(0).mean(0).cpu().numpy()
        # Replace NaN/Inf in error map
        error_map = np.nan_to_num(error_map, nan=0.0, posinf=1.0, neginf=0.0)
        error_map = cv2.resize(error_map, (image.shape[1], image.shape[0]))

        # === Isolation Forest Score ===
        forest_score = 0.5
        if self.is_forest_trained:
            latent = z.cpu().numpy()
            if not np.any(np.isnan(latent)):
                scaled = self.scaler.transform(latent)
                forest_pred = self.isolation_forest.predict(scaled)[0]
                forest_score_raw = self.isolation_forest.score_samples(scaled)[0]
                forest_score = 1 - (forest_score_raw + 0.5)  # Normalize to ~[0,1]
                forest_score = float(np.clip(forest_score, 0, 1))

        # === Spectral Analysis ===
        spectral_score = self._analyze_spectral_anomaly(image)

        # === Texture Analysis ===
        texture_score = self._analyze_texture_anomaly(image)

        # Sanitize all scores
        recon_error = float(np.clip(np.nan_to_num(recon_error, nan=0.5), 0, 1))
        forest_score = float(np.clip(np.nan_to_num(forest_score, nan=0.5), 0, 1))
        spectral_score = float(np.clip(np.nan_to_num(spectral_score, nan=0.3), 0, 1))
        texture_score = float(np.clip(np.nan_to_num(texture_score, nan=0.3), 0, 1))

        # === Ensemble Score ===
        ensemble_score = (
            recon_error * 0.35 +
            forest_score * 0.25 +
            spectral_score * 0.2 +
            texture_score * 0.2
        )
        ensemble_score = float(np.clip(ensemble_score, 0, 1))

        is_anomaly = ensemble_score > ENSEMBLE_ANOMALY_THRESHOLD

        # Classify anomaly type
        anomaly_type = self._classify_anomaly_type(
            image, error_map, recon_error, spectral_score, texture_score)

        # Find anomalous regions
        regions = self._find_anomalous_regions(error_map)

        result = {
            "is_anomaly": bool(is_anomaly),
            "ensemble_score": round(ensemble_score, 3),
            "vae_recon_error": round(recon_error, 4),
            "isolation_forest_score": round(forest_score, 3),
            "spectral_score": round(spectral_score, 3),
            "texture_score": round(texture_score, 3),
            "anomaly_type": anomaly_type,
            "error_map": error_map,
            "anomalous_regions": regions,
            "confidence": round(min(ensemble_score * 1.5, 1.0), 3)
        }

        if is_anomaly:
            self.anomaly_log.append(result)

        return result

    def _analyze_spectral_anomaly(self, image):
        """Detect spectral anomalies via color distribution analysis."""
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        h, s, v = cv2.split(hsv)

        # Check for unusual hue distributions
        h_hist = cv2.calcHist([h], [0], None, [180], [0, 180]).flatten()
        h_hist = h_hist / (h_hist.sum() + 1e-8)

        # High entropy in hue = potentially anomalous
        h_entropy = -np.sum(h_hist * np.log(h_hist + 1e-8))

        # Check for unusual saturation
        s_mean = np.mean(s) / 255.0

        # Combine
        spectral_score = np.clip(
            (h_entropy / 5.0) * 0.5 + (1 - s_mean) * 0.3 + np.std(v) / 128 * 0.2,
            0, 1
        )

        return float(spectral_score)

    def _analyze_texture_anomaly(self, image):
        """Detect texture anomalies using edge and gradient analysis."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Gradient magnitude
        grad_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        grad_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        gradient = np.sqrt(grad_x ** 2 + grad_y ** 2)

        # High gradient variance = complex texture
        grad_var = np.var(gradient)

        # Laplacian for edge density
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        lap_var = np.var(laplacian)

        # LBP-like local contrast
        local_std = cv2.blur((gray.astype(float) - cv2.blur(gray.astype(float),
                             (5, 5))) ** 2, (5, 5))
        local_contrast = np.mean(np.sqrt(np.maximum(local_std, 0)))

        texture_score = np.clip(
            grad_var / 5000 * 0.4 + lap_var / 3000 * 0.3 +
            local_contrast / 50 * 0.3, 0, 1
        )

        return float(texture_score)

    def _classify_anomaly_type(self, image, error_map, recon_error,
                                spectral_score, texture_score):
        """Classify the type of anomaly detected."""
        h, w = image.shape[:2]
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

        # Thermal (red/hot spots)
        red_mask = (hsv[:, :, 0] < 10) | (hsv[:, :, 0] > 170)
        red_ratio = np.sum(red_mask) / (h * w)
        if red_ratio > 0.05 and recon_error > 0.3:
            return "thermal_anomaly"

        # Spectral (unusual colors)
        if spectral_score > 0.6:
            return "spectral_anomaly"

        # Construction (regular geometric patterns with high contrast)
        if texture_score > 0.5 and recon_error > 0.2:
            return "construction_anomaly"

        # Temporal (high reconstruction error without other signals)
        if recon_error > 0.4:
            return "temporal_anomaly"

        # Behavioral (movement patterns)
        if texture_score > 0.4 and spectral_score > 0.4:
            return "behavioral_anomaly"

        return "spatial_anomaly"

    def _find_anomalous_regions(self, error_map, threshold=0.5):
        """Find regions with high anomaly scores."""
        # Threshold error map
        binary = (error_map > np.percentile(error_map, 90)).astype(np.uint8) * 255

        # Find contours
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL,
                                        cv2.CHAIN_APPROX_SIMPLE)

        regions = []
        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area < 100:
                continue

            x, y, w, h = cv2.boundingRect(cnt)
            region_error = np.mean(error_map[y:y+h, x:x+w])

            regions.append({
                "bbox": [int(x), int(y), int(w), int(h)],
                "area": int(area),
                "mean_error": round(float(region_error), 3)
            })

        return sorted(regions, key=lambda r: r["mean_error"], reverse=True)[:10]

    def create_anomaly_visualization(self, image, result):
        """Create anomaly detection visualization."""
        h, w = image.shape[:2]

        # Normalize error map to [0, 255]
        error_map = result["error_map"]
        error_norm = ((error_map - error_map.min()) /
                      (error_map.max() - error_map.min() + 1e-8) * 255).astype(np.uint8)

        # Apply colormap
        heatmap = cv2.applyColorMap(error_norm, cv2.COLORMAP_JET)
        heatmap = cv2.resize(heatmap, (w, h))

        # Blend with original
        overlay = cv2.addWeighted(image, 0.5, heatmap, 0.5, 0)

        # Draw anomalous regions
        for region in result["anomalous_regions"]:
            x, y, rw, rh = region["bbox"]
            cv2.rectangle(overlay, (x, y), (x + rw, y + rh), (0, 0, 255), 2)
            cv2.putText(overlay, f"{region['mean_error']:.2f}",
                       (x, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.4,
                       (0, 0, 255), 1)

        return overlay, heatmap

    def save_models(self):
        """Save VAE and Isolation Forest models."""
        vae_path = MODELS_DIR / "vae_anomaly.pth"
        torch.save(self.vae.state_dict(), vae_path)

        if self.is_forest_trained:
            forest_path = MODELS_DIR / "isolation_forest.pkl"
            with open(forest_path, 'wb') as f:
                pickle.dump({
                    'model': self.isolation_forest,
                    'scaler': self.scaler
                }, f)

    def load_models(self):
        """Load VAE and Isolation Forest models."""
        vae_path = MODELS_DIR / "vae_anomaly.pth"
        if vae_path.exists():
            self.vae.load_state_dict(
                torch.load(vae_path, map_location=self.device, weights_only=True))
            self.vae.eval()

        forest_path = MODELS_DIR / "isolation_forest.pkl"
        if forest_path.exists():
            with open(forest_path, 'rb') as f:
                data = pickle.load(f)
                self.isolation_forest = data['model']
                self.scaler = data['scaler']
                self.is_forest_trained = True

        return vae_path.exists()

    def get_anomaly_summary(self):
        """Get summary of all detected anomalies."""
        if not self.anomaly_log:
            return {"total": 0, "by_type": {}, "avg_score": 0}

        by_type = {}
        scores = []
        for a in self.anomaly_log:
            t = a.get("anomaly_type", "unknown")
            by_type[t] = by_type.get(t, 0) + 1
            scores.append(a["ensemble_score"])

        return {
            "total": len(self.anomaly_log),
            "by_type": by_type,
            "avg_score": round(np.mean(scores), 3),
            "max_score": round(max(scores), 3)
        }
