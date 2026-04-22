import React, { useState } from 'react';

export default function AssetManager({ onDeploy }) {
    const [assets, setAssets] = useState([
        { id: 'DRN-01', type: 'Recon Drone', status: 'Available', color: 'var(--cyan)' },
        { id: 'BR-04', type: 'Tactical Recon Team', status: 'Available', color: 'var(--green)' },
        { id: 'AV-09', type: 'High-Altitude UAV', status: 'In Mission', color: 'var(--text-dim)' },
        { id: 'QS-02', type: 'Quick-Strike Alpha', status: 'Available', color: 'var(--orange)' },
    ]);

    const handleDeploy = (id) => {
        setAssets(prev => prev.map(a => 
            a.id === id ? { ...a, status: 'Departing' } : a
        ));
        setTimeout(() => {
            setAssets(prev => prev.map(a => 
                a.id === id ? { ...a, status: 'En Route' } : a
            ));
        }, 2000);
    };

    return (
        <div className="area-card" style={{ background: 'var(--bg-tertiary)', border: '1px solid var(--border)', padding: '1rem' }}>
            <h4 style={{ fontFamily: 'var(--font-display)', fontSize: '0.8rem', letterSpacing: '2px', color: 'var(--text-primary)', marginBottom: '1.5rem' }}>AVAILABLE OPERATIONAL ASSETS</h4>
            
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
                {assets.map(asset => (
                    <div key={asset.id} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0.8rem', background: 'var(--bg-primary)', border: '1px solid var(--border)', borderRadius: '4px' }}>
                        <div>
                            <div style={{ fontSize: '0.75rem', fontWeight: 'bold', color: 'var(--text-primary)' }}>{asset.id} | {asset.type}</div>
                            <div style={{ fontSize: '0.65rem', color: asset.status === 'Available' ? asset.color : 'var(--orange)', fontFamily: 'var(--font-mono)' }}>STATUS: {asset.status.toUpperCase()}</div>
                        </div>
                        {asset.status === 'Available' && (
                            <button 
                                onClick={() => handleDeploy(asset.id)}
                                style={{
                                    padding: '0.4rem 0.8rem',
                                    background: 'transparent',
                                    border: `1px solid ${asset.color}`,
                                    color: asset.color,
                                    fontSize: '0.65rem',
                                    fontFamily: 'var(--font-mono)',
                                    cursor: 'pointer',
                                    borderRadius: '2px'
                                }}
                            >
                                DEPLOY
                            </button>
                        )}
                    </div>
                ))}
            </div>
        </div>
    );
}
