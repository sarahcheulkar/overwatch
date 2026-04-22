import React, { useState } from 'react';

export default function ThreatPanel({ threats, areas, onEscalate }) {
  const [expandedId, setExpandedId] = useState(null);

  const toggleExpand = (id) => {
    setExpandedId(expandedId === id ? null : id);
  };

  const sortedThreats = [...threats].sort((a, b) => {
    const severityOrder = { critical: 0, high: 1, medium: 2, low: 3 };
    return (severityOrder[a.severity] || 99) - (severityOrder[b.severity] || 99);
  });

  return (
    <div className="threats-list">
      {sortedThreats.map((threat) => {
        const area = areas.find((a) => a.id === threat.areaId);
        const isExpanded = expandedId === threat.id;
        const detected = new Date(threat.detectedAt);
        const timeStr = detected.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
        const dateStr = detected.toLocaleDateString('en-GB', { day: '2-digit', month: 'short' });

        return (
          <div key={threat.id} className={`threat-card severity-${threat.severity}`}>
            <div className="threat-card-summary" onClick={() => toggleExpand(threat.id)}>
              <div className="threat-card-left">
                <span className={`threat-severity-badge ${threat.severity}`}>
                  {threat.severity}
                </span>
                <div>
                  <div className="threat-card-title">{threat.title}</div>
                  <div className="threat-card-area">
                    {threat.id} · {area?.codename || 'UNKNOWN'} · {area?.name || ''}
                  </div>
                </div>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                {threat.escalated && (
                  <span className="esc-status active" style={{ background: 'var(--green-dim)', color: 'var(--green)', borderColor: 'var(--green)' }}>
                    ESCALATED ✓
                  </span>
                )}
                <div className="threat-card-time">
                  {timeStr}<br /><span style={{ color: 'var(--text-dim)' }}>{dateStr}</span>
                </div>
                <span style={{ color: 'var(--text-dim)', fontSize: '1.2rem', transition: 'transform 0.3s', transform: isExpanded ? 'rotate(180deg)' : 'rotate(0)' }}>
                  ▾
                </span>
              </div>
            </div>

            {isExpanded && (
              <div className="threat-expanded">
                {/* Summary */}
                <div className="threat-section">
                  <div className="threat-section-title">SITUATION SUMMARY</div>
                  <p className="threat-summary-text">{threat.analysis.summary}</p>
                </div>

                {/* Sensor Deviations */}
                <div className="threat-section">
                  <div className="threat-section-title">SENSOR DEVIATIONS</div>
                  <div className="threat-deviations">
                    {threat.analysis.deviations.map((dev, idx) => (
                      <div key={idx} className="deviation-item">
                        <div className="deviation-feature">{dev.feature}</div>
                        <div className="deviation-detail">{dev.detail}</div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Historical Comparison */}
                <div className="threat-section">
                  <div className="threat-section-title">HISTORICAL COMPARISON</div>
                  <div className="threat-historical">{threat.analysis.historicalComparison}</div>
                </div>

                {/* Why Is This A Threat */}
                <div className="threat-section">
                  <div className="threat-section-title">WHY IS THIS A THREAT?</div>
                  <div className="threat-reason">{threat.analysis.threatReason}</div>
                </div>

                {/* Recommended Action */}
                <div className="threat-section">
                  <div className="threat-section-title">RECOMMENDED ACTION</div>
                  <div className="threat-recommendation">{threat.analysis.recommendedAction}</div>
                </div>

                {/* Action Buttons */}
                <div className="threat-actions">
                  {threat.escalated ? (
                    <button className="btn btn-escalated" disabled>
                      ✓ ESCALATED TO MILITARY COMMAND
                    </button>
                  ) : (
                    <>
                      <button className="btn btn-escalate" onClick={() => onEscalate(threat)}>
                        ⚠ ESCALATE TO MILITARY SYSTEM
                      </button>
                      <button className="btn btn-dismiss">
                        DISMISS THREAT
                      </button>
                    </>
                  )}
                </div>
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}
