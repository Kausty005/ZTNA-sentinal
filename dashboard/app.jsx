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
  const [nftablesStatus, setNftablesStatus] = useState(null);
  const [allowlistRules, setAllowlistRules] = useState([]);
  const [zoneMatrix, setZoneMatrix] = useState(null);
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

      const flowsRes = await fetch('/api/network/flows?limit=50');
      if (flowsRes.ok) setTrafficFlows(await flowsRes.json());

      const polRes = await fetch('/api/policies');
      if (polRes.ok) setPolicies(await polRes.json());

      const qRes = await fetch('/api/siem/quarantined');
      if (qRes.ok) setQuarantined(await qRes.json());

      const nftRes = await fetch('/api/network/nftables');
      if (nftRes.ok) setNftablesStatus(await nftRes.json());

      const alRes = await fetch('/api/network/allowlist');
      if (alRes.ok) setAllowlistRules(await alRes.json());

      const matRes = await fetch('/api/network/matrix');
      if (matRes.ok) setZoneMatrix(await matRes.json());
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
              if (msg.payload.network_topology?.nftables) setNftablesStatus(msg.payload.network_topology.nftables);
              if (msg.payload.network_topology?.zone_matrix) setZoneMatrix(msg.payload.network_topology.zone_matrix);
              if (msg.payload.allowlist_rules) setAllowlistRules(msg.payload.allowlist_rules);
            } else if (msg.type === "AUDIT_EVENT") {
              setAuditLogs(prev => [msg.payload, ...prev.slice(0, 49)]);
              setStats(prev => ({
                ...prev,
                total_requests: prev.total_requests + 1,
                allowed_requests: msg.payload.decision === "ALLOW" ? prev.allowed_requests + 1 : prev.allowed_requests,
                blocked_attacks: msg.payload.decision !== "ALLOW" ? prev.blocked_attacks + 1 : prev.blocked_attacks
              }));
            } else if (msg.type === "TRAFFIC_FLOW") {
              setTrafficFlows(prev => [msg.payload, ...prev.slice(0, 99)]);
            } else if (msg.type === "NFTABLES_UPDATED") {
              setNftablesStatus(msg.payload);
            } else if (msg.type === "ALLOWLIST_UPDATED") {
              setAllowlistRules(msg.payload);
              fetch('/api/network/matrix').then(r => r.ok ? r.json() : null).then(m => { if (m) setZoneMatrix(m); }).catch(() => {});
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
        nftablesStatus,
        allowlistRules,
        zoneMatrix,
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
// 3. Shared Animation & Visual Helpers
// ==========================================
function AnimatedNumber({ value, decimals = 0 }) {
  const target = Number(value) || 0;
  const [display, setDisplay] = useState(target);
  const prevRef = useRef(target);

  useEffect(() => {
    const startVal = prevRef.current;
    const endVal = target;
    if (startVal === endVal) return;
    const startTime = performance.now();
    const duration = 480;
    let rafId = null;

    const tick = (now) => {
      const t = Math.min(1, (now - startTime) / duration);
      const eased = 1 - Math.pow(1 - t, 3);
      setDisplay(startVal + (endVal - startVal) * eased);
      if (t < 1) {
        rafId = requestAnimationFrame(tick);
      } else {
        prevRef.current = endVal;
      }
    };
    rafId = requestAnimationFrame(tick);
    return () => { if (rafId) cancelAnimationFrame(rafId); };
  }, [target]);

  return <span>{decimals > 0 ? display.toFixed(decimals) : Math.round(display)}</span>;
}

function CircularGauge({ value = 0, max = 100, size = 104, stroke = 8, color = '#22d3ee', label, sublabel }) {
  const pct = Math.max(0, Math.min(100, (Number(value) / max) * 100));
  const r = (size - stroke) / 2;
  const circ = 2 * Math.PI * r;
  const offset = circ - (pct / 100) * circ;

  return (
    <div style={{ position: 'relative', width: size, height: size, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>
      <svg width={size} height={size} style={{ transform: 'rotate(-90deg)' }}>
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="rgba(148,163,184,0.14)" strokeWidth={stroke} />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={r}
          fill="none"
          stroke={color}
          strokeWidth={stroke}
          strokeLinecap="round"
          strokeDasharray={circ}
          strokeDashoffset={offset}
          style={{
            transition: 'stroke-dashoffset 0.7s cubic-bezier(0.22, 1, 0.36, 1), stroke 0.3s ease',
            filter: `drop-shadow(0 0 8px ${color}66)`
          }}
        />
      </svg>
      <div style={{ position: 'absolute', textAlign: 'center' }}>
        <div className="kpi-value" style={{ fontSize: size * 0.23, color: '#fff', lineHeight: 1 }}>
          {label !== undefined ? label : Math.round(value)}
        </div>
        {sublabel && (
          <div style={{ fontSize: '0.62rem', color: 'var(--text-dim)', fontWeight: 600, marginTop: '2px' }}>{sublabel}</div>
        )}
      </div>
    </div>
  );
}

// Navigation Sidebar
function Sidebar({ activeTab, setActiveTab }) {
  const { stats, threatAlerts, nftablesStatus } = useZtna();
  const navItems = [
    { id: 'overview', label: 'SOC Live Overview', icon: Activity },
    { id: 'topology', label: 'Micro-Segmentation', icon: Network, badge: stats.blocked_attacks > 0 ? stats.blocked_attacks : null },
    { id: 'auth_posture', label: 'Continuous Auth & Posture', icon: Laptop, badge: stats.active_sessions > 0 ? stats.active_sessions : null },
    { id: 'simulator', label: 'Threat & Access Simulator', icon: TerminalIcon },
    { id: 'policies', label: 'Zero Trust Policy Engine', icon: Sliders },
    { id: 'reports', label: 'Compliance & Audit', icon: FileText }
  ];

  const elevated = threatAlerts.length > 0 || (nftablesStatus?.quarantined_ips || []).length > 0;

  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <div className="logo-icon-wrapper">
          <ShieldCheck size={20} color="var(--accent-primary)" />
        </div>
        <div className="logo-text">
          <h1>ZTNA SENTINEL</h1>
          <p>Zero Trust Platform</p>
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
              <Icon size={16} color={isActive ? 'var(--accent-primary)' : 'var(--text-dim)'} />
              <span style={{ flex: 1 }}>{item.label}</span>
              {item.badge && (
                <span style={{
                  fontSize: '0.66rem',
                  padding: '2px 7px',
                  borderRadius: '9999px',
                  background: item.id === 'topology' ? 'rgba(244, 63, 94, 0.16)' : 'rgba(34, 211, 238, 0.16)',
                  color: item.id === 'topology' ? '#fda4af' : 'var(--text-cyan)',
                  fontWeight: 700
                }}>
                  {item.badge}
                </span>
              )}
            </div>
          );
        })}
      </nav>

      {/* Perimeter Threat & Firewall Status Footer */}
      <div style={{
        margin: '0 12px 14px',
        padding: '13px 14px',
        borderRadius: 'var(--radius-sm)',
        background: 'rgba(4, 7, 14, 0.55)',
        border: '1px solid var(--border-subtle)'
      }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '7px' }}>
          <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '5px' }}>
            <AlertTriangle size={12} color={elevated ? '#fbbf24' : '#34d399'} /> Threat Posture
          </span>
          <span style={{
            fontSize: '0.66rem',
            fontWeight: 700,
            letterSpacing: '0.04em',
            color: elevated ? '#fb7185' : '#34d399'
          }}>
            {elevated ? 'ELEVATED' : 'NOMINAL'}
          </span>
        </div>
        <div style={{ height: '5px', background: 'rgba(255,255,255,0.06)', borderRadius: '999px', overflow: 'hidden', marginBottom: '10px' }}>
          <div style={{
            width: elevated ? '76%' : '22%',
            height: '100%',
            borderRadius: '999px',
            background: elevated ? 'linear-gradient(90deg, #f59e0b, #f43f5e)' : 'linear-gradient(90deg, #10b981, var(--accent-primary))',
            transition: 'width 0.45s cubic-bezier(0.22, 1, 0.36, 1)'
          }} />
        </div>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontSize: '0.68rem', color: 'var(--text-dim)' }}>
          <span style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
            <span className="live-pulse" style={{ width: '5px', height: '5px' }} />
            nftables PEP
          </span>
          <span className="font-mono">v2.5 NIST</span>
        </div>
      </div>
    </aside>
  );
}

// Topbar Header
function Topbar({ activeTab, onSwitchView, theme, setTheme }) {
  const { connected, refreshData } = useZtna();
  const [syncing, setSyncing] = useState(false);

  const titles = {
    overview: 'Security Operations Center (SOC) Live Telemetry',
    topology: 'Software-Defined Micro-Segmentation & nftables Enforcement',
    auth_posture: 'Continuous Authentication & Endpoint Posture Assessment',
    simulator: 'Zero Trust Threat & Access Simulator',
    policies: 'Attribute-Based Access Control (ABAC) Policy Decision Engine',
    reports: 'NIST SP 800-207 Zero Trust Security & Performance Audit'
  };

  const handleSync = async () => {
    setSyncing(true);
    await refreshData();
    setTimeout(() => setSyncing(false), 600);
  };

  return (
    <header className="topbar">
      <div className="topbar-left">
        <h2 className="page-title">{titles[activeTab] || 'ZTNA Sentinel'}</h2>
        <div className="live-badge">
          <div className="live-pulse" />
          <span>{connected ? 'LIVE TELEMETRY' : 'POLLING ACTIVE'}</span>
        </div>
      </div>

      <div className="topbar-right">
        <div className="theme-pill-group" title="Switch Accent Theme">
          {[
            { id: 'cyan', color: '#22d3ee', title: 'Obsidian Cyan' },
            { id: 'emerald', color: '#10b981', title: 'Matrix Emerald' },
            { id: 'violet', color: '#a78bfa', title: 'Quantum Violet' }
          ].map(t => (
            <button
              key={t.id}
              title={t.title}
              className={`theme-dot ${theme === t.id ? 'active' : ''}`}
              style={{ background: t.color }}
              onClick={() => setTheme(t.id)}
            />
          ))}
        </div>

        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '6px',
          background: 'rgba(16, 185, 129, 0.07)',
          border: '1px solid rgba(16, 185, 129, 0.24)',
          padding: '5px 11px',
          borderRadius: 'var(--radius-sm)',
          fontSize: '0.74rem',
          color: 'var(--text-muted)'
        }}>
          <Lock size={12} color="#34d399" />
          <span>PEP Gateway: <strong style={{ color: '#fff' }}>Enforced</strong></span>
        </div>

        <button className="btn-secondary" onClick={handleSync} title="Refresh Telemetry Snapshot">
          <span className={syncing ? 'spin-icon' : ''} style={{ display: 'inline-flex' }}>
            <RefreshCw size={13} />
          </span>
          <span>Sync</span>
        </button>

        <button
          className="btn-secondary"
          onClick={onSwitchView}
          style={{ borderColor: 'var(--border-active)', color: 'var(--text-cyan)' }}
          title="Open Corporate Banking Portal"
        >
          <ExternalLink size={13} />
          <span>Bank Portal</span>
        </button>

        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', paddingLeft: '8px', borderLeft: '1px solid var(--border-subtle)' }}>
          <div style={{
            width: '28px',
            height: '28px',
            borderRadius: '50%',
            background: 'linear-gradient(135deg, var(--accent-secondary), var(--accent-primary))',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontWeight: 800,
            fontSize: '0.72rem',
            color: '#030712'
          }}>
            SA
          </div>
          <span style={{ fontSize: '0.78rem', fontWeight: 600, color: 'var(--text-main)' }}>SecOps Admin</span>
        </div>
      </div>
    </header>
  );
}

