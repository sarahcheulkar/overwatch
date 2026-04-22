import React from 'react';

export default function EscalationLog({ log }) {
  return (
    <div className="section-card">
      <div className="section-card-header">
        <h3 className="section-card-title">ESCALATION HISTORY</h3>
        <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.7rem', color: 'var(--text-dim)', letterSpacing: '1px' }}>
          {log.length} RECORD{log.length !== 1 ? 'S' : ''}
        </span>
      </div>
      <div className="section-card-body" style={{ padding: 0 }}>
        <table className="escalation-table">
          <thead>
            <tr>
              <th>Escalation ID</th>
              <th>Threat</th>
              <th>Area</th>
              <th>Escalated By</th>
              <th>Time</th>
              <th>Received By</th>
              <th>Status</th>
              <th>Outcome</th>
            </tr>
          </thead>
          <tbody>
            {log.map((entry) => {
              const dt = new Date(entry.escalatedAt);
              const timeStr = dt.toLocaleString('en-GB', {
                day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit',
              });

              return (
                <tr key={entry.id}>
                  <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.75rem', color: 'var(--cyan)', whiteSpace: 'nowrap' }}>
                    {entry.id}
                  </td>
                  <td style={{ fontWeight: 600, color: 'var(--text-primary)' }}>{entry.title}</td>
                  <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem' }}>{entry.areaName}</td>
                  <td style={{ fontSize: '0.8rem' }}>{entry.escalatedBy}</td>
                  <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.75rem', whiteSpace: 'nowrap' }}>{timeStr}</td>
                  <td style={{ fontSize: '0.8rem' }}>{entry.receivedBy}</td>
                  <td><span className={`esc-status ${entry.status}`}>{entry.status}</span></td>
                  <td style={{ fontSize: '0.8rem', maxWidth: '200px' }}>{entry.outcome}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
