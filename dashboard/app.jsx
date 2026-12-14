const { useState, useEffect, useRef, createContext, useContext } = React;

// ==========================================
// 1. High-Precision Inline SVG Icons
// ==========================================
const IconBase = ({ children, size = 18, color = "currentColor", style = {} }) => (
  <svg 
    width={size} 
    height={size} 
    viewBox="0 0 24 24" 
    fill="none" 
    stroke={color} 
    strokeWidth="2" 
    strokeLinecap="round" 
    strokeLinejoin="round" 
    style={{ verticalAlign: 'middle', display: 'inline-block', ...style }}
  >
    {children}
  </svg>
);

const ShieldCheck = (props) => (
  <IconBase {...props}><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/></IconBase>
);
const ShieldAlert = (props) => (
  <IconBase {...props}><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></IconBase>
);
const ExternalLink = (props) => (
  <IconBase {...props}>
    <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6" />
    <polyline points="15 3 21 3 21 9" />
    <line x1="10" y1="14" x2="21" y2="3" />
  </IconBase>
);
const Activity = (props) => (
  <IconBase {...props}><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></IconBase>
);
const Network = (props) => (
  <IconBase {...props}><rect x="16" y="16" width="6" height="6" rx="1"/><rect x="2" y="16" width="6" height="6" rx="1"/><rect x="9" y="2" width="6" height="6" rx="1"/><path d="M5 16v-3a1 1 0 0 1 1-1h12a1 1 0 0 1 1 1v3"/><line x1="12" y1="12" x2="12" y2="8"/></IconBase>
);
const Laptop = (props) => (
  <IconBase {...props}><path d="M20 16V7a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v9m16 0H4m16 0 1.28 2.55a1 1 0 0 1-.9 1.45H3.62a1 1 0 0 1-.9-1.45L4 16"/></IconBase>
);
const Sliders = (props) => (
  <IconBase {...props}><line x1="4" y1="21" x2="4" y2="14"/><line x1="4" y1="10" x2="4" y2="3"/><line x1="12" y1="21" x2="12" y2="12"/><line x1="12" y1="8" x2="12" y2="3"/><line x1="20" y1="21" x2="20" y2="16"/><line x1="20" y1="12" x2="20" y2="3"/><line x1="1" y1="14" x2="7" y2="14"/><line x1="9" y1="8" x2="15" y2="8"/><line x1="17" y1="16" x2="23" y2="16"/></IconBase>
);
const FileText = (props) => (
  <IconBase {...props}><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/><polyline points="10 9 9 9 8 9"/></IconBase>
);
const TerminalIcon = (props) => (
  <IconBase {...props}><polyline points="4 17 10 11 4 5"/><line x1="12" y1="19" x2="20" y2="19"/></IconBase>
);
const AlertTriangle = (props) => (
  <IconBase {...props}><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></IconBase>
);
const CheckCircle2 = (props) => (
  <IconBase {...props}><circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/></IconBase>
);
const XCircle = (props) => (
  <IconBase {...props}><circle cx="12" cy="12" r="10"/><line x1="15" y1="9" x2="9" y2="15"/><line x1="9" y1="9" x2="15" y2="15"/></IconBase>
);
const Users = (props) => (
  <IconBase {...props}><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></IconBase>
);
const Clock = (props) => (
  <IconBase {...props}><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></IconBase>
);
const AlertOctagon = (props) => (
  <IconBase {...props}><polygon points="7.86 2 16.14 2 22 7.86 22 16.14 16.14 22 7.86 22 2 16.14 2 7.86 7.86 2"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></IconBase>
);
const Lock = (props) => (
  <IconBase {...props}><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></IconBase>
);
const Database = (props) => (
  <IconBase {...props}><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/></IconBase>
);
const Server = (props) => (
  <IconBase {...props}><rect x="2" y="2" width="20" height="8" rx="2" ry="2"/><rect x="2" y="14" width="20" height="8" rx="2" ry="2"/><line x1="6" y1="6" x2="6.01" y2="6"/><line x1="6" y1="18" x2="6.01" y2="18"/></IconBase>
);
const Globe = (props) => (
  <IconBase {...props}><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></IconBase>
);
const Key = (props) => (
  <IconBase {...props}><circle cx="7.5" cy="15.5" r="5.5"/><path d="m21 2-9.6 9.6"/><path d="m15.5 7.5 3 3L22 7l-3-3"/></IconBase>
);
const Play = (props) => (
  <IconBase {...props}><polygon points="5 3 19 12 5 21 5 3"/></IconBase>
);
const RefreshCw = (props) => (
  <IconBase {...props}><path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/><path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"/><path d="M3 21v-5h5"/></IconBase>
);
const Download = (props) => (
  <IconBase {...props}><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></IconBase>
);
const Printer = (props) => (
  <IconBase {...props}><polyline points="6 9 6 2 18 2 18 9"/><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="8"/></IconBase>
);
const Award = (props) => (
  <IconBase {...props}><circle cx="12" cy="8" r="7"/><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"/></IconBase>
);
const Zap = (props) => (
  <IconBase {...props}><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></IconBase>
);
const ArrowRight = (props) => (
  <IconBase {...props}><line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/></IconBase>
);
const TrendingDown = (props) => (
  <IconBase {...props}><polyline points="23 18 13.5 8.5 8.5 13.5 1 6"/><polyline points="17 18 23 18 23 12"/></IconBase>
);
const Plus = (props) => (
  <IconBase {...props}><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></IconBase>
);
const Check = (props) => (
  <IconBase {...props}><polyline points="20 6 9 17 4 12"/></IconBase>
);
const Cpu = (props) => (
  <IconBase {...props}><rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><line x1="9" y1="1" x2="9" y2="4"/><line x1="15" y1="1" x2="15" y2="4"/><line x1="9" y1="20" x2="9" y2="23"/><line x1="15" y1="20" x2="15" y2="23"/><line x1="20" y1="9" x2="23" y2="9"/><line x1="20" y1="14" x2="23" y2="14"/><line x1="1" y1="9" x2="4" y2="9"/><line x1="1" y1="14" x2="4" y2="14"/></IconBase>
);
const Flame = (props) => (
  <IconBase {...props}><path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z"/></IconBase>
);

// ==========================================
// 2. Global State Context
// ==========================================
const ZtnaContext = createContext();

