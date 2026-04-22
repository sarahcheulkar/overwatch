import React from 'react';
import { featureDefinitions } from '../data/mockData';

export default function AreaOverview({ areas, threats, feedEvents, escalationLog, onSelectArea }) {
  const activeThreats = threats.filter((t) => t.status === 'active' || t.status === 'monitoring');
  const criticalAreas = areas.filter((a) => a.status === 'critical').length;
  const elevatedAreas = areas.filter((a) => a.status === 'elevated').length;

  return (
    <>
      <div className="page-title-bar">
        <h2 className="page-title">COMMAND OVERVIEW</h2>
      </div>

      {/* Stats Row */}
      <div className="overview-stats">
        <div className="stat-card">
          <div className="stat-number cyan">{areas.length}</div>
          <div className="stat-desc">Monitored Zones</div>
        </div>
        <div className="stat-card">
          <div className="stat-number red">{criticalAreas}</div>
          <div className="stat-desc">Critical Zones</div>
        </div>
        <div className="stat-card">
          <div className="stat-number orange">{elevatedAreas}</div>
          <div className="stat-desc">Elevated Zones</div>
        </div>
        <div className="stat-card">
          <div className="stat-number red">{activeThreats.length}</div>
          <div className="stat-desc">Active Threats</div>
        </div>
        <div className="stat-card">
          <div className="stat-number green">{escalationLog.length}</div>
          <div className="stat-desc">Escalations (Total)</div>
        </div>
      </div>

      {/* Area Cards Grid */}
      <div style={{ marginBottom: '1.5rem' }}>
        <div className="section-card-header" style={{ paddingLeft: 0, borderBottom: 'none' }}>
          <h3 className="section-card-title">MONITORING ZONES — SELECT TO MONITOR</h3>
        </div>
      </div>
      <div className="area-grid">
        {areas.map((area) => (
          <div
            key={area.id}
            className={`area-card status-${area.status}`}
            onClick={() => onSelectArea(area)}
          >
            <div className="area-card-header">
              <div>
                <div className="area-card-name">{area.name}</div>
                <div className="area-card-codename">CODENAME: {area.codename}</div>
              </div>
              <span className={`area-card-status ${area.status}`}>{area.status}</span>
            </div>
            <div className="area-card-meta">
              <span>📍 {area.coordinates}</span>
              <span>🏔 {area.terrain}</span>
            </div>
            <div className="area-card-features">
              {area.featureIds.map((fId) => (
                <span key={fId} className="feature-chip">
                  {featureDefinitions[fId]?.name || fId}
                </span>
              ))}
            </div>
          </div>
        ))}
      </div>

      {/* Live Feed + Escalation Log */}
      <div className="overview-bottom-grid">
        <div className="section-card">
          <div className="section-card-header">
            <h3 className="section-card-title">LIVE OPERATIONS FEED</h3>
            <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.65rem', color: 'var(--green)', letterSpacing: '1px' }}>
              ● STREAMING
            </span>
          </div>
          <div className="section-card-body live-feed">
            {feedEvents.map((evt) => (
              <div key={evt.id} className="feed-item">
                <span className="feed-time">{evt.time}</span>
                <span className={`feed-type-dot ${evt.type}`}></span>
                <div className="feed-content">
                  <div className="feed-area">{evt.area}</div>
                  <div className="feed-message">{evt.message}</div>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="section-card">
          <div className="section-card-header">
            <h3 className="section-card-title">RECENT ESCALATIONS</h3>
          </div>
          <div className="section-card-body">
            <table className="escalation-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Threat</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {escalationLog.slice(0, 5).map((esc) => (
                  <tr key={esc.id}>
                    <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.75rem', color: 'var(--cyan)' }}>{esc.id}</td>
                    <td>{esc.title}</td>
                    <td><span className={`esc-status ${esc.status}`}>{esc.status}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </>
  );
}
