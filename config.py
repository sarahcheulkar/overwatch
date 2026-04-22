"""
OVERWATCH — Autonomous Satellite Imagery Intelligence System
Central Configuration & Constants
"""

import os
from pathlib import Path

# ============================================================
# PROJECT PATHS
# ============================================================
PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data"
SYNTHETIC_TILES_DIR = DATA_DIR / "synthetic_tiles"
TEMPORAL_SEQUENCES_DIR = DATA_DIR / "temporal_sequences"
LABELS_DIR = DATA_DIR / "labels"
KNOWLEDGE_BASE_DIR = DATA_DIR / "knowledge_base"
MODELS_DIR = PROJECT_ROOT / "models"
REPORTS_DIR = PROJECT_ROOT / "reports"

# Ensure directories exist
for d in [SYNTHETIC_TILES_DIR, TEMPORAL_SEQUENCES_DIR, LABELS_DIR,
          KNOWLEDGE_BASE_DIR, MODELS_DIR, REPORTS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ============================================================
# IMAGE CONFIGURATION
# ============================================================
TILE_SIZE = 256                    # Standard tile size for processing
IMAGE_CHANNELS = 3                 # RGB channels
SPECTRAL_BANDS = 6                 # Simulated: R, G, B, NIR, SWIR1, SWIR2
SUPER_RES_SCALE = 4                # Super-resolution upscale factor
MAX_IMAGE_SIZE = 1024              # Maximum image dimension

# ============================================================
# SYNTHETIC DATA GENERATION
# ============================================================
NUM_REGIONS = 8                    # Number of geographic regions to simulate
TILES_PER_REGION = 12              # Tiles per region
TEMPORAL_STEPS = 6                 # Time steps per temporal sequence
NUM_OBJECT_CLASSES = 12            # Detection classes
CHANGE_PROBABILITY = 0.4           # Probability of change between timesteps
ANOMALY_INJECTION_RATE = 0.15      # Rate of anomaly injection in synthetic data

# Region types for generation
REGION_TYPES = [
    "urban_dense", "urban_sparse", "suburban", "industrial",
    "agricultural", "forest", "coastal", "arid_desert",
    "military_zone", "port_area", "mountain", "wetland"
]

# ============================================================
# OBJECT DETECTION (YOLOv8)
# ============================================================
DETECTION_CLASSES = {
    0: "car", 1: "truck", 2: "aircraft", 3: "ship",
    4: "residential_building", 5: "commercial_building",
    6: "industrial_facility", 7: "road_segment",
    8: "bridge", 9: "power_plant", 10: "port_crane",
    11: "military_installation"
}

DETECTION_COLORS = {
    "car": "#00FF88", "truck": "#00CC66", "aircraft": "#FF4444",
    "ship": "#4488FF", "residential_building": "#FFAA00",
    "commercial_building": "#FF8800", "industrial_facility": "#FF00FF",
    "road_segment": "#888888", "bridge": "#AAAAAA",
    "power_plant": "#FFFF00", "port_crane": "#00FFFF",
    "military_installation": "#FF0000"
}

DETECTION_CONFIDENCE_THRESHOLD = 0.45
NMS_IOU_THRESHOLD = 0.5

# ============================================================
# CHANGE DETECTION
# ============================================================
CHANGE_CATEGORIES = {
    0: "no_change",
    1: "deforestation",
    2: "urban_expansion",
    3: "water_change",
    4: "industrial_development",
    5: "fire_burn_scar",
    6: "military_activity",
    7: "agricultural_change"
}

CHANGE_COLORS = {
    "no_change": "#333333",
    "deforestation": "#FF4444",
    "urban_expansion": "#FFAA00",
    "water_change": "#4488FF",
    "industrial_development": "#FF00FF",
    "fire_burn_scar": "#FF6600",
    "military_activity": "#FF0000",
    "agricultural_change": "#88CC00"
}

CHANGE_THRESHOLD = 0.35

# ============================================================
# ANOMALY DETECTION
# ============================================================
ANOMALY_TYPES = [
    "spatial_anomaly",      # Unusual structures/objects
    "temporal_anomaly",     # Sudden unexpected changes
    "spectral_anomaly",     # Abnormal spectral signatures
    "behavioral_anomaly",   # Unusual activity patterns
    "thermal_anomaly",      # Unexpected heat sources
    "construction_anomaly"  # Unauthorized construction
]

VAE_LATENT_DIM = 128
VAE_RECONSTRUCTION_THRESHOLD = 0.7
ISOLATION_FOREST_CONTAMINATION = 0.1
ENSEMBLE_ANOMALY_THRESHOLD = 0.6

# ============================================================
# ENVIRONMENTAL MONITORING
# ============================================================
NDVI_HEALTHY_RANGE = (0.3, 0.8)
NDVI_STRESS_THRESHOLD = 0.2
NDWI_WATER_THRESHOLD = 0.3
FIRE_TEMPERATURE_THRESHOLD = 0.8
DEFORESTATION_RATE_ALERT = 0.05      # 5% loss triggers alert

# ============================================================
# INFRASTRUCTURE ASSESSMENT
# ============================================================
INFRASTRUCTURE_TYPES = [
    "road", "bridge", "building", "power_grid",
    "port", "airport", "dam", "railway"
]

CONDITION_LEVELS = {
    0: ("Critical", "#FF0000"),
    1: ("Poor", "#FF6600"),
    2: ("Fair", "#FFAA00"),
    3: ("Good", "#88CC00"),
    4: ("Excellent", "#00FF88")
}

# ============================================================
# NIGHT-TIME ANALYSIS
# ============================================================
LIGHT_INTENSITY_BINS = 10
ECONOMIC_ACTIVITY_CORRELATION = 0.85
POPULATION_DENSITY_FACTOR = 1200
BLACKOUT_THRESHOLD = 0.15
CURFEW_DETECTION_HOURS = (22, 5)     # 10 PM to 5 AM

# ============================================================
# KNOWLEDGE GRAPH
# ============================================================
ENTITY_TYPES = [
    "building", "vehicle", "infrastructure", "natural_feature",
    "zone", "event", "facility", "vessel", "aircraft_obj"
]

RELATION_TYPES = [
    "near", "part_of", "changed_to", "appeared_at",
    "disappeared_at", "connected_to", "threatens",
    "supports", "monitors", "supplies"
]

GRAPH_MAX_NODES = 5000
GRAPH_MAX_EDGES = 15000

# ============================================================
# PREDICTIVE ENGINE
# ============================================================
FORECAST_HORIZON_DAYS = 90
RISK_SCORE_WEIGHTS = {
    "environmental": 0.2,
    "security": 0.3,
    "infrastructure": 0.2,
    "activity": 0.15,
    "anomaly": 0.15
}

# ============================================================
# INTEL AGENTS
# ============================================================
AGENT_NAMES = [
    "Image Analyst",
    "Geospatial Analyst",
    "Environmental Analyst",
    "Pattern Analyst",
    "Threat Assessor",
    "Strategic Briefer"
]

CLASSIFICATION_LEVELS = ["UNCLASSIFIED", "CONFIDENTIAL", "SECRET", "TOP SECRET"]
DEFAULT_CLASSIFICATION = "CONFIDENTIAL"

# ============================================================
# ALERT SYSTEM
# ============================================================
ALERT_SEVERITIES = {
    "CRITICAL": {"color": "#FF0000", "icon": "🔴", "priority": 4},
    "HIGH": {"color": "#FF6600", "icon": "🟠", "priority": 3},
    "MEDIUM": {"color": "#FFAA00", "icon": "🟡", "priority": 2},
    "LOW": {"color": "#00CC66", "icon": "🟢", "priority": 1}
}

MAX_ALERTS = 500
ALERT_RETENTION_HOURS = 72

# ============================================================
# UI CONFIGURATION
# ============================================================
APP_TITLE = "🛰️ OVERWATCH"
APP_SUBTITLE = "Autonomous Satellite Imagery Intelligence System"
APP_VERSION = "2.0.0"

THEME_COLORS = {
    "bg_primary": "#0a0e17",
    "bg_secondary": "#111827",
    "bg_card": "#1a1f2e",
    "bg_card_hover": "#252b3d",
    "accent_blue": "#3b82f6",
    "accent_cyan": "#06b6d4",
    "accent_amber": "#f59e0b",
    "accent_red": "#ef4444",
    "accent_green": "#10b981",
    "accent_purple": "#8b5cf6",
    "text_primary": "#f1f5f9",
    "text_secondary": "#94a3b8",
    "text_muted": "#64748b",
    "border": "#1e293b",
    "glow_blue": "rgba(59, 130, 246, 0.3)",
    "glow_cyan": "rgba(6, 182, 212, 0.3)",
    "glow_amber": "rgba(245, 158, 11, 0.3)",
    "gradient_1": "linear-gradient(135deg, #3b82f6, #06b6d4)",
    "gradient_2": "linear-gradient(135deg, #8b5cf6, #ec4899)",
    "gradient_3": "linear-gradient(135deg, #f59e0b, #ef4444)",
    "glass": "rgba(17, 24, 39, 0.7)"
}

# Map Configuration
MAP_CENTER = [28.6139, 77.2090]     # Default: New Delhi
MAP_ZOOM = 5
MAP_STYLE = "cartodbdark_matter"

# Refresh interval (seconds)
AUTO_REFRESH_INTERVAL = 30