const ZtnaProvider = ({ children }) => {
  const [connected, setConnected] = useState(false);
  const [stats, setStats] = useState({
    total_requests: 0,
    allowed_requests: 0,
    blocked_attacks: 0,
    active_sessions: 0,
    avg_trust_score: 100.0,
    active_alerts_count: 0,
    quarantined_count: 0
  });
  const [auditLogs, setAuditLogs] = useState([]);
  const [activeSessions, setActiveSessions] = useState([]);
  const [threatAlerts, setThreatAlerts] = useState([]);
  const [trafficFlows, setTrafficFlows] = useState([]);
  const [policies, setPolicies] = useState([]);
  const [quarantined, setQuarantined] = useState({ ips: [], devices: [] });
  const [scenarioRunning, setScenarioRunning] = useState(false);
  const [lastScenarioResult, setLastScenarioResult] = useState(null);
  
  const wsRef = useRef(null);

  const fetchAllInitialData = async () => {
    try {
      const statsRes = await fetch('/api/telemetry/stats');
      if (statsRes.ok) setStats(await statsRes.json());

      const logsRes = await fetch('/api/audit/logs?limit=30');
      if (logsRes.ok) setAuditLogs(await logsRes.json());

      const sessRes = await fetch('/api/auth/sessions');
      if (sessRes.ok) setActiveSessions(await sessRes.json());

      const alertsRes = await fetch('/api/siem/alerts?limit=20');
      if (alertsRes.ok) setThreatAlerts(await alertsRes.json());

      const flowsRes = await fetch('/api/network/flows?limit=30');
      if (flowsRes.ok) setTrafficFlows(await flowsRes.json());

      const polRes = await fetch('/api/policies');
      if (polRes.ok) setPolicies(await polRes.json());

      const qRes = await fetch('/api/siem/quarantined');
      if (qRes.ok) setQuarantined(await qRes.json());
    } catch (err) {
      console.warn("REST load error:", err);
    }
  };

  useEffect(() => {
    fetchAllInitialData();

    const connectWs = () => {
      try {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.host}/ws/telemetry`;
        const ws = new WebSocket(wsUrl);
        wsRef.current = ws;

        ws.onopen = () => setConnected(true);
        ws.onmessage = (event) => {
          try {
            const msg = JSON.parse(event.data);
            if (msg.type === "INITIAL_SNAPSHOT") {
              if (msg.payload.stats) setStats(msg.payload.stats);
              if (msg.payload.recent_logs) setAuditLogs(msg.payload.recent_logs);
              if (msg.payload.active_sessions) setActiveSessions(msg.payload.active_sessions);
              if (msg.payload.recent_alerts) setThreatAlerts(msg.payload.recent_alerts);
              if (msg.payload.traffic_flows) setTrafficFlows(msg.payload.traffic_flows);
            } else if (msg.type === "AUDIT_EVENT") {
              setAuditLogs(prev => [msg.payload, ...prev.slice(0, 49)]);
              setStats(prev => ({
                ...prev,
                total_requests: prev.total_requests + 1,
                allowed_requests: msg.payload.decision === "ALLOW" ? prev.allowed_requests + 1 : prev.allowed_requests,
                blocked_attacks: msg.payload.decision !== "ALLOW" ? prev.blocked_attacks + 1 : prev.blocked_attacks
              }));
            } else if (msg.type === "TRAFFIC_FLOW") {
              setTrafficFlows(prev => [msg.payload, ...prev.slice(0, 49)]);
            } else if (msg.type === "THREAT_ALERT") {
              setThreatAlerts(prev => [msg.payload, ...prev]);
              setStats(prev => ({ ...prev, active_alerts_count: prev.active_alerts_count + 1 }));
            } else if (msg.type === "SESSIONS_UPDATED") {
              setActiveSessions(msg.payload);
              setStats(prev => ({ ...prev, active_sessions: msg.payload.length }));
            } else if (msg.type === "POLICIES_UPDATED") {
              setPolicies(msg.payload);
            } else if (msg.type === "SCENARIO_EXECUTED") {
              setLastScenarioResult(msg.payload);
            } else if (msg.type === "STATS_UPDATED") {
              setStats(msg.payload);
            }
          } catch (e) {
            console.error("WS error", e);
          }
        };
        ws.onclose = () => {
          setConnected(false);
          setTimeout(connectWs, 3000);
        };
      } catch (err) {
        setConnected(false);
        setTimeout(connectWs, 3000);
      }
    };

    connectWs();
    const interval = setInterval(fetchAllInitialData, 8000);
    return () => clearInterval(interval);
  }, []);

  const runScenario = async (scenarioId, targetUsername = null) => {
    setScenarioRunning(true);
    setLastScenarioResult(null);
    try {
      const url = targetUsername 
        ? `/api/simulator/run/${scenarioId}?username=${encodeURIComponent(targetUsername)}`
        : `/api/simulator/run/${scenarioId}`;
      const res = await fetch(url, { method: 'POST' });
      const data = await res.json();
      setLastScenarioResult(data);
      await fetchAllInitialData();
      return data;
    } catch (err) {
      console.error(err);
    } finally {
      setScenarioRunning(false);
    }
  };

  const clearQuarantine = async (entity) => {
    try {
      await fetch(`/api/siem/clear-quarantine?entity=${encodeURIComponent(entity)}`, { method: 'POST' });
      await fetchAllInitialData();
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <ZtnaContext.Provider
      value={{
        connected,
        stats,
        auditLogs,
        activeSessions,
        threatAlerts,
        trafficFlows,
        policies,
        quarantined,
        scenarioRunning,
        lastScenarioResult,
        runScenario,
        clearQuarantine,
        refreshData: fetchAllInitialData
      }}
    >
      {children}
    </ZtnaContext.Provider>
  );
};

const useZtna = () => useContext(ZtnaContext);

// ==========================================
// 3. Sub-Components
// ==========================================

// Navigation Sidebar
function Sidebar({ activeTab, setActiveTab }) {
  const { stats } = useZtna();
  const navItems = [
    { id: 'overview', label: 'SOC Live Overview', icon: Activity },
    { id: 'topology', label: 'Micro-Segmentation', icon: Network, badge: stats.blocked_attacks > 0 ? stats.blocked_attacks : null },
    { id: 'auth_posture', label: 'Continuous Auth & Posture', icon: Laptop, badge: stats.active_sessions > 0 ? stats.active_sessions : null },
    { id: 'simulator', label: 'Threat & Access Simulator', icon: TerminalIcon },
    { id: 'policies', label: 'Zero Trust Policy Engine', icon: Sliders },
    { id: 'reports', label: 'Compliance & Audit', icon: FileText }
  ];

  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <div className="logo-icon-wrapper">
          <ShieldCheck size={18} color="var(--accent-cyan)" />
        </div>
        <div className="logo-text">
          <h1>ZTNA SENTINEL</h1>
          <p>Zero Trust Controller</p>
        </div>
      </div>

      <nav className="nav-menu">
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = activeTab === item.id;
          return (
            <div
              key={item.id}
              className={`nav-item ${isActive ? 'active' : ''}`}
              onClick={() => setActiveTab(item.id)}
            >
              <Icon size={16} color={isActive ? 'var(--text-cyan)' : 'var(--text-dim)'} />
              <span style={{ flex: 1 }}>{item.label}</span>
              {item.badge && (
                <span style={{
                  fontSize: '0.66rem',
                  padding: '1px 6px',
                  borderRadius: '9999px',
                  background: item.id === 'topology' ? 'rgba(244, 63, 94, 0.15)' : 'rgba(56, 189, 248, 0.15)',
                  color: item.id === 'topology' ? '#fb7185' : '#38bdf8',
                  fontWeight: 600
                }}>
                  {item.badge}
                </span>
              )}
            </div>
          );
        })}
      </nav>

      <div style={{
        padding: '14px 16px',
        borderTop: '1px solid var(--border-subtle)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between'
      }}>
        <span style={{ fontSize: '0.72rem', color: 'var(--text-dim)', display: 'flex', alignItems: 'center', gap: '6px' }}>
          <span style={{ width: '6px', height: '6px', borderRadius: '50%', background: '#10b981', display: 'inline-block' }}></span>
          Controller Operational
        </span>
        <span style={{ fontSize: '0.68rem', color: 'var(--text-dim)' }}>v2.4 NIST</span>
      </div>
    </aside>
  );
}

// Topbar Header
function Topbar({ activeTab, onSwitchView }) {
  const { connected, refreshData } = useZtna();
  const titles = {
    overview: 'Security Operations Center (SOC) Live Telemetry',
    topology: 'Software-Defined Micro-Segmentation Network Topology',
    auth_posture: 'Continuous Authentication & Endpoint Posture Assessment',
    simulator: 'Zero Trust Threat & Access Simulator',
    policies: 'Attribute-Based Access Control (ABAC) Policy Decision Engine',
    reports: 'NIST SP 800-207 Zero Trust Security & Performance Audit'
  };

  return (
    <header className="topbar">
      <div className="topbar-left">
        <h2 className="page-title">{titles[activeTab] || 'ZTNA Sentinel'}</h2>
        <div className="live-badge">
          <div className="live-pulse" />
          <span>{connected ? 'LIVE STREAM' : 'POLLING ACTIVE'}</span>
        </div>
      </div>

      <div className="topbar-right">
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '6px',
          background: 'rgba(255,255,255,0.03)',
          border: '1px solid var(--border-subtle)',
          padding: '5px 10px',
          borderRadius: 'var(--radius-sm)',
          fontSize: '0.76rem',
          color: 'var(--text-muted)'
        }}>
          <Lock size={12} color="#10b981" />
          <span>PDP Gateway: <strong style={{ color: '#fff' }}>Enforced</strong></span>
        </div>

        <button className="btn-secondary" onClick={refreshData} title="Refresh Telemetry Snapshot">
          <RefreshCw size={12} />
          <span>Sync</span>
        </button>

        <button 
          className="btn-secondary" 
          onClick={onSwitchView}
          style={{ borderColor: 'rgba(56, 189, 248, 0.3)', color: 'var(--text-cyan)' }}
          title="Open Corporate Banking Portal"
        >
          <ExternalLink size={12} />
          <span>Bank Portal</span>
        </button>

        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', paddingLeft: '8px', borderLeft: '1px solid var(--border-subtle)' }}>
          <div style={{
            width: '26px',
            height: '26px',
            borderRadius: '50%',
            background: 'linear-gradient(135deg, #0284c7, #2563eb)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontWeight: 700,
            fontSize: '0.72rem',
            color: '#fff'
          }}>
            SA
          </div>
          <span style={{ fontSize: '0.78rem', fontWeight: 600, color: 'var(--text-main)' }}>SecOps Admin</span>
        </div>
      </div>
    </header>
  );
}

// Centralized illustrative demo data for SOC Overview (matches docs/ai-context/SOC_OVERVIEW_DEMO_DATA.json)
const SOC_OVERVIEW_DEMO_DATA = {
  kpis: {
    time_window: 'Last 24 hours (demo)',
    total_requests: 12840,
    allowed_requests: 12104,
    blocked_requests: 736,
    active_sessions: 128,
    average_trust_score: 86.4,
    request_allow_rate_percent: 94.27,
    request_block_rate_percent: 5.73,
  },
  trust_score_history: [
    { label: '09:00', score: 91.2 },
    { label: '10:00', score: 90.4 },
    { label: '11:00', score: 89.8 },
    { label: '12:00', score: 87.6 },
    { label: '13:00', score: 88.9 },
    { label: '14:00', score: 86.7 },
    { label: '15:00', score: 84.3 },
    { label: '16:00', score: 85.8 },
    { label: '17:00', score: 87.1 },
    { label: '18:00', score: 86.2 },
    { label: '19:00', score: 88.0 },
    { label: '20:00', score: 86.4 },
  ],
  traffic_history: {
    time_window: 'Selected 8-hour sample (demo)',
    buckets: [
      { label: '13:00', allowed: 397, blocked: 23, total: 420 },
      { label: '14:00', allowed: 451, blocked: 29, total: 480 },
      { label: '15:00', allowed: 579, blocked: 31, total: 610 },
      { label: '16:00', allowed: 682, blocked: 38, total: 720 },
      { label: '17:00', allowed: 651, blocked: 39, total: 690 },
      { label: '18:00', allowed: 550, blocked: 30, total: 580 },
      { label: '19:00', allowed: 402, blocked: 28, total: 430 },
      { label: '20:00', allowed: 328, blocked: 22, total: 350 },
    ],
    sample_totals: { allowed: 4040, blocked: 240, total: 4280 },
  },
  threat_severity: {
    total_alerts: 200,
    items: [
      { key: 'critical', label: 'Critical', count: 8, pct: 4, color: '#ef4444' },
      { key: 'high', label: 'High', count: 27, pct: 13.5, color: '#f97316' },
      { key: 'medium', label: 'Medium', count: 61, pct: 30.5, color: '#fbbf24' },
      { key: 'low', label: 'Low', count: 104, pct: 52, color: '#38bdf8' },
    ],
  },
  recent_activity: [
    { id: 'DEMO-EVT-001', time: '20:41:08', user: 'alice_admin', source_ip: '192.0.2.24', resource: 'Admin Control Plane', action: 'GET /api/protected/admin/cluster-health', decision: 'ALLOW', trust_score: 98.2 },
    { id: 'DEMO-EVT-002', time: '20:39:52', user: 'bob_finance', source_ip: '198.51.100.42', resource: 'Finance Accounts', action: 'GET /api/protected/finance/accounts', decision: 'ALLOW', trust_score: 91.6 },
    { id: 'DEMO-EVT-003', time: '20:37:14', user: 'dave_dev', source_ip: '203.0.113.17', resource: 'Finance Database', action: 'TCP connection attempt :5432', decision: 'DENY', trust_score: 42.8 },
    { id: 'DEMO-EVT-004', time: '20:34:06', user: 'carol_hr', source_ip: '192.0.2.81', resource: 'HR Payroll', action: 'GET /api/protected/hr/payroll', decision: 'STEP_UP_MFA', trust_score: 68.5 },
    { id: 'DEMO-EVT-005', time: '20:31:49', user: 'mallory_attacker', source_ip: '203.0.113.91', resource: 'Corporate Network', action: 'Repeated authentication failures', decision: 'QUARANTINE', trust_score: 12.0 },
    { id: 'DEMO-EVT-006', time: '20:28:33', user: 'bob_finance', source_ip: '198.51.100.42', resource: 'Finance Wire Transfer', action: 'POST /api/protected/finance/transfer', decision: 'STEP_UP_MFA', trust_score: 74.1 },
    { id: 'DEMO-EVT-007', time: '20:25:17', user: 'alice_admin', source_ip: '192.0.2.24', resource: 'Policy Service', action: 'GET /api/policies', decision: 'ALLOW', trust_score: 96.7 },
    { id: 'DEMO-EVT-008', time: '20:21:42', user: 'unknown', source_ip: '203.0.113.204', resource: 'Admin Control Plane', action: 'Unauthenticated access attempt', decision: 'DENY', trust_score: 0 },
  ],
};

// Tab 1: SOC Overview (Demo Shell)
function SocOverview({ setActiveTab }) {
  const { kpis, trust_score_history, traffic_history, threat_severity, recent_activity } = SOC_OVERVIEW_DEMO_DATA;
  const renderDecisionBadge = (decision) => {
    switch (decision) {
      case 'ALLOW':
        return <span className="badge badge-allow"><CheckCircle2 size={11} /> ALLOW</span>;
      case 'DENY':
        return <span className="badge badge-deny"><XCircle size={11} /> DENY</span>;
      case 'STEP_UP_MFA':
        return <span className="badge badge-stepup"><Clock size={11} /> STEP_UP_MFA</span>;
      case 'QUARANTINE':
        return <span className="badge badge-quarantine"><AlertOctagon size={11} /> QUARANTINE</span>;
      default:
        return <span className="badge">{decision}</span>;
    }
  };
  const kpiCards = [
    {
      label: 'Total Requests',
      value: kpis.total_requests.toLocaleString(),
      subtext: `${kpis.time_window} · Illustrative`,
      icon: Activity,
      accent: 'orange',
    },
    {
      label: 'Allowed Requests',
      value: kpis.allowed_requests.toLocaleString(),
      subtext: `${kpis.request_allow_rate_percent}% allow rate (demo)`,
      icon: CheckCircle2,
      accent: 'safe',
    },
    {
      label: 'Blocked Requests',
      value: kpis.blocked_requests.toLocaleString(),
      subtext: `${kpis.request_block_rate_percent}% block rate (demo)`,
      icon: ShieldAlert,
      accent: 'danger',
    },
    {
      label: 'Active Sessions',
      value: kpis.active_sessions.toLocaleString(),
      subtext: 'Verified sessions (demo)',
      icon: Users,
      accent: 'orange',
    },
    {
      label: 'Avg Trust Score',
      value: `${kpis.average_trust_score}`,
      unit: '/ 100',
      subtext: 'Illustrative 24h posture',
      icon: ShieldCheck,
      accent: 'safe',
    },
  ];

  return (
    <div className="soc-overview-shell">
      <header className="soc-overview-header">
        <div>
          <div className="soc-overview-title-row">
            <h2 className="soc-overview-title">SOC Security Overview</h2>
            <span className="soc-demo-badge">
              <ShieldCheck size={13} />
              DEMO ENVIRONMENT
            </span>
          </div>
          <p className="soc-overview-subtitle">
            Illustrative Zero Trust Network Access posture, policy decisions, and traffic snapshot. Static demonstration data only.
          </p>
        </div>
      </header>

      <section className="soc-overview-kpis" aria-label="Key Performance Indicators">
        {kpiCards.map((card) => {
          const IconComponent = card.icon;
          return (
            <div key={card.label} className={`soc-bento-card soc-kpi-card soc-kpi-${card.accent}`}>
              <div className="soc-kpi-top">
                <span className="soc-kpi-label">{card.label}</span>
                <span className={`soc-kpi-icon soc-kpi-icon-${card.accent}`}>
                  <IconComponent size={16} />
                </span>
              </div>
              <div className="soc-kpi-value">
                {card.value}
                {card.unit && <span className="soc-kpi-unit"> {card.unit}</span>}
              </div>
              <div className="soc-kpi-subtext">{card.subtext}</div>
            </div>
          );
        })}
      </section>

      <section className="soc-overview-analytics" aria-label="Traffic and Trust Analytics">
        <div className="soc-bento-card">
          <div className="soc-chart-header">
            <div>
              <h3 className="soc-chart-title">Trust Score Trend</h3>
              <p className="soc-chart-subtitle">Illustrative 12-hour sample (demo) · Hover points for values</p>
            </div>
            <div className="soc-chart-legend">
              <span className="soc-legend-item">
                <span className="soc-legend-dot" style={{ background: '#fb923c' }} />
                Avg Trust
              </span>
            </div>
          </div>
          {(() => {
            const w = 520;
            const h = 170;
            const padL = 34;
            const padR = 14;
            const padT = 14;
            const padB = 26;
            const minY = 75;
            const maxY = 100;
            const plotW = w - padL - padR;
            const plotH = h - padT - padB;
            const pts = trust_score_history.map((d, i) => {
              const x = padL + (i / (trust_score_history.length - 1)) * plotW;
              const y = padT + ((maxY - d.score) / (maxY - minY)) * plotH;
              return { ...d, x, y };
            });
            const linePath = pts.map((p, i) => `${i === 0 ? 'M' : 'L'} ${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join(' ');
            const areaPath = `${linePath} L ${pts[pts.length - 1].x.toFixed(1)} ${(padT + plotH).toFixed(1)} L ${pts[0].x.toFixed(1)} ${(padT + plotH).toFixed(1)} Z`;
            return (
              <svg viewBox={`0 0 ${w} ${h}`} className="soc-chart-svg" role="img" aria-label="Trust score trend demo chart">
                <defs>
                  <linearGradient id="socTrustGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#f97316" stopOpacity="0.32" />
                    <stop offset="100%" stopColor="#f97316" stopOpacity="0.02" />
                  </linearGradient>
                </defs>
                {[75, 85, 95, 100].map((tick) => {
                  const ty = padT + ((maxY - tick) / (maxY - minY)) * plotH;
                  return (
                    <g key={tick}>
                      <line x1={padL} y1={ty} x2={w - padR} y2={ty} stroke="rgba(255,255,255,0.07)" strokeDasharray="3 3" />
                      <text x={padL - 6} y={ty + 3} textAnchor="end" fill="#64748b" fontSize="10" fontFamily="JetBrains Mono, monospace">
                        {tick}
                      </text>
                    </g>
                  );
                })}
                <path d={areaPath} fill="url(#socTrustGrad)" />
                <path d={linePath} fill="none" stroke="#f97316" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" />
                {pts.map((p, i) => (
                  <g key={p.label}>
                    <circle cx={p.x} cy={p.y} r="4" fill="#fb923c" stroke="#0f1420" strokeWidth="1.5">
                      <title>{`${p.label} — Trust Score: ${p.score} / 100 (demo)`}</title>
                    </circle>
                    {i % 2 === 0 && (
                      <text x={p.x} y={h - 6} textAnchor="middle" fill="#64748b" fontSize="10" fontFamily="JetBrains Mono, monospace">
                        {p.label}
                      </text>
                    )}
                  </g>
                ))}
              </svg>
            );
          })()}
        </div>

        <div className="soc-bento-card">
          <div className="soc-chart-header">
            <div>
              <h3 className="soc-chart-title">Allowed vs Blocked Traffic</h3>
              <p className="soc-chart-subtitle">
                {traffic_history.time_window} · Sample total: {traffic_history.sample_totals.total.toLocaleString()}
              </p>
            </div>
            <div className="soc-chart-legend">
              <span className="soc-legend-item">
                <span className="soc-legend-dot" style={{ background: '#34d399' }} />
                Allowed ({traffic_history.sample_totals.allowed.toLocaleString()})
              </span>
              <span className="soc-legend-item">
                <span className="soc-legend-dot" style={{ background: '#fb7185' }} />
                Blocked ({traffic_history.sample_totals.blocked.toLocaleString()})
              </span>
            </div>
          </div>
          {(() => {
            const maxTotal = Math.max(...traffic_history.buckets.map((b) => b.total));
            return (
              <div className="soc-traffic-bars" role="img" aria-label="Allowed versus blocked traffic 8-hour demo chart">
                {traffic_history.buckets.map((b) => {
                  const totalPct = (b.total / maxTotal) * 100;
                  const blockedPct = (b.blocked / b.total) * 100;
                  const allowedPct = 100 - blockedPct;
                  return (
                    <div
                      key={b.label}
                      className="soc-traffic-col"
                      title={`${b.label} — Allowed: ${b.allowed}, Blocked: ${b.blocked}, Total: ${b.total} (demo)`}
                    >
                      <div className="soc-traffic-stack" style={{ height: `${Math.max(12, totalPct)}%` }}>
                        <div className="soc-bar-blocked" style={{ height: `${blockedPct}%` }} />
                        <div className="soc-bar-allowed" style={{ height: `${allowedPct}%` }} />
                      </div>
                      <span className="soc-traffic-label">{b.label}</span>
                    </div>
                  );
                })}
              </div>
            );
          })()}
        </div>
      </section>

      <section className="soc-overview-bottom" aria-label="Threat Summary and Recent Activity">
        <div className="soc-bento-card">
          <div className="soc-chart-header" style={{ marginBottom: '6px' }}>
            <div>
              <h3 className="soc-chart-title">Threat Severity Distribution</h3>
              <p className="soc-chart-subtitle">
                {threat_severity.total_alerts} total demo alerts · Illustrative breakdown
              </p>
            </div>
          </div>
          <div className="soc-severity-list">
            {threat_severity.items.map((item) => (
              <div key={item.key} className="soc-severity-row">
                <div className="soc-severity-meta">
                  <span className="soc-severity-name">
                    <span className="soc-legend-dot" style={{ background: item.color }} />
                    {item.label}
                  </span>
                  <span className="soc-severity-counts">
                    {item.count} ({item.pct}%)
                  </span>
                </div>
                <div className="soc-severity-track">
                  <div
                    className="soc-severity-fill"
                    style={{ width: `${item.pct}%`, background: item.color }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="soc-bento-card">
          <div className="soc-chart-header" style={{ marginBottom: '4px' }}>
            <div>
              <h3 className="soc-chart-title">Recent Security Activity</h3>
              <p className="soc-chart-subtitle">
                Illustrative policy decisions (sample RFC 5737 documentation IPs · demo only)
              </p>
            </div>
          </div>
          <div className="soc-table-wrap">
            <table className="soc-activity-table">
              <thead>
                <tr>
                  <th>Time</th>
                  <th>User</th>
                  <th>Source IP</th>
                  <th>Resource / Action</th>
                  <th>Decision</th>
                  <th>Trust</th>
                </tr>
              </thead>
              <tbody>
                {recent_activity.map((evt) => (
                  <tr key={evt.id}>
                    <td className="font-mono" style={{ fontSize: '0.72rem', color: 'var(--text-dim)' }}>
                      {evt.time}
                    </td>
                    <td style={{ fontWeight: 600 }}>{evt.user}</td>
                    <td className="font-mono" style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>
                      {evt.source_ip}
                    </td>
                    <td>
                      <div style={{ fontWeight: 500 }}>{evt.resource}</div>
                      <div className="font-mono" style={{ fontSize: '0.68rem', color: 'var(--text-dim)' }}>
                        {evt.action}
                      </div>
                    </td>
                    <td>{renderDecisionBadge(evt.decision)}</td>
                    <td
                      className="font-mono"
                      style={{
                        fontWeight: 600,
                        fontSize: '0.76rem',
                        color: evt.trust_score >= 80 ? '#34d399' : evt.trust_score >= 60 ? '#fbbf24' : '#fb7185',
                      }}
                    >
                      {evt.trust_score}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </section>
    </div>
  );
}

// Tab 2: Micro-segmentation Topology
function TopologyMap() {
  const { trafficFlows, refreshData } = useZtna();
  const [sourceZone, setSourceZone] = useState('USER_CORPORATE');
  const [destZone, setDestZone] = useState('FINANCE_ZONE');
  const [attachToken, setAttachToken] = useState(false);
  const [simulating, setSimulating] = useState(false);

  const zones = [
    { id: 'DMZ_PUBLIC', name: 'Edge DMZ', subnet: '10.0.1.0/24', icon: Globe, color: '#38bdf8', tier: 'Tier 1' },
    { id: 'USER_CORPORATE', name: 'Corporate Endpoints', subnet: '10.0.2.0/24', icon: Laptop, color: '#818cf8', tier: 'Tier 2' },
    { id: 'HR_ZONE', name: 'HR & Payroll Zone', subnet: '10.0.3.0/24', icon: Database, color: '#34d399', tier: 'Tier 3' },
    { id: 'FINANCE_ZONE', name: 'Treasury & Ledger', subnet: '10.0.4.0/24', icon: Lock, color: '#fbbf24', tier: 'Tier 4' },
    { id: 'ADMIN_CORE', name: 'Admin / K8s Core', subnet: '10.0.5.0/24', icon: Server, color: '#f87171', tier: 'Tier 5' }
  ];

  const handleTestFlow = async () => {
    setSimulating(true);
    try {
      await fetch(`/api/network/simulate-flow?source_zone=${sourceZone}&dest_zone=${destZone}&has_token=${attachToken}&trust_score=${attachToken ? 88.0 : 0.0}`, { method: 'POST' });
      await refreshData();
    } catch (e) {
      console.error(e);
    } finally {
      setSimulating(false);
    }
  };

  return (
    <div style={{ padding: '24px 28px' }}>
      <div className="glass-card" style={{ marginBottom: '22px', borderLeft: '4px solid var(--accent-cyan)' }}>
        <h3 style={{ fontSize: '1rem', fontWeight: 700, color: '#fff', marginBottom: '4px' }}>
          Software-Defined Micro-Segmentation & Lateral Movement Defense
        </h3>
        <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
          Unlike traditional flat corporate networks where an attacker in Workstations can laterally scan Finance and Admin databases, 
          Zero Trust enforces cryptographically verified micro-perimeters around each enterprise tier. 
          Unbrokered lateral movement is automatically blocked.
        </p>
      </div>

      <div className="glass-card" style={{ padding: '28px', marginBottom: '24px', position: 'relative', overflow: 'hidden' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '20px' }}>
          <span style={{ fontSize: '0.82rem', fontWeight: 700, textTransform: 'uppercase', color: 'var(--text-dim)', letterSpacing: '0.05em' }}>
            Enterprise Micro-Segment Architecture
          </span>
          <span className="badge badge-allow">
            <ShieldCheck size={12} /> Software-Defined Perimeters Active
          </span>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: '16px', position: 'relative', zIndex: 2 }}>
          {zones.map(z => {
            const Icon = z.icon;
            const isSource = sourceZone === z.id;
            const isDest = destZone === z.id;
            return (
              <div 
                key={z.id}
                style={{
                  background: isSource ? 'rgba(6, 182, 212, 0.15)' : isDest ? 'rgba(245, 158, 11, 0.15)' : 'rgba(15, 20, 31, 0.7)',
                  border: `1px solid ${isSource ? '#06b6d4' : isDest ? '#f59e0b' : 'rgba(255,255,255,0.08)'}`,
                  borderRadius: '10px',
                  padding: '16px',
                  textAlign: 'center',
                  boxShadow: isSource || isDest ? '0 0 15px rgba(6, 182, 212, 0.2)' : 'none',
                  transition: 'all 0.2s ease'
                }}
              >
                <div style={{
                  width: '38px',
                  height: '38px',
                  borderRadius: '8px',
                  background: `${z.color}20`,
                  color: z.color,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  margin: '0 auto 10px'
                }}>
                  <Icon size={20} />
                </div>
                <div style={{ fontSize: '0.85rem', fontWeight: 700, color: '#fff', marginBottom: '2px' }}>{z.name}</div>
                <div className="font-mono" style={{ fontSize: '0.72rem', color: z.color, marginBottom: '6px' }}>{z.subnet}</div>
                <span style={{ fontSize: '0.68rem', padding: '2px 6px', borderRadius: '4px', background: 'rgba(255,255,255,0.05)', color: 'var(--text-dim)' }}>
                  {z.tier}
                </span>
              </div>
            );
          })}
        </div>

        <div style={{
          marginTop: '22px',
          padding: '14px 20px',
          borderRadius: '8px',
          background: 'rgba(6, 182, 212, 0.08)',
          border: '1px dashed rgba(6, 182, 212, 0.35)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <ShieldCheck size={20} color="#06b6d4" />
            <div>
              <div style={{ fontSize: '0.82rem', fontWeight: 700, color: '#fff' }}>
                ZTNA Policy Enforcement Point (PEP) Gateway Broker
              </div>
              <div style={{ fontSize: '0.72rem', color: 'var(--text-dim)' }}>
                Intercepts all East-West & North-South inter-zone packets â€¢ Requires cryptographically signed ZTNA token
              </div>
            </div>
          </div>
          <span className="badge badge-compliant">100% Brokered</span>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 2fr', gap: '22px' }}>
        <div className="glass-card">
          <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: '#fff', marginBottom: '14px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Play size={16} color="#06b6d4" /> Test Micro-Segment Packet
          </h4>

          <div style={{ marginBottom: '12px' }}>
            <label style={{ fontSize: '0.75rem', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Source Zone</label>
            <select 
              value={sourceZone} 
              onChange={e => setSourceZone(e.target.value)}
              style={{
                width: '100%',
                background: '#090d16',
                border: '1px solid var(--border-subtle)',
                color: '#fff',
                padding: '8px 10px',
                borderRadius: '6px',
                fontSize: '0.82rem'
              }}
            >
              {zones.map(z => (
                <option key={z.id} value={z.id}>{z.name} ({z.subnet})</option>
              ))}
            </select>
          </div>

          <div style={{ marginBottom: '14px' }}>
            <label style={{ fontSize: '0.75rem', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Target Zone</label>
            <select 
              value={destZone} 
              onChange={e => setDestZone(e.target.value)}
              style={{
                width: '100%',
                background: '#090d16',
                border: '1px solid var(--border-subtle)',
                color: '#fff',
                padding: '8px 10px',
                borderRadius: '6px',
                fontSize: '0.82rem'
              }}
            >
              {zones.map(z => (
                <option key={z.id} value={z.id}>{z.name} ({z.subnet})</option>
              ))}
            </select>
          </div>

          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            marginBottom: '16px',
            padding: '10px',
            background: 'rgba(0,0,0,0.2)',
            borderRadius: '6px'
          }}>
            <input 
              type="checkbox" 
              id="tokenToggle" 
              checked={attachToken} 
              onChange={e => setAttachToken(e.target.checked)} 
            />
            <label htmlFor="tokenToggle" style={{ fontSize: '0.78rem', color: 'var(--text-muted)', cursor: 'pointer' }}>
              Attach Validated ZTNA Token (Trust = 88)
            </label>
          </div>

          <button 
            className="btn-primary" 
            onClick={handleTestFlow}
            disabled={simulating}
            style={{ width: '100%', justifyContent: 'center' }}
          >
            {simulating ? 'Evaluating...' : 'Transmit Inter-Zone Packet'}
          </button>
          
          <p style={{ fontSize: '0.72rem', color: 'var(--text-dim)', marginTop: '10px', textAlign: 'center' }}>
            Sending without token simulates lateral traversal attempt.
          </p>
        </div>

        <div className="glass-card">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
            <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: '#fff' }}>
              Real-Time Inter-Zone Traffic Flow Inspector
            </h4>
            <span style={{ fontSize: '0.72rem', color: 'var(--text-dim)' }}>
              {trafficFlows.length} Inspected Flows
            </span>
          </div>

          <div style={{ maxHeight: '360px', overflowY: 'auto' }}>
            <table className="ztna-table">
              <thead>
                <tr>
                  <th>Timestamp</th>
                  <th>Source â†’ Target Zone</th>
                  <th>Target Port</th>
                  <th>Gateway Action</th>
                  <th>Enforcement Rationale</th>
                </tr>
              </thead>
              <tbody>
                {trafficFlows.length === 0 ? (
                  <tr>
                    <td colSpan="5" style={{ textAlign: 'center', padding: '30px', color: 'var(--text-dim)' }}>
                      No traffic flows recorded yet
                    </td>
                  </tr>
                ) : (
                  trafficFlows.map(flow => (
                    <tr key={flow.id}>
                      <td className="font-mono" style={{ fontSize: '0.72rem', color: 'var(--text-dim)' }}>
                        {new Date(flow.timestamp * 1000).toLocaleTimeString()}
                      </td>
                      <td style={{ fontSize: '0.78rem' }}>
                        <span style={{ color: '#fff', fontWeight: 600 }}>{flow.source_zone}</span>
                        <ArrowRight size={11} style={{ margin: '0 5px', color: 'var(--text-dim)', verticalAlign: 'middle' }} />
                        <span style={{ color: 'var(--text-cyan)', fontWeight: 600 }}>{flow.dest_zone}</span>
                      </td>
                      <td className="font-mono" style={{ fontSize: '0.75rem' }}>
                        :{flow.port}
                      </td>
                      <td>
                        {flow.allowed ? (
                          <span className="badge badge-allow">FORWARDED</span>
                        ) : (
                          <span className="badge badge-deny">BLOCKED LATERAL</span>
                        )}
                      </td>
                      <td style={{ fontSize: '0.75rem', maxWidth: '260px' }}>
                        {flow.reason}
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}

// Tab 3: Continuous Auth & Posture Monitor
function ContinuousAuthMonitor() {
  const { activeSessions, refreshData } = useZtna();
  const [selectedSession, setSelectedSession] = useState(null);
  const [mfaCode, setMfaCode] = useState('');
  const [mfaSuccessMsg, setMfaSuccessMsg] = useState('');

  const currentSelected = selectedSession || activeSessions[0] || null;

  const handleVerifyMfa = async () => {
    if (!currentSelected) return;
    try {
      const res = await fetch('/api/auth/mfa/verify', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          username: currentSelected.username,
          mfa_code: mfaCode || '123456',
          session_id: currentSelected.session_id
        })
      });
      const data = await res.json();
      if (res.ok) {
        setMfaSuccessMsg(`Verified! Trust elevated to ${data.elevated_trust_score}`);
        await refreshData();
        setTimeout(() => setMfaSuccessMsg(''), 4000);
      } else {
        alert(data.detail || 'MFA Verification failed');
      }
    } catch (e) {
      console.error(e);
    }
  };

  return (
    <div style={{ padding: '24px 28px' }}>
      <div className="glass-card" style={{ marginBottom: '22px', borderLeft: '4px solid #8b5cf6' }}>
        <h3 style={{ fontSize: '1rem', fontWeight: 700, color: '#fff', marginBottom: '4px' }}>
          Continuous Authentication & Dynamic Trust Decay Monitor
        </h3>
        <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
          Zero Trust rejects static 8-hour sessions. As a user session sits idle, trust decays continuously. 
          If trust drops below sensitive thresholds, step-up MFA or re-verification is enforced automatically on the next access request.
        </p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 1fr', gap: '22px' }}>
        <div className="glass-card">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
            <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: '#fff', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <ShieldCheck size={18} color="#06b6d4" /> Active Authenticated Sessions
            </h4>
            <span style={{ fontSize: '0.72rem', color: 'var(--text-dim)' }}>
              {activeSessions.length} Active Sessions
            </span>
          </div>

          <div style={{ maxHeight: '420px', overflowY: 'auto' }}>
            <table className="ztna-table">
              <thead>
                <tr>
                  <th>Identity</th>
                  <th>Hardware Device</th>
                  <th>Dynamic Trust</th>
                  <th>MFA State</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {activeSessions.length === 0 ? (
                  <tr>
                    <td colSpan="5" style={{ textAlign: 'center', padding: '30px', color: 'var(--text-dim)' }}>
                      No active sessions currently authenticated
                    </td>
                  </tr>
                ) : (
                  activeSessions.map(sess => {
                    const isSelected = currentSelected && currentSelected.session_id === sess.session_id;
                    return (
                      <tr 
                        key={sess.session_id}
                        onClick={() => setSelectedSession(sess)}
                        style={{
                          background: isSelected ? 'rgba(6, 182, 212, 0.08)' : 'transparent',
                          cursor: 'pointer'
                        }}
                      >
                        <td>
                          <div style={{ fontWeight: 600, color: '#fff' }}>{sess.username}</div>
                          <div style={{ fontSize: '0.7rem', color: 'var(--text-dim)' }}>{sess.role}</div>
                        </td>
                        <td className="font-mono" style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                          {sess.device_id}
                        </td>
                        <td>
                          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                            <span style={{
                              fontWeight: 800,
                              color: sess.current_trust_score >= 80 ? '#34d399' : sess.current_trust_score >= 60 ? '#fbbf24' : '#f87171'
                            }}>
                              {sess.current_trust_score}
                            </span>
                            <TrendingDown size={12} color="var(--text-dim)" />
                          </div>
                        </td>
                        <td>
                          {sess.mfa_verified ? (
                            <span className="badge badge-compliant">VERIFIED</span>
                          ) : (
                            <span className="badge badge-stepup">REQUIRED</span>
                          )}
                        </td>
                        <td>
                          <button 
                            className="btn-secondary" 
                            style={{ padding: '4px 8px', fontSize: '0.72rem' }}
                            onClick={(e) => {
                              e.stopPropagation();
                              setSelectedSession(sess);
                            }}
                          >
                            Inspect
                          </button>
                        </td>
                      </tr>
                    );
                  })
                )}
              </tbody>
            </table>
          </div>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '18px' }}>
          {currentSelected ? (
            <div className="glass-card">
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
                <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: '#fff' }}>
                  Endpoint Posture Assessment
                </h4>
                <span className="badge badge-compliant">Hardware Bound</span>
              </div>

              <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '16px', padding: '12px', background: 'rgba(0,0,0,0.2)', borderRadius: '8px' }}>
                <div style={{ width: '40px', height: '40px', borderRadius: '8px', background: 'rgba(6, 182, 212, 0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#06b6d4' }}>
                  <Laptop size={22} />
                </div>
                <div>
                  <div style={{ fontWeight: 700, color: '#fff', fontSize: '0.88rem' }}>{currentSelected.device_id}</div>
                  <div style={{ fontSize: '0.72rem', color: 'var(--text-dim)' }}>Bound to: {currentSelected.username} ({currentSelected.role})</div>
                </div>
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', marginBottom: '18px' }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontSize: '0.8rem', padding: '6px 10px', background: 'rgba(255,255,255,0.02)', borderRadius: '6px' }}>
                  <span style={{ color: 'var(--text-muted)' }}>Disk Encryption (BitLocker / FileVault)</span>
                  <span style={{ color: '#34d399', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '4px' }}>
                    <CheckCircle2 size={13} /> Active
                  </span>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontSize: '0.8rem', padding: '6px 10px', background: 'rgba(255,255,255,0.02)', borderRadius: '6px' }}>
                  <span style={{ color: 'var(--text-muted)' }}>Antivirus & EDR Agent</span>
                  <span style={{ color: '#34d399', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '4px' }}>
                    <CheckCircle2 size={13} /> Running
                  </span>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontSize: '0.8rem', padding: '6px 10px', background: 'rgba(255,255,255,0.02)', borderRadius: '6px' }}>
                  <span style={{ color: 'var(--text-muted)' }}>Host Firewall</span>
                  <span style={{ color: '#34d399', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '4px' }}>
                    <CheckCircle2 size={13} /> Enforced
                  </span>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontSize: '0.8rem', padding: '6px 10px', background: 'rgba(255,255,255,0.02)', borderRadius: '6px' }}>
                  <span style={{ color: 'var(--text-muted)' }}>Enterprise MDM Managed</span>
                  <span style={{ color: '#34d399', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '4px' }}>
                    <CheckCircle2 size={13} /> Enrolled
                  </span>
                </div>
              </div>

              <div style={{
                padding: '14px',
                background: 'rgba(6, 182, 212, 0.05)',
                border: '1px solid rgba(6, 182, 212, 0.25)',
                borderRadius: '8px'
              }}>
                <div style={{ fontSize: '0.82rem', fontWeight: 700, color: '#fff', marginBottom: '4px', display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <Key size={14} color="#06b6d4" /> Step-Up Multi-Factor Verification
                </div>
                <div style={{ fontSize: '0.72rem', color: 'var(--text-dim)', marginBottom: '10px' }}>
                  Re-elevate trust score for access to Tier 4/5 sensitive workloads.
                </div>
                
                <div style={{ display: 'flex', gap: '8px' }}>
                  <input 
                    type="text" 
                    placeholder="Enter code: 123456" 
                    value={mfaCode}
                    onChange={e => setMfaCode(e.target.value)}
                    style={{
                      flex: 1,
                      background: '#090d16',
                      border: '1px solid var(--border-subtle)',
                      borderRadius: '6px',
                      padding: '8px 10px',
                      color: '#fff',
                      fontSize: '0.82rem',
                      fontFamily: 'var(--font-mono)'
                    }}
                  />
                  <button className="btn-primary" onClick={handleVerifyMfa}>
                    Verify MFA
                  </button>
                </div>
                {mfaSuccessMsg && (
                  <div style={{ fontSize: '0.75rem', color: '#34d399', marginTop: '8px', fontWeight: 600 }}>
                    {mfaSuccessMsg}
                  </div>
                )}
              </div>
            </div>
          ) : (
            <div className="glass-card" style={{ textAlign: 'center', padding: '40px', color: 'var(--text-dim)' }}>
              Select a session to inspect posture
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

// Tab 4: Attack & Access Simulator
function SimulatorConsole() {
  const { runScenario, scenarioRunning, lastScenarioResult } = useZtna();
  const scenarios = [
    {
      id: 'legitimate',
      title: '1. Legitimate Enterprise Access',
      subtitle: 'Compliant Workstation + Verified Identity',
      icon: ShieldCheck,
      color: '#34d399',
      description: 'Bob (Finance) requests /api/protected/finance/accounts from a healthy managed laptop with full BitLocker and active EDR.',
      expected: 'Decision: ALLOW (Trust Score ~88). Micro-segmentation forwards packet to Finance Zone.'
    },
    {
      id: 'trust_decay',
      title: '2. Continuous Verification & Trust Decay',
      subtitle: 'Simulated 30-min Inactive Session Aging',
      icon: Clock,
      color: '#818cf8',
      description: 'Simulates 30 minutes of idle session time without re-authentication. Trust score naturally decays below high-assurance threshold.',
      expected: 'Decision: STEP-UP MFA / DENY for critical /api/protected/finance/transfer (Requires >=88).'
    },
    {
      id: 'lateral_attack',
      title: '3. Lateral Movement Breach Attempt',
      subtitle: 'Compromised Workstation â†’ Finance Core',
      icon: Network,
      color: '#ef4444',
      description: 'An attacker gains a foothold on a corporate workstation (10.0.2.199) and attempts direct lateral port traversal into the Finance DB (10.0.4.15).',
      expected: 'Decision: BLOCKED_LATERAL_BREACH. Gateway drops packet; SIEM logs Critical incident.'
    },
    {
      id: 'posture_degrade',
      title: '4. Device Posture Degradation',
      subtitle: 'Antivirus & Firewall Disabled Mid-Session',
      icon: Laptop,
      color: '#f59e0b',
      description: 'An active user turns off endpoint Defender/EDR and firewall or a rootkit is detected mid-session.',
      expected: 'Decision: QUARANTINE / DENY. Trust score plummets to 25. Active session instantly cut off.'
    },
    {
      id: 'brute_force',
      title: '5. Brute Force Credential Attack',
      subtitle: 'Automated Password Guessing Flood',
      icon: Flame,
      color: '#ef4444',
      description: 'Malicious actor sends 4 rapid failed password attempts against the Alice Admin account from external IP.',
      expected: 'Decision: BRUTE_FORCE_LOCKOUT. Account locked; Attacker IP auto-quarantined.'
    },
    {
      id: 'impossible_travel',
      title: '6. Impossible Travel Anomaly',
      subtitle: 'US â†’ Japan Geo-velocity Violation',
      icon: Globe,
      color: '#38bdf8',
      description: 'User logs in from New York, then 2 minutes later an access request originates from Tokyo, Japan (>5,000 km/h).',
      expected: 'Decision: IMPOSSIBLE_TRAVEL alert. Trust penalized by -50 points; Step-Up enforced.'
    }
  ];

  return (
    <div style={{ padding: '24px 28px' }}>
      <div className="glass-card" style={{ marginBottom: '22px', borderLeft: '4px solid #06b6d4' }}>
        <h3 style={{ fontSize: '1rem', fontWeight: 700, color: '#fff', marginBottom: '4px' }}>
          Interactive CDAC Evaluation & Testing Console
        </h3>
        <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
          Click any scenario below to trigger a live Zero Trust evaluation pipeline. 
          Watch the live audit logs, micro-segmentation packets, and SIEM alerts react in sub-second real time across the platform.
        </p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '18px', marginBottom: '24px' }}>
        {scenarios.map(sc => {
          const Icon = sc.icon;
          return (
            <div 
              key={sc.id} 
              className="glass-card" 
              style={{
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                padding: '20px',
                border: '1px solid rgba(255,255,255,0.08)'
              }}
            >
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '10px' }}>
                  <div style={{
                    width: '38px',
                    height: '38px',
                    borderRadius: '8px',
                    background: `${sc.color}20`,
                    color: sc.color,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center'
                  }}>
                    <Icon size={20} />
                  </div>
                  <div>
                    <h4 style={{ fontSize: '0.9rem', fontWeight: 700, color: '#fff' }}>{sc.title}</h4>
                    <span style={{ fontSize: '0.72rem', color: 'var(--text-dim)' }}>{sc.subtitle}</span>
                  </div>
                </div>

                <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginBottom: '12px', lineHeight: '1.4' }}>
                  {sc.description}
                </p>

                <div style={{
                  padding: '8px 10px',
                  background: 'rgba(0,0,0,0.3)',
                  borderRadius: '6px',
                  fontSize: '0.72rem',
                  color: 'var(--text-dim)',
                  marginBottom: '16px'
                }}>
                  <strong style={{ color: sc.color }}>Expected:</strong> {sc.expected}
                </div>
              </div>

              <button
                className="btn-primary"
                onClick={() => runScenario(sc.id)}
                disabled={scenarioRunning}
                style={{
                  width: '100%',
                  justifyContent: 'center',
                  background: `linear-gradient(135deg, ${sc.color}dd, ${sc.color}99)`
                }}
              >
                <Play size={14} />
                <span>Execute Scenario</span>
              </button>
            </div>
          );
        })}
      </div>

      {lastScenarioResult && (
        <div className="glass-card" style={{
          background: 'rgba(9, 13, 22, 0.95)',
          border: '1px solid var(--border-active)',
          padding: '20px'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px' }}>
            <span style={{ fontSize: '0.82rem', fontWeight: 700, color: 'var(--text-cyan)', display: 'flex', alignItems: 'center', gap: '6px' }}>
              <TerminalIcon size={16} /> Live Simulation Execution Output
            </span>
            <span className="badge badge-compliant">Telemetry Dispatched</span>
          </div>

          <pre className="font-mono" style={{
            fontSize: '0.78rem',
            color: '#34d399',
            background: 'rgba(0,0,0,0.4)',
            padding: '14px',
            borderRadius: '8px',
            overflowX: 'auto'
          }}>
            {JSON.stringify(lastScenarioResult, null, 2)}
          </pre>
        </div>
      )}
    </div>
  );
}

