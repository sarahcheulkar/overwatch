import React from 'react';

export default function EnvironmentalMiniBoard({ metrics, criticality }) {
    if (!metrics) return (
        <div className="area-card" style={{ padding: '0.8rem', opacity: 0.5, textAlign: 'center' }}>
            <span style={{ fontSize: '0.6rem', fontFamily: 'var(--font-mono)' }}>WAITING FOR SENSOR DATA...</span>
        </div>
    );

    return (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
            {/* Criticality Gauge */}
            <div className="area-card" style={{ padding: '0.8rem', background: 'var(--bg-primary)' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.3rem' }}>
                    <span style={{ fontSize: '0.6rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>CRITICALITY</span>
                    <span style={{ fontSize: '0.6rem', color: criticality > 60 ? 'var(--red)' : 'var(--orange)', fontWeight: 'bold' }}>{criticality.toFixed(1)}%</span>
                </div>
                <div style={{ height: '4px', background: 'var(--bg-tertiary)', borderRadius: '2px', overflow: 'hidden' }}>
                    <div style={{ width: `${criticality}%`, height: '100%', background: criticality > 60 ? 'var(--red)' : 'var(--orange)' }} />
                </div>
            </div>

            {/* Metrics Grid */}
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem' }}>
                <div className="area-card" style={{ padding: '0.5rem' }}>
                    <div style={{ fontSize: '0.5rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>VEGETATION</div>
                    <div style={{ fontSize: '0.8rem', color: 'var(--green)', fontWeight: 'bold' }}>{metrics.vegetation_index.toFixed(0)}%</div>
                </div>
                <div className="area-card" style={{ padding: '0.5rem' }}>
                    <div style={{ fontSize: '0.5rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>URBAN DENSITY</div>
                    <div style={{ fontSize: '0.8rem', color: 'var(--orange)', fontWeight: 'bold' }}>{metrics.urban_density.toFixed(0)}%</div>
                </div>
            </div>

            <div className="area-card" style={{ padding: '0.5rem', borderLeft: '3px solid var(--cyan)' }}>
                <div style={{ fontSize: '0.5rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>HYDROLOGICAL PROXY</div>
                <div style={{ fontSize: '0.8rem', color: 'var(--cyan)', fontWeight: 'bold' }}>{metrics.water_proxy.toFixed(0)}%</div>
            </div>
        </div>
    );
}
