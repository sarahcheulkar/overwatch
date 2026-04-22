import React, { useState } from 'react';

// Maps feature types to their surveillance imagery
const imageryMap = {
  thermal: {
    normal: '/surveillance/thermal_before.png',
    anomaly: '/surveillance/thermal_after.png',
    normalLabel: 'THERMAL SCAN — ALL CLEAR · NO SIGNATURES',
    anomalyLabel: 'THERMAL SCAN — ALERT · HEAT SIGNATURES DETECTED',
  },
  radar: {
    normal: '/surveillance/radar_before.png',
    anomaly: '/surveillance/radar_after.png',
    normalLabel: 'RADAR — STATUS NOMINAL · STANDARD RETURNS',
    anomalyLabel: 'RADAR — ALERT · MULTIPLE UNIDENTIFIED CONTACTS',
  },
  satellite: {
    normal: '/surveillance/satellite_before.png',
    anomaly: '/surveillance/satellite_after.png',
    normalLabel: 'SAT IMAGERY — CLEAR · NO ACTIVITY',
    anomalyLabel: 'SAT IMAGERY — ANOMALY · ACTIVITY DETECTED',
  },
};

export default function ImageComparison({ featureId, featureName, hasAnomaly, onClose }) {
  const [sliderPos, setSliderPos] = useState(50);
  const imagery = imageryMap[featureId];

  if (!imagery) {
    return (
      <div className="modal-overlay" onClick={onClose}>
        <div className="modal-content" onClick={(e) => e.stopPropagation()} style={{ maxWidth: '500px' }}>
          <div className="modal-header">
            <div>
              <h2 style={{ color: 'var(--cyan)' }}>NO IMAGERY AVAILABLE</h2>
              <div className="modal-sub">{featureName} — Visual feed not configured for this sensor type</div>
            </div>
          </div>
          <div className="modal-body">
            <p>Visual comparison imagery is available for: <strong>Thermal Imaging</strong>, <strong>Radar Activity</strong>, and <strong>Satellite Imagery</strong>.</p>
            <p>Other sensor types provide data-only readings.</p>
          </div>
          <div className="modal-footer">
            <button className="btn-cancel" onClick={onClose}>CLOSE</button>
          </div>
        </div>
      </div>
    );
  }

  // If stable / no anomaly: show the SAME "normal" image on both sides
  const beforeImg = imagery.normal;
  const afterImg = hasAnomaly ? imagery.anomaly : imagery.normal;
  const beforeLabel = hasAnomaly ? 'YESTERDAY (BASELINE)' : 'YESTERDAY (BASELINE)';
  const afterLabel = hasAnomaly ? 'TODAY (LIVE) — CHANGE DETECTED' : 'TODAY (LIVE) — NO CHANGE';
  const beforeCaption = imagery.normalLabel;
  const afterCaption = hasAnomaly ? imagery.anomalyLabel : imagery.normalLabel;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="imagery-modal" onClick={(e) => e.stopPropagation()}>
        <div className="imagery-modal-header">
          <div>
            <h2>{featureName.toUpperCase()} — VISUAL INTELLIGENCE</h2>
            <div className="imagery-modal-sub">
              {hasAnomaly
                ? 'ANOMALY DETECTED — Drag slider to compare yesterday vs today'
                : 'NO ANOMALY — Visual feed matches yesterday\'s baseline'}
            </div>
          </div>
          <button className="imagery-close-btn" onClick={onClose}>✕</button>
        </div>

        <div className="imagery-labels">
          <span className="imagery-label before-label">◀ {beforeLabel}</span>
          <span className={`imagery-label ${hasAnomaly ? 'after-label' : 'after-label-ok'}`}>
            {afterLabel} ▶
          </span>
        </div>

        {/* Status Banner */}
        {!hasAnomaly && (
          <div className="imagery-status-ok">
            ✓ PATTERN MATCH CONFIRMED — No visual deviation from baseline. Both feeds are identical.
          </div>
        )}
        {hasAnomaly && (
          <div className="imagery-status-alert">
            ⚠ VISUAL DEVIATION DETECTED — Drag the slider to compare changes between yesterday and today.
          </div>
        )}

        <div
          className="imagery-comparison-container"
          onMouseMove={(e) => {
            const rect = e.currentTarget.getBoundingClientRect();
            const x = ((e.clientX - rect.left) / rect.width) * 100;
            setSliderPos(Math.max(2, Math.min(98, x)));
          }}
          onTouchMove={(e) => {
            const rect = e.currentTarget.getBoundingClientRect();
            const touch = e.touches[0];
            const x = ((touch.clientX - rect.left) / rect.width) * 100;
            setSliderPos(Math.max(2, Math.min(98, x)));
          }}
        >
          {/* After image (full, behind) */}
          <img src={afterImg} alt="Current" className="imagery-img imagery-after" />

          {/* Before image (clipped) */}
          <div className="imagery-before-clip" style={{ width: `${sliderPos}%` }}>
            <img src={beforeImg} alt="Yesterday" className="imagery-img imagery-before" />
          </div>

          {/* Slider handle */}
          <div className="imagery-slider" style={{ left: `${sliderPos}%` }}>
            <div className="imagery-slider-line"></div>
            <div className="imagery-slider-handle">
              <span>◀ ▶</span>
            </div>
          </div>
        </div>

        <div className="imagery-captions">
          <div className="imagery-caption before-caption">{beforeCaption}</div>
          <div className={`imagery-caption ${hasAnomaly ? 'after-caption' : 'before-caption'}`}>{afterCaption}</div>
        </div>
      </div>
    </div>
  );
}