// Tab 5: Policy Rules Editor
function PolicyRulesEditor() {
  const { policies, refreshData } = useZtna();
  const [showAddModal, setShowAddModal] = useState(false);
  const [newPolicy, setNewPolicy] = useState({
    id: `POL-${Math.floor(Math.random() * 900 + 100)}`,
    resource: '/api/protected/research/vault',
    zone: 'ADMIN_CORE',
    min_trust: 85,
    required_roles: ['ADMIN'],
    require_mfa: true,
    require_compliant_device: true,
    sensitivity: 'CONFIDENTIAL',
    description: 'R&D Intellectual Property Vault'
  });

  const handleCreatePolicy = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch('/api/policies', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(newPolicy)
      });
      if (res.ok) {
        setShowAddModal(false);
        await refreshData();
      }
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div style={{ padding: '24px 28px' }}>
      <div className="glass-card" style={{ marginBottom: '22px', borderLeft: '4px solid #3b82f6' }}>
        <h3 style={{ fontSize: '1rem', fontWeight: 700, color: '#fff', marginBottom: '4px' }}>
          Attribute-Based Access Control (ABAC) Policy Decision Engine
        </h3>
        <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
          Zero Trust replaces perimeter firewalls with fine-grained software policies. 
          Each resource specifies the exact required roles, device posture health, MFA condition, and minimum dynamic trust score.
        </p>
      </div>

      <div className="glass-card">
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px' }}>
          <div>
            <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: '#fff' }}>Active Zero-Trust Security Policies</h4>
            <span style={{ fontSize: '0.72rem', color: 'var(--text-dim)' }}>Default-Deny Model Active</span>
          </div>

          <button className="btn-primary" onClick={() => setShowAddModal(true)}>
            <Plus size={14} />
            <span>Create Zero-Trust Policy</span>
          </button>
        </div>

        <div style={{ overflowX: 'auto' }}>
          <table className="ztna-table">
            <thead>
              <tr>
                <th>Policy ID</th>
                <th>Target Resource</th>
                <th>Micro-Segment Zone</th>
                <th>Sensitivity</th>
                <th>Min Trust Score</th>
                <th>Required Roles</th>
                <th>Posture & MFA</th>
              </tr>
            </thead>
            <tbody>
              {policies.map(p => (
                <tr key={p.id}>
                  <td className="font-mono" style={{ fontWeight: 700, color: '#38bdf8' }}>{p.id}</td>
                  <td className="font-mono" style={{ fontSize: '0.78rem', color: '#fff' }}>{p.resource}</td>
                  <td>
                    <span style={{ fontSize: '0.72rem', color: 'var(--text-dim)', fontWeight: 600 }}>
                      {p.zone}
                    </span>
                  </td>
                  <td>
                    <span style={{
                      fontSize: '0.7rem',
                      padding: '2px 8px',
                      borderRadius: '4px',
                      fontWeight: 700,
                      background: p.sensitivity === 'TOP_SECRET' ? 'rgba(239, 68, 68, 0.2)' : p.sensitivity === 'CRITICAL' ? 'rgba(245, 158, 11, 0.2)' : 'rgba(59, 130, 246, 0.2)',
                      color: p.sensitivity === 'TOP_SECRET' ? '#f87171' : p.sensitivity === 'CRITICAL' ? '#fbbf24' : '#60a5fa'
                    }}>
                      {p.sensitivity}
                    </span>
                  </td>
                  <td>
                    <span style={{ fontWeight: 800, color: '#34d399' }}>â‰¥ {p.min_trust}</span>
                  </td>
                  <td>
                    <div style={{ display: 'flex', gap: '4px', flexWrap: 'wrap' }}>
                      {p.required_roles.map(r => (
                        <span key={r} style={{ fontSize: '0.68rem', padding: '1px 6px', background: 'rgba(255,255,255,0.06)', borderRadius: '4px', color: 'var(--text-main)' }}>
                          {r}
                        </span>
                      ))}
                    </div>
                  </td>
                  <td>
                    <div style={{ display: 'flex', gap: '10px', fontSize: '0.72rem' }}>
                      <span style={{ color: p.require_compliant_device ? '#34d399' : 'var(--text-dim)' }}>
                        {p.require_compliant_device ? 'âœ“ Compliant Device' : 'Any Device'}
                      </span>
                      <span style={{ color: p.require_mfa ? '#fbbf24' : 'var(--text-dim)' }}>
                        {p.require_mfa ? 'âœ“ MFA Enforced' : 'No MFA'}
                      </span>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {showAddModal && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: 'rgba(0,0,0,0.7)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 100
        }}>
          <div className="glass-card" style={{ width: '480px', background: '#0f141f', border: '1px solid var(--border-active)' }}>
            <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#fff', marginBottom: '14px' }}>
              Add Zero Trust ABAC Policy
            </h3>
            <form onSubmit={handleCreatePolicy} style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <div>
                <label style={{ fontSize: '0.75rem', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Resource URI</label>
                <input 
                  type="text" 
                  value={newPolicy.resource} 
                  onChange={e => setNewPolicy({ ...newPolicy, resource: e.target.value })}
                  style={{ width: '100%', padding: '8px', background: '#07090e', border: '1px solid var(--border-subtle)', color: '#fff', borderRadius: '6px' }}
                />
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px' }}>
                <div>
                  <label style={{ fontSize: '0.75rem', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Zone</label>
                  <select 
                    value={newPolicy.zone} 
                    onChange={e => setNewPolicy({ ...newPolicy, zone: e.target.value })}
                    style={{ width: '100%', padding: '8px', background: '#07090e', border: '1px solid var(--border-subtle)', color: '#fff', borderRadius: '6px' }}
                  >
                    <option value="DMZ_PUBLIC">DMZ_PUBLIC</option>
                    <option value="USER_CORPORATE">USER_CORPORATE</option>
                    <option value="HR_ZONE">HR_ZONE</option>
                    <option value="FINANCE_ZONE">FINANCE_ZONE</option>
                    <option value="ADMIN_CORE">ADMIN_CORE</option>
                  </select>
                </div>

                <div>
                  <label style={{ fontSize: '0.75rem', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Min Trust Score</label>
                  <input 
                    type="number" 
                    value={newPolicy.min_trust} 
                    onChange={e => setNewPolicy({ ...newPolicy, min_trust: parseInt(e.target.value) })}
                    style={{ width: '100%', padding: '8px', background: '#07090e', border: '1px solid var(--border-subtle)', color: '#fff', borderRadius: '6px' }}
                  />
                </div>
              </div>

              <div style={{ display: 'flex', gap: '16px', margin: '6px 0' }}>
                <label style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                  <input 
                    type="checkbox" 
                    checked={newPolicy.require_compliant_device} 
                    onChange={e => setNewPolicy({ ...newPolicy, require_compliant_device: e.target.checked })} 
                  />
                  Require Compliant Device
                </label>
                <label style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                  <input 
                    type="checkbox" 
                    checked={newPolicy.require_mfa} 
                    onChange={e => setNewPolicy({ ...newPolicy, require_mfa: e.target.checked })} 
                  />
                  Require Step-Up MFA
                </label>
              </div>

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px', marginTop: '10px' }}>
                <button type="button" className="btn-secondary" onClick={() => setShowAddModal(false)}>
                  Cancel
                </button>
                <button type="submit" className="btn-primary">
                  Deploy Policy
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

// Tab 6: Security & Compliance Reports
function SecurityReports() {
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch('/api/reports/nist')
      .then(res => res.json())
      .then(data => {
        setReport(data);
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setLoading(false);
      });
  }, []);

  const handleDownloadCsv = () => {
    window.open('/api/reports/logs/csv', '_blank');
  };

  const handlePrint = () => {
    window.print();
  };

  if (loading) {
    return <div style={{ padding: '40px', textAlign: 'center', color: 'var(--text-muted)' }}>Generating Security Audit Report...</div>;
  }

  return (
    <div style={{ padding: '24px 28px' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '22px' }}>
        <div>
          <h3 style={{ fontSize: '1.15rem', fontWeight: 700, color: '#fff' }}>
            NIST SP 800-207 Zero Trust Security & Performance Audit
          </h3>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
            Report ID: <span className="font-mono" style={{ color: 'var(--text-cyan)' }}>{report?.report_id}</span> â€¢ Generated: {report?.generated_at}
          </p>
        </div>

        <div style={{ display: 'flex', gap: '10px' }}>
          <button className="btn-secondary" onClick={handleDownloadCsv}>
            <Download size={14} />
            <span>Export CSV Logs</span>
          </button>
          <button className="btn-primary" onClick={handlePrint}>
            <Printer size={14} />
            <span>Print Compliance Report</span>
          </button>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '18px', marginBottom: '24px' }}>
        <div className="glass-card" style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div style={{ width: '48px', height: '48px', borderRadius: '12px', background: 'rgba(16, 185, 129, 0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#10b981' }}>
            <Award size={26} />
          </div>
          <div>
            <div className="kpi-label">NIST SP 800-207 Score</div>
            <div className="kpi-value" style={{ color: '#34d399' }}>{report?.overall_compliance_percentage}%</div>
            <div className="kpi-subtext" style={{ color: 'var(--text-emerald)' }}>Level 4 Mature Zero Trust</div>
          </div>
        </div>

        <div className="glass-card" style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div style={{ width: '48px', height: '48px', borderRadius: '12px', background: 'rgba(6, 182, 212, 0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#06b6d4' }}>
            <Zap size={26} />
          </div>
          <div>
            <div className="kpi-label">PDP Evaluation Latency</div>
            <div className="kpi-value" style={{ color: '#38bdf8' }}>{report?.telemetry_summary?.avg_policy_evaluation_latency_ms} ms</div>
            <div className="kpi-subtext">Sub-2ms continuous decision loop</div>
          </div>
        </div>

        <div className="glass-card" style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div style={{ width: '48px', height: '48px', borderRadius: '12px', background: 'rgba(139, 92, 246, 0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#8b5cf6' }}>
            <ShieldCheck size={26} />
          </div>
          <div>
            <div className="kpi-label">Enforced Perimeters</div>
            <div className="kpi-value" style={{ color: '#fff' }}>7 / 7 Tenets</div>
            <div className="kpi-subtext">Zero Trust Tenets Fully Addressed</div>
          </div>
        </div>
      </div>

      <div className="glass-card">
        <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: '#fff', marginBottom: '14px' }}>
          NIST Special Publication 800-207 Tenet Implementation Scorecard
        </h4>

        <div style={{ overflowX: 'auto' }}>
          <table className="ztna-table">
            <thead>
              <tr>
                <th>Tenet #</th>
                <th>Zero Trust Principle</th>
                <th>System Implementation</th>
                <th>Compliance Status</th>
                <th>Maturity Score</th>
              </tr>
            </thead>
            <tbody>
              {report?.nist_tenets?.map(t => (
                <tr key={t.tenet_number}>
                  <td className="font-mono" style={{ fontWeight: 700, color: '#06b6d4' }}>
                    Tenet #{t.tenet_number}
                  </td>
                  <td style={{ fontWeight: 600, color: '#fff' }}>
                    {t.title}
                  </td>
                  <td style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                    {t.implementation}
                  </td>
                  <td>
                    <span className="badge badge-compliant">
                      <CheckCircle2 size={12} /> {t.status}
                    </span>
                  </td>
                  <td>
                    <span style={{ fontWeight: 800, color: '#34d399' }}>
                      {t.score}%
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

// ==========================================
// 4. Demo Banking Application (Client Side)
// ==========================================
function DemoBankApp({ onSwitchView }) {
  const { runScenario } = useZtna();
  const [token, setToken] = useState(null);
  const [username, setUsername] = useState('bob_finance');
  const [password, setPassword] = useState('');
  const [loginError, setLoginError] = useState('');
  const [sessionTerminated, setSessionTerminated] = useState(false);
  const [sessionReason, setSessionReason] = useState('');
  // Generate a unique client IP per page load so brute-force quarantines on demo IPs don't persist
  const [clientIp] = useState(() => `10.0.${Math.floor(Math.random()*50)+10}.${Math.floor(Math.random()*200)+10}`);

  useEffect(() => {
    if (!token) return;
    const interval = setInterval(async () => {
      try {
        const res = await fetch('/api/protected/finance/accounts', {
          headers: { 'Authorization': `Bearer ${token}` }
        });
        if (res.status === 401 || res.status === 403) {
           const data = await res.json();
           setToken(null);
           setSessionTerminated(true);
           setSessionReason(data.detail || 'Zero Trust Session Revoked');
        }
      } catch(e) {}
    }, 3000);
    return () => clearInterval(interval);
  }, [token, username]);

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoginError('');
    setSessionTerminated(false);
    // Always clear any lingering quarantine on the client IP before trying to login
    try { await fetch(`/api/siem/clear-quarantine?entity=${encodeURIComponent(clientIp)}`, { method: 'POST' }); } catch(e) {}
    try {
      const res = await fetch('/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password, source_ip: clientIp, country: 'United States' })
      });
      const data = await res.json();
      if (res.ok) {
        setToken(data.token.access_token);
      } else {
        setLoginError(data.detail);
      }
    } catch(err) {
      setLoginError('Network Error: Cannot reach ZTNA backend');
    }
  };

  const handleTransfer = async () => {
    try {
      const res = await fetch('/api/protected/finance/transfer', {
        method: 'POST',
        headers: { 
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}` 
        },
        body: JSON.stringify({ amount: "$500,000.00" })
      });
      if (!res.ok) {
        const data = await res.json();
        alert(`ZTNA DENIED: ${data.detail}`);
      } else {
        alert('Wire Transfer Dispatched! ZTNA authorized the transaction.');
      }
    } catch(e) {}
  };

  const triggerAttack = async (type) => {
    const res = await runScenario(type, username);
    if (type === 'impossible_travel') {
      alert(`âš ï¸ ZTNA ANOMALY DETECTED!\n\nGeo-velocity impossible travel anomaly recorded for ${username} (US to Japan in 2 minutes).\nTrust score dropped to ${res?.trust_score_impact || '36/100'}.\nSession status changed to STEP_UP_REQUIRED.\nAll critical actions (wire transfers) are now restricted.`);
    } else if (type === 'posture_degrade') {
      setSessionReason("Device health dropped below corporate baseline: Antivirus service disabled & rootkit signature detected.");
      setSessionTerminated(true);
    } else if (type === 'lateral_attack') {
      alert("âš ï¸ LATERAL BREACH INTERCEPTED!\n\nMicro-segmentation gateway dropped unauthorized direct TCP connection attempt to core Finance database (Port 5432).");
    }
  };

  if (sessionTerminated) {
    return (
      <div style={{ height: '100vh', background: '#050810', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <div style={{ background: 'rgba(239, 68, 68, 0.1)', border: '2px solid #ef4444', padding: '40px', borderRadius: '12px', textAlign: 'center', maxWidth: '500px' }}>
          <AlertOctagon size={48} color="#ef4444" style={{ marginBottom: '20px' }} />
          <h2 style={{ color: '#ef4444', fontSize: '1.8rem', marginBottom: '10px' }}>SESSION TERMINATED</h2>
          <p style={{ color: '#fff', fontSize: '1rem', marginBottom: '20px' }}>
            Zero Trust Network Access (ZTNA) has actively revoked your session.
          </p>
          <div style={{ padding: '15px', background: 'rgba(0,0,0,0.5)', borderRadius: '8px', color: '#fca5a5', fontFamily: 'monospace', fontSize: '0.9rem', marginBottom: '30px' }}>
            Reason: {sessionReason}
          </div>
          <button onClick={() => setSessionTerminated(false)} style={{ padding: '10px 20px', background: 'transparent', border: '1px solid #ef4444', color: '#ef4444', borderRadius: '6px', cursor: 'pointer', marginRight: '10px' }}>
            Return to Login
          </button>
          <button onClick={onSwitchView} style={{ padding: '10px 20px', background: '#06b6d4', border: 'none', color: '#fff', borderRadius: '6px', cursor: 'pointer' }}>
            View SOC Logs
          </button>
        </div>
      </div>
    );
  }

  if (!token) {
    return (
      <div style={{ height: '100vh', background: '#050810', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <div style={{ position: 'absolute', top: 20, right: 20 }}>
          <button onClick={onSwitchView} style={{ padding: '8px 16px', background: 'rgba(6, 182, 212, 0.2)', color: '#06b6d4', border: '1px solid #06b6d4', borderRadius: '6px', cursor: 'pointer' }}>
            Switch to ZTNA SOC Admin
          </button>
        </div>
        <div className="glass-card" style={{ width: '400px', padding: '40px' }}>
          <div style={{ textAlign: 'center', marginBottom: '30px' }}>
            <div style={{ width: '60px', height: '60px', background: 'linear-gradient(135deg, #3b82f6, #06b6d4)', borderRadius: '16px', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 16px' }}>
              <Database size={32} color="#fff" />
            </div>
            <h2 style={{ color: '#fff', fontSize: '1.5rem', fontWeight: 700 }}>Global Trust Bank</h2>
            <p style={{ color: 'var(--text-dim)', fontSize: '0.85rem', marginTop: '5px' }}>Corporate Finance Portal (Protected by ZTNA)</p>
          </div>

          <form onSubmit={handleLogin}>
            <div style={{ marginBottom: '16px' }}>
              <label style={{ display: 'block', color: 'var(--text-dim)', fontSize: '0.8rem', marginBottom: '6px' }}>Username</label>
              <input type="text" value={username} onChange={e => setUsername(e.target.value)} style={{ width: '100%', padding: '12px', background: '#0a0f18', border: '1px solid var(--border-subtle)', borderRadius: '8px', color: '#fff' }} />
            </div>
            <div style={{ marginBottom: '24px' }}>
              <label style={{ display: 'block', color: 'var(--text-dim)', fontSize: '0.8rem', marginBottom: '6px' }}>Password</label>
              <input type="password" value={password} onChange={e => setPassword(e.target.value)} style={{ width: '100%', padding: '12px', background: '#0a0f18', border: '1px solid var(--border-subtle)', borderRadius: '8px', color: '#fff' }} />
            </div>
            {loginError && <div style={{ color: '#ef4444', fontSize: '0.8rem', marginBottom: '16px', textAlign: 'center' }}>{loginError}</div>}
            <button type="submit" style={{ width: '100%', padding: '12px', background: '#3b82f6', color: '#fff', border: 'none', borderRadius: '8px', fontWeight: 700, cursor: 'pointer', fontSize: '1rem' }}>
              Secure Login
            </button>
          </form>
          
          <div style={{ marginTop: '20px', textAlign: 'center', fontSize: '0.75rem', color: 'var(--text-dim)', lineHeight: '1.7' }}>
            <strong style={{ color: '#94a3b8' }}>Demo Accounts:</strong><br/>
            <span style={{ fontFamily: 'monospace' }}>bob_finance</span> / <span style={{ fontFamily: 'monospace' }}>FinancePass2026!</span><br/>
            <span style={{ fontFamily: 'monospace' }}>alice_admin</span> / <span style={{ fontFamily: 'monospace' }}>AdminPass2026!</span><br/>
            <span style={{ fontFamily: 'monospace' }}>carol_hr</span> / <span style={{ fontFamily: 'monospace' }}>HRPass2026!</span>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div style={{ height: '100vh', background: '#f8fafc', display: 'flex', flexDirection: 'column', fontFamily: 'Inter, sans-serif' }}>
      <header style={{ background: '#1e293b', padding: '15px 30px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <Database size={24} color="#38bdf8" />
          <h1 style={{ color: '#fff', fontSize: '1.2rem', fontWeight: 700, margin: 0 }}>Global Trust Bank</h1>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '15px' }}>
          <span style={{ color: '#94a3b8', fontSize: '0.85rem' }}>Protected by ZTNA Sentinel</span>
          <button onClick={() => setToken(null)} style={{ background: 'transparent', border: '1px solid #475569', color: '#fff', padding: '6px 12px', borderRadius: '4px', cursor: 'pointer' }}>Logout</button>
          <button onClick={onSwitchView} style={{ background: '#06b6d4', border: 'none', color: '#fff', padding: '6px 12px', borderRadius: '4px', cursor: 'pointer', fontWeight: 'bold' }}>View SOC Admin</button>
        </div>
      </header>
      
      <div style={{ display: 'flex', flex: 1, overflow: 'hidden' }}>
        <div style={{ flex: 1, padding: '40px', overflowY: 'auto' }}>
          <h2 style={{ color: '#0f172a', fontSize: '1.8rem', marginBottom: '5px' }}>Welcome back, {username}</h2>
          <p style={{ color: '#64748b', marginBottom: '30px' }}>Corporate Treasury Dashboard</p>
          
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '20px', marginBottom: '40px' }}>
            <div style={{ background: '#fff', padding: '25px', borderRadius: '12px', boxShadow: '0 4px 6px -1px rgba(0,0,0,0.05)', border: '1px solid #e2e8f0' }}>
              <div style={{ color: '#64748b', fontSize: '0.9rem', marginBottom: '10px' }}>Operating Account</div>
              <div style={{ color: '#0f172a', fontSize: '2rem', fontWeight: 700 }}>$14,250,000.00</div>
            </div>
            <div style={{ background: '#fff', padding: '25px', borderRadius: '12px', boxShadow: '0 4px 6px -1px rgba(0,0,0,0.05)', border: '1px solid #e2e8f0' }}>
              <div style={{ color: '#64748b', fontSize: '0.9rem', marginBottom: '10px' }}>Payroll Reserve</div>
              <div style={{ color: '#0f172a', fontSize: '2rem', fontWeight: 700 }}>$3,500,000.00</div>
            </div>
            <div style={{ background: '#fff', padding: '25px', borderRadius: '12px', boxShadow: '0 4px 6px -1px rgba(0,0,0,0.05)', border: '1px solid #e2e8f0' }}>
              <div style={{ color: '#64748b', fontSize: '0.9rem', marginBottom: '10px' }}>Investment Yield</div>
              <div style={{ color: '#10b981', fontSize: '2rem', fontWeight: 700 }}>+4.2%</div>
            </div>
          </div>
          
          <div style={{ background: '#fff', padding: '25px', borderRadius: '12px', boxShadow: '0 4px 6px -1px rgba(0,0,0,0.05)', border: '1px solid #e2e8f0' }}>
            <h3 style={{ color: '#0f172a', fontSize: '1.2rem', marginBottom: '20px' }}>Initiate Wire Transfer</h3>
            <div style={{ display: 'flex', gap: '15px', alignItems: 'flex-end' }}>
              <div style={{ flex: 1 }}>
                <label style={{ display: 'block', color: '#64748b', fontSize: '0.8rem', marginBottom: '6px' }}>Destination</label>
                <input type="text" defaultValue="Federal Reserve" style={{ width: '100%', padding: '10px', border: '1px solid #cbd5e1', borderRadius: '6px', color: '#0f172a' }} />
              </div>
              <div style={{ flex: 1 }}>
                <label style={{ display: 'block', color: '#64748b', fontSize: '0.8rem', marginBottom: '6px' }}>Amount</label>
                <input type="text" defaultValue="$500,000.00" style={{ width: '100%', padding: '10px', border: '1px solid #cbd5e1', borderRadius: '6px', color: '#0f172a' }} />
              </div>
              <button onClick={handleTransfer} style={{ padding: '10px 25px', background: '#3b82f6', color: '#fff', border: 'none', borderRadius: '6px', fontWeight: 600, cursor: 'pointer', height: '40px' }}>
                Dispatch Transfer
              </button>
            </div>
            <p style={{ fontSize: '0.75rem', color: '#94a3b8', marginTop: '10px' }}>* Transfers require ZTNA Trust Score >= 88.</p>
          </div>
        </div>
        
        {/* Attacker / ZTNA Simulation Side Panel */}
        <div style={{ width: '350px', background: '#1e293b', borderLeft: '1px solid #334155', padding: '25px', color: '#fff', display: 'flex', flexDirection: 'column' }}>
          <h3 style={{ fontSize: '1.1rem', marginBottom: '20px', display: 'flex', alignItems: 'center', gap: '8px', color: '#f87171' }}>
            <Flame size={18} /> Attack Simulation Panel
          </h3>
          <p style={{ fontSize: '0.8rem', color: '#94a3b8', marginBottom: '25px', lineHeight: '1.4' }}>
            Use these tools to simulate malicious activity. ZTNA will detect this in real-time and revoke your session instantly.
          </p>
          
          <div style={{ display: 'flex', flexDirection: 'column', gap: '15px' }}>
            <button onClick={() => triggerAttack('impossible_travel')} style={{ padding: '12px', background: 'rgba(239, 68, 68, 0.1)', border: '1px solid rgba(239, 68, 68, 0.4)', borderRadius: '6px', color: '#fca5a5', cursor: 'pointer', textAlign: 'left', display: 'flex', flexDirection: 'column', gap: '4px' }}>
              <span style={{ fontWeight: 'bold', fontSize: '0.9rem' }}>Simulate Impossible Travel</span>
              <span style={{ fontSize: '0.7rem' }}>Triggers login from Japan while you are in US.</span>
            </button>
            
            <button onClick={() => triggerAttack('posture_degrade')} style={{ padding: '12px', background: 'rgba(245, 158, 11, 0.1)', border: '1px solid rgba(245, 158, 11, 0.4)', borderRadius: '6px', color: '#fcd34d', cursor: 'pointer', textAlign: 'left', display: 'flex', flexDirection: 'column', gap: '4px' }}>
              <span style={{ fontWeight: 'bold', fontSize: '0.9rem' }}>Disable Antivirus (Posture)</span>
              <span style={{ fontSize: '0.7rem' }}>Drops device posture health instantly.</span>
            </button>
            
            <button onClick={() => triggerAttack('lateral_attack')} style={{ padding: '12px', background: 'rgba(139, 92, 246, 0.1)', border: '1px solid rgba(139, 92, 246, 0.4)', borderRadius: '6px', color: '#d8b4fe', cursor: 'pointer', textAlign: 'left', display: 'flex', flexDirection: 'column', gap: '4px' }}>
              <span style={{ fontWeight: 'bold', fontSize: '0.9rem' }}>Attempt Lateral Movement</span>
              <span style={{ fontSize: '0.7rem' }}>Bypass proxy and access Admin Zone directly.</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

// ==========================================
// 5. Master Application Shell
// ==========================================
function App() {
  const [activeTab, setActiveTab] = useState('overview');
  const [viewMode, setViewMode] = useState('landing'); // 'landing', 'soc', 'bank'

  const renderTabContent = () => {
    switch (activeTab) {
      case 'overview': return <SocOverview setActiveTab={setActiveTab} />;
      case 'topology': return <TopologyMap />;
      case 'auth_posture': return <ContinuousAuthMonitor />;
      case 'simulator': return <SimulatorConsole />;
      case 'policies': return <PolicyRulesEditor />;
      case 'reports': return <SecurityReports />;
      default: return <SocOverview setActiveTab={setActiveTab} />;
    }
  };

  if (viewMode === 'landing') {
    return (
      <div style={{ display: 'flex', flexDirection: 'column', height: '100vh', width: '100vw', alignItems: 'center', justifyContent: 'center', background: '#050810', gap: '40px' }}>
        <div style={{ textAlign: 'center', marginBottom: '20px' }}>
          <ShieldCheck size={64} color="#06b6d4" style={{ marginBottom: '20px' }} />
          <h1 style={{ color: '#fff', fontSize: '2.5rem', marginBottom: '10px' }}>ZTNA Prototype Demonstration</h1>
          <p style={{ color: 'var(--text-muted)', fontSize: '1.1rem' }}>Choose your experience path to see Zero Trust in action.</p>
        </div>
        <div style={{ display: 'flex', gap: '30px' }}>
          <button onClick={() => setViewMode('bank')} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '15px', padding: '40px', background: 'linear-gradient(135deg, #1e293b, #0f172a)', border: '1px solid #334155', borderRadius: '16px', color: '#fff', cursor: 'pointer', width: '320px', transition: 'transform 0.2s' }}>
            <Database size={48} color="#3b82f6" />
            <span style={{ fontSize: '1.4rem', fontWeight: 'bold' }}>Client Portal</span>
            <span style={{ fontSize: '0.85rem', color: '#94a3b8', textAlign: 'center' }}>Experience the Demo Banking App. See how ZTNA invisibly protects and enforces sessions.</span>
          </button>
          
          <button onClick={() => setViewMode('soc')} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '15px', padding: '40px', background: 'linear-gradient(135deg, #1e293b, #0f172a)', border: '1px solid #334155', borderRadius: '16px', color: '#fff', cursor: 'pointer', width: '320px', transition: 'transform 0.2s' }}>
            <Activity size={48} color="#06b6d4" />
            <span style={{ fontSize: '1.4rem', fontWeight: 'bold' }}>SOC Admin</span>
            <span style={{ fontSize: '0.85rem', color: '#94a3b8', textAlign: 'center' }}>View live network telemetry, micro-segmentation routing, and policy enforcements.</span>
          </button>
        </div>
      </div>
    );
  }

  if (viewMode === 'bank') {
    return (
      <ZtnaProvider>
        <DemoBankApp onSwitchView={() => setViewMode('soc')} />
      </ZtnaProvider>
    );
  }

  return (
    <ZtnaProvider>
      <div className="app-container">
        <Sidebar activeTab={activeTab} setActiveTab={setActiveTab} />
        <main className="main-content">
          <Topbar activeTab={activeTab} onSwitchView={() => setViewMode('bank')} />
          {renderTabContent()}
        </main>
      </div>
    </ZtnaProvider>
  );
}

// Render Root
const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(<App />);
