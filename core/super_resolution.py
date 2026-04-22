"""
OVERWATCH — Super-Resolution GAN (SRGAN)
Enhances low-resolution satellite imagery to high-resolution using
a Generator-Discriminator architecture with perceptual loss.
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import numpy as np
import cv2
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import SUPER_RES_SCALE, TILE_SIZE, MODELS_DIR


# ============================================================
# RESIDUAL BLOCK
# ============================================================
class ResidualBlock(nn.Module):
    """Residual block with batch normalization."""

    def __init__(self, channels):
        super().__init__()
        self.block = nn.Sequential(
            nn.Conv2d(channels, channels, 3, padding=1),
            nn.BatchNorm2d(channels),
            nn.PReLU(),
            nn.Conv2d(channels, channels, 3, padding=1),
            nn.BatchNorm2d(channels),
        )

    def forward(self, x):
        return x + self.block(x)


# ============================================================
# SUB-PIXEL CONVOLUTION UPSCALE
# ============================================================
class UpsampleBlock(nn.Module):
    """Sub-pixel convolution upscaling block."""

    def __init__(self, channels, scale_factor):
        super().__init__()
        self.block = nn.Sequential(
            nn.Conv2d(channels, channels * scale_factor ** 2, 3, padding=1),
            nn.PixelShuffle(scale_factor),
            nn.PReLU()
        )

    def forward(self, x):
        return self.block(x)


# ============================================================
# GENERATOR (SRResNet-based)
# ============================================================
class SRGenerator(nn.Module):
    """Super-Resolution Generator Network."""

    def __init__(self, in_channels=3, num_residual_blocks=8, num_features=64):
        super().__init__()

        # Initial feature extraction
        self.initial = nn.Sequential(
            nn.Conv2d(in_channels, num_features, 9, padding=4),
            nn.PReLU()
        )

        # Residual blocks
        self.residual_blocks = nn.Sequential(
            *[ResidualBlock(num_features) for _ in range(num_residual_blocks)]
        )

        # Post-residual
        self.post_residual = nn.Sequential(
            nn.Conv2d(num_features, num_features, 3, padding=1),
            nn.BatchNorm2d(num_features)
        )

        # Upsampling (2x twice for 4x total)
        self.upsample = nn.Sequential(
            UpsampleBlock(num_features, 2),
            UpsampleBlock(num_features, 2)
        )

        # Final output
        self.output = nn.Sequential(
            nn.Conv2d(num_features, in_channels, 9, padding=4),
            nn.Tanh()
        )

    def forward(self, x):
        initial = self.initial(x)
        residual = self.residual_blocks(initial)
        post = self.post_residual(residual) + initial
        upsampled = self.upsample(post)
        return self.output(upsampled)


# ============================================================
# DISCRIMINATOR (PatchGAN)
# ============================================================
class SRDiscriminator(nn.Module):
    """PatchGAN Discriminator for SRGAN."""

    def __init__(self, in_channels=3):
        super().__init__()

        def disc_block(in_ch, out_ch, stride=1, bn=True):
            layers = [nn.Conv2d(in_ch, out_ch, 3, stride=stride, padding=1)]
            if bn:
                layers.append(nn.BatchNorm2d(out_ch))
            layers.append(nn.LeakyReLU(0.2, inplace=True))
            return nn.Sequential(*layers)

        self.features = nn.Sequential(
            disc_block(in_channels, 64, stride=1, bn=False),
            disc_block(64, 64, stride=2),
            disc_block(64, 128, stride=1),
            disc_block(128, 128, stride=2),
            disc_block(128, 256, stride=1),
            disc_block(256, 256, stride=2),
            disc_block(256, 512, stride=1),
            disc_block(512, 512, stride=2),
        )

        self.classifier = nn.Sequential(
            nn.AdaptiveAvgPool2d(1),
            nn.Flatten(),
            nn.Linear(512, 1024),
            nn.LeakyReLU(0.2, inplace=True),
            nn.Linear(1024, 1),
            nn.Sigmoid()
        )

    def forward(self, x):
        features = self.features(x)
        return self.classifier(features)


# ============================================================
# PERCEPTUAL LOSS (VGG-based, simplified)
# ============================================================
class PerceptualLoss(nn.Module):
    """Simplified perceptual loss using learned conv features."""

    def __init__(self):
        super().__init__()
        # Simple feature extractor (replaces VGG for portability)
        self.features = nn.Sequential(
            nn.Conv2d(3, 64, 3, padding=1), nn.ReLU(),
            nn.Conv2d(64, 64, 3, padding=1), nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Conv2d(64, 128, 3, padding=1), nn.ReLU(),
            nn.Conv2d(128, 128, 3, padding=1), nn.ReLU(),
        )
        # Freeze
        for param in self.features.parameters():
            param.requires_grad = False

    def forward(self, sr, hr):
        sr_features = self.features(sr)
        hr_features = self.features(hr)
        return nn.functional.mse_loss(sr_features, hr_features)


# ============================================================
# TRAINING DATASET
# ============================================================
class SatelliteSRDataset(Dataset):
    """Dataset for super-resolution training on satellite tiles."""

    def __init__(self, image_dir, scale_factor=SUPER_RES_SCALE,
                 tile_size=TILE_SIZE):
        self.image_dir = Path(image_dir)
        self.scale_factor = scale_factor
        self.tile_size = tile_size

        self.image_paths = sorted([
            p for p in self.image_dir.glob("*.png")
            if "night" not in p.name
        ])

    def __len__(self):
        return len(self.image_paths)

    def __getitem__(self, idx):
        # Load high-res image
        hr_img = cv2.imread(str(self.image_paths[idx]))
        hr_img = cv2.cvtColor(hr_img, cv2.COLOR_BGR2RGB)

        # Ensure correct size
        hr_img = cv2.resize(hr_img, (self.tile_size, self.tile_size))

        # Create low-res version
        lr_size = self.tile_size // self.scale_factor
        lr_img = cv2.resize(hr_img, (lr_size, lr_size),
                           interpolation=cv2.INTER_AREA)
        lr_img = cv2.GaussianBlur(lr_img, (3, 3), 0.5)

        # To tensor and normalize to [-1, 1]
        hr_tensor = torch.from_numpy(hr_img).permute(2, 0, 1).float() / 127.5 - 1
        lr_tensor = torch.from_numpy(lr_img).permute(2, 0, 1).float() / 127.5 - 1

        return lr_tensor, hr_tensor


# ============================================================
# SRGAN TRAINER
# ============================================================
class SRGANTrainer:
    """Training pipeline for SRGAN."""

    def __init__(self, device=None):
        self.device = device or torch.device(
            "cuda" if torch.cuda.is_available() else "cpu")

        self.generator = SRGenerator().to(self.device)
        self.discriminator = SRDiscriminator().to(self.device)
        self.perceptual_loss = PerceptualLoss().to(self.device)

        self.g_optimizer = optim.Adam(self.generator.parameters(),
                                      lr=1e-4, betas=(0.9, 0.999))
        self.d_optimizer = optim.Adam(self.discriminator.parameters(),
                                      lr=1e-4, betas=(0.9, 0.999))

        self.pixel_loss = nn.L1Loss()
        self.adversarial_loss = nn.BCELoss()

        self.training_history = {"g_loss": [], "d_loss": [], "psnr": []}

    def train(self, data_dir, epochs=20, batch_size=4):
        """Train the SRGAN model."""
        dataset = SatelliteSRDataset(data_dir)

        if len(dataset) == 0:
            print("⚠️ No training images found. Skipping SRGAN training.")
            return

        dataloader = DataLoader(dataset, batch_size=batch_size,
                               shuffle=True, num_workers=0)

        print(f"  Training SRGAN on {len(dataset)} images for {epochs} epochs")
        print(f"  Device: {self.device}")

        for epoch in range(epochs):
            g_losses, d_losses = [], []

            for lr_imgs, hr_imgs in dataloader:
                lr_imgs = lr_imgs.to(self.device)
                hr_imgs = hr_imgs.to(self.device)

                # === Train Discriminator ===
                self.d_optimizer.zero_grad()

                sr_imgs = self.generator(lr_imgs).detach()
                real_pred = self.discriminator(hr_imgs)
                fake_pred = self.discriminator(sr_imgs)

                real_labels = torch.ones_like(real_pred) * 0.9  # Label smoothing
                fake_labels = torch.zeros_like(fake_pred) + 0.1

                d_loss = (self.adversarial_loss(real_pred, real_labels) +
                         self.adversarial_loss(fake_pred, fake_labels)) / 2

                d_loss.backward()
                self.d_optimizer.step()

                # === Train Generator ===
                self.g_optimizer.zero_grad()

                sr_imgs = self.generator(lr_imgs)
                fake_pred = self.discriminator(sr_imgs)

                pixel_l = self.pixel_loss(sr_imgs, hr_imgs)
                percept_l = self.perceptual_loss(sr_imgs, hr_imgs)
                adv_l = self.adversarial_loss(fake_pred,
                                              torch.ones_like(fake_pred))

                g_loss = pixel_l * 1.0 + percept_l * 0.006 + adv_l * 0.001

                g_loss.backward()
                self.g_optimizer.step()

                g_losses.append(g_loss.item())
                d_losses.append(d_loss.item())

            avg_g = np.mean(g_losses)
            avg_d = np.mean(d_losses)
            self.training_history["g_loss"].append(avg_g)
            self.training_history["d_loss"].append(avg_d)

            if (epoch + 1) % 5 == 0 or epoch == 0:
                print(f"    Epoch [{epoch + 1}/{epochs}] "
                      f"G_Loss: {avg_g:.4f} | D_Loss: {avg_d:.4f}")

        # Save model
        self.save_model()
        print("  ✅ SRGAN training complete")

    def save_model(self):
        """Save generator weights."""
        path = MODELS_DIR / "srgan_generator.pth"
        torch.save(self.generator.state_dict(), path)
        print(f"  Model saved to {path}")

    def load_model(self):
        """Load generator weights."""
        path = MODELS_DIR / "srgan_generator.pth"
        if path.exists():
            self.generator.load_state_dict(
                torch.load(path, map_location=self.device, weights_only=True))
            self.generator.eval()
            return True
        return False

    def enhance(self, image):
        """Enhance a single image using the trained generator."""
        self.generator.eval()

        # Prepare input
        if image.shape[2] == 4:
            image = image[:, :, :3]

        img = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        img = torch.from_numpy(img).permute(2, 0, 1).float().unsqueeze(0) / 127.5 - 1
        img = img.to(self.device)

        with torch.no_grad():
            sr = self.generator(img)

        # Convert back
        sr = sr.squeeze(0).cpu().permute(1, 2, 0).numpy()
        sr = ((sr + 1) * 127.5).clip(0, 255).astype(np.uint8)
        sr = cv2.cvtColor(sr, cv2.COLOR_RGB2BGR)

        return sr


def train_srgan(data_dir):
    """Train SRGAN on synthetic data."""
    print("=" * 60)
    print("🔬 OVERWATCH — Super-Resolution GAN Training")
    print("=" * 60)

    trainer = SRGANTrainer()
    trainer.train(data_dir, epochs=15, batch_size=4)
    return trainer
