import React from 'react';

export default function IntelligenceReport({ detections }) {
  if (!detections || detections.length === 0) return null;

  const avgConfidence = (detections.reduce((acc, d) => acc + d.confidence, 0) / detections.length).toFixed(2);
  const highImpactCount = detections.filter(d => d.strategic_impact === 'HIGH').length;

  return (
    <div className="intel-card" style={{ marginTop: '1rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '1rem', borderBottom: '1px solid var(--border)', paddingBottom: '0.5rem' }}>
        <h5 style={{ fontFamily: 'var(--font-display)', fontSize: '0.8rem', letterSpacing: '2px', color: 'var(--cyan)' }}>DETAILED INTELLIGENCE REPORT</h5>
        <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.7rem', color: 'var(--text-dim)' }}>ID: {Math.random().toString(36).substr(2, 9).toUpperCase()}</span>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '1rem', marginBottom: '1rem' }}>
        <div>
          <div style={{ fontSize: '0.65rem', fontFamily: 'var(--font-mono)', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Avg Confidence</div>
          <div style={{ fontSize: '1.2rem', fontWeight: 'bold', color: 'var(--text-primary)' }}>{(avgConfidence * 100).toFixed(0)}%</div>
        </div>
        <div>
          <div style={{ fontSize: '0.65rem', fontFamily: 'var(--font-mono)', color: 'var(--text-dim)', textTransform: 'uppercase' }}>High Impact Assets</div>
          <div style={{ fontSize: '1.2rem', fontWeight: 'bold', color: 'var(--red)' }}>{highImpactCount}</div>
        </div>
        <div>
          <div style={{ fontSize: '0.65rem', fontFamily: 'var(--font-mono)', color: 'var(--text-dim)', textTransform: 'uppercase' }}>Threat Signature</div>
          <div style={{ fontSize: '1.2rem', fontWeight: 'bold', color: 'var(--orange)' }}>CLASS-IV</div>
        </div>
      </div>

      <div style={{ background: 'var(--bg-primary)', padding: '0.8rem', borderRadius: '3px', border: '1px solid var(--border)' }}>
        <div style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)', color: 'var(--text-secondary)', marginBottom: '0.4rem' }}>STRATEGIC ASSESSMENT</div>
        <p style={{ fontSize: '0.8rem', color: 'var(--text-primary)', lineHeight: '1.4', margin: 0 }}>
          Temporal comparison suggests non-industrial terrestrial modification consistent with 
          {highImpactCount > 0 ? " high-priority strategic deployment or unauthorized infrastructure development." : " low-level resource extraction or clearing activity."}
          Operational coordinates indicate proximity to sensitive topographical boundaries. 
          Recommendation: Immediate Commander Verification required for escalation to Tactical Units.
        </p>
      </div>

      <div style={{ display: 'flex', gap: '0.5rem', marginTop: '1rem' }}>
        <div className="intel-badge high">THERMAL ANOMALY</div>
        <div className="intel-badge elevated">STRUCTURAL SHIFT</div>
        <div className="intel-badge nominal">UNV-CLEARANCE</div>
      </div>
    </div>
  );
}
