import React from 'react';

export default function ThematicAnalysisPage({ activeView, lastScanResult, selectedRegion }) {
    if (!lastScanResult) {
        return (
            <div className="area-card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem', minHeight: '60vh' }}>
                <div style={{ fontSize: '0.8rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>TARGET: {selectedRegion?.toUpperCase()}</div>
                <div style={{ display: 'flex', flex: 1, justifyContent: 'center', alignItems: 'center', color: 'var(--orange)' }}>
                   NO DATA CAPTURED. RETURN TO TACTICAL ACQUISITION AND INITIATE AI SCAN.
                </div>
             </div>
        );
    }

    const { environmental_assessment, vegetation_img_b64, water_img_b64, night_img_b64, criticality_score } = lastScanResult;

    let title, imageB64, color, primaryMetricTitle, primaryMetricValue, paragraph;

    // Build the dynamic paragraph combining specific analysis + combined analysis.
    const combinedP = `Overall Operational Criticality remains at ${criticality_score.toFixed(1)}%, heavily influenced by the dominant ${environmental_assessment.lead_environment.toLowerCase()} environment mapping.`;

    if (activeView === 'vegetation') {
        title = "VEGETATION (NDVI) INTELLIGENCE";
        imageB64 = vegetation_img_b64;
        color = "var(--green)";
        primaryMetricTitle = "NDVI INDEX DENSITY";
        primaryMetricValue = `${environmental_assessment.vegetation_index.toFixed(1)}%`;
        paragraph = `This NDVI (Normalized Difference Vegetation Index) spectral proxy distinctly isolates the foliar density across ${selectedRegion}. The bright green contrast algorithm correlates with a ${primaryMetricValue} vegetation density, suggesting ${environmental_assessment.vegetation_index > 40 ? 'dense biological obstruction masking target surface movement.' : 'sparse agricultural spread or deforested terrain, ensuring high surface visibility.'} Urban footprint tracking currently intercepts at ${environmental_assessment.urban_density.toFixed(1)}%, corroborating this spectral output. ${combinedP}`;
    } else if (activeView === 'water') {
        title = "HYDROLOGICAL (THERMAL AQUA) INTELLIGENCE";
        imageB64 = water_img_b64;
        color = "#3b82f6"; // blue
        primaryMetricTitle = "AQUA THERMAL PROXY";
        primaryMetricValue = `${environmental_assessment.water_temperature.toFixed(1)}°C`;
        paragraph = `By isolating the blue channels and simulating a thermal threshold mapping, this proxy highlights standing water bodies and high thermal variance zones. The surface water temperature is projected at ${primaryMetricValue}. Combined with a hydrological mass proxy index of ${environmental_assessment.water_proxy.toFixed(1)}%, the AI classifies this area's aquatic risk as ${environmental_assessment.water_proxy > 20 ? 'HIGH - significant aquatic structures detected.' : 'LOW - arid or sealed surfaces.'} ${combinedP}`;
    } else {
        // night
        title = "NIGHT-VISION (LUX INVERSION) INTELLIGENCE";
        imageB64 = night_img_b64;
        color = "var(--orange)";
        primaryMetricTitle = "AMBIENT LUX INTENSITY";
        primaryMetricValue = `${environmental_assessment.lux_intensity.toFixed(0)} lx`;
        paragraph = `This inverted activity matrix simulates non-visible lux radiation to clearly surface extreme hot-spots and artificial lighting. Currently observing an ambient intensity of ${primaryMetricValue} during ${environmental_assessment.time_of_day} operations. Combined analysis matrix cross-references the ${environmental_assessment.urban_density.toFixed(1)}% urban sprawl; high intensity clustered points likely represent industrialized operational outposts rather than civilian noise. ${combinedP}`;
    }

    return (
        <div className="area-card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem', minHeight: '60vh' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px solid var(--border)', paddingBottom: '0.5rem' }}>
                <div style={{ fontSize: '0.8rem', color: color, fontFamily: 'var(--font-mono)' }}>TARGET: {selectedRegion?.toUpperCase()}</div>
                <div style={{ fontSize: '0.8rem', color: 'var(--text-primary)', fontFamily: 'var(--font-display)', letterSpacing: '1px' }}>{title}</div>
            </div>
            
            <div style={{ display: 'flex', gap: '2rem', marginTop: '1rem' }}>
                {/* Image Map */}
                <div style={{ flex: 2, background: '#000', padding: '1rem', border: `1px solid ${color}`, borderRadius: '4px', position: 'relative' }}>
                    <div style={{ position: 'absolute', top: '10px', left: '10px', fontSize: '0.6rem', color, fontFamily: 'var(--font-mono)' }}>LIVE FEED UPLINK</div>
                    <img 
                        src={`data:image/jpeg;base64,${imageB64}`} 
                        style={{ width: '100%', objectFit: 'contain' }} 
                        alt={title} 
                    />
                </div>
                
                {/* Analytical Context */}
                <div style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: '1.5rem', background: 'var(--bg-tertiary)', padding: '1.5rem', borderRadius: '4px', border: '1px solid var(--border)' }}>
                    <div>
                        <div style={{ fontSize: '0.65rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)', marginBottom: '0.2rem' }}>{primaryMetricTitle}</div>
                        <div style={{ fontSize: '1.8rem', color: color, fontWeight: 'bold' }}>{primaryMetricValue}</div>
                    </div>

                    <div>
                        <div style={{ fontSize: '0.65rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)', marginBottom: '0.5rem' }}>ALGORITHMIC SYNTHESIS</div>
                        <p style={{ color: 'var(--text-primary)', fontSize: '0.85rem', lineHeight: '1.6', margin: 0 }}>
                            {paragraph}
                        </p>
                    </div>

                    <div style={{ marginTop: 'auto', background: 'var(--bg-primary)', padding: '1rem', borderLeft: `3px solid ${color}`, fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
                        <strong>TACTICAL HEURISTIC:</strong> Analysis combined and matched with Base Structural intelligence. Overall operational constraints dictate standard engagement protocols.
                    </div>
                </div>
            </div>
        </div>
    );
}
