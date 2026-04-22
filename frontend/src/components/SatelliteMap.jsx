import React, { useState, useEffect } from 'react';

export default function SatelliteMap({ selectedRegion }) {
    const [satellitePos, setSatellitePos] = useState({ x: 10, y: 30 });
    const [nextPass, setNextPass] = useState(142); // seconds

    // Animate satellite across a fixed orbital path
    useEffect(() => {
        const interval = setInterval(() => {
            setSatellitePos(prev => ({
                x: (prev.x + 0.2) % 100,
                y: 30 + Math.sin(prev.x / 10) * 20
            }));
            setNextPass(prev => prev > 0 ? prev - 1 : 5800);
        }, 100);
        return () => clearInterval(interval);
    }, []);

    const formatTime = (seconds) => {
        const m = Math.floor(seconds / 60);
        const s = seconds % 60;
        return `${m}:${s.toString().padStart(2, '0')}`;
    };

    const getRegionCoordinates = (regionName) => {
        if (!regionName) return { cx: 50, cy: 30 };
        let hash = 0;
        for (let i = 0; i < regionName.length; i++) {
            hash = regionName.charCodeAt(i) + ((hash << 5) - hash);
        }
        const cx = 20 + (Math.abs(hash) % 50);
        const cy = 15 + (Math.abs(hash >> 8) % 30);
        return { cx, cy };
    };

    const targetLoc = getRegionCoordinates(selectedRegion);

    return (
        <div className="area-card" style={{ background: 'var(--bg-tertiary)', border: '1px solid var(--border)', padding: '0', overflow: 'hidden', height: '100%', position: 'relative' }}>
            <div style={{ padding: '0.8rem', borderBottom: '1px solid var(--border)', display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: 'var(--bg-primary)' }}>
                <span style={{ fontFamily: 'var(--font-display)', fontSize: '0.7rem', color: 'var(--cyan)', letterSpacing: '2px' }}>THEATER ORBITAL TRACKING</span>
                <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.7rem' }}>UPLINK: ACTIVE</span>
            </div>

            <div style={{ height: '200px', width: '100%', position: 'relative', background: '#070a0f' }}>
                <svg width="100%" height="100%" viewBox="0 0 100 60" style={{ opacity: 0.3 }}>
                    <path d="M10,20 Q30,10 50,30 T90,20" stroke="var(--cyan-glow)" fill="none" strokeWidth="0.5" strokeDasharray="2,2" />
                    <path d="M5,15 Q15,5 25,20 T40,15 T50,30 Q40,40 20,45 Z" fill="var(--text-dim)" />
                    <path d="M60,10 Q80,5 95,20 T80,40 T60,25 Z" fill="var(--text-dim)" />
                </svg>

                <svg width="100%" height="100%" viewBox="0 0 100 60" style={{ position: 'absolute', top: 0, left: 0 }}>
                    <path 
                        d="M0,30 Q25,10 50,30 T100,30" 
                        stroke="rgba(0, 229, 255, 0.1)" 
                        fill="none" 
                        strokeWidth="0.5" 
                    />
                    
                    <g transform={`translate(${satellitePos.x}, ${satellitePos.y})`}>
                        <circle r="1" fill="var(--cyan)" />
                        <circle r="4" fill="none" stroke="var(--cyan-glow)" strokeWidth="0.5">
                            <animate attributeName="r" values="3;6;3" dur="2s" repeatCount="indefinite" />
                        </circle>
                        <text y="-3" fontSize="2" fill="var(--cyan)" textAnchor="middle" fontFamily="var(--font-mono)">OW-1</text>
                    </g>

                    {/* Target Locator dynamically placed based on selectedRegion string */}
                    <path d={`M${targetLoc.cx - 2},${targetLoc.cy - 2} L${targetLoc.cx + 2},${targetLoc.cy + 2} M${targetLoc.cx - 2},${targetLoc.cy + 2} L${targetLoc.cx + 2},${targetLoc.cy - 2}`} stroke="var(--red)" strokeWidth="0.5" />
                    <circle cx={targetLoc.cx} cy={targetLoc.cy} r="2" fill="none" stroke="var(--red-glow)" strokeWidth="0.2" />
                </svg>
            </div>

            <div style={{ padding: '1rem', borderTop: '1px solid var(--border)', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
                <div>
                    <div style={{ fontSize: '0.6rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>NEXT ACQUISITION</div>
                    <div style={{ fontSize: '1.2rem', color: 'var(--cyan)', fontWeight: 'bold', fontFamily: 'var(--font-mono)' }}>{formatTime(nextPass)}</div>
                </div>
                <div>
                    <div style={{ fontSize: '0.6rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>SATELLITE STATUS</div>
                    <div style={{ fontSize: '0.8rem', color: 'var(--green)', fontWeight: 'bold' }}>NOMINAL</div>
                </div>
            </div>
        </div>
    );
}
