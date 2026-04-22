import React, { useState } from 'react';
import { generatePDFReport } from '../services/ReportGenerator';

export default function OfficerView({ escalationLog, setEscalationLog }) {
  const pendingEscalations = escalationLog.filter((e) => e.status === 'pending');
  const resolvedEscalations = escalationLog.filter((e) => e.status === 'resolved');

  const handleAcknowledge = (id, responseUnit) => {
    setEscalationLog(
      escalationLog.map((e) =>
        e.id === id ? { ...e, status: 'active', outcome: `Acknowledged by Military Command. ${responseUnit} being dispatched.` } : e
      )
    );
  };

  const handleResolve = (id) => {
    setEscalationLog(
      escalationLog.map((e) =>
        e.id === id ? { ...e, status: 'resolved', outcome: 'Sector secured. Situation resolved by Ground Units. No further suspicious activity localized.' } : e
      )
    );
  };

  return (
    <div style={{ animation: 'fadeIn 0.5s ease-out' }}>
      <div className="page-title-bar">
        <h2 className="page-title">TACTICAL COMMAND: INCOMING ALERTS</h2>
      </div>

      {/* Stats Board */}
      <div className="overview-stats" style={{ marginBottom: '2rem', display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem' }}>
        <div className="area-card" style={{ borderLeft: '4px solid var(--red)' }}>
          <div style={{ fontSize: '0.7rem', color: 'var(--text-secondary)', fontFamily: 'var(--font-mono)' }}>CRITICAL PENDING</div>
          <div style={{ fontSize: '2rem', fontWeight: 'bold', color: 'var(--red)' }}>{pendingEscalations.length}</div>
        </div>
        <div className="area-card" style={{ borderLeft: '4px solid var(--orange)' }}>
          <div style={{ fontSize: '0.7rem', color: 'var(--text-secondary)', fontFamily: 'var(--font-mono)' }}>ACTIVE DEPLOYMENTS</div>
          <div style={{ fontSize: '2rem', fontWeight: 'bold', color: 'var(--orange)' }}>{escalationLog.filter(e => e.status === 'active').length}</div>
        </div>
        <div className="area-card" style={{ borderLeft: '4px solid var(--green)' }}>
          <div style={{ fontSize: '0.7rem', color: 'var(--text-secondary)', fontFamily: 'var(--font-mono)' }}>RESOLVED SECTORS</div>
          <div style={{ fontSize: '2rem', fontWeight: 'bold', color: 'var(--green)' }}>{resolvedEscalations.length}</div>
        </div>
      </div>

      {/* Alert Feed */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
        {escalationLog.length === 0 ? (
          <div style={{ padding: '4rem', textAlign: 'center', border: '1px dashed var(--border)', borderRadius: '8px', color: 'var(--text-dim)' }}>
             <p style={{ fontFamily: 'var(--font-display)', letterSpacing: '2px' }}>NO ACTIVE THREATS IN OPERATIONAL SATELLITE RANGE</p>
          </div>
        ) : (
          escalationLog.map((esc) => {
            const isPending = esc.status === 'pending';
            const isActive = esc.status === 'active';
            const isResolved = esc.status === 'resolved';
            const dt = new Date(esc.escalatedAt);
            const timeStr = dt.toLocaleTimeString('en-GB') + ' ' + dt.toLocaleDateString('en-GB');

            // Default fallback if metadata isn't fully propagated in older tests
            const criticality = esc.meta?.criticality_score || 85.0;

            return (
              <div 
                key={esc.id} 
                className="area-card" 
                style={{ 
                  borderLeft: `5px solid ${isPending ? 'var(--red)' : isActive ? 'var(--orange)' : 'var(--green)'}`,
                  background: isPending ? 'var(--red-dim)' : 'var(--bg-tertiary)',
                  padding: '1.5rem',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '1rem'
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                  <div>
                    <h3 style={{ fontFamily: 'var(--font-display)', fontSize: '1.2rem', color: isResolved ? 'var(--text-secondary)' : 'var(--text-primary)', marginBottom: '0.3rem' }}>{esc.title}</h3>
                    <div style={{ fontSize: '0.7rem', color: 'var(--text-secondary)', fontFamily: 'var(--font-mono)', display: 'flex', gap: '1rem' }}>
                      <span>BY: {esc.escalatedBy}</span>
                      <span>TIME: {timeStr}</span>
                      <span>REF: {esc.id}</span>
                    </div>
                  </div>
                  <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                    {esc.meta && (
                        <button onClick={() => generatePDFReport(esc.meta, esc.areaName)} style={{ background: 'transparent', border: `1px solid ${isPending ? 'var(--red)' : 'var(--cyan)'}`, color: isPending ? 'var(--red)' : 'var(--cyan)', fontSize: '0.65rem', padding: '0.3rem 0.6rem', cursor: 'pointer', borderRadius: '2px' }}>
                            📥 TARGET DOSSIER
                        </button>
                    )}
                    <div style={{ padding: '0.3rem 0.8rem', background: isPending ? 'var(--red)' : isActive ? 'var(--orange)' : 'var(--green)', color: '#fff', borderRadius: '2px', fontSize: '0.7rem', fontFamily: 'var(--font-mono)', fontWeight: 'bold' }}>
                        {esc.status.toUpperCase()}
                    </div>
                  </div>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: 'minmax(0, 2fr) minmax(0, 1fr)', gap: '1rem' }}>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                    <div style={{ background: 'rgba(0,0,0,0.2)', padding: '1rem', borderRadius: '4px', border: '1px solid var(--border)' }}>
                       <div style={{ fontSize: '0.65rem', color: 'var(--cyan)', fontFamily: 'var(--font-mono)', marginBottom: '0.5rem' }}>COMMANDER ASSESSMENT</div>
                       <p style={{ color: 'var(--text-primary)', fontSize: '0.85rem', lineHeight: '1.5', margin: 0 }}>{esc.outcome}</p>
                    </div>

                    {/* Threat Visual Feed */}
                    <div style={{ background: '#000', border: '1px solid var(--red)', borderRadius: '4px', padding: '0.5rem', position: 'relative' }}>
                       <div style={{ fontSize: '0.65rem', color: 'var(--red)', fontFamily: 'var(--font-mono)', marginBottom: '0.5rem', display: 'flex', justifyContent: 'space-between' }}>
                          <span>VISUAL THREAT ACQUISITION</span>
                          <span className="blinking">LIVE</span>
                       </div>
                       {esc.meta?.annotated_image_b64 ? (
                          <img src={`data:image/jpeg;base64,${esc.meta.annotated_image_b64}`} style={{ width: '100%', borderRadius: '2px', objectFit: 'contain' }} alt="Visual Threat Overlay" />
                       ) : (
                          <div style={{ padding: '2rem', textAlign: 'center', color: 'var(--text-dim)', border: '1px dashed var(--border)' }}>UPLINKING SENSOR DATA...</div>
                       )}
                    </div>
                  </div>
                  
                  {/* Threat Matrix */}
                  <div style={{ background: 'rgba(0,0,0,0.2)', padding: '1rem', borderRadius: '4px', border: '1px solid var(--border)', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                     <div style={{ fontSize: '0.65rem', color: 'var(--orange)', fontFamily: 'var(--font-mono)' }}>THREAT MATRIX / TACTICAL METRICS</div>
                     <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem' }}>
                        <span style={{ color: 'var(--text-dim)' }}>SEVERITY INDEX:</span>
                        <span style={{ color: criticality > 70 ? 'var(--red)' : 'var(--orange)', fontWeight: 'bold' }}>{criticality.toFixed(1)}%</span>
                     </div>
                     <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem' }}>
                        <span style={{ color: 'var(--text-dim)' }}>RESPONSE TIER:</span>
                        <span style={{ color: 'var(--text-primary)' }}>{criticality > 70 ? 'TIER 1 (IMMEDIATE)' : 'TIER 2 (EVALUATE)'}</span>
                     </div>
                     <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem' }}>
                        <span style={{ color: 'var(--text-dim)' }}>TARGET LOC:</span>
                        <span style={{ color: 'var(--cyan)', fontFamily: 'var(--font-mono)' }}>{esc.meta?.detections?.[0]?.coordinates || 'UNKNOWN'}</span>
                     </div>
                  </div>
                </div>

                {isPending && (
                  <div style={{ display: 'flex', gap: '1rem', alignItems: 'center', marginTop: '0.5rem', background: 'var(--bg-primary)', padding: '0.5rem', border: '1px solid var(--border)', borderRadius: '4px' }}>
                    <div style={{ flex: 1, display: 'flex', gap: '1rem', alignItems: 'center' }}>
                      <span style={{ fontSize: '0.7rem', color: 'var(--text-dim)', fontFamily: 'var(--font-mono)' }}>INTERVENTION ASSET:</span>
                      <select id={`asset-select-${esc.id}`} style={{ padding: '0.4rem', fontSize: '0.75rem', background: 'var(--bg-tertiary)', color: 'var(--text-primary)', border: '1px solid var(--border)', borderRadius: '4px', fontFamily: 'var(--font-mono)', flex: 1 }}>
                         <option value="Rapid Deployment Alpha">Rapid Deployment Alpha (Ground)</option>
                         <option value="Aerial Interdiction Unit 7">Aerial Interdiction Unit 7</option>
                         <option value="Recon Drone Swarm X">Recon Drone Swarm X</option>
                         <option value="Naval Support Squadron">Naval Support Squadron</option>
                      </select>
                    </div>
                    <button 
                      className="btn-confirm-escalate" 
                      style={{ background: 'var(--orange)', color: '#000', padding: '0.6rem 2rem', fontWeight: 'bold' }}
                      onClick={() => handleAcknowledge(esc.id, document.getElementById(`asset-select-${esc.id}`).value)}
                    >
                      AUTHORIZE DEPLOYMENT
                    </button>
                    <button 
                      className="btn-confirm-escalate" 
                      style={{ background: 'transparent', border: '1px solid var(--green)', color: 'var(--green)', padding: '0.6rem 1.5rem' }}
                      onClick={() => handleResolve(esc.id)}
                    >
                      MARK FALSE ALARM
                    </button>
                  </div>
                )}

                {isActive && (
                   <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '0.5rem' }}>
                       <button 
                        className="btn-confirm-escalate" 
                        style={{ background: 'var(--green)', color: '#000', padding: '0.6rem 2.5rem', fontWeight: 'bold' }}
                        onClick={() => handleResolve(esc.id)}
                       >
                         CONFIRM SECTOR SECURED
                       </button>
                   </div>
                )}
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}