// Tab 1: SOC Live Overview
function SocOverview({ setActiveTab }) {
  const { stats, auditLogs, threatAlerts, nftablesStatus, clearQuarantine, runScenario, scenarioRunning } = useZtna();
  const [filterDecision, setFilterDecision] = useState('ALL');

  const filteredLogs = auditLogs.filter(log => {
    if (filterDecision === 'ALL') return true;
    return log.decision === filterDecision;
  });

  const totalReqs = Math.max(1, stats.total_requests || 0);
  const allowPct = stats.total_requests > 0 ? Math.round((stats.allowed_requests / totalReqs) * 100) : 100;
  const blockPct = stats.total_requests > 0 ? 100 - allowPct : 0;

  const getDecisionBadge = (decision) => {
    switch (decision) {
      case 'ALLOW':
        return <span className="badge badge-allow"><CheckCircle2 size={11} /> Allow</span>;
      case 'DENY':
        return <span className="badge badge-deny"><XCircle size={11} /> Deny</span>;
      case 'STEP_UP_MFA':
        return <span className="badge badge-stepup"><Clock size={11} /> Step-Up</span>;
      case 'QUARANTINE':
        return <span className="badge badge-quarantine"><AlertOctagon size={11} /> Quarantine</span>;
      default:
        return <span className="badge">{decision}</span>;
    }
  };

  return (
    <div style={{ padding: '22px 26px' }}>
      <div className="kpi-grid">
        <div className="glass-card kpi-card" style={{ animationDelay: '0ms' }}>
          <div>
            <div className="kpi-label">Access Requests</div>
            <div className="kpi-value"><AnimatedNumber value={stats.total_requests} /></div>
            <div className="kpi-subtext" style={{ color: 'var(--text-cyan)' }}>Continuous PDP evaluations</div>
          </div>
          <div className="kpi-icon" style={{ background: 'rgba(34, 211, 238, 0.12)', color: 'var(--accent-primary)' }}>
            <Activity size={20} />
          </div>
        </div>

        <div className="glass-card kpi-card" style={{ animationDelay: '60ms' }}>
          <div>
            <div className="kpi-label">Security Interventions</div>
            <div className="kpi-value" style={{ color: stats.blocked_attacks > 0 ? '#fb7185' : '#fff' }}>
              <AnimatedNumber value={stats.blocked_attacks} />
            </div>
            <div className="kpi-subtext">Blocked breaches & Step-Up</div>
          </div>
          <div className="kpi-icon" style={{ background: 'rgba(244, 63, 94, 0.12)', color: '#fb7185' }}>
            <ShieldAlert size={20} />
          </div>
        </div>

        <div className="glass-card kpi-card" style={{ animationDelay: '120ms' }}>
          <div>
            <div className="kpi-label">Avg Dynamic Trust</div>
            <div className="kpi-value" style={{ color: stats.avg_trust_score >= 80 ? '#34d399' : stats.avg_trust_score >= 60 ? '#fbbf24' : '#fb7185' }}>
              <AnimatedNumber value={stats.avg_trust_score} decimals={1} /> <span style={{ fontSize: '0.85rem', color: 'var(--text-dim)', fontWeight: 500 }}>/ 100</span>
            </div>
            <div className="kpi-subtext">Decays over risk & idle time</div>
          </div>
          <div className="kpi-icon" style={{ background: 'rgba(59, 130, 246, 0.12)', color: '#60a5fa' }}>
            <ShieldCheck size={20} />
          </div>
        </div>

        <div className="glass-card kpi-card" style={{ animationDelay: '180ms', cursor: 'pointer' }} onClick={() => setActiveTab('topology')}>
          <div>
            <div className="kpi-label">Active Micro-Perimeters</div>
            <div className="kpi-value">5 <span style={{ fontSize: '0.85rem', color: 'var(--text-dim)', fontWeight: 500 }}>Zones</span></div>
            <div className="kpi-subtext" style={{ color: '#34d399' }}>
              {nftablesStatus?.counters?.lateral_block_drops || 0} lateral blocks • Inspect →
            </div>
          </div>
          <div className="kpi-icon" style={{ background: 'rgba(16, 185, 129, 0.12)', color: '#34d399' }}>
            <Cpu size={20} />
          </div>
        </div>
      </div>

      {/* Live Enforcement Telemetry Ribbon */}
      <div className="glass-card" style={{ marginBottom: '18px', padding: '14px 18px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '20px', flexWrap: 'wrap' }}>
        <div style={{ flex: '1 1 280px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.73rem', marginBottom: '6px' }}>
            <span style={{ color: 'var(--text-muted)', fontWeight: 600 }}>Zero Trust Decision Ratio (Allow vs Blocked / Step-Up)</span>
            <span className="font-mono" style={{ color: '#fff' }}>
              <span style={{ color: '#34d399' }}>{allowPct}% Allow</span> • <span style={{ color: '#fb7185' }}>{blockPct}% Intercepted</span>
            </span>
          </div>
          <div style={{ height: '7px', borderRadius: '999px', background: 'rgba(244, 63, 94, 0.25)', overflow: 'hidden', display: 'flex' }}>
            <div style={{
              width: `${allowPct}%`,
              background: 'linear-gradient(90deg, #10b981, var(--accent-primary))',
              transition: 'width 0.5s cubic-bezier(0.22, 1, 0.36, 1)'
            }} />
          </div>
        </div>
        <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
          <span className="badge badge-allow">NFT Leases: {(nftablesStatus?.active_leases || []).length}</span>
          <span className="badge badge-deny">NFT Quarantined: {(nftablesStatus?.quarantined_ips || []).length}</span>
          <button className="btn-secondary" style={{ padding: '5px 10px', fontSize: '0.72rem' }} onClick={() => setActiveTab('topology')}>
            <Network size={12} /> Open Topology
          </button>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1.9fr 1.1fr', gap: '18px' }}>
        <div className="glass-card" style={{ padding: '18px 20px' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px', flexWrap: 'wrap', gap: '10px' }}>
            <div>
              <h3 style={{ fontSize: '0.96rem', fontWeight: 700, color: '#fff' }}>Continuous Decision Audit Trail</h3>
              <p style={{ fontSize: '0.74rem', color: 'var(--text-dim)' }}>Policy decision engine evaluations across Identity, Device Posture, and Threat Context</p>
            </div>
            
            <div className="filter-tabs">
              {[
                { id: 'ALL', label: 'All' },
                { id: 'ALLOW', label: 'Allowed' },
                { id: 'STEP_UP_MFA', label: 'Step-Up' },
                { id: 'DENY', label: 'Denied' },
                { id: 'QUARANTINE', label: 'Quarantined' }
              ].map(f => (
                <button
                  key={f.id}
                  onClick={() => setFilterDecision(f.id)}
                  className={`filter-tab-btn ${filterDecision === f.id ? 'active' : ''}`}
                >
                  {f.label}
                </button>
              ))}
            </div>
          </div>

          <div style={{ overflowX: 'auto', maxHeight: '420px', overflowY: 'auto' }}>
            <table className="ztna-table">
              <thead>
                <tr>
                  <th>Timestamp</th>
                  <th>Identity & Zone</th>
                  <th>Resource Target</th>
                  <th>Decision</th>
                  <th>Trust</th>
                  <th>Rationale</th>
                </tr>
              </thead>
              <tbody>
                {filteredLogs.length === 0 ? (
                  <tr>
                    <td colSpan="6" style={{ textAlign: 'center', padding: '40px', color: 'var(--text-dim)', fontSize: '0.78rem' }}>
                      No audit events recorded under this filter — trigger a scenario on the right to see live telemetry.
                    </td>
                  </tr>
                ) : (
                  filteredLogs.map((log, idx) => (
                    <tr key={log.id} className={idx === 0 ? 'row-animate-in' : ''}>
                      <td className="font-mono" style={{ fontSize: '0.74rem', color: 'var(--text-dim)' }}>
                        {log.time_str || new Date(log.timestamp * 1000).toLocaleTimeString()}
                      </td>
                      <td>
                        <div style={{ fontWeight: 600, color: '#fff' }}>{log.username}</div>
                        <div style={{ fontSize: '0.68rem', color: 'var(--text-dim)' }}>{log.role} • {log.source_ip}</div>
                      </td>
                      <td className="font-mono" style={{ fontSize: '0.74rem', color: 'var(--text-cyan)' }}>
                        {log.resource}
                      </td>
                      <td>{getDecisionBadge(log.decision)}</td>
                      <td>
                        <span className="font-mono" style={{
                          fontWeight: 700,
                          fontSize: '0.78rem',
                          color: log.trust_score >= 80 ? '#34d399' : log.trust_score >= 60 ? '#fbbf24' : '#fb7185'
                        }}>
                          {log.trust_score}
                        </span>
                      </td>
                      <td style={{ fontSize: '0.74rem', maxWidth: '240px', lineHeight: '1.35' }}>
                        {log.reason}
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <div className="glass-card">
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <TerminalIcon size={15} color="var(--accent-primary)" />
                <h4 style={{ fontSize: '0.88rem', fontWeight: 700, color: '#fff' }}>Quick Scenario Validation</h4>
              </div>
              <button 
                onClick={() => setActiveTab('simulator')}
                style={{ background: 'transparent', border: 'none', color: 'var(--text-cyan)', fontSize: '0.72rem', cursor: 'pointer', fontWeight: 600 }}
              >
                Full Console →
              </button>
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px' }}>
              <button 
                className="btn-secondary" 
                onClick={() => runScenario('impossible_travel')}
                disabled={scenarioRunning}
                style={{ fontSize: '0.74rem', padding: '9px 10px', justifyContent: 'flex-start' }}
              >
                <Globe size={13} color="#38bdf8" />
                <span>Impossible Travel</span>
              </button>
              <button 
                className="btn-secondary" 
                onClick={() => runScenario('trust_decay')}
                disabled={scenarioRunning}
                style={{ fontSize: '0.74rem', padding: '9px 10px', justifyContent: 'flex-start' }}
              >
                <Clock size={13} color="#fbbf24" />
                <span>Session Decay</span>
              </button>
              <button 
                className="btn-secondary" 
                onClick={() => runScenario('lateral_attack')}
                disabled={scenarioRunning}
                style={{ fontSize: '0.74rem', padding: '9px 10px', justifyContent: 'flex-start' }}
              >
                <Network size={13} color="#f43f5e" />
                <span>Lateral Breach</span>
              </button>
              <button 
                className="btn-secondary" 
                onClick={() => runScenario('posture_degrade')}
                disabled={scenarioRunning}
                style={{ fontSize: '0.74rem', padding: '9px 10px', justifyContent: 'flex-start' }}
              >
                <Laptop size={13} color="#fb7185" />
                <span>Posture Drop</span>
              </button>
            </div>
          </div>

          <div className="glass-card" style={{ flex: 1 }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <AlertOctagon size={15} color="var(--accent-crimson)" />
                <h4 style={{ fontSize: '0.88rem', fontWeight: 700, color: '#fff' }}>SIEM Threat Telemetry</h4>
              </div>
              <span className={`badge ${threatAlerts.length > 0 ? 'badge-deny' : 'badge-allow'}`} style={{ fontSize: '0.64rem' }}>
                {threatAlerts.length} Active
              </span>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', maxHeight: '310px', overflowY: 'auto' }}>
              {threatAlerts.length === 0 ? (
                <div style={{ textAlign: 'center', padding: '36px 12px', color: 'var(--text-dim)', fontSize: '0.78rem' }}>
                  <Check size={22} color="#10b981" style={{ margin: '0 auto 8px', display: 'block' }} />
                  Zero active threats detected. Micro-perimeters secure.
                </div>
              ) : (
                threatAlerts.map(alert => (
                  <div key={alert.id} className="row-animate-in" style={{
                    padding: '10px 12px',
                    borderRadius: 'var(--radius-sm)',
                    background: 'rgba(244, 63, 94, 0.06)',
                    border: '1px solid rgba(244, 63, 94, 0.25)'
                  }}>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '4px' }}>
                      <span style={{ fontSize: '0.73rem', fontWeight: 700, color: '#fb7185' }}>
                        {alert.threat_type}
                      </span>
                      <span className="badge badge-deny" style={{ fontSize: '0.62rem', padding: '1px 5px' }}>
                        {alert.severity}
                      </span>
                    </div>
                    <p style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginBottom: '6px', lineHeight: 1.35 }}>
                      {alert.description}
                    </p>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                      <span className="font-mono" style={{ fontSize: '0.68rem', color: 'var(--text-dim)' }}>
                        Source: {alert.source_ip}
                      </span>
                      <button 
                        onClick={() => clearQuarantine(alert.source_ip)}
                        style={{
                          background: 'transparent',
                          border: 'none',
                          color: 'var(--text-cyan)',
                          fontSize: '0.7rem',
                          cursor: 'pointer',
                          fontWeight: 600
                        }}
                      >
                        Dismiss / Lift
                      </button>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

// Tab 2: Micro-Segmentation Topology, Linux nftables & Lateral Movement Workbench
function TopologyMap() {
  const { trafficFlows, nftablesStatus, allowlistRules, zoneMatrix, clearQuarantine, refreshData } = useZtna();
  const [sourceZone, setSourceZone] = useState('USER_CORPORATE');
  const [destZone, setDestZone] = useState('FINANCE_ZONE');
  const [targetPort, setTargetPort] = useState(443);
  const [userRole, setUserRole] = useState('FINANCE');
  const [trustScore, setTrustScore] = useState(88);
  const [attachToken, setAttachToken] = useState(false);
  const [simulating, setSimulating] = useState(false);
  const [flowFilter, setFlowFilter] = useState('ALL');
  const [subTab, setSubTab] = useState('inspector'); // 'inspector', 'matrix', 'nftables', 'tests'
  const [testSuiteReport, setTestSuiteReport] = useState(null);
  const [runningTests, setRunningTests] = useState(false);
  const [quarantineIpInput, setQuarantineIpInput] = useState('');
  const [showAllowlistModal, setShowAllowlistModal] = useState(false);
  const [newRule, setNewRule] = useState({
    name: 'Dev Workstation to HR API',
    source_zone: 'USER_CORPORATE',
    dest_zone: 'HR_ZONE',
    protocol: 'TCP',
    ports: '443, 8090',
    min_trust: 65,
    allowed_roles: ['EMPLOYEE', 'HR', 'ADMIN'],
    requires_ztna_token: true,
    description: 'Custom brokered inter-zone allowlist policy'
  });

  // Live SVG Packet Animation State
  const [packetAnim, setPacketAnim] = useState(null);
  const animRafRef = useRef(null);
  const lastFlowIdRef = useRef(null);

  const zones = [
    { id: 'DMZ_PUBLIC', name: 'Edge DMZ', subnet: '10.0.1.0/24', icon: Globe, color: '#38bdf8', tier: 'Tier 1', x: 100, isolated: false },
    { id: 'USER_CORPORATE', name: 'Corporate Endpoints', subnet: '10.0.2.0/24', icon: Laptop, color: '#818cf8', tier: 'Tier 2', x: 300, isolated: false },
    { id: 'HR_ZONE', name: 'HR & Payroll Zone', subnet: '10.0.3.0/24', icon: Database, color: '#34d399', tier: 'Tier 3', x: 500, isolated: true },
    { id: 'FINANCE_ZONE', name: 'Treasury & Ledger', subnet: '10.0.4.0/24', icon: Lock, color: '#fbbf24', tier: 'Tier 4', x: 700, isolated: true },
    { id: 'ADMIN_CORE', name: 'Admin / K8s Core', subnet: '10.0.5.0/24', icon: Server, color: '#f87171', tier: 'Tier 5', x: 900, isolated: true }
  ];

  const zoneCoords = {
    DMZ_PUBLIC: { x: 100, y: 26 },
    USER_CORPORATE: { x: 300, y: 26 },
    HR_ZONE: { x: 500, y: 26 },
    FINANCE_ZONE: { x: 700, y: 26 },
    ADMIN_CORE: { x: 900, y: 26 }
  };
  const pepCoord = { x: 500, y: 175 };

  const evalQuadratic = (p0, cp, p1, t) => {
    const u = 1 - t;
    return {
      x: u * u * p0.x + 2 * u * t * cp.x + t * t * p1.x,
      y: u * u * p0.y + 2 * u * t * cp.y + t * t * p1.y
    };
  };

  const triggerPacketAnimation = (src, dst, allowed, labelText) => {
    if (animRafRef.current) cancelAnimationFrame(animRafRef.current);
    const pSrc = zoneCoords[src] || zoneCoords.USER_CORPORATE;
    const pDst = zoneCoords[dst] || zoneCoords.FINANCE_ZONE;
    const cpIn = { x: (pSrc.x + pepCoord.x) / 2, y: 120 };
    const cpOut = { x: (pepCoord.x + pDst.x) / 2, y: 120 };
    const start = performance.now();
    const totalDuration = allowed ? 1400 : 1200;

    const step = (now) => {
      const elapsed = now - start;
      const p = Math.min(1, elapsed / totalDuration);

      if (p < 0.5) {
        const t = p / 0.5;
        const pos = evalQuadratic(pSrc, cpIn, pepCoord, t);
        setPacketAnim({
          x: pos.x,
          y: pos.y,
          phase: 'inbound',
          allowed,
          src,
          dst,
          label: labelText,
          impact: false
        });
      } else if (allowed) {
        const t = (p - 0.5) / 0.5;
        const pos = evalQuadratic(pepCoord, cpOut, pDst, t);
        setPacketAnim({
          x: pos.x,
          y: pos.y,
          phase: 'outbound',
          allowed: true,
          src,
          dst,
          label: labelText,
          impact: t < 0.25
        });
      } else {
        setPacketAnim({
          x: pepCoord.x,
          y: pepCoord.y,
          phase: 'blocked',
          allowed: false,
          src,
          dst,
          label: labelText,
          impact: true
        });
      }

      if (p < 1) {
        animRafRef.current = requestAnimationFrame(step);
      } else {
        setTimeout(() => setPacketAnim(null), 500);
      }
    };

    animRafRef.current = requestAnimationFrame(step);
  };

  // Trigger animation when a new WebSocket flow arrives
  useEffect(() => {
    if (trafficFlows.length > 0 && trafficFlows[0].id !== lastFlowIdRef.current) {
      const latest = trafficFlows[0];
      if (lastFlowIdRef.current !== null) {
        triggerPacketAnimation(
          latest.source_zone,
          latest.dest_zone,
          latest.allowed,
          `${latest.protocol || 'TCP'}:${latest.port}`
        );
      }
      lastFlowIdRef.current = latest.id;
    }
  }, [trafficFlows]);

  useEffect(() => {
    return () => {
      if (animRafRef.current) cancelAnimationFrame(animRafRef.current);
    };
  }, []);

  const handleTestFlow = async () => {
    setSimulating(true);
    try {
      const effectiveTrust = attachToken ? trustScore : 0.0;
      const url = `/api/network/simulate-flow?source_zone=${sourceZone}&dest_zone=${destZone}&port=${targetPort}&has_token=${attachToken}&trust_score=${effectiveTrust}&user_role=${encodeURIComponent(userRole)}`;
      const res = await fetch(url, { method: 'POST' });
      const flow = await res.json();
      triggerPacketAnimation(flow.source_zone, flow.dest_zone, flow.allowed, `TCP:${flow.port}`);
      lastFlowIdRef.current = flow.id;
      await refreshData();
    } catch (e) {
      console.error(e);
    } finally {
      setSimulating(false);
    }
  };

  const handleRunLateralSuite = async () => {
    setRunningTests(true);
    try {
      const res = await fetch('/api/network/test-lateral-movement', { method: 'POST' });
      const report = await res.json();
      setTestSuiteReport(report);
      triggerPacketAnimation('USER_CORPORATE', 'FINANCE_ZONE', true, '8-TEST SUITE');
      await refreshData();
    } catch (e) {
      console.error(e);
    } finally {
      setRunningTests(false);
    }
  };

  const handleToggleRule = async (ruleId) => {
    try {
      await fetch(`/api/network/allowlist/${ruleId}/toggle`, { method: 'POST' });
      await refreshData();
    } catch (e) {
      console.error(e);
    }
  };

  const handleDeleteRule = async (ruleId) => {
    try {
      await fetch(`/api/network/allowlist/${ruleId}`, { method: 'DELETE' });
      await refreshData();
    } catch (e) {
      console.error(e);
    }
  };

  const handleAddAllowlistRule = async (e) => {
    e.preventDefault();
    try {
      const parsedPorts = String(newRule.ports)
        .split(',')
        .map(s => parseInt(s.trim(), 10))
        .filter(n => !isNaN(n) && n > 0 && n <= 65535);
      await fetch('/api/network/allowlist', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ...newRule,
          ports: parsedPorts.length ? parsedPorts : [443]
        })
      });
      setShowAllowlistModal(false);
      await refreshData();
    } catch (err) {
      console.error(err);
    }
  };

  const handleQuarantineIp = async () => {
    if (!quarantineIpInput.trim()) return;
    try {
      await fetch(`/api/network/quarantine?ip=${encodeURIComponent(quarantineIpInput.trim())}&reason=SecOps+Manual+nftables+Drop`, {
        method: 'POST'
      });
      setQuarantineIpInput('');
      await refreshData();
    } catch (e) {
      console.error(e);
    }
  };

  const filteredFlows = trafficFlows.filter(f => {
    if (flowFilter === 'ALLOW') return f.allowed;
    if (flowFilter === 'BLOCK') return !f.allowed;
    return true;
  });

  const counters = nftablesStatus?.counters || {
    allow_packets: 0,
    pdp_lease_packets: 0,
    lateral_block_drops: 0,
    quarantine_drops: 0,
    default_deny_drops: 0
  };
  const totalDrops = (counters.lateral_block_drops || 0) + (counters.quarantine_drops || 0) + (counters.default_deny_drops || 0);

  return (
    <div style={{ padding: '20px 24px' }}>
      {/* Micro-Segmentation Enforcement Telemetry Strip */}
      <div className="kpi-grid" style={{ marginBottom: '18px' }}>
        <div className="glass-card kpi-card">
          <div>
            <div className="kpi-label">Firewall Engine</div>
            <div style={{ fontSize: '0.96rem', fontWeight: 700, color: '#fff' }}>
              {nftablesStatus?.kernel_enforced ? 'Linux Kernel nftables' : 'nftables + SDN PEP'}
            </div>
            <div className="kpi-subtext" style={{ color: '#34d399' }}>Default-Deny (policy drop)</div>
          </div>
          <div className="kpi-icon" style={{ background: 'rgba(16, 185, 129, 0.12)', color: '#34d399' }}>
            <ShieldCheck size={18} />
          </div>
        </div>

        <div className="glass-card kpi-card">
          <div>
            <div className="kpi-label">Permitted Flows</div>
            <div className="kpi-value" style={{ color: '#34d399' }}>{counters.allow_packets}</div>
            <div className="kpi-subtext">{counters.pdp_lease_packets} via PDP ephemeral leases</div>
          </div>
          <div className="kpi-icon" style={{ background: 'rgba(56, 189, 248, 0.12)', color: '#38bdf8' }}>
            <Activity size={18} />
          </div>
        </div>

        <div className="glass-card kpi-card">
          <div>
            <div className="kpi-label">Blocked Lateral / Drops</div>
            <div className="kpi-value" style={{ color: totalDrops > 0 ? '#fb7185' : '#fff' }}>{totalDrops}</div>
            <div className="kpi-subtext">{counters.lateral_block_drops} lateral traps • {counters.quarantine_drops} quarantine</div>
          </div>
          <div className="kpi-icon" style={{ background: 'rgba(244, 63, 94, 0.12)', color: '#fb7185' }}>
            <ShieldAlert size={18} />
          </div>
        </div>

        <div className="glass-card kpi-card">
          <div>
            <div className="kpi-label">Active Allowlists & Leases</div>
            <div className="kpi-value" style={{ color: '#818cf8' }}>
              {allowlistRules.filter(r => r.enabled).length} <span style={{ fontSize: '0.85rem', color: 'var(--text-dim)', fontWeight: 400 }}>rules</span>
            </div>
            <div className="kpi-subtext">{(nftablesStatus?.active_leases || []).length} live PDP leases</div>
          </div>
          <div className="kpi-icon" style={{ background: 'rgba(139, 92, 246, 0.12)', color: '#a78bfa' }}>
            <Key size={18} />
          </div>
        </div>
      </div>

      {/* Animated 5-Zone Micro-Segmentation Architecture + Live SVG Packet Flow */}
      <div className="glass-card" style={{ padding: '22px 24px', marginBottom: '20px', position: 'relative', overflow: 'hidden' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px', flexWrap: 'wrap', gap: '10px' }}>
          <div>
            <span style={{ fontSize: '0.78rem', fontWeight: 700, textTransform: 'uppercase', color: 'var(--text-cyan)', letterSpacing: '0.06em' }}>
              Software-Defined 5-Zone Isolation Topology
            </span>
            <p style={{ fontSize: '0.74rem', color: 'var(--text-dim)', marginTop: '2px' }}>
              Click any zone to select Source/Target. Transmit a packet below to watch live nftables PEP inspection.
            </p>
          </div>
          <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
            <span className="badge badge-allow">
              <ShieldCheck size={12} /> 5 Isolated Docker Bridges
            </span>
            <span className="badge badge-quarantine">
              <Lock size={12} /> Default-Deny Active
            </span>
          </div>
        </div>

        {/* 5 Zone Cards Row */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: '14px', position: 'relative', zIndex: 3 }}>
          {zones.map(z => {
            const Icon = z.icon;
            const isSource = sourceZone === z.id;
            const isDest = destZone === z.id;
            const isAnimHit = packetAnim && ((packetAnim.phase === 'inbound' && packetAnim.src === z.id) || (packetAnim.phase === 'outbound' && packetAnim.dst === z.id));
            return (
              <div
                key={z.id}
                className="zone-node-card"
                onClick={() => {
                  if (sourceZone !== z.id && destZone !== z.id) {
                    setDestZone(z.id);
                  } else if (destZone === z.id && sourceZone !== z.id) {
                    setSourceZone(z.id);
                  }
                }}
                style={{
                  cursor: 'pointer',
                  background: isSource
                    ? 'rgba(6, 182, 212, 0.16)'
                    : isDest
                    ? 'rgba(245, 158, 11, 0.15)'
                    : 'rgba(15, 20, 31, 0.85)',
                  border: `1px solid ${isSource ? '#06b6d4' : isDest ? '#f59e0b' : isAnimHit ? z.color : 'rgba(255,255,255,0.09)'}`,
                  borderRadius: '10px',
                  padding: '14px 12px',
                  textAlign: 'center',
                  boxShadow: isSource
                    ? '0 0 20px rgba(6, 182, 212, 0.25)'
                    : isDest
                    ? '0 0 20px rgba(245, 158, 11, 0.22)'
                    : 'none',
                  position: 'relative'
                }}
              >
                {(isSource || isDest) && (
                  <span style={{
                    position: 'absolute',
                    top: '6px',
                    right: '6px',
                    fontSize: '0.6rem',
                    fontWeight: 800,
                    padding: '1px 5px',
                    borderRadius: '4px',
                    background: isSource ? '#06b6d4' : '#f59e0b',
                    color: '#050810'
                  }}>
                    {isSource ? 'SRC' : 'DST'}
                  </span>
                )}
                <div style={{
                  width: '36px',
                  height: '36px',
                  borderRadius: '8px',
                  background: `${z.color}22`,
                  color: z.color,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  margin: '0 auto 8px'
                }}>
                  <Icon size={18} />
                </div>
                <div style={{ fontSize: '0.82rem', fontWeight: 700, color: '#fff', marginBottom: '2px' }}>{z.name}</div>
                <div className="font-mono" style={{ fontSize: '0.7rem', color: z.color, marginBottom: '6px' }}>{z.subnet}</div>
                <div style={{ display: 'flex', justifyContent: 'center', gap: '4px', flexWrap: 'wrap' }}>
                  <span style={{ fontSize: '0.63rem', padding: '1px 6px', borderRadius: '4px', background: 'rgba(255,255,255,0.06)', color: 'var(--text-dim)' }}>
                    {z.tier}
                  </span>
                  {z.isolated && (
                    <span style={{ fontSize: '0.63rem', padding: '1px 6px', borderRadius: '4px', background: 'rgba(244,63,94,0.1)', color: '#fb7185' }}>
                      Internal
                    </span>
                  )}
                </div>
              </div>
            );
          })}
        </div>

        {/* Interactive Animated SVG Routing Mesh -> Central PEP Core */}
        <div style={{ position: 'relative', width: '100%', height: '205px', marginTop: '-4px' }}>
          <svg viewBox="0 0 1000 205" preserveAspectRatio="none" style={{ width: '100%', height: '100%', display: 'block' }}>
            <defs>
              <filter id="packetGlow" x="-50%" y="-50%" width="200%" height="200%">
                <feGaussianBlur stdDeviation="4" result="coloredBlur" />
                <feMerge>
                  <feMergeNode in="coloredBlur" />
                  <feMergeNode in="SourceGraphic" />
                </feMerge>
              </filter>
            </defs>

            {zones.map(z => {
              const isSelectedSrc = z.id === sourceZone;
              const isSelectedDst = z.id === destZone;
              const cpX = (z.x + pepCoord.x) / 2;
              const d = `M ${z.x} 8 Q ${cpX} 115 ${pepCoord.x} 165`;
              return (
                <g key={z.id}>
                  <path
                    d={d}
                    fill="none"
                    stroke={isSelectedSrc ? '#06b6d4' : isSelectedDst ? '#f59e0b' : 'rgba(148, 163, 184, 0.2)'}
                    strokeWidth={isSelectedSrc || isSelectedDst ? 2.5 : 1.5}
                    className={isSelectedSrc || isSelectedDst ? 'svg-dash-flow' : ''}
                  />
                  <circle cx={z.x} cy={8} r={4} fill={z.color} />
                </g>
              );
            })}

            {/* Impact Shockwave on PEP Firewall Core */}
            {packetAnim && packetAnim.impact && (
              <circle
                cx={pepCoord.x}
                cy={165}
                r={26}
                fill="none"
                stroke={packetAnim.allowed ? '#10b981' : '#f43f5e'}
                strokeWidth="3"
                style={{
                  transformOrigin: `${pepCoord.x}px 165px`,
                  animation: `${packetAnim.allowed ? 'allowRipple' : 'blockShockwave'} 0.65s ease-out infinite`
                }}
              />
            )}

            {/* Live Travelling Packet Orb */}
            {packetAnim && (
              <g filter="url(#packetGlow)">
                <circle
                  cx={packetAnim.x}
                  cy={packetAnim.y}
                  r={packetAnim.phase === 'blocked' ? 11 : 8}
                  fill={packetAnim.phase === 'inbound' ? '#38bdf8' : packetAnim.allowed ? '#10b981' : '#f43f5e'}
                />
                <circle
                  cx={packetAnim.x}
                  cy={packetAnim.y}
                  r={14}
                  fill="none"
                  stroke={packetAnim.phase === 'inbound' ? '#38bdf8' : packetAnim.allowed ? '#10b981' : '#f43f5e'}
                  strokeWidth="1.5"
                  opacity="0.65"
                />
                <rect
                  x={packetAnim.x - 46}
                  y={packetAnim.y - 28}
                  width="92"
                  height="18"
                  rx="4"
                  fill="#0a0e17"
                  stroke={packetAnim.phase === 'inbound' ? '#38bdf8' : packetAnim.allowed ? '#10b981' : '#f43f5e'}
                  strokeWidth="1"
                />
                <text
                  x={packetAnim.x}
                  y={packetAnim.y - 16}
                  textAnchor="middle"
                  fill="#fff"
                  fontSize="10"
                  fontFamily="JetBrains Mono, monospace"
                  fontWeight="700"
                >
                  {packetAnim.phase === 'blocked' ? 'DROP [NFT]' : packetAnim.label}
                </text>
              </g>
            )}
          </svg>

          {/* Central Glowing PEP & Linux nftables Firewall Gateway Box */}
          <div
            className="pep-core-glow"
            style={{
              position: 'absolute',
              left: '50%',
              bottom: '6px',
              transform: 'translateX(-50%)',
              width: 'min(580px, 92%)',
              padding: '12px 18px',
              borderRadius: '10px',
              background: packetAnim?.phase === 'blocked'
                ? 'rgba(244, 63, 94, 0.18)'
                : 'rgba(10, 18, 32, 0.94)',
              border: `1px solid ${packetAnim?.phase === 'blocked' ? '#f43f5e' : 'rgba(6, 182, 212, 0.5)'}`,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              gap: '12px',
              transition: 'background 0.2s ease, border-color 0.2s ease'
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
              {packetAnim?.phase === 'blocked' ? (
                <ShieldAlert size={22} color="#fb7185" />
              ) : (
                <ShieldCheck size={22} color="#06b6d4" />
              )}
              <div>
                <div style={{ fontSize: '0.82rem', fontWeight: 700, color: '#fff' }}>
                  ZTNA PEP Broker & Linux <code style={{ color: '#38bdf8' }}>nftables</code> Firewall Core
                </div>
                <div style={{ fontSize: '0.7rem', color: 'var(--text-dim)' }}>
                  {packetAnim?.phase === 'blocked'
                    ? 'LATERAL TRAVERSAL INTERCEPTED • Packet dropped by Default-Deny policy'
                    : 'Inspects all East-West & North-South flows • Enforces Dynamic PDP Trust Leases'}
                </div>
              </div>
            </div>
            <span className={`badge ${packetAnim?.phase === 'blocked' ? 'badge-deny' : 'badge-compliant'}`}>
              {packetAnim?.phase === 'blocked' ? 'PACKET DROPPED' : '100% BROKERED'}
            </span>
          </div>
        </div>
      </div>

      {/* Micro-Segmentation Workbench Sub-Tabs */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px', flexWrap: 'wrap', gap: '10px' }}>
        <div className="filter-tabs" style={{ padding: '4px', gap: '4px' }}>
          {[
            { id: 'inspector', label: '1. Packet Injector & Flow Logs' },
            { id: 'matrix', label: '2. 5x5 Zone Matrix & Allowlists' },
            { id: 'nftables', label: '3. Linux nftables & PDP Leases' },
            { id: 'tests', label: '4. Lateral Movement Test Suite' }
          ].map(tab => (
            <button
              key={tab.id}
              onClick={() => setSubTab(tab.id)}
              className={`filter-tab-btn ${subTab === tab.id ? 'active' : ''}`}
              style={{ fontSize: '0.76rem', padding: '7px 12px' }}
            >
              {tab.label}
            </button>
          ))}
        </div>

        <button
          className="btn-primary"
          onClick={() => { setSubTab('tests'); handleRunLateralSuite(); }}
          disabled={runningTests}
          style={{ background: 'linear-gradient(135deg, #0ea5e9, #2563eb)' }}
        >
          <Zap size={14} />
          <span>{runningTests ? 'Running 8 Attack Vectors...' : 'Verify Lateral Defense (Auto-Test)'}</span>
        </button>
      </div>

      {/* SUB-TAB 1: Packet Injector & Live Flow Table */}
      {subTab === 'inspector' && (
        <div style={{ display: 'grid', gridTemplateColumns: '340px 1fr', gap: '18px' }} className="tab-animate">
          <div className="glass-card">
            <h4 style={{ fontSize: '0.92rem', fontWeight: 700, color: '#fff', marginBottom: '12px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Play size={15} color="#06b6d4" /> Micro-Segment Packet Injector
            </h4>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px', marginBottom: '10px' }}>
              <div>
                <label style={{ fontSize: '0.72rem', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Source Zone</label>
                <select
                  value={sourceZone}
                  onChange={e => setSourceZone(e.target.value)}
                  style={{ width: '100%', background: '#090d16', border: '1px solid var(--border-subtle)', color: '#fff', padding: '7px 8px', borderRadius: '6px', fontSize: '0.78rem' }}
                >
                  {zones.map(z => <option key={z.id} value={z.id}>{z.name}</option>)}
                </select>
              </div>
              <div>
                <label style={{ fontSize: '0.72rem', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Target Zone</label>
                <select
                  value={destZone}
                  onChange={e => setDestZone(e.target.value)}
                  style={{ width: '100%', background: '#090d16', border: '1px solid var(--border-subtle)', color: '#fff', padding: '7px 8px', borderRadius: '6px', fontSize: '0.78rem' }}
                >
                  {zones.map(z => <option key={z.id} value={z.id}>{z.name}</option>)}
                </select>
              </div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px', marginBottom: '10px' }}>
              <div>
                <label style={{ fontSize: '0.72rem', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Target Port</label>
                <select
                  value={targetPort}
                  onChange={e => setTargetPort(parseInt(e.target.value, 10))}
                  style={{ width: '100%', background: '#090d16', border: '1px solid var(--border-subtle)', color: '#fff', padding: '7px 8px', borderRadius: '6px', fontSize: '0.78rem' }}
                >
                  <option value={443}>443 (HTTPS / ZTNA)</option>
                  <option value={8090}>8090 (Controller API)</option>
                  <option value={5432}>5432 (Postgres DB)</option>
                  <option value={22}>22 (SSH Lateral)</option>
                  <option value={445}>445 (SMB Lateral)</option>
                  <option value={3389}>3389 (RDP Lateral)</option>
                  <option value={80}>80 (HTTP Public)</option>
                </select>
              </div>
              <div>
                <label style={{ fontSize: '0.72rem', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Identity Role</label>
                <select
                  value={userRole}
                  onChange={e => setUserRole(e.target.value)}
                  style={{ width: '100%', background: '#090d16', border: '1px solid var(--border-subtle)', color: '#fff', padding: '7px 8px', borderRadius: '6px', fontSize: '0.78rem' }}
                >
                  <option value="ADMIN">ADMIN (Tier 5)</option>
                  <option value="FINANCE">FINANCE (Tier 4)</option>
                  <option value="HR">HR (Tier 3)</option>
                  <option value="EMPLOYEE">EMPLOYEE (Tier 2)</option>
                  <option value="GUEST">GUEST (Tier 1)</option>
                </select>
              </div>
            </div>

            <div style={{ padding: '10px', background: 'rgba(0,0,0,0.22)', borderRadius: '6px', marginBottom: '12px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: attachToken ? '10px' : '0' }}>
                <input
                  type="checkbox"
                  id="tokenToggle"
                  checked={attachToken}
                  onChange={e => setAttachToken(e.target.checked)}
                />
                <label htmlFor="tokenToggle" style={{ fontSize: '0.78rem', color: 'var(--text-main)', cursor: 'pointer', fontWeight: 600 }}>
                  Attach Validated ZTNA Token
                </label>
              </div>
              {attachToken && (
                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.72rem', color: 'var(--text-dim)', marginBottom: '4px' }}>
                    <span>Dynamic Trust Score</span>
                    <span className="font-mono" style={{ color: trustScore >= 80 ? '#34d399' : '#fbbf24', fontWeight: 700 }}>{trustScore}/100</span>
                  </div>
                  <input
                    type="range"
                    min="0"
                    max="100"
                    value={trustScore}
                    onChange={e => setTrustScore(parseInt(e.target.value, 10))}
                    style={{ width: '100%' }}
                  />
                </div>
              )}
            </div>

            <button
              className="btn-primary"
              onClick={handleTestFlow}
              disabled={simulating}
              style={{ width: '100%', justifyContent: 'center' }}
            >
              <Play size={14} />
              <span>{simulating ? 'Inspecting Packet...' : 'Transmit Inter-Zone Packet'}</span>
            </button>

            <div style={{ display: 'flex', gap: '6px', marginTop: '10px' }}>
              <button
                className="btn-danger"
                style={{ flex: 1, justifyContent: 'center', fontSize: '0.72rem' }}
                onClick={() => {
                  setSourceZone('USER_CORPORATE');
                  setDestZone('FINANCE_ZONE');
                  setTargetPort(5432);
                  setAttachToken(false);
                }}
              >
                Preset: DB Attack
              </button>
              <button
                className="btn-secondary"
                style={{ flex: 1, justifyContent: 'center', fontSize: '0.72rem' }}
                onClick={() => {
                  setSourceZone('USER_CORPORATE');
                  setDestZone('FINANCE_ZONE');
                  setTargetPort(443);
                  setUserRole('FINANCE');
                  setTrustScore(92);
                  setAttachToken(true);
                }}
              >
                Preset: Valid Finance
              </button>
            </div>
          </div>

          <div className="glass-card">
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px', flexWrap: 'wrap', gap: '8px' }}>
              <h4 style={{ fontSize: '0.92rem', fontWeight: 700, color: '#fff' }}>
                Permitted & Blocked Inter-Zone Traffic Log
              </h4>
              <div className="filter-tabs">
                {[
                  { id: 'ALL', label: `All (${trafficFlows.length})` },
                  { id: 'ALLOW', label: 'Permitted' },
                  { id: 'BLOCK', label: 'Blocked' }
                ].map(f => (
                  <button
                    key={f.id}
                    onClick={() => setFlowFilter(f.id)}
                    className={`filter-tab-btn ${flowFilter === f.id ? 'active' : ''}`}
                  >
                    {f.label}
                  </button>
                ))}
              </div>
            </div>

            <div style={{ maxHeight: '380px', overflowY: 'auto' }}>
              <table className="ztna-table">
                <thead>
                  <tr>
                    <th>Time</th>
                    <th>Source → Target</th>
                    <th>Port</th>
                    <th>Rule / Prefix</th>
                    <th>Action</th>
                    <th>Rationale</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredFlows.length === 0 ? (
                    <tr>
                      <td colSpan="6" style={{ textAlign: 'center', padding: '32px', color: 'var(--text-dim)' }}>
                        No traffic flows recorded under this filter yet.
                      </td>
                    </tr>
                  ) : (
                    filteredFlows.map((flow, idx) => (
                      <tr key={flow.id} className={idx === 0 ? 'row-animate-in' : ''}>
                        <td className="font-mono" style={{ fontSize: '0.7rem', color: 'var(--text-dim)' }}>
                          {flow.time_str || new Date(flow.timestamp * 1000).toLocaleTimeString()}
                        </td>
                        <td style={{ fontSize: '0.76rem' }}>
                          <div>
                            <span style={{ color: '#fff', fontWeight: 600 }}>{flow.source_zone}</span>
                            <ArrowRight size={11} style={{ margin: '0 4px', color: 'var(--text-dim)', verticalAlign: 'middle' }} />
                            <span style={{ color: 'var(--text-cyan)', fontWeight: 600 }}>{flow.dest_zone}</span>
                          </div>
                          <div className="font-mono" style={{ fontSize: '0.67rem', color: 'var(--text-dim)' }}>
                            {flow.source_ip} → {flow.dest_ip}
                          </div>
                        </td>
                        <td className="font-mono" style={{ fontSize: '0.74rem' }}>
                          {flow.protocol || 'TCP'}:{flow.port}
                        </td>
                        <td className="font-mono" style={{ fontSize: '0.68rem', color: flow.allowed ? '#34d399' : '#fb7185' }}>
                          {flow.rule_id || 'NFT'}
                        </td>
                        <td>
                          {flow.allowed ? (
                            <span className="badge badge-allow">FORWARDED</span>
                          ) : (
                            <span className="badge badge-deny">BLOCKED</span>
                          )}
                        </td>
                        <td style={{ fontSize: '0.73rem', maxWidth: '250px', lineHeight: 1.35 }}>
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
      )}

      {/* SUB-TAB 2: 5x5 Zone Matrix & Allowlist Editor */}
      {subTab === 'matrix' && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '18px' }} className="tab-animate">
          <div className="glass-card">
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
              <div>
                <h4 style={{ fontSize: '0.94rem', fontWeight: 700, color: '#fff' }}>5×5 Inter-Zone Default-Deny Access Matrix</h4>
                <p style={{ fontSize: '0.74rem', color: 'var(--text-dim)' }}>Click any cell to pre-load that zone pair into the Packet Injector.</p>
              </div>
              <span className="badge badge-deny">Implicit Default-Deny Everywhere Else</span>
            </div>

            {zoneMatrix && (
              <div style={{ overflowX: 'auto' }}>
                <table className="ztna-table">
                  <thead>
                    <tr>
                      <th>Source \ Destination</th>
                      {zoneMatrix.zones.map(z => (
                        <th key={z} style={{ textAlign: 'center' }}>{z}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {zoneMatrix.zones.map(src => (
                      <tr key={src}>
                        <td style={{ fontWeight: 700, color: '#fff', fontSize: '0.76rem' }}>{src}</td>
                        {zoneMatrix.zones.map(dst => {
                          const cell = zoneMatrix.matrix[src]?.[dst] || { posture: 'DEFAULT_DENY' };
                          const bg = cell.posture === 'BROKERED_ZTNA'
                            ? 'rgba(56, 189, 248, 0.14)'
                            : cell.posture === 'ALLOW_PUBLIC'
                            ? 'rgba(16, 185, 129, 0.14)'
                            : cell.posture === 'INTRA_ZONE'
                            ? 'rgba(139, 92, 246, 0.14)'
                            : 'rgba(244, 63, 94, 0.1)';
                          const color = cell.posture === 'BROKERED_ZTNA'
                            ? '#38bdf8'
                            : cell.posture === 'ALLOW_PUBLIC'
                            ? '#34d399'
                            : cell.posture === 'INTRA_ZONE'
                            ? '#c4b5fd'
                            : '#fb7185';
                          return (
                            <td
                              key={dst}
                              className="matrix-cell"
                              onClick={() => {
                                setSourceZone(src);
                                setDestZone(dst);
                                setSubTab('inspector');
                              }}
                              style={{
                                textAlign: 'center',
                                background: bg,
                                color,
                                cursor: 'pointer',
                                border: '1px solid rgba(255,255,255,0.05)',
                                padding: '10px 8px'
                              }}
                            >
                              <div style={{ fontSize: '0.68rem', fontWeight: 700 }}>{cell.posture.replace('_', ' ')}</div>
                              {cell.min_trust !== null && cell.min_trust > 0 && (
                                <div className="font-mono" style={{ fontSize: '0.64rem', opacity: 0.85 }}>Trust ≥ {cell.min_trust}</div>
                              )}
                            </td>
                          );
                        })}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>

          <div className="glass-card">
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
              <div>
                <h4 style={{ fontSize: '0.94rem', fontWeight: 700, color: '#fff' }}>Inter-Zone Traffic Allowlist Rules</h4>
                <span style={{ fontSize: '0.73rem', color: 'var(--text-dim)' }}>Synced with network/configs/allowlist.json & nftables</span>
              </div>
              <button className="btn-primary" onClick={() => setShowAllowlistModal(true)}>
                <Plus size={14} /> <span>Add Allowlist Rule</span>
              </button>
            </div>

            <div style={{ overflowX: 'auto' }}>
              <table className="ztna-table">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Rule Name</th>
                    <th>Path (Src → Dst)</th>
                    <th>Ports</th>
                    <th>Min Trust & Token</th>
                    <th>Allowed Roles</th>
                    <th>Status / Controls</th>
                  </tr>
                </thead>
                <tbody>
                  {allowlistRules.map(rule => (
                    <tr key={rule.id} style={{ opacity: rule.enabled ? 1 : 0.55 }}>
                      <td className="font-mono" style={{ fontWeight: 700, color: '#38bdf8' }}>{rule.id}</td>
                      <td style={{ color: '#fff', fontWeight: 600 }}>{rule.name}</td>
                      <td className="font-mono" style={{ fontSize: '0.74rem' }}>
                        {rule.source_zone} → <span style={{ color: 'var(--text-cyan)' }}>{rule.dest_zone}</span>
                      </td>
                      <td className="font-mono" style={{ fontSize: '0.74rem' }}>
                        {rule.protocol}:{(rule.ports || []).join(',')}
                      </td>
                      <td style={{ fontSize: '0.74rem' }}>
                        <span style={{ color: '#34d399', fontWeight: 700 }}>≥ {rule.min_trust}</span> • {rule.requires_ztna_token ? 'Token Req' : 'No Token'}
                      </td>
                      <td>
                        <div style={{ display: 'flex', gap: '4px', flexWrap: 'wrap' }}>
                          {(rule.allowed_roles || []).map(r => (
                            <span key={r} style={{ fontSize: '0.66rem', padding: '1px 5px', background: 'rgba(255,255,255,0.07)', borderRadius: '4px', color: '#fff' }}>{r}</span>
                          ))}
                        </div>
                      </td>
                      <td>
                        <div style={{ display: 'flex', gap: '6px' }}>
                          <button
                            className="btn-secondary"
                            style={{ padding: '4px 8px', fontSize: '0.7rem' }}
                            onClick={() => handleToggleRule(rule.id)}
                          >
                            {rule.enabled ? 'Disable' : 'Enable'}
                          </button>
                          <button
                            className="btn-danger"
                            style={{ padding: '4px 8px', fontSize: '0.7rem' }}
                            onClick={() => handleDeleteRule(rule.id)}
                          >
                            Delete
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* SUB-TAB 3: Linux nftables Live Ruleset & Dynamic PDP Leases */}
      {subTab === 'nftables' && (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1.15fr', gap: '18px' }} className="tab-animate">
          <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            <div className="glass-card">
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px' }}>
                <h4 style={{ fontSize: '0.92rem', fontWeight: 700, color: '#fff' }}>
                  Policy Decision Point (PDP) → Ephemeral Leases
                </h4>
                <span className="badge badge-allow">{(nftablesStatus?.active_leases || []).length} Active</span>
              </div>
              <div style={{ maxHeight: '190px', overflowY: 'auto' }}>
                {(nftablesStatus?.active_leases || []).length === 0 ? (
                  <div style={{ padding: '18px', textAlign: 'center', color: 'var(--text-dim)', fontSize: '0.78rem' }}>
                    No active leases. Run Scenario 1 (Legitimate Access) or evaluate an access request to issue a live nftables lease.
                  </div>
                ) : (
                  <table className="ztna-table">
                    <thead>
                      <tr>
                        <th>User (Role)</th>
                        <th>Tuple (Src → Dst:Port)</th>
                        <th>Trust</th>
                        <th>TTL</th>
                      </tr>
                    </thead>
                    <tbody>
                      {(nftablesStatus?.active_leases || []).map(l => (
                        <tr key={l.lease_id}>
                          <td><strong style={{ color: '#fff' }}>{l.username}</strong> <span style={{ fontSize: '0.68rem', color: 'var(--text-dim)' }}>({l.role})</span></td>
                          <td className="font-mono" style={{ fontSize: '0.72rem', color: '#38bdf8' }}>{l.source_ip} → {l.dest_ip}:{l.port}</td>
                          <td style={{ color: '#34d399', fontWeight: 700 }}>{l.trust_score}</td>
                          <td className="font-mono" style={{ fontSize: '0.72rem' }}>{l.ttl_remaining_sec}s</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                )}
              </div>
            </div>

            <div className="glass-card">
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '10px' }}>
                <h4 style={{ fontSize: '0.92rem', fontWeight: 700, color: '#fff' }}>
                  nftables Quarantined IPs (@quarantined_ips)
                </h4>
                <span className="badge badge-deny">{(nftablesStatus?.quarantined_ips || []).length} Dropped</span>
              </div>
              <div style={{ display: 'flex', gap: '8px', marginBottom: '12px' }}>
                <input
                  type="text"
                  placeholder="Quarantine IP e.g. 10.0.2.199"
                  value={quarantineIpInput}
                  onChange={e => setQuarantineIpInput(e.target.value)}
                  style={{ flex: 1, background: '#090d16', border: '1px solid var(--border-subtle)', color: '#fff', padding: '7px 10px', borderRadius: '6px', fontSize: '0.78rem', fontFamily: 'var(--font-mono)' }}
                />
                <button className="btn-danger" onClick={handleQuarantineIp}>Quarantine IP</button>
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '6px', maxHeight: '150px', overflowY: 'auto' }}>
                {(nftablesStatus?.quarantined_ips || []).length === 0 ? (
                  <div style={{ fontSize: '0.76rem', color: 'var(--text-dim)', textAlign: 'center', padding: '12px' }}>No IPs quarantined in nftables drop set.</div>
                ) : (
                  (nftablesStatus?.quarantined_ips || []).map(q => (
                    <div key={q.ip} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '8px 10px', background: 'rgba(244,63,94,0.08)', border: '1px solid rgba(244,63,94,0.25)', borderRadius: '6px' }}>
                      <div>
                        <span className="font-mono" style={{ fontWeight: 700, color: '#fb7185', fontSize: '0.78rem' }}>{q.ip}</span>
                        <span style={{ fontSize: '0.7rem', color: 'var(--text-dim)', marginLeft: '8px' }}>{q.reason} ({q.ttl_remaining_sec}s)</span>
                      </div>
                      <button className="btn-secondary" style={{ padding: '3px 8px', fontSize: '0.7rem' }} onClick={() => clearQuarantine(q.ip)}>
                        Release
                      </button>
                    </div>
                  ))
                )}
              </div>
            </div>
          </div>

          <div className="glass-card" style={{ display: 'flex', flexDirection: 'column' }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '10px' }}>
              <h4 style={{ fontSize: '0.92rem', fontWeight: 700, color: '#fff' }}>
                Live Linux <code style={{ color: '#38bdf8' }}>nft list table inet ztna_filter</code>
              </h4>
              <span className="badge badge-allow">{nftablesStatus?.mode || 'SDN_PEP'}</span>
            </div>
            <pre className="font-mono" style={{
              flex: 1,
              fontSize: '0.72rem',
              lineHeight: 1.45,
              color: '#a5f3fc',
              background: '#060911',
              border: '1px solid var(--border-subtle)',
              borderRadius: '8px',
              padding: '14px',
              overflowX: 'auto',
              maxHeight: '420px',
              overflowY: 'auto'
            }}>
              {nftablesStatus?.ruleset_preview || '# Loading nftables ruleset...'}
            </pre>
          </div>
        </div>
      )}

      {/* SUB-TAB 4: Automated 8-Vector Lateral Movement Test Suite */}
      {subTab === 'tests' && (
        <div className="glass-card tab-animate">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px', flexWrap: 'wrap', gap: '10px' }}>
            <div>
              <h4 style={{ fontSize: '0.98rem', fontWeight: 700, color: '#fff' }}>
                Automated Lateral Movement & Default-Deny Verification Suite
              </h4>
              <p style={{ fontSize: '0.76rem', color: 'var(--text-dim)' }}>
                Validates direct DB scans, SSH/SMB lateral pivots, insufficient trust, role mismatches, and allowlisted ZTNA paths in 1 click.
              </p>
            </div>
            {testSuiteReport && (
              <span className={`badge ${testSuiteReport.all_passed ? 'badge-allow' : 'badge-deny'}`} style={{ fontSize: '0.8rem', padding: '6px 12px' }}>
                <CheckCircle2 size={14} /> {testSuiteReport.passed} / {testSuiteReport.total_tests} PASSED
              </span>
            )}
          </div>

          {!testSuiteReport ? (
            <div style={{ textAlign: 'center', padding: '44px 20px', color: 'var(--text-dim)' }}>
              <ShieldCheck size={40} color="#06b6d4" style={{ marginBottom: '12px', opacity: 0.85 }} />
              <p style={{ marginBottom: '14px', fontSize: '0.86rem', color: 'var(--text-muted)' }}>
                Click "Verify Lateral Defense (Auto-Test)" above to execute all 8 automated micro-segmentation tests.
              </p>
              <button className="btn-primary" onClick={handleRunLateralSuite} disabled={runningTests}>
                <Play size={14} /> <span>{runningTests ? 'Running Suite...' : 'Run 8-Vector Lateral Movement Suite'}</span>
              </button>
            </div>
          ) : (
            <div style={{ overflowX: 'auto' }}>
              <table className="ztna-table">
                <thead>
                  <tr>
                    <th>Test ID</th>
                    <th>Attack / Traffic Vector</th>
                    <th>Expected</th>
                    <th>Actual Action</th>
                    <th>Rule / nftables Prefix</th>
                    <th>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {testSuiteReport.results.map(r => (
                    <tr key={r.test_id} className="row-animate-in">
                      <td className="font-mono" style={{ fontWeight: 700, color: '#38bdf8' }}>{r.test_id}</td>
                      <td style={{ color: '#fff', fontWeight: 500 }}>{r.name}</td>
                      <td>
                        <span className={`badge ${r.expected_allowed ? 'badge-allow' : 'badge-deny'}`}>
                          {r.expected_allowed ? 'ALLOW' : 'DENY'}
                        </span>
                      </td>
                      <td className="font-mono" style={{ fontSize: '0.74rem' }}>{r.action}</td>
                      <td className="font-mono" style={{ fontSize: '0.72rem', color: 'var(--text-dim)' }}>{r.rule_id} • {r.nft_prefix}</td>
                      <td>
                        <span className={`badge ${r.passed ? 'badge-allow' : 'badge-deny'}`}>
                          {r.passed ? 'PASS' : 'FAIL'}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {/* Add Allowlist Rule Modal */}
      {showAllowlistModal && (
        <div style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.72)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 100 }}>
          <div className="glass-card tab-animate" style={{ width: '480px', background: '#0f141f', border: '1px solid var(--border-active)' }}>
            <h3 style={{ fontSize: '1.02rem', fontWeight: 700, color: '#fff', marginBottom: '14px' }}>
              Add Inter-Zone Allowlist Rule
            </h3>
            <form onSubmit={handleAddAllowlistRule} style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <div>
                <label style={{ fontSize: '0.74rem', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Rule Name</label>
                <input
                  type="text"
                  value={newRule.name}
                  onChange={e => setNewRule({ ...newRule, name: e.target.value })}
                  style={{ width: '100%', padding: '8px', background: '#07090e', border: '1px solid var(--border-subtle)', color: '#fff', borderRadius: '6px' }}
                />
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px' }}>
                <div>
                  <label style={{ fontSize: '0.74rem', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Source Zone</label>
                  <select
                    value={newRule.source_zone}
                    onChange={e => setNewRule({ ...newRule, source_zone: e.target.value })}
                    style={{ width: '100%', padding: '8px', background: '#07090e', border: '1px solid var(--border-subtle)', color: '#fff', borderRadius: '6px' }}
                  >
                    {zones.map(z => <option key={z.id} value={z.id}>{z.id}</option>)}
                    <option value="*">* (Any)</option>
                  </select>
                </div>
                <div>
                  <label style={{ fontSize: '0.74rem', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Target Zone</label>
                  <select
                    value={newRule.dest_zone}
                    onChange={e => setNewRule({ ...newRule, dest_zone: e.target.value })}
                    style={{ width: '100%', padding: '8px', background: '#07090e', border: '1px solid var(--border-subtle)', color: '#fff', borderRadius: '6px' }}
                  >
                    {zones.map(z => <option key={z.id} value={z.id}>{z.id}</option>)}
                  </select>
                </div>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px' }}>
                <div>
                  <label style={{ fontSize: '0.74rem', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Allowed Ports (CSV)</label>
                  <input
                    type="text"
                    value={newRule.ports}
                    onChange={e => setNewRule({ ...newRule, ports: e.target.value })}
                    style={{ width: '100%', padding: '8px', background: '#07090e', border: '1px solid var(--border-subtle)', color: '#fff', borderRadius: '6px' }}
                  />
                </div>
                <div>
                  <label style={{ fontSize: '0.74rem', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Minimum Trust Score</label>
                  <input
                    type="number"
                    value={newRule.min_trust}
                    onChange={e => setNewRule({ ...newRule, min_trust: parseInt(e.target.value, 10) || 0 })}
                    style={{ width: '100%', padding: '8px', background: '#07090e', border: '1px solid var(--border-subtle)', color: '#fff', borderRadius: '6px' }}
                  />
                </div>
              </div>
              <label style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                <input
                  type="checkbox"
                  checked={newRule.requires_ztna_token}
                  onChange={e => setNewRule({ ...newRule, requires_ztna_token: e.target.checked })}
                />
                Require Cryptographic ZTNA Token (PDP Verified)
              </label>
              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px', marginTop: '8px' }}>
                <button type="button" className="btn-secondary" onClick={() => setShowAllowlistModal(false)}>Cancel</button>
                <button type="submit" className="btn-primary">Deploy Allowlist Rule</button>
              </div>
            </form>
          </div>
        </div>
      )}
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

              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '16px', marginBottom: '16px', padding: '14px', background: 'rgba(4,7,14,0.55)', border: '1px solid var(--border-subtle)', borderRadius: '10px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                  <div style={{ width: '44px', height: '44px', borderRadius: '10px', background: 'rgba(34, 211, 238, 0.14)', border: '1px solid rgba(34,211,238,0.3)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--accent-primary)' }}>
                    <Laptop size={22} />
                  </div>
                  <div>
                    <div style={{ fontWeight: 700, color: '#fff', fontSize: '0.92rem' }}>{currentSelected.device_id}</div>
                    <div style={{ fontSize: '0.73rem', color: 'var(--text-dim)' }}>Bound to: <strong style={{ color: '#fff' }}>{currentSelected.username}</strong> ({currentSelected.role})</div>
                    <div style={{ fontSize: '0.68rem', color: currentSelected.status === 'ACTIVE' ? '#34d399' : '#fbbf24', marginTop: '3px', fontWeight: 600 }}>
                      Session State: {currentSelected.status}
                    </div>
                  </div>
                </div>
                <CircularGauge
                  value={currentSelected.current_trust_score}
                  size={84}
                  stroke={7}
                  color={currentSelected.current_trust_score >= 80 ? '#10b981' : currentSelected.current_trust_score >= 60 ? '#f59e0b' : '#f43f5e'}
                  sublabel="TRUST"
                />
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
      subtitle: 'Compromised Workstation → Finance Core',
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
      subtitle: 'US → Japan Geo-velocity Violation',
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
          Zero Trust Security Validation &amp; Attack Simulation Console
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
              className="glass-card scenario-card" 
              style={{
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                padding: '20px',
                border: '1px solid rgba(148,163,184,0.12)',
                borderTop: `3px solid ${sc.color}`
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
                    <span style={{ fontWeight: 800, color: '#34d399' }}>≥ {p.min_trust}</span>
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
                        {p.require_compliant_device ? '✓ Compliant Device' : 'Any Device'}
                      </span>
                      <span style={{ color: p.require_mfa ? '#fbbf24' : 'var(--text-dim)' }}>
                        {p.require_mfa ? '✓ MFA Enforced' : 'No MFA'}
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
            Report ID: <span className="font-mono" style={{ color: 'var(--text-cyan)' }}>{report?.report_id}</span> • Generated: {report?.generated_at}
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
        <div className="glass-card kpi-card" style={{ display: 'flex', alignItems: 'center', gap: '18px', justifyContent: 'flex-start' }}>
          <CircularGauge
            value={report?.overall_compliance_percentage || 99}
            size={76}
            stroke={7}
            color="#10b981"
            label={`${report?.overall_compliance_percentage || 99}%`}
          />
          <div>
            <div className="kpi-label">NIST SP 800-207 Score</div>
            <div className="kpi-value" style={{ color: '#34d399', fontSize: '1.35rem' }}>{report?.overall_rating}</div>
            <div className="kpi-subtext" style={{ color: 'var(--text-emerald)' }}>Level 4 Mature Zero Trust</div>
          </div>
        </div>

        <div className="glass-card kpi-card" style={{ display: 'flex', alignItems: 'center', gap: '16px', justifyContent: 'flex-start' }}>
          <div style={{ width: '50px', height: '50px', borderRadius: '12px', background: 'rgba(34, 211, 238, 0.14)', border: '1px solid rgba(34,211,238,0.28)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--accent-primary)' }}>
            <Zap size={24} />
          </div>
          <div>
            <div className="kpi-label">PDP Evaluation Latency</div>
            <div className="kpi-value" style={{ color: 'var(--text-cyan)' }}>{report?.telemetry_summary?.avg_policy_evaluation_latency_ms} ms</div>
            <div className="kpi-subtext">Sub-2ms continuous decision loop</div>
          </div>
        </div>

        <div className="glass-card kpi-card" style={{ display: 'flex', alignItems: 'center', gap: '16px', justifyContent: 'flex-start' }}>
          <div style={{ width: '50px', height: '50px', borderRadius: '12px', background: 'rgba(139, 92, 246, 0.15)', border: '1px solid rgba(139,92,246,0.3)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#a78bfa' }}>
            <ShieldCheck size={24} />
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
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', minWidth: '100px' }}>
                      <div style={{ flex: 1, height: '6px', background: 'rgba(255,255,255,0.08)', borderRadius: '999px', overflow: 'hidden' }}>
                        <div style={{ width: `${t.score}%`, height: '100%', background: 'linear-gradient(90deg, #10b981, var(--accent-primary))', borderRadius: '999px' }} />
                      </div>
                      <span className="font-mono" style={{ fontWeight: 700, color: '#34d399', fontSize: '0.76rem' }}>
                        {t.score}%
                      </span>
                    </div>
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
      alert(`⚠️ ZTNA ANOMALY DETECTED!\n\nGeo-velocity impossible travel anomaly recorded for ${username} (US to Japan in 2 minutes).\nTrust score dropped to ${res?.trust_score_impact || '36/100'}.\nSession status changed to STEP_UP_REQUIRED.\nAll critical actions (wire transfers) are now restricted.`);
    } else if (type === 'posture_degrade') {
      setSessionReason("Device health dropped below corporate baseline: Antivirus service disabled & rootkit signature detected.");
      setSessionTerminated(true);
    } else if (type === 'lateral_attack') {
      alert("⚠️ LATERAL BREACH INTERCEPTED!\n\nMicro-segmentation gateway dropped unauthorized direct TCP connection attempt to core Finance database (Port 5432).");
    }
  };

  if (sessionTerminated) {
    return (
      <div style={{ height: '100vh', background: '#04070e', display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '24px', backgroundImage: 'radial-gradient(circle at 50% 40%, rgba(244,63,94,0.18), transparent 60%)' }}>
        <div className="glass-card tab-animate" style={{ background: 'rgba(15, 10, 18, 0.92)', border: '1.5px solid rgba(244, 63, 94, 0.65)', boxShadow: '0 0 50px rgba(244,63,94,0.22)', padding: '40px', borderRadius: '16px', textAlign: 'center', maxWidth: '520px' }}>
          <div className="float-hero" style={{ width: '68px', height: '68px', borderRadius: '50%', background: 'rgba(244,63,94,0.14)', border: '1px solid rgba(244,63,94,0.4)', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 18px' }}>
            <AlertOctagon size={34} color="#fb7185" />
          </div>
          <span className="badge badge-quarantine" style={{ marginBottom: '12px' }}>ZTNA ZERO-TRUST LOCKDOWN</span>
          <h2 style={{ color: '#fb7185', fontSize: '1.85rem', marginBottom: '10px', letterSpacing: '-0.02em' }}>SESSION TERMINATED</h2>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.92rem', marginBottom: '20px' }}>
            Zero Trust Network Access (ZTNA) &amp; Linux <code style={{ color: '#fb7185' }}>nftables</code> PEP actively revoked your session and dropped active leases.
          </p>
          <div className="font-mono" style={{ padding: '14px', background: 'rgba(0,0,0,0.55)', border: '1px solid rgba(244,63,94,0.25)', borderRadius: '10px', color: '#fda4af', fontSize: '0.82rem', marginBottom: '26px', lineHeight: 1.5 }}>
            Reason: {sessionReason}
          </div>
          <div style={{ display: 'flex', gap: '12px', justifyContent: 'center' }}>
            <button className="btn-danger" onClick={() => setSessionTerminated(false)}>
              Return to Login
            </button>
            <button className="btn-primary" onClick={onSwitchView}>
              Inspect SOC Telemetry →
            </button>
          </div>
        </div>
      </div>
    );
  }

  if (!token) {
    return (
      <div style={{
        position: 'relative',
        height: '100vh',
        background: '#04070e',
        backgroundImage: 'radial-gradient(circle at 30% 20%, rgba(59,130,246,0.16), transparent 50%), radial-gradient(circle at 75% 80%, rgba(34,211,238,0.12), transparent 50%)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '20px'
      }}>
        <div style={{ position: 'absolute', top: 20, right: 24 }}>
          <button className="btn-secondary" onClick={onSwitchView} style={{ borderColor: 'var(--border-active)', color: 'var(--text-cyan)' }}>
            <Activity size={13} /> Switch to ZTNA SOC Admin
          </button>
        </div>
        <div className="glass-card tab-animate" style={{ width: '430px', padding: '36px 34px', borderColor: 'rgba(59,130,246,0.3)' }}>
          <div style={{ textAlign: 'center', marginBottom: '24px' }}>
            <div className="float-hero" style={{ width: '58px', height: '58px', background: 'linear-gradient(135deg, #2563eb, #22d3ee)', borderRadius: '16px', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 14px', boxShadow: '0 0 24px rgba(59,130,246,0.35)' }}>
              <Database size={28} color="#030712" />
            </div>
            <h2 style={{ color: '#fff', fontSize: '1.48rem', fontWeight: 700 }}>Global Trust Bank</h2>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.82rem', marginTop: '4px' }}>Corporate Finance Portal • Protected by ZTNA Sentinel</p>
          </div>

          {/* 1-Click Demo Account Autofill */}
          <div style={{ marginBottom: '16px' }}>
            <div style={{ fontSize: '0.7rem', color: 'var(--text-dim)', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: '6px', fontWeight: 700 }}>Quick Demo Autofill</div>
            <div style={{ display: 'flex', gap: '6px' }}>
              {[
                { label: 'Bob (Finance)', u: 'bob_finance', p: 'FinancePass2026!' },
                { label: 'Alice (Admin)', u: 'alice_admin', p: 'AdminPass2026!' },
                { label: 'Carol (HR)', u: 'carol_hr', p: 'HRPass2026!' }
              ].map(acc => (
                <button
                  key={acc.u}
                  type="button"
                  className="btn-secondary"
                  onClick={() => { setUsername(acc.u); setPassword(acc.p); }}
                  style={{ flex: 1, justifyContent: 'center', padding: '5px 6px', fontSize: '0.69rem' }}
                >
                  {acc.label}
                </button>
              ))}
            </div>
          </div>

          <form onSubmit={handleLogin}>
            <div style={{ marginBottom: '14px' }}>
              <label style={{ display: 'block', color: 'var(--text-dim)', fontSize: '0.76rem', marginBottom: '5px', fontWeight: 600 }}>Username</label>
              <input type="text" value={username} onChange={e => setUsername(e.target.value)} style={{ width: '100%', padding: '11px 12px', background: '#070b14', border: '1px solid var(--border-subtle)', borderRadius: '8px', color: '#fff', fontSize: '0.88rem' }} />
            </div>
            <div style={{ marginBottom: '20px' }}>
              <label style={{ display: 'block', color: 'var(--text-dim)', fontSize: '0.76rem', marginBottom: '5px', fontWeight: 600 }}>Password</label>
              <input type="password" value={password} onChange={e => setPassword(e.target.value)} style={{ width: '100%', padding: '11px 12px', background: '#070b14', border: '1px solid var(--border-subtle)', borderRadius: '8px', color: '#fff', fontSize: '0.88rem' }} />
            </div>
            {loginError && <div className="badge badge-deny" style={{ width: '100%', justifyContent: 'center', padding: '8px', marginBottom: '14px' }}>{loginError}</div>}
            <button type="submit" className="btn-primary" style={{ width: '100%', justifyContent: 'center', padding: '11px', fontSize: '0.92rem' }}>
              <Lock size={15} /> <span>Authenticate via ZTNA IdP</span>
            </button>
          </form>
          
          <div style={{ marginTop: '18px', textAlign: 'center', fontSize: '0.72rem', color: 'var(--text-dim)', lineHeight: '1.6' }}>
            Assigned Demo IP: <span className="font-mono" style={{ color: 'var(--text-cyan)' }}>{clientIp}</span>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div style={{ height: '100vh', background: '#04070e', display: 'flex', flexDirection: 'column', color: '#f8fafc' }}>
      <header className="topbar" style={{ padding: '0 28px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <div style={{ width: '34px', height: '34px', borderRadius: '8px', background: 'linear-gradient(135deg, #2563eb, #22d3ee)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <Database size={18} color="#030712" />
          </div>
          <div>
            <h1 style={{ color: '#fff', fontSize: '1.05rem', fontWeight: 700, margin: 0 }}>Global Trust Bank</h1>
            <div style={{ fontSize: '0.68rem', color: 'var(--text-dim)' }}>Corporate Treasury • Finance Micro-Segment (10.0.4.0/24)</div>
          </div>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <div className="live-badge">
            <div className="live-pulse" />
            <span>ZTNA SESSION MONITORED</span>
          </div>
          <button className="btn-secondary" onClick={() => setToken(null)}>Logout</button>
          <button className="btn-primary" onClick={onSwitchView}>View SOC Admin →</button>
        </div>
      </header>
      
      <div style={{ display: 'flex', flex: 1, overflow: 'hidden' }}>
        <div style={{ flex: 1, padding: '32px 36px', overflowY: 'auto' }} className="main-content tab-animate">
          <div style={{ marginBottom: '26px' }}>
            <h2 style={{ color: '#fff', fontSize: '1.75rem', marginBottom: '4px', fontWeight: 700 }}>Welcome back, {username}</h2>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.88rem' }}>Protected Corporate Treasury Dashboard • Source IP: <span className="font-mono" style={{ color: 'var(--text-cyan)' }}>{clientIp}</span></p>
          </div>
          
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '18px', marginBottom: '28px' }}>
            <div className="glass-card kpi-card">
              <div>
                <div className="kpi-label">Operating Account</div>
                <div className="kpi-value" style={{ fontSize: '1.85rem' }}>$14,250,000</div>
                <div className="kpi-subtext" style={{ color: '#34d399' }}>JPMorgan Chase • Verified</div>
              </div>
            </div>
            <div className="glass-card kpi-card">
              <div>
                <div className="kpi-label">Payroll Reserve</div>
                <div className="kpi-value" style={{ fontSize: '1.85rem' }}>$3,500,000</div>
                <div className="kpi-subtext">Citigroup Escrow</div>
              </div>
            </div>
            <div className="glass-card kpi-card">
              <div>
                <div className="kpi-label">Treasury Yield</div>
                <div className="kpi-value" style={{ color: '#34d399', fontSize: '1.85rem' }}>+4.2%</div>
                <div className="kpi-subtext">Federal Reserve Custody</div>
              </div>
            </div>
          </div>
          
          <div className="glass-card" style={{ padding: '24px' }}>
            <h3 style={{ color: '#fff', fontSize: '1.1rem', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <ShieldCheck size={18} color="#22d3ee" /> Initiate ZTNA-Authorized Wire Transfer
            </h3>
            <div style={{ display: 'flex', gap: '14px', alignItems: 'flex-end', flexWrap: 'wrap' }}>
              <div style={{ flex: 1, minWidth: '180px' }}>
                <label style={{ display: 'block', color: 'var(--text-dim)', fontSize: '0.76rem', marginBottom: '6px' }}>Destination</label>
                <input type="text" defaultValue="Federal Reserve" style={{ width: '100%', padding: '10px 12px', background: '#070b14', border: '1px solid var(--border-subtle)', borderRadius: '8px', color: '#fff' }} />
              </div>
              <div style={{ flex: 1, minWidth: '160px' }}>
                <label style={{ display: 'block', color: 'var(--text-dim)', fontSize: '0.76rem', marginBottom: '6px' }}>Amount</label>
                <input type="text" defaultValue="$500,000.00" style={{ width: '100%', padding: '10px 12px', background: '#070b14', border: '1px solid var(--border-subtle)', borderRadius: '8px', color: '#fff', fontFamily: 'var(--font-mono)' }} />
              </div>
              <button className="btn-primary" onClick={handleTransfer} style={{ height: '41px', padding: '0 22px' }}>
                Dispatch Transfer
              </button>
            </div>
            <p style={{ fontSize: '0.74rem', color: 'var(--text-dim)', marginTop: '12px' }}>* Transfers require active ZTNA Trust Score &ge; 88, compliant posture, and valid nftables lease.</p>
          </div>
        </div>
        
        {/* Attacker / ZTNA Simulation Side Panel */}
        <div style={{ width: '350px', background: 'rgba(10,15,28,0.92)', borderLeft: '1px solid var(--border-subtle)', padding: '24px', color: '#fff', display: 'flex', flexDirection: 'column' }}>
          <h3 style={{ fontSize: '1.05rem', marginBottom: '12px', display: 'flex', alignItems: 'center', gap: '8px', color: '#fb7185' }}>
            <Flame size={18} /> Live Attack Simulator
          </h3>
          <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginBottom: '22px', lineHeight: '1.45' }}>
            Simulate live cyber threats from this endpoint. ZTNA &amp; Linux <code style={{ color: '#22d3ee' }}>nftables</code> PEP will intercept and lock down your session immediately.
          </p>
          
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            <button className="scenario-card" onClick={() => triggerAttack('impossible_travel')} style={{ padding: '14px', background: 'rgba(244, 63, 94, 0.08)', border: '1px solid rgba(244, 63, 94, 0.35)', borderRadius: '10px', color: '#fda4af', cursor: 'pointer', textAlign: 'left', display: 'flex', flexDirection: 'column', gap: '4px' }}>
              <span style={{ fontWeight: 700, fontSize: '0.88rem' }}>Simulate Impossible Travel</span>
              <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>Triggers login from Japan 2m after US session.</span>
            </button>
            
            <button className="scenario-card" onClick={() => triggerAttack('posture_degrade')} style={{ padding: '14px', background: 'rgba(245, 158, 11, 0.08)', border: '1px solid rgba(245, 158, 11, 0.35)', borderRadius: '10px', color: '#fcd34d', cursor: 'pointer', textAlign: 'left', display: 'flex', flexDirection: 'column', gap: '4px' }}>
              <span style={{ fontWeight: 700, fontSize: '0.88rem' }}>Disable Antivirus (Posture)</span>
              <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>Drops endpoint health and quarantines device.</span>
            </button>
            
            <button className="scenario-card" onClick={() => triggerAttack('lateral_attack')} style={{ padding: '14px', background: 'rgba(167, 139, 250, 0.08)', border: '1px solid rgba(167, 139, 250, 0.35)', borderRadius: '10px', color: '#ddd6fe', cursor: 'pointer', textAlign: 'left', display: 'flex', flexDirection: 'column', gap: '4px' }}>
              <span style={{ fontWeight: 700, fontSize: '0.88rem' }}>Attempt Lateral Movement</span>
              <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>Bypass proxy and probe Finance DB Port 5432 directly.</span>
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
  const [theme, setTheme] = useState('cyan');

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
  }, [theme]);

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
      <div style={{
        position: 'relative',
        display: 'flex',
        flexDirection: 'column',
        height: '100vh',
        width: '100vw',
        alignItems: 'center',
        justifyContent: 'center',
        background: '#04070e',
        backgroundImage: 'linear-gradient(rgba(148,163,184,0.03) 1px, transparent 1px), linear-gradient(90deg, rgba(148,163,184,0.03) 1px, transparent 1px)',
        backgroundSize: '42px 42px',
        overflow: 'hidden',
        gap: '34px',
        padding: '24px'
      }}>
        {/* Ambient Animated Cyber Orbs */}
        <div className="orb-ambient" style={{ position: 'absolute', width: '420px', height: '420px', borderRadius: '50%', background: 'radial-gradient(circle, rgba(34,211,238,0.16), transparent 70%)', top: '-90px', left: '10%', pointerEvents: 'none' }} />
        <div className="orb-ambient" style={{ position: 'absolute', width: '460px', height: '460px', borderRadius: '50%', background: 'radial-gradient(circle, rgba(59,130,246,0.15), transparent 70%)', bottom: '-120px', right: '8%', animationDelay: '-4s', pointerEvents: 'none' }} />

        <div style={{ textAlign: 'center', position: 'relative', zIndex: 2 }} className="tab-animate">
          <div style={{ position: 'relative', width: '96px', height: '96px', margin: '0 auto 20px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <div className="orbit-ring" style={{ position: 'absolute', inset: 0, borderRadius: '50%', border: '1.5px dashed rgba(34,211,238,0.45)' }} />
            <div className="float-hero" style={{ width: '68px', height: '68px', borderRadius: '18px', background: 'rgba(13,19,34,0.9)', border: '1px solid rgba(34,211,238,0.45)', display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 0 28px rgba(34,211,238,0.35)' }}>
              <ShieldCheck size={36} color="#22d3ee" />
            </div>
          </div>

          <div className="live-badge" style={{ display: 'inline-flex', marginBottom: '14px' }}>
            <div className="live-pulse" />
            <span>ZERO TRUST ACTIVE • 5 ISOLATED ZONES • LINUX NFTABLES PEP</span>
          </div>

          <h1 style={{ color: '#fff', fontSize: '2.75rem', marginBottom: '10px', letterSpacing: '-0.03em', fontWeight: 700 }}>
            ZTNA <span style={{ background: 'linear-gradient(90deg, #22d3ee, #60a5fa)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>Sentinel</span> Control Plane
          </h1>
          <p style={{ color: 'var(--text-muted)', fontSize: '1.05rem', maxWidth: '620px', margin: '0 auto' }}>
            Enterprise Zero Trust Network Access with Continuous Trust Scoring, Linux <code style={{ color: '#22d3ee' }}>nftables</code> Micro-Segmentation &amp; Live SIEM Telemetry.
          </p>
        </div>

        <div style={{ display: 'flex', gap: '28px', flexWrap: 'wrap', justifyContent: 'center', position: 'relative', zIndex: 2 }}>
          <button
            className="landing-portal-card glass-card"
            onClick={() => setViewMode('bank')}
            style={{
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              gap: '14px',
              padding: '36px 32px',
              background: 'linear-gradient(155deg, rgba(17,25,44,0.9), rgba(10,15,28,0.95))',
              border: '1px solid rgba(59,130,246,0.28)',
              borderRadius: '18px',
              color: '#fff',
              cursor: 'pointer',
              width: '340px'
            }}
          >
            <div style={{ width: '58px', height: '58px', borderRadius: '14px', background: 'rgba(59,130,246,0.16)', border: '1px solid rgba(59,130,246,0.35)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <Database size={30} color="#60a5fa" />
            </div>
            <span style={{ fontSize: '1.35rem', fontWeight: 700, fontFamily: 'var(--font-display)' }}>Client Portal</span>
            <span style={{ fontSize: '0.84rem', color: '#94a3b8', textAlign: 'center', lineHeight: 1.5 }}>
              Experience Global Trust Bank protected invisibly by Zero Trust sessions and live lateral attack interception.
            </span>
            <span className="badge badge-allow" style={{ marginTop: '4px' }}>Enter Treasury Portal →</span>
          </button>

          <button
            className="landing-portal-card glass-card"
            onClick={() => setViewMode('soc')}
            style={{
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              gap: '14px',
              padding: '36px 32px',
              background: 'linear-gradient(155deg, rgba(17,25,44,0.9), rgba(10,15,28,0.95))',
              border: '1px solid rgba(34,211,238,0.32)',
              borderRadius: '18px',
              color: '#fff',
              cursor: 'pointer',
              width: '340px'
            }}
          >
            <div style={{ width: '58px', height: '58px', borderRadius: '14px', background: 'rgba(34,211,238,0.16)', border: '1px solid rgba(34,211,238,0.35)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <Activity size={30} color="#22d3ee" />
            </div>
            <span style={{ fontSize: '1.35rem', fontWeight: 700, fontFamily: 'var(--font-display)' }}>SOC Admin Center</span>
            <span style={{ fontSize: '0.84rem', color: '#94a3b8', textAlign: 'center', lineHeight: 1.5 }}>
              Inspect animated 5-zone micro-segmentation routing, Linux nftables leases, SIEM alerts &amp; NIST compliance.
            </span>
            <span className="badge badge-allow" style={{ marginTop: '4px', background: 'rgba(34,211,238,0.14)', color: '#22d3ee', borderColor: 'rgba(34,211,238,0.35)' }}>Open SOC Dashboard →</span>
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
          <Topbar activeTab={activeTab} onSwitchView={() => setViewMode('bank')} theme={theme} setTheme={setTheme} />
          <div key={activeTab} className="tab-animate">
            {renderTabContent()}
          </div>
        </main>
      </div>
    </ZtnaProvider>
  );
}

// Render Root
const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(<App />);
