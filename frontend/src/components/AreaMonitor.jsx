import React, { useState } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, ReferenceLine } from 'recharts';
import { featureDefinitions, areaFeatureData } from '../data/mockData';
import ImageComparison from './ImageComparison';

export default function AreaMonitor({ area, onBack, threats, onEscalate }) {
  const featureData = areaFeatureData[area.id] || {};
  const areaThreats = threats || [];
  const [viewImagery, setViewImagery] = useState(null); // { featureId, featureName }

  return (
    <>
      {/* Header */}
      <div className="monitor-header">
        <button className="monitor-back-btn" onClick={onBack}>← BACK</button>
        <h2 className="page-title">{area.codename} — LIVE MONITOR</h2>
      </div>

      {/* Area Info Bar */}
      <div className="monitor-area-info">
        <div className="info-item">
          <span className="info-label">Sector</span>
          <span className="info-value">{area.name}</span>
        </div>
        <div className="info-item">
          <span className="info-label">Coordinates</span>
          <span className="info-value">{area.coordinates}</span>
        </div>
        <div className="info-item">
          <span className="info-label">Terrain</span>
          <span className="info-value">{area.terrain}</span>
        </div>
        <div className="info-item">
          <span className="info-label">Status</span>
          <span className="info-value">
            <span className={`area-card-status ${area.status}`}>{area.status}</span>
          </span>
        </div>
      </div>

      {/* Threat Alert if any active threat for this area */}
      {areaThreats.filter(t => !t.escalated).map((threat) => (
        <div key={threat.id} style={{
          padding: '1rem 1.5rem',
          marginBottom: '1.2rem',
          background: threat.severity === 'critical' ? 'var(--red-dim)' : 'var(--orange-dim)',
          border: `1px solid ${threat.severity === 'critical' ? 'rgba(255,23,68,0.3)' : 'rgba(255,145,0,0.3)'}`,
          borderRadius: '4px',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
        }}>
          <div>
            <div style={{ fontFamily: 'var(--font-mono)', fontSize: '0.7rem', color: threat.severity === 'critical' ? 'var(--red)' : 'var(--orange)', letterSpacing: '1px', marginBottom: '0.2rem' }}>
              ⚠ {threat.severity.toUpperCase()} THREAT — {threat.id}
            </div>
            <div style={{ fontSize: '0.95rem', color: 'var(--text-primary)', fontWeight: 600 }}>{threat.title}</div>
          </div>
          <button className="btn btn-escalate" onClick={() => onEscalate(threat)}>
            ESCALATE →
          </button>
        </div>
      ))}

      {/* Feature Panels Grid */}
      <div className="feature-panels-grid">
        {area.featureIds.map((fId) => {
          const def = featureDefinitions[fId];
          const data = featureData[fId];
          if (!def || !data) return null;

          const patternClass = data.patternMatch >= 80 ? 'good' : data.patternMatch >= 40 ? 'warning' : 'danger';
          const hasImagery = ['thermal', 'radar', 'satellite'].includes(fId);
          // Anomaly = trend is spike or pattern match is below 40%
          const hasAnomaly = data.trend === 'spike' || data.patternMatch < 40;

          return (
            <div key={fId} className="feature-panel">
              <div className="feature-panel-header">
                <div className="feature-panel-title">
                  <span className="feature-dot" style={{ background: def.color }}></span>
                  <h3>{def.name}</h3>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                  {hasImagery && (
                    <button
                      className="view-imagery-btn"
                      onClick={() => setViewImagery({ featureId: fId, featureName: def.name, hasAnomaly })}
                      title="View before/after surveillance imagery"
                    >
                      🔍 VIEW IMAGERY
                    </button>
                  )}
                  <span className={`feature-panel-trend ${data.trend}`}>{data.trend.replace('_', ' ')}</span>
                </div>
              </div>
              <div className="feature-panel-body">
                {/* Stats */}
                <div className="feature-stats-row">
                  <div className="feature-stat">
                    <div className={`stat-value ${data.trend === 'spike' ? 'danger' : ''}`}>
                      {data.currentValue}
                    </div>
                    <div className="stat-label">Current</div>
                  </div>
                  <div className="feature-stat">
                    <div className="stat-value">{data.yesterdayAvg}</div>
                    <div className="stat-label">Yesterday Avg</div>
                  </div>
                  <div className="feature-stat">
                    <div className="stat-value">{data.baselineAvg}</div>
                    <div className="stat-label">30-Day Baseline</div>
                  </div>
                  <div className="feature-stat">
                    <div className={`stat-value ${patternClass === 'danger' ? 'danger' : ''}`}>
                      {data.trend === 'spike'
                        ? `+${Math.round(((data.currentValue - data.baselineAvg) / data.baselineAvg) * 100)}%`
                        : 'NORMAL'}
                    </div>
                    <div className="stat-label">Deviation</div>
                  </div>
                </div>

                {/* Chart — clickable for imagery */}
                <div
                  className={`feature-chart-container ${hasImagery ? 'clickable-chart' : ''}`}
                  onClick={() => hasImagery && setViewImagery({ featureId: fId, featureName: def.name, hasAnomaly })}
                  title={hasImagery ? 'Click to view before/after imagery' : ''}
                >
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={data.timeSeries}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="time" tick={{ fontSize: 9 }} interval={3} />
                      <YAxis tick={{ fontSize: 9 }} />
                      <Tooltip
                        contentStyle={{
                          background: '#0d1321',
                          border: '1px solid rgba(0,229,255,0.3)',
                          borderRadius: '4px',
                          fontFamily: 'Share Tech Mono',
                          fontSize: '0.75rem',
                        }}
                      />
                      <Legend />
                      <ReferenceLine y={data.baselineAvg} stroke="rgba(0,229,255,0.3)" strokeDasharray="5 5" label={{ value: 'Baseline', fill: '#4a5568', fontSize: 9 }} />
                      <Line type="monotone" dataKey="yesterday" stroke="#4a5568" strokeWidth={1.5} dot={false} name="Yesterday" strokeDasharray="4 4" />
                      <Line type="monotone" dataKey="today" stroke={def.color} strokeWidth={2} dot={false} name="Today (Live)" />
                    </LineChart>
                  </ResponsiveContainer>
                  {hasImagery && (
                    <div className="chart-imagery-hint">
                      🔍 CLICK TO VIEW VISUAL COMPARISON
                    </div>
                  )}
                </div>

                {/* Pattern Match Bar */}
                <div className="pattern-match-bar">
                  <span className="pm-label">PATTERN MATCH vs YESTERDAY</span>
                  <div className="pattern-bar-track">
                    <div
                      className={`pattern-bar-fill ${patternClass}`}
                      style={{ width: `${data.patternMatch}%` }}
                    ></div>
                  </div>
                  <span className={`pm-value ${patternClass}`}>{data.patternMatch}%</span>
                </div>

                {/* Quick Analysis Text */}
                <div style={{ marginTop: '0.8rem', padding: '0.6rem 0.8rem', background: 'var(--bg-primary)', borderRadius: '3px', fontFamily: 'var(--font-mono)', fontSize: '0.75rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                  {data.patternMatch >= 80 ? (
                    <>✓ Pattern is consistent with yesterday's data. Current readings are within expected range. No anomalies detected.</>
                  ) : data.patternMatch >= 40 ? (
                    <>⚡ Moderate deviation from historical pattern. Current value ({data.currentValue} {def.unit}) deviates from yesterday's average ({data.yesterdayAvg}). Monitoring recommended.</>
                  ) : (
                    <>⚠ SIGNIFICANT ANOMALY: Current reading ({data.currentValue} {def.unit}) deviates sharply from yesterday's average ({data.yesterdayAvg}) and 30-day baseline ({data.baselineAvg}). Pattern match is only {data.patternMatch}%. This deviation warrants immediate review.</>
                  )}
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Image Comparison Modal */}
      {viewImagery && (
        <ImageComparison
          featureId={viewImagery.featureId}
          featureName={viewImagery.featureName}
          hasAnomaly={viewImagery.hasAnomaly}
          onClose={() => setViewImagery(null)}
        />
      )}
    </>
  );
}
