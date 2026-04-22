"""
OVERWATCH — Siamese CNN Change Detection
Compares temporal image pairs to detect and classify ground changes.
Uses twin encoders with shared weights and attention-based differencing.
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import numpy as np
import cv2
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import (
    CHANGE_CATEGORIES, CHANGE_COLORS, CHANGE_THRESHOLD,
    TILE_SIZE, MODELS_DIR, LABELS_DIR, TEMPORAL_STEPS
)


# ============================================================
# SIAMESE ENCODER (Shared weights)
# ============================================================
class SiameseEncoder(nn.Module):
    """ResNet-18 inspired encoder for feature extraction."""

    def __init__(self, in_channels=3):
        super().__init__()

        self.features = nn.Sequential(
            # Block 1
            nn.Conv2d(in_channels, 64, 7, stride=2, padding=3, bias=False),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(3, stride=2, padding=1),

            # Block 2
            self._make_layer(64, 64, 2),

            # Block 3
            self._make_layer(64, 128, 2, stride=2),

            # Block 4
            self._make_layer(128, 256, 2, stride=2),

            # Block 5
            self._make_layer(256, 512, 2, stride=2),
        )

    def _make_layer(self, in_ch, out_ch, num_blocks, stride=1):
        layers = []
        layers.append(nn.Sequential(
            nn.Conv2d(in_ch, out_ch, 3, stride, 1, bias=False),
            nn.BatchNorm2d(out_ch),
            nn.ReLU(inplace=True),
            nn.Conv2d(out_ch, out_ch, 3, 1, 1, bias=False),
            nn.BatchNorm2d(out_ch),
        ))

        for _ in range(1, num_blocks):
            layers.append(nn.Sequential(
                nn.Conv2d(out_ch, out_ch, 3, 1, 1, bias=False),
                nn.BatchNorm2d(out_ch),
                nn.ReLU(inplace=True),
                nn.Conv2d(out_ch, out_ch, 3, 1, 1, bias=False),
                nn.BatchNorm2d(out_ch),
            ))

        return nn.Sequential(*layers)

    def forward(self, x):
        return self.features(x)


# ============================================================
# ATTENTION MODULE
# ============================================================
class ChangeAttention(nn.Module):
    """Attention module for focusing on changed regions."""

    def __init__(self, channels):
        super().__init__()
        self.attention = nn.Sequential(
            nn.Conv2d(channels * 2, channels, 1),
            nn.BatchNorm2d(channels),
            nn.ReLU(inplace=True),
            nn.Conv2d(channels, channels, 3, padding=1),
            nn.BatchNorm2d(channels),
            nn.ReLU(inplace=True),
            nn.Conv2d(channels, 1, 1),
            nn.Sigmoid()
        )

    def forward(self, feat_diff, feat_concat):
        att_map = self.attention(feat_concat)
        return feat_diff * att_map


# ============================================================
# CHANGE DETECTION MODEL
# ============================================================
class SiameseChangeDetector(nn.Module):
    """Siamese network for satellite image change detection."""

    def __init__(self, num_classes=len(CHANGE_CATEGORIES)):
        super().__init__()
        self.num_classes = num_classes

        # Shared encoder
        self.encoder = SiameseEncoder()

        # Attention
        self.attention = ChangeAttention(512)

        # Decoder for change mask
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
            nn.ConvTranspose2d(32, num_classes, 4, stride=2, padding=1),
        )

        # Binary change classification head
        self.binary_head = nn.Sequential(
            nn.AdaptiveAvgPool2d(1),
            nn.Flatten(),
            nn.Linear(512, 256),
            nn.ReLU(inplace=True),
            nn.Dropout(0.3),
            nn.Linear(256, 1),
            nn.Sigmoid()
        )

        # Multi-class classification head
        self.class_head = nn.Sequential(
            nn.AdaptiveAvgPool2d(1),
            nn.Flatten(),
            nn.Linear(512, 256),
            nn.ReLU(inplace=True),
            nn.Dropout(0.3),
            nn.Linear(256, num_classes)
        )

    def forward(self, img1, img2):
        # Shared encoder
        feat1 = self.encoder(img1)
        feat2 = self.encoder(img2)

        # Feature differencing
        feat_diff = torch.abs(feat1 - feat2)
        feat_concat = torch.cat([feat1, feat2], dim=1)

        # Attention-weighted difference
        att_diff = self.attention(feat_diff, feat_concat)

        # Binary change
        binary_change = self.binary_head(att_diff)

        # Change class
        change_class = self.class_head(att_diff)

        # Change mask
        change_mask = self.decoder(att_diff)

        return binary_change, change_class, change_mask


# ============================================================
# CHANGE DETECTION DATASET
# ============================================================
class ChangeDetectionDataset(Dataset):
    """Dataset for training change detection."""

    def __init__(self, metadata_path, tile_size=TILE_SIZE):
        self.tile_size = tile_size
        self.pairs = []

        if metadata_path.exists():
            with open(metadata_path) as f:
                metadata = json.load(f)

            for region in metadata.get("regions", []):
                for seq in region.get("temporal_sequences", []):
                    frames = seq.get("frames", [])
                    for i in range(len(frames) - 1):
                        has_change = len(frames[i + 1].get("changes", [])) > 0
                        change_types = [c.get("type", "no_change")
                                       for c in frames[i + 1].get("changes", [])]

                        self.pairs.append({
                            "before": frames[i]["path"],
                            "after": frames[i + 1]["path"],
                            "has_change": has_change,
                            "change_types": change_types
                        })

    def __len__(self):
        return len(self.pairs)

    def __getitem__(self, idx):
        pair = self.pairs[idx]

        # Load images
        img1 = cv2.imread(pair["before"])
        img2 = cv2.imread(pair["after"])

        if img1 is None:
            img1 = np.random.randint(0, 255,
                                      (self.tile_size, self.tile_size, 3), dtype=np.uint8)
        if img2 is None:
            img2 = np.random.randint(0, 255,
                                      (self.tile_size, self.tile_size, 3), dtype=np.uint8)

        img1 = cv2.resize(img1, (self.tile_size, self.tile_size))
        img2 = cv2.resize(img2, (self.tile_size, self.tile_size))

        img1 = cv2.cvtColor(img1, cv2.COLOR_BGR2RGB)
        img2 = cv2.cvtColor(img2, cv2.COLOR_BGR2RGB)

        # To tensors
        t1 = torch.from_numpy(img1).permute(2, 0, 1).float() / 255.0
        t2 = torch.from_numpy(img2).permute(2, 0, 1).float() / 255.0

        # Labels
        binary_label = torch.tensor([1.0 if pair["has_change"] else 0.0])

        # Change type (use first change or 'no_change')
        change_type = pair["change_types"][0] if pair["change_types"] else "no_change"
        inv_map = {v: k for k, v in CHANGE_CATEGORIES.items()}
        class_label = inv_map.get(change_type, 0)

        return t1, t2, binary_label, class_label


# ============================================================
# CHANGE DETECTION ENGINE
# ============================================================
class ChangeDetectionEngine:
    """Training and inference engine for change detection."""

    def __init__(self, device=None):
        self.device = device or torch.device(
            "cuda" if torch.cuda.is_available() else "cpu")
        self.model = SiameseChangeDetector().to(self.device)
        self.optimizer = optim.Adam(self.model.parameters(), lr=1e-4)
        self.training_history = {"loss": [], "accuracy": []}

    def train(self, metadata_path, epochs=15, batch_size=4):
        """Train the change detection model."""
        dataset = ChangeDetectionDataset(metadata_path)

        if len(dataset) == 0:
            print("  ⚠️ No temporal pairs found. Using random initialization.")
            self.save_model()
            return

        dataloader = DataLoader(dataset, batch_size=batch_size,
                               shuffle=True, num_workers=0)

        print(f"  Training change detector on {len(dataset)} pairs for {epochs} epochs")

        bce_loss = nn.BCELoss()
        ce_loss = nn.CrossEntropyLoss()

        self.model.train()
        for epoch in range(epochs):
            epoch_losses = []
            correct = 0
            total = 0

            for t1, t2, binary_label, class_label in dataloader:
                t1 = t1.to(self.device)
                t2 = t2.to(self.device)
                binary_label = binary_label.to(self.device)
                class_label = class_label.to(self.device).long()

                self.optimizer.zero_grad()

                binary_pred, class_pred, change_mask = self.model(t1, t2)

                loss_binary = bce_loss(binary_pred, binary_label)
                loss_class = ce_loss(class_pred, class_label)
                loss = loss_binary + loss_class * 0.5

                loss.backward()
                self.optimizer.step()

                epoch_losses.append(loss.item())
                pred_binary = (binary_pred > 0.5).float()
                correct += (pred_binary == binary_label).sum().item()
                total += binary_label.size(0)

            avg_loss = np.mean(epoch_losses)
            accuracy = correct / max(total, 1)
            self.training_history["loss"].append(avg_loss)
            self.training_history["accuracy"].append(accuracy)

            if (epoch + 1) % 5 == 0 or epoch == 0:
                print(f"    Epoch [{epoch + 1}/{epochs}] "
                      f"Loss: {avg_loss:.4f} | Acc: {accuracy:.3f}")

        self.save_model()
        print("  ✅ Change detection training complete")

    def detect_changes(self, image_before, image_after):
        """Detect changes between two images."""
        self.model.eval()

        # Prepare inputs
        def prep(img):
            img = cv2.resize(img, (TILE_SIZE, TILE_SIZE))
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            return torch.from_numpy(img).permute(2, 0, 1).float().unsqueeze(0) / 255.0

        t1 = prep(image_before).to(self.device)
        t2 = prep(image_after).to(self.device)

        with torch.no_grad():
            binary_pred, class_pred, change_mask = self.model(t1, t2)

        binary_score = binary_pred.item()
        class_probs = torch.softmax(class_pred, dim=1).squeeze().cpu().numpy()
        pred_class = int(class_probs.argmax())

        # Process change mask
        mask = change_mask.squeeze(0).cpu().numpy()
        mask = np.argmax(mask, axis=0)  # Get class per pixel

        # Also compute pixel-level difference
        diff = cv2.absdiff(image_before, image_after)
        diff_gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
        diff_score = np.mean(diff_gray) / 255.0

        # Combine model prediction and pixel difference
        combined_score = binary_score * 0.6 + diff_score * 0.4

        result = {
            "has_change": combined_score > CHANGE_THRESHOLD,
            "change_score": round(combined_score, 3),
            "binary_model_score": round(binary_score, 3),
            "pixel_diff_score": round(diff_score, 3),
            "predicted_class": CHANGE_CATEGORIES.get(pred_class, "unknown"),
            "class_probabilities": {
                CHANGE_CATEGORIES[i]: round(float(class_probs[i]), 3)
                for i in range(len(class_probs))
            },
            "change_mask": mask,
            "diff_map": diff_gray,
            "changed_area_percent": round(
                np.sum(mask > 0) / mask.size * 100, 2)
        }

        return result

    def create_change_visualization(self, img_before, img_after, result):
        """Create a visual change detection output."""
        h, w = img_before.shape[:2]

        # Resize mask to match image dimensions
        mask = cv2.resize(result["change_mask"].astype(np.uint8),
                         (w, h), interpolation=cv2.INTER_NEAREST)

        # Create colored overlay
        overlay = np.zeros_like(img_before)
        for class_id, class_name in CHANGE_CATEGORIES.items():
            if class_id == 0:
                continue
            color_hex = CHANGE_COLORS.get(class_name, "#FFFFFF")
            color = tuple(int(color_hex[i:i+2], 16) for i in (1, 3, 5))
            overlay[mask == class_id] = color[::-1]  # RGB to BGR

        # Blend with after image
        blended = cv2.addWeighted(img_after, 0.6, overlay, 0.4, 0)

        # Create comparison strip
        before_resized = cv2.resize(img_before, (w, h))
        after_resized = cv2.resize(img_after, (w, h))

        comparison = np.hstack([before_resized, after_resized, blended])

        # Add labels
        font = cv2.FONT_HERSHEY_SIMPLEX
        cv2.putText(comparison, "BEFORE", (10, 25), font, 0.7, (255, 255, 255), 2)
        cv2.putText(comparison, "AFTER", (w + 10, 25), font, 0.7, (255, 255, 255), 2)
        cv2.putText(comparison, "CHANGES", (2 * w + 10, 25), font, 0.7,
                   (0, 200, 255), 2)

        return comparison, overlay

    def save_model(self):
        path = MODELS_DIR / "siamese_change.pth"
        torch.save(self.model.state_dict(), path)

    def load_model(self):
        path = MODELS_DIR / "siamese_change.pth"
        if path.exists():
            self.model.load_state_dict(
                torch.load(path, map_location=self.device, weights_only=True))
            self.model.eval()
            return True
        return False
