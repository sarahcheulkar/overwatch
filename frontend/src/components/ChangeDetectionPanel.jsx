import React, { useState, useEffect } from 'react';
import IntelligenceReport from './IntelligenceReport';
import VoiceEngine from '../services/VoiceEngine';
import { generatePDFReport } from '../services/ReportGenerator';

export default function ChangeDetectionPanel({ selectedRegion, regionData, setEscalationLog, weatherMode, sensorMode, onResult }) {
    const [pass1, setPass1] = useState('');
    const [pass2, setPass2] = useState('');
    const [isAnalyzing, setIsAnalyzing] = useState(false);
    const [result, setResult] = useState(null);
    const [isEscalated, setIsEscalated] = useState(false);
    const [error, setError] = useState(null);

    // Auto-select passes when regionData changes
    useEffect(() => {
        if (regionData && Object.keys(regionData).length >= 2) {
            const keys = Object.keys(regionData).sort();
            setPass1(regionData[keys[0]][0]);
            setPass2(regionData[keys[keys.length - 1]][0]);
            setResult(null);
            setIsEscalated(false);
        }
    }, [regionData]);

    const handleDetect = async () => {
        if (!pass1 || !pass2) return;
        setIsAnalyzing(true);
        setError(null);
        setResult(null);
        setIsEscalated(false);

        try {
            const response = await fetch('http://127.0.0.1:5001/api/detect_change', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ image1: pass1, image2: pass2 })
            });

            const data = await response.json();
            if (!response.ok || data.error) {
                throw new Error(data.error || "Change Detection Failed");
            }

            // Adjust confidence and criticality based on weather
            let weatherPenalty = 1.0;
            if (weatherMode === 'rain') weatherPenalty = 0.85;
            if (weatherMode === 'sand') weatherPenalty = 0.7;

            const adjustedDetections = (data.detections || []).map(d => ({
                ...d,
                confidence: d.confidence * weatherPenalty
            }));

            const adjustedResult = { 
                ...data, 
                detections: adjustedDetections,
                criticality_score: data.criticality_score * weatherPenalty 
            };
            setResult(adjustedResult);
            if (onResult) onResult(adjustedResult);

            VoiceEngine.announceDetection(adjustedResult.anomalies_count, selectedRegion);

        } catch (err) {
            setError(err.message);
        } finally {
            setIsAnalyzing(false);
        }
    };

    const handleEscalate = () => {
        if (!result) return;
        
        const newEscalation = {
            id: `ESC-${Date.now()}`,
            title: `VERIFIED THREAT: ${selectedRegion.toUpperCase()}`,
            escalatedBy: "Commander Primary-Zero",
            escalatedAt: new Date().toISOString(),
            areaName: selectedRegion,
            status: 'pending',
            outcome: `AI detected ${result.anomalies_count} anomalies. Criticality: ${result.criticality_score}%. Environment: ${weatherMode.toUpperCase()}. Reported to Military Command for intervention.`,
            meta: {
                detections: result.detections,
                annotated_image_b64: result.annotated_image_b64,
                images: [pass1, pass2],
                criticality_score: result.criticality_score,
                environmental_assessment: result.environmental_assessment,
                anomalies_count: result.anomalies_count
            }
        };

        setEscalationLog(prev => [newEscalation, ...prev]);
        setIsEscalated(true);
    };

    const handleAbort = () => {
        setResult(null);
        setIsEscalated(false);
    };

    const handleDownloadReport = () => {
        if (!result) return;
        generatePDFReport(result, selectedRegion);
    };

    if (!regionData || Object.keys(regionData).length < 2) {
        return (
            <div style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-dim)' }}>
                Insufficient temporal data for this sector. Select another region.
            </div>
        );
    }

    const allFiles = [];
    Object.keys(regionData).forEach(t => {
        regionData[t].forEach(f => allFiles.push(f));
    });

    return (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
            <div className="area-card" style={{ display: 'flex', gap: '2rem', alignItems: 'flex-end', background: 'var(--bg-tertiary)' }}>
                <div style={{ flex: 1 }}>
                    <label style={{ fontSize: '0.65rem', color: 'var(--text-secondary)', fontFamily: 'var(--font-mono)' }}>REFERENCE T0 (BASE)</label>
                    <select 
                        className="login-input"
                        style={{ margin: '0.5rem 0 0 0', padding: '0.5rem' }}
                        value={pass1} 
                        onChange={e => setPass1(e.target.value)}
                    >
                        {allFiles.map(f => <option key={f} value={f}>{f}</option>)}
                    </select>
                </div>
                
                <div style={{ color: 'var(--cyan)', fontSize: '1.5rem', paddingBottom: '5px' }}>⟶</div>
                
                <div style={{ flex: 1 }}>
                    <label style={{ fontSize: '0.65rem', color: 'var(--text-secondary)', fontFamily: 'var(--font-mono)' }}>CURRENT T1 (ANALYSIS)</label>
                    <select 
                        className="login-input"
                        style={{ margin: '0.5rem 0 0 0', padding: '0.5rem' }}
                        value={pass2} 
                        onChange={e => setPass2(e.target.value)}
                    >
                        {allFiles.map(f => <option key={f} value={f}>{f}</option>)}
                    </select>
                </div>

                <button 
                    onClick={handleDetect} 
                    disabled={isAnalyzing}
                    className="btn-confirm-escalate"
                    style={{
                        padding: '0.8rem 2rem',
                        background: 'var(--cyan-dim)',
                        border: '1px solid var(--cyan)',
                        color: 'var(--cyan)',
                        width: 'auto'
                    }}
                >
                    {isAnalyzing ? 'UPLINKING...' : 'INITIATE AI SCAN'}
                </button>
            </div>

            {error && (
                <div style={{ padding: '1rem', background: 'var(--red-dim)', color: 'var(--red)', border: '1px solid var(--red)', borderRadius: '4px', fontFamily: 'var(--font-mono)', fontSize: '0.8rem' }}>
                    ⚠ ERROR: {error}
                </div>
            )}

            {result && (
                <div style={{ display: 'grid', gridTemplateColumns: 'minmax(0, 2fr) minmax(0, 1fr)', gap: '1.5rem' }}>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
                        {/* Environmental Metrics Bar: Granular Photo Classes */}
                        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1rem' }}>
                            {/* Card 1: Lead Environment */}
                            <div className="area-card" style={{ padding: '0.8rem', borderTop: '2px solid var(--cyan)' }}>
                                <div style={{ fontSize: '0.55rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>CLASS: DOMINANT ENV</div>
                                <div style={{ fontSize: '0.7rem', color: 'var(--cyan)', fontWeight: 'bold', marginTop: '0.3rem' }}>{result.environmental_assessment.lead_environment}</div>
                            </div>
                            
                            {/* Card 2: Time of Day */}
                            <div className="area-card" style={{ padding: '0.8rem', borderTop: '2px solid var(--orange)', position: 'relative', overflow: 'hidden' }}>
                                <div style={{ fontSize: '0.55rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>CLASS: TEMPORAL LUX</div>
                                <div style={{ fontSize: '0.7rem', color: 'var(--orange)', fontWeight: 'bold', marginTop: '0.3rem' }}>
                                    {result.environmental_assessment.time_of_day} ({result.environmental_assessment.lux_intensity.toFixed(0)} lx)
                                </div>
                                <div style={{ position: 'absolute', right: '-10px', bottom: '-10px', fontSize: '3rem', opacity: 0.1 }}>
                                    {result.environmental_assessment.time_of_day === 'DAYTIME' ? '☀️' : '🌙'}
                                </div>
                            </div>

                            {/* Card 3: Water Temp */}
                            <div className="area-card" style={{ padding: '0.8rem', borderTop: '2px solid #3b82f6', position: 'relative', overflow: 'hidden' }}>
                                <div style={{ fontSize: '0.55rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>CLASS: THERMAL AQUA</div>
                                <div style={{ fontSize: '1rem', color: '#3b82f6', fontWeight: 'bold', marginTop: '0.3rem' }}>
                                    {result.environmental_assessment.water_temperature.toFixed(1)}°C
                                </div>
                                <div style={{ position: 'absolute', right: '5px', bottom: '-5px', fontSize: '1.5rem', opacity: 0.2 }}>🌊</div>
                            </div>

                            {/* Additional Raw Metrics */}
                            <div className="area-card" style={{ padding: '0.6rem' }}>
                                <div style={{ fontSize: '0.5rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>VEGETATION (NDVI)</div>
                                <div style={{ fontSize: '1rem', color: 'var(--green)', fontWeight: 'bold' }}>{result.environmental_assessment.vegetation_index.toFixed(1)}%</div>
                            </div>
                            <div className="area-card" style={{ padding: '0.6rem' }}>
                                <div style={{ fontSize: '0.5rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>URBAN DENSITY</div>
                                <div style={{ fontSize: '1rem', color: 'var(--orange)', fontWeight: 'bold' }}>{result.environmental_assessment.urban_density.toFixed(1)}%</div>
                            </div>
                            <div className="area-card" style={{ padding: '0.6rem' }}>
                                <div style={{ fontSize: '0.5rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>HYDRO PROXY</div>
                                <div style={{ fontSize: '1rem', color: 'var(--cyan)', fontWeight: 'bold' }}>{result.environmental_assessment.water_proxy.toFixed(1)}%</div>
                            </div>
                        </div>

                        <div className="area-card" style={{ padding: '0', overflow: 'hidden', display: 'flex', flexDirection: 'column' }}>
                            <div style={{ padding: '0.8rem', borderBottom: '1px solid var(--border)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                <span style={{ color: 'var(--orange)', fontFamily: 'var(--font-mono)', fontSize: '0.75rem' }}>AI DETECTION OVERLAY | SENSOR: {sensorMode.toUpperCase()}</span>
                                <div style={{ display: 'flex', gap: '1rem' }}>
                                    <button onClick={handleDownloadReport} style={{ background: 'transparent', border: '1px solid var(--cyan)', color: 'var(--cyan)', fontSize: '0.65rem', padding: '0.2rem 0.5rem', cursor: 'pointer', borderRadius: '2px' }}>
                                        📥 DOWNLOAD PDF REPORT
                                    </button>
                                </div>
                            </div>
                            <div className="monitor-image-container" style={{ background: '#000', minHeight: '300px', display: 'flex', justifyContent: 'center', alignItems: 'center', padding: '1rem', flex: 1, position: 'relative' }}>
                                <img 
                                    src={`data:image/jpeg;base64,${result.annotated_image_b64}`} 
                                    alt="Change Detection" 
                                    style={{ maxWidth: '100%', border: '1px solid var(--border)' }}
                                />
                                <div className={`weather-overlay active weather-${weatherMode}`} />
                            </div>

                            <div style={{ padding: '1rem', borderTop: '1px solid var(--border)', background: 'var(--bg-primary)' }}>
                                <IntelligenceReport detections={result.detections} />
                            </div>
                        </div>
                    </div>

                    <div className="area-card" style={{ background: 'var(--bg-tertiary)', display: 'flex', flexDirection: 'column' }}>
                        <h4 style={{ fontFamily: 'var(--font-display)', letterSpacing: '1px', marginBottom: '1.5rem', color: 'var(--text-primary)', fontSize: '0.8rem' }}>MISSION ASSESSMENT</h4>
                        
                        {/* Criticality Meter */}
                        <div style={{ marginBottom: '2rem', padding: '1.5rem', background: 'var(--bg-primary)', border: '1px solid var(--border)', borderRadius: '4px' }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                                <span style={{ fontSize: '0.65rem', fontFamily: 'var(--font-mono)', color: 'var(--text-dim)' }}>CRITICALITY RATING</span>
                                <span style={{ fontSize: '0.8rem', color: result.criticality_score > 60 ? 'var(--red)' : 'var(--orange)', fontWeight: 'bold' }}>{result.criticality_score.toFixed(1)}%</span>
                            </div>
                            <div style={{ height: '8px', background: 'var(--bg-tertiary)', borderRadius: '4px', overflow: 'hidden' }}>
                                <div style={{ 
                                    width: `${result.criticality_score}%`, 
                                    height: '100%', 
                                    background: result.criticality_score > 60 ? 'linear-gradient(90deg, #f87171, #ef4444)' : 'linear-gradient(90deg, #fb923c, #f97316)',
                                    boxShadow: '0 0 10px rgba(0,0,0,0.5)'
                                }} />
                            </div>
                        </div>

                        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '1.5rem', paddingBottom: '1.5rem', borderBottom: '1px solid var(--border)' }}>
                            <div style={{ width: '12px', height: '12px', borderRadius: '50%', background: result.anomalies_count > 0 ? 'var(--red)' : 'var(--green)', boxShadow: result.anomalies_count > 0 ? '0 0 10px var(--red)' : 'none' }} />
                            <div>
                                <div style={{ fontSize: '0.65rem', fontFamily: 'var(--font-mono)', color: 'var(--text-secondary)' }}>SCAN RESULT</div>
                                <div style={{ color: result.anomalies_count > 0 ? 'var(--red)' : 'var(--green)', fontWeight: 'bold', fontSize: '1.1rem' }}>
                                    {result.anomalies_count > 0 ? 'THREAT DETECTED' : 'CLEAR'}
                                </div>
                            </div>
                        </div>

                        <div className="detection-list" style={{ flex: 1, overflowY: 'auto', marginBottom: '1.5rem' }}>
                            {result.detections.map((det, idx) => (
                                <div key={idx} style={{ padding: '0.6rem', marginBottom: '0.5rem', background: 'var(--bg-primary)', border: '1px solid var(--border)', borderLeft: '3px solid var(--red)' }}>
                                    <div style={{ fontSize: '0.7rem', color: 'var(--text-primary)', fontWeight: 'bold', textTransform: 'uppercase' }}>{det.label}</div>
                                    <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '0.2rem' }}>
                                        <span style={{ fontSize: '0.6rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>CONF: {(det.confidence * 100).toFixed(1)}%</span>
                                        <span style={{ fontSize: '0.6rem', color: 'var(--orange)', fontFamily: 'var(--font-mono)' }}>CRIT: {det.criticality}%</span>
                                    </div>
                                </div>
                            ))}
                        </div>

                        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.8rem' }}>
                            {result.anomalies_count > 0 && (
                                <button onClick={handleEscalate} disabled={isEscalated} className="btn-confirm-escalate" style={{ background: isEscalated ? 'var(--green-dim)' : 'var(--red-dim)', color: isEscalated ? 'var(--green)' : 'var(--red)', border: `1px solid ${isEscalated ? 'var(--green)' : 'var(--red)'}` }}>
                                    {isEscalated ? 'REPORTED TO MILITARY ✓' : 'REPORT TO MILITARY'}
                                </button>
                            )}
                            <button onClick={handleAbort} className="sidebar-logout" style={{ width: '100%', padding: '0.8rem', borderRadius: '4px', fontSize: '0.7rem', background: 'var(--bg-primary)', border: '1px solid var(--border)', color: 'var(--text-dim)' }}>
                                ABORT SCAN / CLEAR
                            </button>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
