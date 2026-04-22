import os
from pathlib import Path

# Mapping region indices to geographical themes
REGION_MAP = {
    "R0": "Urban Analysis Sector Alpha",
    "R1": "Urban Analysis Sector Beta",
    "R2": "Forest Surveillance Zone 1",
    "R3": "Forest Surveillance Zone 2",
    "R4": "Rural Outpost Region A",
    "R5": "Rural Outpost Region B",
    "R6": "Coastal Border Sector North",
    "R7": "Coastal Border Sector South"
}

def get_available_samples():
    """Fallback logic for existing components, returns real_samples"""
    data_dir = Path(__file__).parent.parent / "data" / "real_samples"
    samples = []
    if data_dir.exists():
        for file in os.listdir(data_dir):
            if file.endswith(".jpg"):
                samples.append(file)
    return samples

def get_sample_path(filename):
    return Path(__file__).parent.parent / "data" / "real_samples" / filename


def get_temporal_sequences():
    """Group temporal sequences into a structured format by region and timestamp."""
    data_dir = Path(__file__).parent.parent / "data" / "temporal_sequences"
    
    # Structure: { "RegionName": { "T0": ["t0.png", "t1.png"...], "T1": ... } }
    regions = {}
    
    if not data_dir.exists():
        return regions
        
    for filename in sorted(os.listdir(data_dir)):
        if filename.startswith("seq_") and filename.endswith(".png"):
            # e.g., seq_R0_T0_t0.png
            parts = filename.split('_')
            r_idx = parts[1]  # "R0"
            t_pass = parts[2] # "T0"
            
            region_name = REGION_MAP.get(r_idx, f"Unknown Sector {r_idx}")
            
            if region_name not in regions:
                regions[region_name] = {}
                
            if t_pass not in regions[region_name]:
                regions[region_name][t_pass] = []
                
            regions[region_name][t_pass].append(filename)
            
    return regions

def get_temporal_path(filename):
    return Path(__file__).parent.parent / "data" / "temporal_sequences" / filename
