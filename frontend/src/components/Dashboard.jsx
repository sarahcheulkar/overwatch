import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import ChangeDetectionPanel from './ChangeDetectionPanel';
import OfficerView from './OfficerView';
import AnalysisDashboard from './AnalysisDashboard';
import SatelliteMap from './SatelliteMap';
import TacticalChat from './TacticalChat';
import AssetManager from './AssetManager';
import ThemeToggle from './ThemeToggle';
import VoiceEngine from '../services/VoiceEngine';
import EnvironmentalMiniBoard from './EnvironmentalMiniBoard';
import ThematicAnalysisPage from './ThematicAnalysisPage';

export default function Dashboard() {
  const navigate = useNavigate();
  const [user, setUser] = useState(null);
  const [clock, setClock] = useState('');
  const [visionMode, setVisionMode] = useState('day'); 
  const [sensorMode, setSensorMode] = useState('optical'); 
  const [weatherMode, setWeatherMode] = useState('clear'); 
  const [voiceEnabled, setVoiceEnabled] = useState(false);
  const [activeView, setActiveView] = useState('command'); // 'command' or 'analytics'
  
  // Shared Analytical State
  const [lastScanResult, setLastScanResult] = useState(null);
  const [regionsData, setRegionsData] = useState({});
  const [selectedRegion, setSelectedRegion] = useState('');
  const [escalationLog, setEscalationLog] = useState([]);
  const [error, setError] = useState(null);

  // Auth check & Shared State Load
  useEffect(() => {
    const stored = sessionStorage.getItem('overwatch_user');
    if (!stored) {
      setUser({ name: "Commander", role: "commander", rank: "O-5", clearance: "TOP SECRET" });
    } else {
      setUser(JSON.parse(stored));
    }

    const savedLogs = localStorage.getItem('overwatch_escalations');
    if (savedLogs) {
      setEscalationLog(JSON.parse(savedLogs));
    }
  }, [navigate]);

  useEffect(() => {
    const root = document.documentElement;
    root.setAttribute('data-vision', visionMode);
    root.setAttribute('data-sensor', sensorMode);
  }, [visionMode, sensorMode]);

  useEffect(() => {
    VoiceEngine.toggle(voiceEnabled);
  }, [voiceEnabled]);

  useEffect(() => {
    const handleStorageChange = (e) => {
      if (e.key === 'overwatch_escalations') {
        const newVal = JSON.parse(e.newValue);
        if (newVal) {
          setEscalationLog(newVal);
          if (user?.role === 'officer' && newVal.length > (escalationLog.length || 0)) {
            VoiceEngine.announceEscalation(newVal[0].areaName);
          }
        }
      }
    };
    window.addEventListener('storage', handleStorageChange);
    return () => window.removeEventListener('storage', handleStorageChange);
  }, [escalationLog, user]);

  useEffect(() => {
    if (escalationLog.length > 0) {
      localStorage.setItem('overwatch_escalations', JSON.stringify(escalationLog));
    }
  }, [escalationLog]);

  // Live clock
  useEffect(() => {
    const tick = () => {
      const now = new Date();
      setClock(now.toLocaleTimeString('en-GB') + ' LCL');
    };
    tick();
    const id = setInterval(tick, 1000);
    return () => clearInterval(id);
  }, []);

  // Fetch regions on load
  useEffect(() => {
    fetch('http://127.0.0.1:5001/api/regions')
      .then(res => res.json())
      .then(data => {
        if(data.regions) {
            setRegionsData(data.regions);
            const firstRegion = Object.keys(data.regions)[0];
            if(firstRegion) setSelectedRegion(firstRegion);
        }
      })
      .catch(err => {
        console.error("Failed to load regions", err);
        setError("Failed to connect to AI Backend.");
      });
  }, []);

  const handleLogout = () => {
    sessionStorage.removeItem('overwatch_user');
    navigate('/login');
  };

  if (!user) return null;
  const isCommander = user.role === 'commander';

  return (
    <div className="dashboard-layout">
      {/* Sidebar */}
      <aside className="sidebar">
        <div className="sidebar-logo">
          <h1>OVERWATCH</h1>
          <div className="logo-sub">C4I INTELLIGENCE UPLINK</div>
        </div>

        <div className="sidebar-section">
          <div className="sidebar-section-title">Primary Intelligence</div>
          <div 
            className={`sidebar-item ${activeView === 'command' ? 'active' : ''}`}
            onClick={() => setActiveView('command')}
          >
            <span>🛰️</span> {isCommander ? 'TACTICAL ACQUISITION' : 'MILITARY COMMAND'}
          </div>
          
          {isCommander && (
            <>
              <div 
                className={`sidebar-item ${activeView === 'vegetation' ? 'active' : ''}`}
                onClick={() => setActiveView('vegetation')}
              >
                <span>🌿</span> VEGETATION ANALYSIS
              </div>
              <div 
                className={`sidebar-item ${activeView === 'water' ? 'active' : ''}`}
                onClick={() => setActiveView('water')}
              >
                <span>🌊</span> HYDROLOGICAL ANALYSIS
              </div>
              <div 
                className={`sidebar-item ${activeView === 'night' ? 'active' : ''}`}
                onClick={() => setActiveView('night')}
              >
                <span>🌙</span> NIGHT-VISION METRICS
              </div>
              <div 
                className={`sidebar-item ${activeView === 'analytics' ? 'active' : ''}`}
                onClick={() => setActiveView('analytics')}
              >
                <span>📊</span> OVERALL ANALYTICS
              </div>
            </>
          )}
        </div>

        {activeView !== 'analytics' && isCommander && (
          <div className="sidebar-section">
            <div className="sidebar-section-title">Geospatial Sectors</div>
            <div style={{ maxHeight: '200px', overflowY: 'auto' }}>
              {Object.keys(regionsData).map((region) => (
                  <div key={region} className={`sidebar-item ${selectedRegion === region ? 'active' : ''}`} onClick={() => setSelectedRegion(region)}>
                    <span style={{ fontSize: '0.7rem' }}>◈</span>
                    <span style={{ flex: 1, fontSize: '0.7rem' }}>{region.split('-')[0]}</span>
                  </div>
              ))}
            </div>
          </div>
        )}

        <div style={{ padding: '1rem', marginTop: 'auto' }}>
           <div className="sidebar-section-title" style={{ marginBottom: '0.8rem' }}>LIVE SECTOR HEALTH</div>
           <EnvironmentalMiniBoard 
              metrics={lastScanResult?.environmental_assessment} 
              criticality={lastScanResult?.criticality_score || 0} 
           />
           <div style={{ marginTop: '1rem' }}>
              <SatelliteMap selectedRegion={selectedRegion} />
           </div>
        </div>

        <div className="sidebar-user">
          <div className="sidebar-user-avatar">{isCommander ? '⬡' : '★'}</div>
          <div className="sidebar-user-info">
            <div className="user-name">{user.name}</div>
            <div className="user-role">{user.rank} · {user.clearance}</div>
          </div>
          <button className="sidebar-logout" onClick={handleLogout} title="Logout">⏻</button>
        </div>
      </aside>

      {/* Main Content */}
      <div className="main-content">
        <header className="top-header">
          <div className="header-left">
            <div className="header-breadcrumb">
              OVERWATCH / <span>
                {activeView === 'analytics' ? 'OVERALL ANALYSIS' : 
                 activeView === 'vegetation' ? 'VEGETATION INTELLIGENCE' :
                 activeView === 'water' ? 'HYDROLOGICAL INTELLIGENCE' :
                 activeView === 'night' ? 'NIGHT-VISION INTELLIGENCE' :
                 (isCommander ? selectedRegion.toUpperCase() : 'BATTLESPACE MANAGEMENT')}
              </span>
            </div>
          </div>
          <div className="header-right">
            <div style={{ display: 'flex', gap: '0.5rem', marginRight: '1rem', borderRight: '1px solid var(--border)', paddingRight: '1rem' }}>
               <button onClick={() => setVoiceEnabled(!voiceEnabled)} style={{ background: 'transparent', border: 'none', color: voiceEnabled ? 'var(--cyan)' : 'var(--text-dim)', cursor: 'pointer', fontSize: '1.1rem' }} title="Toggle AI Oracle">
                 {voiceEnabled ? '🔊' : '🔈'}
               </button>
            </div>
            
            {activeView === 'command' && (
              <>
                <div style={{ display: 'flex', gap: '0.5rem', background: 'var(--bg-tertiary)', padding: '0.2rem', borderRadius: '4px', border: '1px solid var(--border)' }}>
                   {['optical', 'thermal', 'radar'].map(m => (
                     <button key={m} onClick={() => setSensorMode(m)} style={{ padding: '0.3rem 0.6rem', fontSize: '0.65rem', border: 'none', borderRadius: '2px', background: sensorMode === m ? 'var(--cyan)' : 'transparent', color: sensorMode === m ? '#000' : 'var(--text-secondary)', cursor: 'pointer', fontFamily: 'var(--font-mono)', textTransform: 'uppercase' }}>{m}</button>
                   ))}
                </div>

                <select value={weatherMode} onChange={(e) => setWeatherMode(e.target.value)} style={{ padding: '0.4rem', fontSize: '0.7rem', background: 'var(--bg-primary)', color: 'var(--text-primary)', border: '1px solid var(--border)', borderRadius: '4px', fontFamily: 'var(--font-mono)' }}>
                   <option value="clear">☀️ CLEAR</option>
                   <option value="rain">⛈️ PRECIPITATION</option>
                   <option value="sand">🌪️ SANDSTORM</option>
                </select>
              </>
            )}

            <ThemeToggle />
            <div className="header-clock">{clock}</div>
          </div>
        </header>

        <div className="page-content" style={{ display: 'grid', gridTemplateColumns: activeView === 'analytics' ? '1fr' : 'minmax(0, 1fr) 300px', gap: '20px' }}>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
               {activeView === 'analytics' ? (
                 <AnalysisDashboard lastScanResult={lastScanResult} selectedRegion={selectedRegion} regionsData={regionsData} />
               ) : activeView === 'vegetation' || activeView === 'water' || activeView === 'night' ? (
                 <ThematicAnalysisPage activeView={activeView} lastScanResult={lastScanResult} selectedRegion={selectedRegion} />
               ) : (
                  isCommander ? (
                    <ChangeDetectionPanel 
                        selectedRegion={selectedRegion} 
                        regionData={regionsData[selectedRegion]} 
                        setEscalationLog={setEscalationLog}
                        weatherMode={weatherMode}
                        sensorMode={sensorMode}
                        onResult={(res) => setLastScanResult(res)}
                    />
                ) : (
                    <OfficerView escalationLog={escalationLog} setEscalationLog={setEscalationLog} lastScanResult={lastScanResult} />
                )
               )}
            </div>

            {activeView !== 'analytics' && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
                  <TacticalChat userRole={user.role} />
                  {!isCommander && <div style={{ flex: 1 }}><AssetManager /></div>}
              </div>
            )}
        </div>
      </div>
    </div>
  );
}
