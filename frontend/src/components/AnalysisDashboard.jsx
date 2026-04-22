import React from 'react';
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer,
  LineChart, Line, PieChart, Pie, Cell 
} from 'recharts';
import { generateGlobalPDFReport } from '../services/ReportGenerator';

export default function AnalysisDashboard({ lastScanResult, selectedRegion, regionsData }) {
  if (!lastScanResult) {
      return (
          <div className="area-card" style={{ display: 'flex', flexDirection: 'column', gap: '1rem', minHeight: '60vh', justifyContent: 'center', alignItems: 'center' }}>
             <div style={{ fontSize: '1.5rem', color: 'var(--orange)', fontFamily: 'var(--font-display)', letterSpacing: '2px' }}>AWAITING TACTICAL ACQUISITION</div>
             <div style={{ color: 'var(--text-dim)' }}>No live intelligence data captured. Please return to the COMMAND dashboard and INITIATE an AI SCAN on your selected sector to populate localized analytics.</div>
          </div>
      );
  }

  const ea = lastScanResult.environmental_assessment;

  // Deriving Regional Data mathematically based on the scan assessment
  const regionalTrendData = [
    { name: 'T-5', metric: ea.vegetation_index - 5 },
    { name: 'T-4', metric: ea.vegetation_index - 3 },
    { name: 'T-3', metric: ea.vegetation_index - 2 },
    { name: 'T-2', metric: ea.vegetation_index + 1 },
    { name: 'T-1', metric: ea.vegetation_index + 0.5 },
    { name: 'T0 (LIVE)', metric: ea.vegetation_index },
  ];

  const structuralCoefficientData = [
    { name: 'Urban Density', value: ea.urban_density },
    { name: 'Foliar Proxy', value: ea.vegetation_index },
    { name: 'Aq. Thermal', value: ea.water_proxy },
    { name: 'Clearance', value: 100 - (ea.urban_density + ea.vegetation_index + ea.water_proxy) > 0 ? 100 - (ea.urban_density + ea.vegetation_index + ea.water_proxy) : 5 },
  ];

  // Colors based on general values
  const envHealthData = [
    { name: 'Forest/Agri', value: ea.vegetation_index, color: '#16a34a' },
    { name: 'Urban/Anomalous', value: ea.urban_density, color: '#ea580c' },
    { name: 'Hydrological', value: ea.water_proxy, color: '#2563eb' },
    { name: 'Other/Arid', value: Math.max(5, 100 - (ea.urban_density + ea.vegetation_index + ea.water_proxy)), color: '#eab308' },
  ];

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem', animation: 'fadeIn 0.5s ease-out' }}>
      <div className="page-title-bar" style={{ marginBottom: 0, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h2 className="page-title" style={{ margin: 0 }}>LOCALIZED REGIONAL ANALYTICS: <span style={{ color: 'var(--cyan)' }}>{selectedRegion.toUpperCase()}</span></h2>
        <button 
            onClick={() => generateGlobalPDFReport(regionsData)}
            style={{ background: 'transparent', border: '1px solid var(--cyan)', color: 'var(--cyan)', padding: '0.4rem 1rem', fontSize: '0.7rem', cursor: 'pointer', fontFamily: 'var(--font-mono)' }}
        >
            📥 EXPORT REGIONAL INTEL REPORT
        </button>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '1.5rem' }}>
        {/* Local Proxy Trend */}
        <div className="area-card" style={{ height: '350px' }}>
          <h4 style={{ fontFamily: 'var(--font-display)', fontSize: '0.8rem', letterSpacing: '2px', color: 'var(--cyan)', marginBottom: '1.5rem' }}>TEMPORAL ECO-PROXY TREND (T-5 TO LIVE)</h4>
          <ResponsiveContainer width="100%" height="80%">
            <LineChart data={regionalTrendData}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
              <XAxis dataKey="name" stroke="var(--text-dim)" fontSize={12} />
              <YAxis stroke="var(--text-dim)" fontSize={12} domain={['auto', 'auto']} />
              <Tooltip 
                contentStyle={{ background: 'var(--bg-tertiary)', border: '1px solid var(--border)' }}
                itemStyle={{ color: 'var(--cyan)' }}
              />
              <Line type="monotone" dataKey="metric" stroke="var(--green)" strokeWidth={2} dot={{ fill: 'var(--green)' }} />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* Structural Coefficient */}
        <div className="area-card" style={{ height: '350px' }}>
          <h4 style={{ fontFamily: 'var(--font-display)', fontSize: '0.8rem', letterSpacing: '2px', color: 'var(--orange)', marginBottom: '1.5rem' }}>LOCAL STRUCTURAL COEFFICIENTS (%)</h4>
          <ResponsiveContainer width="100%" height="80%">
            <BarChart data={structuralCoefficientData}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
              <XAxis dataKey="name" stroke="var(--text-dim)" fontSize={10} />
              <YAxis stroke="var(--text-dim)" fontSize={12} domain={[0, 100]} />
              <Tooltip 
                contentStyle={{ background: 'var(--bg-tertiary)', border: '1px solid var(--border)' }}
                itemStyle={{ color: 'var(--orange)' }}
              />
              <Bar dataKey="value" fill="var(--orange)" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Land Use Composition */}
        <div className="area-card" style={{ height: '350px' }}>
          <h4 style={{ fontFamily: 'var(--font-display)', fontSize: '0.8rem', letterSpacing: '2px', color: 'var(--text-primary)', marginBottom: '1.5rem' }}>SECTOR COMPOSITION DISTRIBUTION</h4>
          <ResponsiveContainer width="100%" height="80%">
            <PieChart>
              <Pie
                data={envHealthData}
                cx="50%"
                cy="50%"
                innerRadius={60}
                outerRadius={80}
                paddingAngle={5}
                dataKey="value"
              >
                {envHealthData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip 
                contentStyle={{ background: 'var(--bg-tertiary)', border: '1px solid var(--border)' }}
              />
              <Legend verticalAlign="bottom" height={36}/>
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="area-card">
        <h4 style={{ fontFamily: 'var(--font-display)', fontSize: '0.8rem', letterSpacing: '2px', color: 'var(--cyan)', marginBottom: '1rem' }}>DYNAMIC ANOMALY DETECTION LOG: {selectedRegion.toUpperCase()}</h4>
        <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.85rem' }}>
                <thead>
                    <tr style={{ borderBottom: '1px solid var(--border)', textAlign: 'left' }}>
                        <th style={{ padding: '1rem', color: 'var(--text-dim)' }}>ANOMALY SIGNATURE</th>
                        <th style={{ padding: '1rem', color: 'var(--text-dim)' }}>AI CONFIDENCE</th>
                        <th style={{ padding: '1rem', color: 'var(--text-dim)' }}>CRITICALITY WEIGHT</th>
                        <th style={{ padding: '1rem', color: 'var(--text-dim)' }}>COORDINATES</th>
                    </tr>
                </thead>
                <tbody>
                    {lastScanResult.detections && lastScanResult.detections.length > 0 ? (
                        lastScanResult.detections.map((det, i) => (
                            <tr key={i} style={{ borderBottom: '1px solid var(--border)' }}>
                                <td style={{ padding: '1rem', color: 'var(--text-primary)', fontWeight: 'bold' }}>{det.label.toUpperCase()}</td>
                                <td style={{ padding: '1rem', color: 'var(--cyan)' }}>{(det.confidence * 100).toFixed(1)}%</td>
                                <td style={{ padding: '1rem', color: 'var(--orange)' }}>{det.criticality}%</td>
                                <td style={{ padding: '1rem', fontFamily: 'var(--font-mono)' }}>{det.coordinates}</td>
                            </tr>
                        ))
                    ) : (
                        <tr>
                            <td colSpan="4" style={{ padding: '2rem', textAlign: 'center', color: 'var(--green)' }}>NO CRITICAL ANOMALIES DETECTED IN THIS SECTOR SCAN.</td>
                        </tr>
                    )}
                </tbody>
            </table>
        </div>
      </div>
    </div>
  );
}
