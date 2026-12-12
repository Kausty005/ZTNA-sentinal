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

const shouldClearSessionOnMfaResponse = (status, detail) => {
  if (status !== 401) return false;
  const normalized = typeof detail === 'string' ? detail.trim() : '';
  return normalized !== 'Invalid MFA verification code';
};

const SUPPORTED_NETWORK_ZONES = ['DMZ_PUBLIC', 'USER_CORPORATE', 'HR_ZONE', 'FINANCE_ZONE', 'ADMIN_CORE'];
const SUPPORTED_SIMULATOR_SCENARIOS = [
  'legitimate',
  'trust_decay',
  'lateral_attack',
  'posture_degrade',
  'brute_force',
  'impossible_travel',
];
const SUPPORTED_POLICY_ACTIONS = ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'];
const SUPPORTED_POLICY_ROLES = ['*', 'ADMIN', 'FINANCE', 'HR', 'EMPLOYEE', 'GUEST'];
const SUPPORTED_POLICY_SENSITIVITIES = ['PUBLIC', 'INTERNAL', 'RESTRICTED', 'CONFIDENTIAL', 'CRITICAL', 'TOP_SECRET'];

const formatApiErrorDetail = (data, fallbackMessage) => {
  if (data && typeof data === 'object') {
    if (typeof data.detail === 'string' && data.detail.trim()) {
      return data.detail.trim();
    }
    if (Array.isArray(data.detail) && data.detail.length > 0) {
      const formatted = data.detail
        .map(item => (item && typeof item === 'object' ? item.msg || JSON.stringify(item) : String(item)))
        .filter(Boolean)
        .join('; ');
      if (formatted) return formatted;
    }
    if (typeof data.message === 'string' && data.message.trim()) {
      return data.message.trim();
    }
    if (typeof data.error === 'string' && data.error.trim()) {
      return data.error.trim();
    }
  }
  return fallbackMessage;
};

const isValidIpv4 = (value) => {
  const parts = value.split('.');
  if (parts.length !== 4) return false;
  return parts.every(part => /^\d{1,3}$/.test(part) && Number(part) >= 0 && Number(part) <= 255 && !(part.length > 1 && part.startsWith('0')));
};

const isValidIpv6Basic = (value) => {
  if (!value.includes(':') || !/^[0-9A-Fa-f:]+$/.test(value)) return false;
  const doubleColonCount = value.split('::').length - 1;
  if (doubleColonCount > 1) return false;
  const segments = value.split(':').filter(seg => seg.length > 0);
  if (segments.some(seg => seg.length > 4)) return false;
  if (doubleColonCount === 0) return value.split(':').length === 8;
  return segments.length <= 7;
};

const validateQuarantineEntity = (rawEntity) => {
  if (typeof rawEntity !== 'string') {
    return { ok: false, error: 'Quarantine entity must be an IP address or device identifier.' };
  }
  const cleaned = rawEntity.trim();
  if (!cleaned || cleaned.length > 128) {
    return { ok: false, error: 'Quarantine entity must be between 1 and 128 characters.' };
  }
  for (let i = 0; i < cleaned.length; i++) {
    if (cleaned.charCodeAt(i) < 32) {
      return { ok: false, error: 'Invalid control characters in quarantine entity identifier.' };
    }
  }
  if (isValidIpv4(cleaned) || isValidIpv6Basic(cleaned) || /^[A-Za-z0-9._:-]{2,64}$/.test(cleaned)) {
    return { ok: true, entity: cleaned };
  }
  return { ok: false, error: 'Invalid quarantine entity identifier. Enter a valid IPv4/IPv6 address or device ID.' };
};

const validatePolicyPayload = (form) => {
  const id = typeof form?.id === 'string' ? form.id.trim() : '';
  if (!/^POL-[A-Za-z0-9_-]{2,32}$/.test(id)) {
    return { ok: false, error: "Policy ID must match pattern 'POL-<2..32 chars>' (letters, digits, '_' or '-')." };
  }
  const rawResource = typeof form?.resource === 'string' ? form.resource.trim() : '';
  if (!rawResource || /\s/.test(rawResource)) {
    return { ok: false, error: 'Target resource URI must be non-empty without whitespace.' };
  }
  if (rawResource.includes('?') || rawResource.includes('#') || rawResource.includes('..')) {
    return { ok: false, error: 'Target resource cannot contain ?, #, or path traversal sequences.' };
  }
  const normalizedResource = rawResource === '/' ? '/' : rawResource.replace(/\/+$/, '');
  if ((!normalizedResource.startsWith('/api/') && normalizedResource !== '/ws/telemetry') || normalizedResource === '/api' || normalizedResource === '/api/*') {
    return { ok: false, error: "Target resource must start with '/api/' (or equal '/ws/telemetry') and specify a concrete path." };
  }
  if (normalizedResource.includes('*') && !normalizedResource.endsWith('/*')) {
    return { ok: false, error: "Wildcard '*' is only permitted as a trailing '/*' segment." };
  }

  const zone = typeof form?.zone === 'string' ? form.zone.trim() : '';
  if (!SUPPORTED_NETWORK_ZONES.includes(zone)) {
    return { ok: false, error: `Invalid target micro-segment zone '${zone}'.` };
  }

  const effect = String(form?.effect || 'ALLOW').trim().toUpperCase();
  if (!['ALLOW', 'DENY'].includes(effect)) {
    return { ok: false, error: "Policy effect must be 'ALLOW' or 'DENY'." };
  }

  const actions = Array.isArray(form?.allowed_actions)
    ? form.allowed_actions.map(a => String(a).trim().toUpperCase()).filter(a => SUPPORTED_POLICY_ACTIONS.includes(a))
    : [];
  if (actions.length === 0) {
    return { ok: false, error: 'Select at least one allowed HTTP action (e.g., GET or POST).' };
  }

  const minTrust = Number(form?.min_trust);
  if (typeof form?.min_trust === 'boolean' || !Number.isFinite(minTrust) || minTrust < 0 || minTrust > 100) {
    return { ok: false, error: 'Minimum trust score must be a number between 0 and 100.' };
  }

  const roles = Array.isArray(form?.required_roles)
    ? form.required_roles.map(r => String(r).trim()).filter(r => SUPPORTED_POLICY_ROLES.includes(r))
    : [];
  if (roles.length === 0) {
    return { ok: false, error: 'Select at least one required role.' };
  }
  if (effect === 'ALLOW' && roles.includes('*') && zone !== 'DMZ_PUBLIC') {
    return { ok: false, error: "Wildcard role '*' is not permitted on internal ALLOW policies outside DMZ_PUBLIC." };
  }

  const sensitivity = String(form?.sensitivity || 'CONFIDENTIAL').trim().toUpperCase();
  if (!SUPPORTED_POLICY_SENSITIVITIES.includes(sensitivity)) {
    return { ok: false, error: `Invalid sensitivity level '${sensitivity}'.` };
  }

  return {
    ok: true,
    payload: {
      id,
      resource: normalizedResource,
      zone,
      effect,
      allowed_actions: [...new Set(actions)],
      min_trust: minTrust,
      required_roles: [...new Set(roles)],
      require_mfa: Boolean(form?.require_mfa),
      require_compliant_device: Boolean(form?.require_compliant_device),
      sensitivity,
      description: typeof form?.description === 'string' ? form.description.trim() : '',
    }
  };
};

const validateNistReportPayload = (data) => {
  if (!data || typeof data !== 'object' || Array.isArray(data)) {
    return false;
  }
  if (typeof data.report_id !== 'string' || !data.report_id.trim()) {
    return false;
  }
  if (typeof data.generated_at !== 'string' || !data.generated_at.trim()) {
    return false;
  }
  if (typeof data.overall_compliance_percentage !== 'number' || !Number.isFinite(data.overall_compliance_percentage)) {
    return false;
  }
  if (!data.telemetry_summary || typeof data.telemetry_summary !== 'object' || Array.isArray(data.telemetry_summary)) {
    return false;
  }
  if (!Array.isArray(data.nist_tenets)) {
    return false;
  }
  return true;
};

const extractCsvFilenameFromHeaders = (headers, fallback = 'ztna_audit_logs.csv') => {
  try {
    const disposition = headers && typeof headers.get === 'function' ? headers.get('Content-Disposition') : '';
    if (!disposition || typeof disposition !== 'string') return fallback;
    const match = disposition.match(/filename\*?=(?:UTF-8''|")?([^";\r\n]+)"?/i);
    if (!match || !match[1]) return fallback;
    const rawName = decodeURIComponent(match[1].trim()).replace(/[/\\]/g, '_');
    const safeName = rawName.replace(/[^A-Za-z0-9._-]/g, '_');
    if (!safeName || safeName === '.' || safeName === '..') return fallback;
    return safeName.toLowerCase().endsWith('.csv') ? safeName : `${safeName}.csv`;
  } catch (e) {
    return fallback;
  }
};

const WS_TICKET_SUBPROTOCOL = 'ztna-ticket';
const MAX_WS_RECONNECT_ATTEMPTS = 6;

const computeWsReconnectDelayMs = (attempt, baseMs = 1000, maxMs = 30000) => {
  const exp = Math.max(0, Number(attempt) || 0);
  return Math.min(maxMs, baseMs * Math.pow(2, exp));
};

const shouldStopWsReconnect = ({ cancelled, intentionallyClosed, closeCode, session, attempt }) => {
  if (cancelled || intentionallyClosed) return true;
  if (!session || !session.token || session.role !== 'ADMIN' || session.sessionStatus !== 'ACTIVE') return true;
  if (closeCode === 1008) return true;
  if ((Number(attempt) || 0) >= MAX_WS_RECONNECT_ATTEMPTS) return true;
  return false;
};

const isValidWsTicketPayload = (data) => (
  Boolean(data && typeof data === 'object' && !Array.isArray(data) && typeof data.ticket === 'string' && data.ticket.trim().length > 0 && !/[\s,]/.test(data.ticket))
);

const validateWsMessageEnvelope = (msg) => (
  Boolean(msg && typeof msg === 'object' && !Array.isArray(msg) && typeof msg.type === 'string' && msg.type.length > 0)
);

const isSafeCsvContentType = (contentTypeHeader) => {
  const ct = typeof contentTypeHeader === 'string' ? contentTypeHeader.toLowerCase().split(';')[0].trim() : '';
  if (!ct) return true;
  return ct === 'text/csv' || ct === 'application/csv' || ct === 'text/plain';
};

const INITIAL_SOC_STATS = {
  total_requests: 0,
  allowed_requests: 0,
  blocked_attacks: 0,
  active_sessions: 0,
  avg_trust_score: 0.0,
  active_alerts_count: 0,
  quarantined_count: 0
};

const INITIAL_NETWORK_TOPOLOGY = {
  zones: [],
  total_flows_inspected: 0,
  blocked_lateral_attempts: 0
};

const ZtnaProvider = ({ children, socActive = true }) => {
  const readStoredAuthSession = () => {
    try {
      const raw = window.sessionStorage.getItem('ztna_auth_session');
      return raw ? JSON.parse(raw) : null;
    } catch (e) {
      return null;
    }
  };

  const initialStoredSession = readStoredAuthSession();
  const [connected, setConnected] = useState(false);
  const [stats, setStats] = useState(INITIAL_SOC_STATS);
  const [auditLogs, setAuditLogs] = useState([]);
  const [activeSessions, setActiveSessions] = useState([]);
  const [threatAlerts, setThreatAlerts] = useState([]);
  const [trafficFlows, setTrafficFlows] = useState([]);
  const [networkTopology, setNetworkTopology] = useState(INITIAL_NETWORK_TOPOLOGY);
  const [policies, setPolicies] = useState([]);
  const [quarantined, setQuarantined] = useState({ ips: [], devices: [] });
  const [telemetryLoading, setTelemetryLoading] = useState(false);
  const [scenarioRunning, setScenarioRunning] = useState(false);
  const [lastScenarioResult, setLastScenarioResult] = useState(null);
  const [clearingQuarantine, setClearingQuarantine] = useState(false);
  const [quarantineActionState, setQuarantineActionState] = useState({ status: 'idle', message: '', entity: '', cleared: null });
  const [authSession, setAuthSessionState] = useState(initialStoredSession);
  const [validatingAuth, setValidatingAuth] = useState(() => Boolean(initialStoredSession && initialStoredSession.token));
  const [authError, setAuthError] = useState('');
  const [endpointErrors, setEndpointErrors] = useState({});

  const authSessionRef = useRef(initialStoredSession);
  const wsRef = useRef(null);
  const wsReconnectTimerRef = useRef(null);
  const wsClosingRef = useRef(false);
  const pollingInFlightRef = useRef(false);
  const pollGenerationRef = useRef(0);
  const hasLoadedTelemetryRef = useRef(false);
  const scenarioRunningRef = useRef(false);
  const clearingQuarantineRef = useRef(false);
  const wsConnectingRef = useRef(false);
  const wsReconnectAttemptRef = useRef(0);

  const isSocAuthenticated = Boolean(
    !validatingAuth &&
    authSession &&
    authSession.token &&
    authSession.role === 'ADMIN' &&
    authSession.sessionStatus === 'ACTIVE'
  );

  const persistSessionStorage = (sessionObj) => {
    try {
      if (sessionObj) {
        window.sessionStorage.setItem('ztna_auth_session', JSON.stringify(sessionObj));
      } else {
        window.sessionStorage.removeItem('ztna_auth_session');
      }
    } catch (e) {}
  };

  const setAuthSession = (nextSession) => {
    authSessionRef.current = nextSession;
    setAuthSessionState(nextSession);
    persistSessionStorage(nextSession);
    if (nextSession) {
      setAuthError('');
    }
  };

  const updateAuthToken = (newAccessToken, sessionStatus = 'ACTIVE', trustScore = null) => {
    if (!newAccessToken) return;
    const prev = authSessionRef.current;
    if (!prev) return;
    const updated = {
      ...prev,
      token: newAccessToken,
      sessionStatus: sessionStatus || prev.sessionStatus,
      ...(trustScore !== null && trustScore !== undefined ? { trustScore } : {}),
    };
    authSessionRef.current = updated;
    setAuthSessionState(updated);
    persistSessionStorage(updated);
  };

  const closeWebSocket = () => {
    wsClosingRef.current = true;
    wsConnectingRef.current = false;
    wsReconnectAttemptRef.current = 0;
    if (wsReconnectTimerRef.current) {
      clearTimeout(wsReconnectTimerRef.current);
      wsReconnectTimerRef.current = null;
    }
    if (wsRef.current) {
      try {
        wsRef.current.close(1000, 'Client closed connection');
      } catch (e) {}
      wsRef.current = null;
    }
    setConnected(false);
  };

  const resetSocTelemetryState = () => {
    setStats(INITIAL_SOC_STATS);
    setAuditLogs([]);
    setActiveSessions([]);
    setThreatAlerts([]);
    setTrafficFlows([]);
    setNetworkTopology(INITIAL_NETWORK_TOPOLOGY);
    setPolicies([]);
    setQuarantined({ ips: [], devices: [] });
    setLastScenarioResult(null);
    setQuarantineActionState({ status: 'idle', message: '', entity: '', cleared: null });
    setClearingQuarantine(false);
    clearingQuarantineRef.current = false;
    setScenarioRunning(false);
    scenarioRunningRef.current = false;
    setEndpointErrors({});
    setTelemetryLoading(false);
    hasLoadedTelemetryRef.current = false;
  };

  const clearAuthSession = (reason = '') => {
    pollGenerationRef.current += 1;
    pollingInFlightRef.current = false;
    closeWebSocket();
    resetSocTelemetryState();
    authSessionRef.current = null;
    setAuthSessionState(null);
    persistSessionStorage(null);
    setValidatingAuth(false);
    if (typeof reason === 'string' && reason) {
      setAuthError(reason);
    }
  };

  const recordEndpointError = (key, message) => {
    setEndpointErrors(prev => {
      if (prev[key] === message) return prev;
      return { ...prev, [key]: message };
    });
  };

  const clearEndpointError = (key) => {
    setEndpointErrors(prev => {
      if (!prev[key]) return prev;
      const next = { ...prev };
      delete next[key];
      return next;
    });
  };

  const authFetch = async (url, options = {}) => {
    const session = authSessionRef.current;
    if (!session || !session.token) {
      throw new Error('Authentication required for protected SOC request.');
    }

    const headers = new Headers(options.headers || {});
    headers.set('Authorization', `Bearer ${session.token}`);
    if (session.deviceId && !headers.has('X-Device-Id')) {
      headers.set('X-Device-Id', session.deviceId);
    }

    const { preserveAuthOn401, ...fetchOptions } = options;
    const res = await fetch(url, { ...fetchOptions, headers });

    if (res.status === 401 && !preserveAuthOn401) {
      let detail = 'Your SOC session has expired or was revoked. Please sign in again.';
      try {
        const errData = await res.clone().json();
        if (errData && typeof errData.detail === 'string') {
          detail = errData.detail;
        }
      } catch (e) {}
      clearAuthSession(detail);
    }

    return res;
  };

  const readErrorDetail = async (res, fallbackMessage) => {
    try {
      const data = await res.clone().json();
      return formatApiErrorDetail(data, fallbackMessage);
    } catch (e) {}
    return fallbackMessage;
  };

  useEffect(() => {
    let active = true;
    const validateStoredSession = async () => {
      const stored = authSessionRef.current;
      if (!stored || !stored.token) {
        if (active) setValidatingAuth(false);
        return;
      }
      if (stored.role !== 'ADMIN' || stored.sessionStatus !== 'ACTIVE') {
        if (active) clearAuthSession('');
        return;
      }
      try {
        const headers = { 'Authorization': `Bearer ${stored.token}` };
        if (stored.deviceId) {
          headers['X-Device-Id'] = stored.deviceId;
        }
        const res = await fetch('/api/auth/me', { headers });
        if (!active) return;
        if (!res.ok) {
          const detail = await readErrorDetail(res, 'Stored SOC session is no longer valid. Please sign in again.');
          clearAuthSession(detail);
          return;
        }
        const profile = await res.json();
        if (!active) return;
        if (!profile || profile.role !== 'ADMIN') {
          clearAuthSession('SOC Admin access requires an ADMIN account.');
          return;
        }
        setAuthSession({
          ...stored,
          username: profile.username || stored.username,
          name: profile.name || stored.name,
          role: profile.role,
          deviceId: profile.assigned_device_id || stored.deviceId,
          sessionStatus: 'ACTIVE',
        });
        setValidatingAuth(false);
      } catch (err) {
        if (active) {
          clearAuthSession('Unable to verify stored SOC session with backend.');
        }
      }
    };

    validateStoredSession();
    return () => { active = false; };
  }, []);

  const loginAdmin = async ({ username, password }) => {
    setAuthError('');
    try {
      const res = await fetch('/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          username: (username || '').trim(),
          password: password || '',
        }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        const msg = (data && typeof data.detail === 'string' && data.detail) || `Login failed (${res.status})`;
        setAuthError(msg);
        return { ok: false, error: msg };
      }

      const authInfo = data.auth || {};
      const tokenInfo = data.token || {};
      const role = authInfo.role;

      if (role !== 'ADMIN') {
        if (tokenInfo.access_token) {
          try {
            const logoutHeaders = { 'Authorization': `Bearer ${tokenInfo.access_token}` };
            if (authInfo.assigned_device_id) {
              logoutHeaders['X-Device-Id'] = authInfo.assigned_device_id;
            }
            await fetch('/api/auth/logout', { method: 'POST', headers: logoutHeaders });
          } catch (e) {}
        }
        const deniedMsg = `Access denied for role "${role || 'UNKNOWN'}". SOC Admin portal requires an ADMIN account.`;
        setAuthError(deniedMsg);
        return { ok: false, error: deniedMsg };
      }

      const nextStatus = data.session_status || (data.mfa_required ? 'STEP_UP_REQUIRED' : 'ACTIVE');
      const nextSession = {
        token: tokenInfo.access_token,
        sessionId: tokenInfo.session_id,
        expiresIn: tokenInfo.expires_in,
        trustScore: tokenInfo.initial_trust_score ?? data.trust?.score ?? null,
        username: authInfo.username,
        name: authInfo.name,
        role: authInfo.role,
        deviceId: authInfo.assigned_device_id || null,
        sessionStatus: nextStatus,
        mfaRequired: Boolean(data.mfa_required),
      };

      setValidatingAuth(false);
      setAuthSession(nextSession);
      return { ok: true, sessionStatus: nextStatus, mfaRequired: nextSession.mfaRequired };
    } catch (err) {
      const msg = 'Unable to connect to Zero Trust Identity Provider.';
      setAuthError(msg);
      return { ok: false, error: msg };
    }
  };

  const verifyAdminMfa = async (mfaCode) => {
    setAuthError('');
    const session = authSessionRef.current;
    if (!session || !session.token || !session.sessionId) {
      const msg = 'No active pending login session found. Please sign in again.';
      setAuthError(msg);
      return { ok: false, error: msg };
    }

    const trimmedCode = (mfaCode || '').trim();
    if (!/^\d{6}$/.test(trimmedCode)) {
      return { ok: false, error: 'Please enter a valid 6-digit TOTP code from your authenticator.' };
    }

    try {
      const res = await authFetch('/api/auth/mfa/verify', {
        method: 'POST',
        preserveAuthOn401: true,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          username: session.username,
          mfa_code: trimmedCode,
          session_id: session.sessionId,
        }),
      });
      const data = await res.json().catch(() => ({}));
      if (res.ok && data.access_token) {
        updateAuthToken(
          data.access_token,
          data.session_status || 'ACTIVE',
          data.elevated_trust_score ?? data.trust_score
        );
        return { ok: true, data };
      }

      const detail = (data && typeof data.detail === 'string' && data.detail) || `MFA verification failed (${res.status})`;
      if (shouldClearSessionOnMfaResponse(res.status, detail)) {
        clearAuthSession(detail);
      }
      return { ok: false, error: detail };
    } catch (err) {
      return { ok: false, error: 'Network error during MFA verification.' };
    }
  };

  const logoutAdmin = async () => {
    const session = authSessionRef.current;
    closeWebSocket();
    if (session && session.token) {
      try {
        const headers = { 'Authorization': `Bearer ${session.token}` };
        if (session.deviceId) {
          headers['X-Device-Id'] = session.deviceId;
        }
        await fetch('/api/auth/logout', { method: 'POST', headers });
      } catch (e) {}
    }
    clearAuthSession('');
  };

  const isPlainObject = (val) => Boolean(val && typeof val === 'object' && !Array.isArray(val));

  const fetchAllInitialData = async () => {
    const current = authSessionRef.current;
    if (!current || !current.token || current.role !== 'ADMIN' || current.sessionStatus !== 'ACTIVE') {
      return;
    }
    if (pollingInFlightRef.current) {
      return;
    }

    pollingInFlightRef.current = true;
    const gen = pollGenerationRef.current;
    if (!hasLoadedTelemetryRef.current) {
      setTelemetryLoading(true);
    }

    const endpoints = [
      {
        key: 'stats',
        url: '/api/telemetry/stats',
        validate: (d) => isPlainObject(d) && typeof d.total_requests === 'number',
        apply: setStats
      },
      {
        key: 'audit_logs',
        url: '/api/audit/logs?limit=30',
        validate: Array.isArray,
        apply: setAuditLogs
      },
      {
        key: 'sessions',
        url: '/api/auth/sessions',
        validate: Array.isArray,
        apply: setActiveSessions
      },
      {
        key: 'siem_alerts',
        url: '/api/siem/alerts?limit=20',
        validate: Array.isArray,
        apply: setThreatAlerts
      },
      {
        key: 'network_flows',
        url: '/api/network/flows?limit=30',
        validate: Array.isArray,
        apply: setTrafficFlows
      },
      {
        key: 'network_zones',
        url: '/api/network/zones',
        validate: (d) => isPlainObject(d) && Array.isArray(d.zones),
        apply: setNetworkTopology
      },
      {
        key: 'quarantined',
        url: '/api/siem/quarantined',
        validate: (d) => isPlainObject(d) && Array.isArray(d.ips) && Array.isArray(d.devices),
        apply: setQuarantined
      },
      {
        key: 'policies',
        url: '/api/policies',
        validate: Array.isArray,
        apply: setPolicies
      },
    ];

    try {
      await Promise.all(
        endpoints.map(async (ep) => {
          if (pollGenerationRef.current !== gen || !authSessionRef.current || authSessionRef.current.sessionStatus !== 'ACTIVE') {
            return;
          }
          try {
            const res = await authFetch(ep.url);
            if (pollGenerationRef.current !== gen || !authSessionRef.current || authSessionRef.current.sessionStatus !== 'ACTIVE') {
              return;
            }
            if (res.status === 401) {
              return;
            }
            if (res.status === 403) {
              const detail = await readErrorDetail(res, `Access denied for ${ep.url} (403)`);
              recordEndpointError(ep.key, detail);
              return;
            }
            if (!res.ok) {
              const detail = await readErrorDetail(res, `Request failed for ${ep.url} (${res.status})`);
              recordEndpointError(ep.key, detail);
              return;
            }
            const payload = await res.json().catch(() => null);
            if (pollGenerationRef.current !== gen || !authSessionRef.current) {
              return;
            }
            if (!ep.validate(payload)) {
              recordEndpointError(ep.key, `Malformed telemetry payload received from ${ep.url}`);
              return;
            }
            ep.apply(payload);
            clearEndpointError(ep.key);
          } catch (epErr) {
            if (pollGenerationRef.current === gen && authSessionRef.current && authSessionRef.current.sessionStatus === 'ACTIVE') {
              recordEndpointError(ep.key, `Unable to reach ${ep.url}`);
            }
          }
        })
      );
    } catch (err) {
      console.warn("REST load error:", err);
    } finally {
      if (pollGenerationRef.current === gen) {
        hasLoadedTelemetryRef.current = true;
        setTelemetryLoading(false);
      }
      pollingInFlightRef.current = false;
    }
  };

  useEffect(() => {
    if (!isSocAuthenticated || !socActive) {
      pollGenerationRef.current += 1;
      pollingInFlightRef.current = false;
      closeWebSocket();
      return;
    }

    let cancelled = false;
    wsClosingRef.current = false;
    wsReconnectAttemptRef.current = 0;
    fetchAllInitialData();

    const scheduleWsReconnect = (closeCode = null) => {
      if (wsReconnectTimerRef.current) {
        clearTimeout(wsReconnectTimerRef.current);
        wsReconnectTimerRef.current = null;
      }
      const attempt = wsReconnectAttemptRef.current;
      if (
        shouldStopWsReconnect({
          cancelled,
          intentionallyClosed: wsClosingRef.current,
          closeCode,
          session: authSessionRef.current,
          attempt,
        })
      ) {
        if (!cancelled && !wsClosingRef.current && attempt >= MAX_WS_RECONNECT_ATTEMPTS) {
          recordEndpointError('websocket', 'WebSocket reconnect limit reached. Using authenticated REST polling.');
        }
        return;
      }
      const delayMs = computeWsReconnectDelayMs(attempt);
      wsReconnectAttemptRef.current = attempt + 1;
      wsReconnectTimerRef.current = setTimeout(connectWs, delayMs);
    };

    const connectWs = async () => {
      if (cancelled || wsClosingRef.current || wsConnectingRef.current) {
        return;
      }
      const currentSession = authSessionRef.current;
      if (!currentSession || !currentSession.token || currentSession.role !== 'ADMIN' || currentSession.sessionStatus !== 'ACTIVE') {
        return;
      }
      if (wsRef.current && wsRef.current.readyState <= WebSocket.OPEN) {
        return;
      }

      wsConnectingRef.current = true;
      try {
        const ticketRes = await authFetch('/api/auth/ws-ticket', { method: 'POST' });
        if (cancelled || wsClosingRef.current || !authSessionRef.current) return;

        if (!ticketRes.ok) {
          setConnected(false);
          if (ticketRes.status === 401 || ticketRes.status === 403) {
            if (ticketRes.status === 403) {
              const detail = await readErrorDetail(ticketRes, 'WebSocket ticket authorization denied (403).');
              recordEndpointError('websocket', detail);
            }
            return;
          }
          scheduleWsReconnect(null);
          return;
        }

        const ticketData = await ticketRes.json().catch(() => null);
        if (cancelled || wsClosingRef.current || !authSessionRef.current) return;
        if (!isValidWsTicketPayload(ticketData)) {
          setConnected(false);
          recordEndpointError('websocket', 'Invalid WebSocket ticket payload received from backend.');
          return;
        }

        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.host}/ws/telemetry`;
        const ws = new WebSocket(wsUrl, [WS_TICKET_SUBPROTOCOL, ticketData.ticket.trim()]);
        wsRef.current = ws;

        ws.onopen = () => {
          if (cancelled || wsClosingRef.current) {
            try { ws.close(1000, 'Navigation closed stream'); } catch (e) {}
            return;
          }
          if (ws.protocol !== WS_TICKET_SUBPROTOCOL) {
            wsClosingRef.current = true;
            recordEndpointError('websocket', 'WebSocket server failed subprotocol negotiation.');
            try { ws.close(1002, 'Unexpected subprotocol'); } catch (e) {}
            setConnected(false);
            return;
          }
          wsReconnectAttemptRef.current = 0;
          clearEndpointError('websocket');
          setConnected(true);
        };
        ws.onerror = () => {
          // Avoid logging socket URLs or ticket subprotocol details
          setConnected(false);
        };
        ws.onmessage = (event) => {
          if (cancelled || wsClosingRef.current) return;
          if (typeof event?.data !== 'string') return;
          if (event.data === 'pong') return;
          try {
            const msg = JSON.parse(event.data);
            if (!validateWsMessageEnvelope(msg)) return;
            if (msg.type === "INITIAL_SNAPSHOT" && isPlainObject(msg.payload)) {
              if (isPlainObject(msg.payload.stats) && typeof msg.payload.stats.total_requests === 'number') setStats(msg.payload.stats);
              if (Array.isArray(msg.payload.recent_logs)) setAuditLogs(msg.payload.recent_logs);
              if (Array.isArray(msg.payload.active_sessions)) setActiveSessions(msg.payload.active_sessions);
              if (Array.isArray(msg.payload.recent_alerts)) setThreatAlerts(msg.payload.recent_alerts);
              if (Array.isArray(msg.payload.traffic_flows)) setTrafficFlows(msg.payload.traffic_flows);
            } else if (msg.type === "AUDIT_EVENT" && isPlainObject(msg.payload) && typeof msg.payload.decision === 'string') {
              setAuditLogs(prev => [msg.payload, ...prev.slice(0, 49)]);
              setStats(prev => ({
                ...prev,
                total_requests: prev.total_requests + 1,
                allowed_requests: msg.payload.decision === "ALLOW" ? prev.allowed_requests + 1 : prev.allowed_requests,
                blocked_attacks: msg.payload.decision !== "ALLOW" ? prev.blocked_attacks + 1 : prev.blocked_attacks
              }));
            } else if (msg.type === "TRAFFIC_FLOW" && isPlainObject(msg.payload)) {
              setTrafficFlows(prev => [msg.payload, ...prev.slice(0, 49)]);
            } else if (msg.type === "THREAT_ALERT" && isPlainObject(msg.payload)) {
              setThreatAlerts(prev => [msg.payload, ...prev]);
              setStats(prev => ({ ...prev, active_alerts_count: prev.active_alerts_count + 1 }));
            } else if (msg.type === "SESSIONS_UPDATED" && Array.isArray(msg.payload)) {
              setActiveSessions(msg.payload);
              setStats(prev => ({ ...prev, active_sessions: msg.payload.length }));
            } else if (msg.type === "POLICIES_UPDATED" && Array.isArray(msg.payload)) {
              setPolicies(msg.payload);
            } else if (msg.type === "SCENARIO_EXECUTED" && isPlainObject(msg.payload)) {
              setLastScenarioResult(msg.payload);
            } else if (msg.type === "STATS_UPDATED" && isPlainObject(msg.payload) && typeof msg.payload.total_requests === 'number') {
              setStats(msg.payload);
            }
          } catch (e) {
            recordEndpointError('websocket', 'Ignored malformed telemetry WebSocket message.');
          }
        };
        ws.onclose = (event) => {
          setConnected(false);
          if (wsRef.current === ws) {
            wsRef.current = null;
          }
          if (event && event.code === 1008 && !cancelled && !wsClosingRef.current) {
            recordEndpointError('websocket', 'WebSocket stream rejected or closed by Zero Trust policy (1008). Reconnect halted.');
          }
          scheduleWsReconnect(event ? event.code : null);
        };
      } catch (err) {
        setConnected(false);
        scheduleWsReconnect(null);
      } finally {
        wsConnectingRef.current = false;
      }
    };

    connectWs();
    const interval = setInterval(fetchAllInitialData, 8000);
    return () => {
      cancelled = true;
      pollGenerationRef.current += 1;
      pollingInFlightRef.current = false;
      clearInterval(interval);
      closeWebSocket();
    };
  }, [isSocAuthenticated, socActive]);

  const runScenario = async (scenarioId, targetUsername = null) => {
    if (scenarioRunningRef.current) {
      return { status: 'error', status_code: 409, detail: 'A simulation scenario is already executing.' };
    }
    const normalizedScenario = typeof scenarioId === 'string' ? scenarioId.trim() : '';
    if (!SUPPORTED_SIMULATOR_SCENARIOS.includes(normalizedScenario)) {
      const invalidPayload = {
        status: 'error',
        status_code: 400,
        detail: `Unsupported scenario identifier '${normalizedScenario}'.`,
      };
      setLastScenarioResult(invalidPayload);
      return invalidPayload;
    }

    let trimmedUser = null;
    if (targetUsername !== null && targetUsername !== undefined) {
      trimmedUser = String(targetUsername).trim();
      if (!trimmedUser) {
        const invalidUserPayload = {
          status: 'error',
          status_code: 400,
          detail: 'Target username must be a non-empty identifier when specified.',
        };
        setLastScenarioResult(invalidUserPayload);
        return invalidUserPayload;
      }
    }

    scenarioRunningRef.current = true;
    setScenarioRunning(true);
    setLastScenarioResult(null);
    try {
      const url = trimmedUser
        ? `/api/simulator/run/${encodeURIComponent(normalizedScenario)}?username=${encodeURIComponent(trimmedUser)}`
        : `/api/simulator/run/${encodeURIComponent(normalizedScenario)}`;
      const res = await authFetch(url, { method: 'POST' });
      const data = await res.json().catch(() => null);
      if (!res.ok) {
        const detail = formatApiErrorDetail(
          data,
          res.status === 403
            ? 'Simulator execution denied (403): verify simulator is enabled and trust >= 90.'
            : `Scenario execution failed (${res.status})`
        );
        const errPayload = {
          status: 'error',
          status_code: res.status,
          detail,
          simulator_disabled: res.status === 403 && detail.toLowerCase().includes('disabled'),
        };
        setLastScenarioResult(errPayload);
        return errPayload;
      }
      const successPayload = data || { status: 'success' };
      setLastScenarioResult(successPayload);
      await fetchAllInitialData();
      return successPayload;
    } catch (err) {
      console.error(err);
      const netErr = {
        status: 'error',
        status_code: 0,
        detail: err?.message || 'Network failure while contacting simulator endpoint.',
      };
      setLastScenarioResult(netErr);
      return netErr;
    } finally {
      scenarioRunningRef.current = false;
      setScenarioRunning(false);
    }
  };

  const clearQuarantine = async (entity) => {
    if (clearingQuarantineRef.current) {
      return { ok: false, error: 'Quarantine clearance already in progress.' };
    }
    const validation = validateQuarantineEntity(entity);
    if (!validation.ok) {
      setQuarantineActionState({
        status: 'error',
        status_code: 400,
        entity: typeof entity === 'string' ? entity : '',
        cleared: null,
        message: validation.error,
      });
      return { ok: false, status: 400, error: validation.error };
    }

    const cleanedEntity = validation.entity;
    clearingQuarantineRef.current = true;
    setClearingQuarantine(true);
    setQuarantineActionState({
      status: 'loading',
      entity: cleanedEntity,
      cleared: null,
      message: `Submitting quarantine clearance for ${cleanedEntity}...`,
    });

    try {
      const res = await authFetch(`/api/siem/clear-quarantine?entity=${encodeURIComponent(cleanedEntity)}`, { method: 'POST' });
      const data = await res.json().catch(() => null);

      if (res.status === 401) {
        return { ok: false, status: 401, error: formatApiErrorDetail(data, 'Authentication expired.') };
      }
      if (res.status === 403) {
        const detail = formatApiErrorDetail(data, 'Insufficient trust (>= 90) or policy permissions (POL-SIEM-003) to lift quarantine.');
        recordEndpointError('quarantine', detail);
        setQuarantineActionState({ status: 'error', status_code: 403, entity: cleanedEntity, cleared: null, message: detail });
        return { ok: false, status: 403, error: detail };
      }
      if (!res.ok) {
        const detail = formatApiErrorDetail(data, `Quarantine clearance failed (${res.status}).`);
        setQuarantineActionState({ status: 'error', status_code: res.status, entity: cleanedEntity, cleared: null, message: detail });
        return { ok: false, status: res.status, error: detail };
      }

      clearEndpointError('quarantine');
      const clearedFlag = Boolean(data && data.cleared);
      const backendMsg = (data && typeof data.message === 'string' && data.message) || `Quarantine lifted for ${cleanedEntity}`;
      setQuarantineActionState({
        status: 'success',
        entity: cleanedEntity,
        cleared: clearedFlag,
        message: `${backendMsg} (${clearedFlag ? 'active quarantine entry removed' : 'entity was not on active blocklist'}). Previously quarantined/revoked sessions and account lockouts remain inactive until re-authenticated.`,
      });
      await fetchAllInitialData();
      return { ok: true, data };
    } catch (err) {
      console.error(err);
      const netMsg = err?.message || 'Network error while lifting SIEM quarantine.';
      setQuarantineActionState({ status: 'error', status_code: 0, entity: cleanedEntity, cleared: null, message: netMsg });
      return { ok: false, status: 0, error: netMsg };
    } finally {
      clearingQuarantineRef.current = false;
      setClearingQuarantine(false);
    }
  };

  const clearQuarantineFeedback = () => {
    setQuarantineActionState({ status: 'idle', message: '', entity: '', cleared: null });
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
        networkTopology,
        policies,
        quarantined,
        telemetryLoading,
        scenarioRunning,
        lastScenarioResult,
        clearingQuarantine,
        quarantineActionState,
        clearQuarantineFeedback,
        authSession,
        validatingAuth,
        isSocAuthenticated,
        authError,
        endpointErrors,
        setAuthSession,
        updateAuthToken,
        clearAuthSession,
        loginAdmin,
        verifyAdminMfa,
        logoutAdmin,
        authFetch,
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
  const { connected, refreshData, authSession, logoutAdmin } = useZtna();
  const [loggingOut, setLoggingOut] = useState(false);
  const titles = {
    overview: 'Security Operations Center (SOC) Live Telemetry',
    topology: 'Software-Defined Micro-Segmentation Network Topology',
    auth_posture: 'Continuous Authentication & Endpoint Posture Assessment',
    simulator: 'Zero Trust Threat & Access Simulator',
    policies: 'Attribute-Based Access Control (ABAC) Policy Decision Engine',
    reports: 'NIST SP 800-207 Zero Trust Security & Performance Audit'
  };

  const displayName = authSession?.name || authSession?.username || 'SecOps Admin';
  const initials = displayName
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map(part => part[0].toUpperCase())
    .join('') || 'SA';

  const handleLogout = async () => {
    setLoggingOut(true);
    try {
      await logoutAdmin();
    } finally {
      setLoggingOut(false);
    }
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
            {initials}
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', lineHeight: 1.15 }}>
            <span style={{ fontSize: '0.76rem', fontWeight: 600, color: 'var(--text-main)' }}>{displayName}</span>
            <span className="font-mono" style={{ fontSize: '0.64rem', color: 'var(--text-cyan)' }}>
              {authSession?.username || 'admin'} • {authSession?.deviceId || 'No Device'}
            </span>
          </div>
          <button
            className="btn-secondary"
            onClick={handleLogout}
            disabled={loggingOut}
            style={{ marginLeft: '6px', borderColor: 'rgba(244, 63, 94, 0.35)', color: '#fda4af' }}
            title="Sign out and revoke SOC session"
          >
            <span>{loggingOut ? 'Signing Out...' : 'Logout'}</span>
          </button>
        </div>
      </div>
    </header>
  );
}

// Tab 1: SOC Live Overview
function SocOverview({ setActiveTab }) {
  const {
    stats,
    auditLogs,
    threatAlerts,
    quarantined,
    telemetryLoading,
    endpointErrors,
    clearQuarantine,
    clearingQuarantine,
    quarantineActionState,
    clearQuarantineFeedback,
    runScenario,
    scenarioRunning
  } = useZtna();
  const [filterDecision, setFilterDecision] = useState('ALL');
  const quarantinedIps = Array.isArray(quarantined?.ips) ? quarantined.ips : [];
  const quarantinedDevices = Array.isArray(quarantined?.devices) ? quarantined.devices : [];
  const totalQuarantined = quarantinedIps.length + quarantinedDevices.length;

  const filteredLogs = auditLogs.filter(log => {
    if (filterDecision === 'ALL') return true;
    return log.decision === filterDecision;
  });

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
    <div style={{ padding: '20px 24px' }}>
      <div className="kpi-grid">
        <div className="glass-card kpi-card">
          <div>
            <div className="kpi-label">Access Requests</div>
            <div className="kpi-value">{stats.total_requests}</div>
            <div className="kpi-subtext">Continuous PDP checks</div>
          </div>
          <div className="kpi-icon" style={{ background: 'rgba(56, 189, 248, 0.08)', color: '#38bdf8' }}>
            <Activity size={18} />
          </div>
        </div>

        <div className="glass-card kpi-card">
          <div>
            <div className="kpi-label">Security Interventions</div>
            <div className="kpi-value" style={{ color: stats.blocked_attacks > 0 ? '#fb7185' : '#fff' }}>
              {stats.blocked_attacks}
            </div>
            <div className="kpi-subtext">Blocked breaches & Step-Up</div>
          </div>
          <div className="kpi-icon" style={{ background: 'rgba(244, 63, 94, 0.08)', color: '#fb7185' }}>
            <ShieldAlert size={18} />
          </div>
        </div>

        <div className="glass-card kpi-card">
          <div>
            <div className="kpi-label">Avg Dynamic Trust</div>
            <div className="kpi-value" style={{ color: stats.avg_trust_score >= 80 ? '#34d399' : stats.avg_trust_score >= 60 ? '#fbbf24' : '#fb7185' }}>
              {stats.avg_trust_score} <span style={{ fontSize: '0.85rem', color: 'var(--text-dim)', fontWeight: 400 }}>/ 100</span>
            </div>
            <div className="kpi-subtext">Decays over risk & idle time</div>
          </div>
          <div className="kpi-icon" style={{ background: 'rgba(59, 130, 246, 0.08)', color: '#3b82f6' }}>
            <ShieldCheck size={18} />
          </div>
        </div>

        <div className="glass-card kpi-card">
          <div>
            <div className="kpi-label">Active Micro-Perimeters</div>
            <div className="kpi-value">5 <span style={{ fontSize: '0.85rem', color: 'var(--text-dim)', fontWeight: 400 }}>Zones</span></div>
            <div className="kpi-subtext">Isolated security boundaries</div>
          </div>
          <div className="kpi-icon" style={{ background: 'rgba(16, 185, 129, 0.08)', color: '#10b981' }}>
            <Cpu size={18} />
          </div>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1.9fr 1.1fr', gap: '18px' }}>
        <div className="glass-card" style={{ padding: '18px 20px' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
            <div>
              <h3 style={{ fontSize: '0.94rem', fontWeight: 600, color: '#fff' }}>Continuous Decision Audit Trail</h3>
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
                {telemetryLoading && auditLogs.length === 0 ? (
                  <tr>
                    <td colSpan="6" style={{ textAlign: 'center', padding: '36px', color: 'var(--text-dim)', fontSize: '0.78rem' }}>
                      Loading authenticated Zero Trust audit trail...
                    </td>
                  </tr>
                ) : endpointErrors?.audit_logs && auditLogs.length === 0 ? (
                  <tr>
                    <td colSpan="6" style={{ textAlign: 'center', padding: '28px', color: '#fcd34d', fontSize: '0.78rem' }}>
                      {endpointErrors.audit_logs}
                    </td>
                  </tr>
                ) : filteredLogs.length === 0 ? (
                  <tr>
                    <td colSpan="6" style={{ textAlign: 'center', padding: '36px', color: 'var(--text-dim)', fontSize: '0.78rem' }}>
                      No audit events recorded under this filter
                    </td>
                  </tr>
                ) : (
                  filteredLogs.map(log => (
                    <tr key={log.id}>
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
                        <span style={{
                          fontWeight: 700,
                          fontSize: '0.78rem',
                          color: log.trust_score >= 80 ? '#34d399' : log.trust_score >= 60 ? '#fbbf24' : '#fb7185'
                        }}>
                          {log.trust_score}
                        </span>
                      </td>
                      <td style={{ fontSize: '0.74rem', maxWidth: '240px', lineHeight: '1.3' }}>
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
                <TerminalIcon size={15} color="var(--accent-cyan)" />
                <h4 style={{ fontSize: '0.86rem', fontWeight: 600, color: '#fff' }}>Quick Scenario Validation</h4>
              </div>
              <button 
                onClick={() => setActiveTab('simulator')}
                style={{ background: 'transparent', border: 'none', color: 'var(--text-cyan)', fontSize: '0.72rem', cursor: 'pointer', fontWeight: 500 }}
              >
                Full Console →
              </button>
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px' }}>
              <button 
                className="btn-secondary" 
                onClick={() => runScenario('impossible_travel')}
                disabled={scenarioRunning}
                style={{ fontSize: '0.74rem', padding: '8px 10px', justifyContent: 'flex-start' }}
              >
                <Globe size={13} color="#38bdf8" />
                <span>Impossible Travel</span>
              </button>
              <button 
                className="btn-secondary" 
                onClick={() => runScenario('trust_decay')}
                disabled={scenarioRunning}
                style={{ fontSize: '0.74rem', padding: '8px 10px', justifyContent: 'flex-start' }}
              >
                <Clock size={13} color="#fbbf24" />
                <span>Session Decay</span>
              </button>
              <button 
                className="btn-secondary" 
                onClick={() => runScenario('lateral_attack')}
                disabled={scenarioRunning}
                style={{ fontSize: '0.74rem', padding: '8px 10px', justifyContent: 'flex-start' }}
              >
                <Network size={13} color="#f43f5e" />
                <span>Lateral Breach</span>
              </button>
              <button 
                className="btn-secondary" 
                onClick={() => runScenario('posture_degrade')}
                disabled={scenarioRunning}
                style={{ fontSize: '0.74rem', padding: '8px 10px', justifyContent: 'flex-start' }}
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
                <h4 style={{ fontSize: '0.86rem', fontWeight: 600, color: '#fff' }}>SIEM Threat Telemetry</h4>
              </div>
              <span className="badge badge-deny" style={{ fontSize: '0.64rem' }}>{threatAlerts.length} Active</span>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', maxHeight: '310px', overflowY: 'auto' }}>
              {telemetryLoading && threatAlerts.length === 0 ? (
                <div style={{ textAlign: 'center', padding: '36px 12px', color: 'var(--text-dim)', fontSize: '0.78rem' }}>
                  Loading authenticated SIEM alerts...
                </div>
              ) : endpointErrors?.siem_alerts && threatAlerts.length === 0 ? (
                <div style={{ padding: '14px 12px', borderRadius: '6px', background: 'rgba(245, 158, 11, 0.08)', border: '1px solid rgba(245, 158, 11, 0.3)', color: '#fcd34d', fontSize: '0.76rem' }}>
                  {endpointErrors.siem_alerts}
                </div>
              ) : threatAlerts.length === 0 ? (
                <div style={{ textAlign: 'center', padding: '36px 12px', color: 'var(--text-dim)', fontSize: '0.78rem' }}>
                  <Check size={20} color="#10b981" style={{ margin: '0 auto 8px', display: 'block' }} />
                  Zero active threats detected. Micro-perimeters secure.
                </div>
              ) : (
                threatAlerts.map(alert => (
                  <div key={alert.id} style={{
                    padding: '10px 12px',
                    borderRadius: 'var(--radius-sm)',
                    background: 'rgba(244, 63, 94, 0.05)',
                    border: '1px solid rgba(244, 63, 94, 0.2)'
                  }}>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '4px' }}>
                      <span style={{ fontSize: '0.73rem', fontWeight: 600, color: '#fb7185' }}>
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
                        disabled={clearingQuarantine}
                        style={{
                          background: 'transparent',
                          border: 'none',
                          color: clearingQuarantine ? 'var(--text-dim)' : 'var(--text-cyan)',
                          fontSize: '0.7rem',
                          cursor: clearingQuarantine ? 'not-allowed' : 'pointer',
                          fontWeight: 500
                        }}
                      >
                        {clearingQuarantine ? 'Lifting...' : 'Lift Quarantine'}
                      </button>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>

          <div className="glass-card">
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <ShieldAlert size={15} color="#f59e0b" />
                <h4 style={{ fontSize: '0.86rem', fontWeight: 600, color: '#fff' }}>Quarantined Entities</h4>
              </div>
              <span className="badge badge-quarantine" style={{ fontSize: '0.64rem' }}>
                {totalQuarantined} Isolated
              </span>
            </div>

            {quarantineActionState && quarantineActionState.status !== 'idle' && (
              <div style={{
                marginBottom: '10px',
                padding: '9px 11px',
                borderRadius: '6px',
                fontSize: '0.74rem',
                lineHeight: 1.4,
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'flex-start',
                gap: '8px',
                background: quarantineActionState.status === 'success'
                  ? 'rgba(16, 185, 129, 0.1)'
                  : quarantineActionState.status === 'error'
                  ? 'rgba(244, 63, 94, 0.1)'
                  : 'rgba(56, 189, 248, 0.08)',
                border: quarantineActionState.status === 'success'
                  ? '1px solid rgba(16, 185, 129, 0.35)'
                  : quarantineActionState.status === 'error'
                  ? '1px solid rgba(244, 63, 94, 0.35)'
                  : '1px solid rgba(56, 189, 248, 0.3)',
                color: quarantineActionState.status === 'success'
                  ? '#6ee7b7'
                  : quarantineActionState.status === 'error'
                  ? '#fda4af'
                  : '#7dd3fc'
              }}>
                <span>{quarantineActionState.message}</span>
                {quarantineActionState.status !== 'loading' && (
                  <button
                    onClick={clearQuarantineFeedback}
                    style={{ background: 'transparent', border: 'none', color: 'inherit', cursor: 'pointer', fontSize: '0.72rem', fontWeight: 700 }}
                    title="Dismiss notice"
                  >
                    ×
                  </button>
                )}
              </div>
            )}

            {telemetryLoading && totalQuarantined === 0 ? (
              <div style={{ textAlign: 'center', padding: '18px 12px', color: 'var(--text-dim)', fontSize: '0.76rem' }}>
                Loading quarantined IPs and devices...
              </div>
            ) : endpointErrors?.quarantined && totalQuarantined === 0 ? (
              <div style={{ padding: '10px 12px', borderRadius: '6px', background: 'rgba(245, 158, 11, 0.08)', border: '1px solid rgba(245, 158, 11, 0.3)', color: '#fcd34d', fontSize: '0.75rem' }}>
                {endpointErrors.quarantined}
              </div>
            ) : totalQuarantined === 0 ? (
              <div style={{ textAlign: 'center', padding: '16px 12px', color: 'var(--text-dim)', fontSize: '0.76rem' }}>
                No quarantined IP addresses or endpoint devices.
              </div>
            ) : (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '10px', fontSize: '0.74rem' }}>
                <div>
                  <div style={{ color: 'var(--text-dim)', marginBottom: '4px', fontSize: '0.7rem', textTransform: 'uppercase' }}>
                    Quarantined IPs ({quarantinedIps.length})
                  </div>
                  {quarantinedIps.length === 0 ? (
                    <span style={{ color: 'var(--text-dim)' }}>None</span>
                  ) : (
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
                      {quarantinedIps.map(ip => (
                        <span key={ip} className="font-mono badge badge-deny" style={{ fontSize: '0.7rem', display: 'inline-flex', alignItems: 'center', gap: '6px' }}>
                          <span>{ip}</span>
                          <button
                            onClick={() => clearQuarantine(ip)}
                            disabled={clearingQuarantine}
                            style={{ background: 'transparent', border: 'none', color: '#7dd3fc', cursor: clearingQuarantine ? 'not-allowed' : 'pointer', fontSize: '0.68rem', fontWeight: 700, padding: 0 }}
                            title={`Lift quarantine for ${ip} (POL-SIEM-003)`}
                          >
                            Lift
                          </button>
                        </span>
                      ))}
                    </div>
                  )}
                </div>
                <div>
                  <div style={{ color: 'var(--text-dim)', marginBottom: '4px', fontSize: '0.7rem', textTransform: 'uppercase' }}>
                    Quarantined Devices ({quarantinedDevices.length})
                  </div>
                  {quarantinedDevices.length === 0 ? (
                    <span style={{ color: 'var(--text-dim)' }}>None</span>
                  ) : (
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
                      {quarantinedDevices.map(dev => (
                        <span key={dev} className="font-mono badge badge-quarantine" style={{ fontSize: '0.7rem', display: 'inline-flex', alignItems: 'center', gap: '6px' }}>
                          <span>{dev}</span>
                          <button
                            onClick={() => clearQuarantine(dev)}
                            disabled={clearingQuarantine}
                            style={{ background: 'transparent', border: 'none', color: '#7dd3fc', cursor: clearingQuarantine ? 'not-allowed' : 'pointer', fontSize: '0.68rem', fontWeight: 700, padding: 0 }}
                            title={`Lift quarantine for ${dev} (POL-SIEM-003)`}
                          >
                            Lift
                          </button>
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

// Tab 2: Micro-segmentation Topology
function TopologyMap() {
  const { trafficFlows, networkTopology, telemetryLoading, endpointErrors, refreshData, authFetch } = useZtna();
  const [sourceZone, setSourceZone] = useState('USER_CORPORATE');
  const [destZone, setDestZone] = useState('FINANCE_ZONE');
  const [attachToken, setAttachToken] = useState(false);
  const [trustScoreInput, setTrustScoreInput] = useState('88');
  const [simulating, setSimulating] = useState(false);
  const [flowError, setFlowError] = useState('');
  const [lastFlowResult, setLastFlowResult] = useState(null);
  const simulatingRef = useRef(false);

  const zoneVisualMeta = {
    DMZ_PUBLIC: { icon: Globe, tier: 'Tier 1' },
    USER_CORPORATE: { icon: Laptop, tier: 'Tier 2' },
    HR_ZONE: { icon: Database, tier: 'Tier 3' },
    FINANCE_ZONE: { icon: Lock, tier: 'Tier 4' },
    ADMIN_CORE: { icon: Server, tier: 'Tier 5' }
  };

  const serverZones = Array.isArray(networkTopology?.zones) ? networkTopology.zones : [];
  const zones = serverZones.map(z => ({
    ...z,
    icon: (zoneVisualMeta[z.id] && zoneVisualMeta[z.id].icon) || Server,
    tier: (zoneVisualMeta[z.id] && zoneVisualMeta[z.id].tier) || `Tier ${z.trust_level || '?'}`,
    color: z.color || '#38bdf8'
  }));
  const selectableZones = zones.length > 0 ? zones : SUPPORTED_NETWORK_ZONES.map(id => ({ id, name: id, subnet: '' }));

  const handleTestFlow = async () => {
    if (simulatingRef.current) return;
    setFlowError('');

    const normSource = typeof sourceZone === 'string' ? sourceZone.trim() : '';
    const normDest = typeof destZone === 'string' ? destZone.trim() : '';
    if (!SUPPORTED_NETWORK_ZONES.includes(normSource) || !SUPPORTED_NETWORK_ZONES.includes(normDest)) {
      setFlowError('Select valid source and target micro-segment zones before running simulation.');
      return;
    }

    const effectiveTrust = attachToken ? Number(trustScoreInput) : 0.0;
    if (!Number.isFinite(effectiveTrust) || effectiveTrust < 0 || effectiveTrust > 100) {
      setFlowError('Simulated token trust score must be a number between 0 and 100.');
      return;
    }

    simulatingRef.current = true;
    setSimulating(true);
    try {
      const qs = new URLSearchParams({
        source_zone: normSource,
        dest_zone: normDest,
        has_token: String(Boolean(attachToken)),
        trust_score: String(effectiveTrust),
      });
      const res = await authFetch(`/api/network/simulate-flow?${qs.toString()}`, { method: 'POST' });
      const data = await res.json().catch(() => null);
      if (res.status === 401) {
        return;
      }
      if (!res.ok) {
        setFlowError(formatApiErrorDetail(data, `Network simulation failed (${res.status})`));
        return;
      }
      setLastFlowResult(data);
      await refreshData();
    } catch (e) {
      console.error(e);
      setFlowError(e?.message || 'Network error during micro-segmentation simulation.');
    } finally {
      simulatingRef.current = false;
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

        {telemetryLoading && zones.length === 0 ? (
          <div style={{ textAlign: 'center', padding: '24px', color: 'var(--text-dim)', fontSize: '0.8rem' }}>
            Loading authenticated micro-segmentation zone topology...
          </div>
        ) : endpointErrors?.network_zones && zones.length === 0 ? (
          <div style={{ padding: '14px', borderRadius: '8px', background: 'rgba(245, 158, 11, 0.08)', border: '1px solid rgba(245, 158, 11, 0.3)', color: '#fcd34d', fontSize: '0.78rem' }}>
            {endpointErrors.network_zones}
          </div>
        ) : zones.length === 0 ? (
          <div style={{ textAlign: 'center', padding: '24px', color: 'var(--text-dim)', fontSize: '0.8rem' }}>
            No network zones returned by backend controller.
          </div>
        ) : (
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
        )}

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
                Intercepts all East-West & North-South inter-zone packets • Requires cryptographically signed ZTNA token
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
              {selectableZones.map(z => (
                <option key={z.id} value={z.id}>{z.name}{z.subnet ? ` (${z.subnet})` : ''}</option>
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
              {selectableZones.map(z => (
                <option key={z.id} value={z.id}>{z.name}{z.subnet ? ` (${z.subnet})` : ''}</option>
              ))}
            </select>
          </div>

          <div style={{
            display: 'flex',
            flexDirection: 'column',
            gap: '8px',
            marginBottom: '16px',
            padding: '10px',
            background: 'rgba(0,0,0,0.2)',
            borderRadius: '6px'
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <input
                type="checkbox"
                id="tokenToggle"
                checked={attachToken}
                onChange={e => setAttachToken(e.target.checked)}
              />
              <label htmlFor="tokenToggle" style={{ fontSize: '0.78rem', color: 'var(--text-muted)', cursor: 'pointer' }}>
                Attach Simulated ZTNA Token
              </label>
            </div>
            {attachToken && (
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '8px' }}>
                <label style={{ fontSize: '0.74rem', color: 'var(--text-dim)' }}>Simulated Trust (0–100)</label>
                <input
                  type="number"
                  min={0}
                  max={100}
                  step="1"
                  value={trustScoreInput}
                  onChange={e => setTrustScoreInput(e.target.value)}
                  style={{ width: '80px', padding: '4px 8px', background: '#07090e', border: '1px solid var(--border-subtle)', color: '#fff', borderRadius: '4px', fontSize: '0.78rem' }}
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
            {simulating ? 'Evaluating...' : 'Transmit Inter-Zone Packet'}
          </button>

          {flowError && (
            <div style={{ marginTop: '10px', padding: '8px 10px', borderRadius: '6px', background: 'rgba(244, 63, 94, 0.12)', border: '1px solid rgba(244, 63, 94, 0.35)', color: '#fda4af', fontSize: '0.75rem' }}>
              {flowError}
            </div>
          )}

          {lastFlowResult && !flowError && (
            <div style={{ marginTop: '10px', padding: '9px 10px', borderRadius: '6px', background: 'rgba(6, 182, 212, 0.08)', border: '1px solid rgba(6, 182, 212, 0.3)', fontSize: '0.74rem', lineHeight: 1.4 }}>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '4px' }}>
                <strong style={{ color: '#fff' }}>Backend Gateway Decision:</strong>
                <span className={lastFlowResult.allowed ? 'badge badge-allow' : 'badge badge-deny'} style={{ fontSize: '0.64rem' }}>
                  {lastFlowResult.action || (lastFlowResult.allowed ? 'FORWARDED' : 'BLOCKED')}
                </span>
              </div>
              <div style={{ color: 'var(--text-muted)' }}>{lastFlowResult.reason}</div>
            </div>
          )}
          
          <p style={{ fontSize: '0.72rem', color: 'var(--text-dim)', marginTop: '10px', textAlign: 'center' }}>
            Tests simulated packet routing (POL-SIM-002); caller authorization source zone is verified server-side.
          </p>
        </div>

        <div className="glass-card">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
            <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: '#fff' }}>
              Real-Time Inter-Zone Traffic Flow Inspector
            </h4>
            <span style={{ fontSize: '0.72rem', color: 'var(--text-dim)' }}>
              {trafficFlows.length} Displayed • {networkTopology?.total_flows_inspected ?? trafficFlows.length} Total • {networkTopology?.blocked_lateral_attempts ?? 0} Blocked
            </span>
          </div>

          <div style={{ maxHeight: '360px', overflowY: 'auto' }}>
            <table className="ztna-table">
              <thead>
                <tr>
                  <th>Timestamp</th>
                  <th>Source → Target Zone</th>
                  <th>Target Port</th>
                  <th>Gateway Action</th>
                  <th>Enforcement Rationale</th>
                </tr>
              </thead>
              <tbody>
                {telemetryLoading && trafficFlows.length === 0 ? (
                  <tr>
                    <td colSpan="5" style={{ textAlign: 'center', padding: '30px', color: 'var(--text-dim)' }}>
                      Loading authenticated network flow telemetry...
                    </td>
                  </tr>
                ) : endpointErrors?.network_flows && trafficFlows.length === 0 ? (
                  <tr>
                    <td colSpan="5" style={{ textAlign: 'center', padding: '24px', color: '#fcd34d', fontSize: '0.78rem' }}>
                      {endpointErrors.network_flows}
                    </td>
                  </tr>
                ) : trafficFlows.length === 0 ? (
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
  const { activeSessions, telemetryLoading, endpointErrors, refreshData, authSession, authFetch, updateAuthToken, clearAuthSession } = useZtna();
  const [selectedSession, setSelectedSession] = useState(null);
  const [mfaCode, setMfaCode] = useState('');
  const [mfaSuccessMsg, setMfaSuccessMsg] = useState('');
  const [mfaErrorMsg, setMfaErrorMsg] = useState('');
  const [verifying, setVerifying] = useState(false);

  const currentSelected = selectedSession || activeSessions[0] || null;
  const isOwnSession = Boolean(
    currentSelected &&
    authSession &&
    authSession.token &&
    authSession.sessionId &&
    currentSelected.session_id === authSession.sessionId &&
    (!authSession.username || currentSelected.username === authSession.username)
  );

  const handleVerifyMfa = async () => {
    setMfaSuccessMsg('');
    setMfaErrorMsg('');

    if (!authSession || !authSession.token || !authSession.sessionId || !isOwnSession) {
      setMfaErrorMsg('Step-Up MFA verification is restricted to your own currently authenticated session.');
      return;
    }

    const trimmedCode = (mfaCode || '').trim();
    if (!/^\d{6}$/.test(trimmedCode)) {
      setMfaErrorMsg('Please enter a valid 6-digit TOTP code.');
      return;
    }

    setVerifying(true);
    try {
      const res = await authFetch('/api/auth/mfa/verify', {
        method: 'POST',
        preserveAuthOn401: true,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          username: authSession.username,
          mfa_code: trimmedCode,
          session_id: authSession.sessionId,
        }),
      });
      const data = await res.json().catch(() => ({}));
      if (res.ok && data.access_token) {
        updateAuthToken(data.access_token, data.session_status, data.elevated_trust_score ?? data.trust_score);
        setMfaCode('');
        setMfaSuccessMsg(`Verified! Trust elevated to ${data.elevated_trust_score}`);
        await refreshData();
        setTimeout(() => setMfaSuccessMsg(''), 4000);
      } else {
        const detail = (data && typeof data.detail === 'string' && data.detail) || `MFA verification failed (${res.status})`;
        if (shouldClearSessionOnMfaResponse(res.status, detail)) {
          clearAuthSession(detail);
        }
        setMfaErrorMsg(detail);
      }
    } catch (e) {
      setMfaErrorMsg('Network error during MFA verification.');
    } finally {
      setVerifying(false);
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
                {telemetryLoading && activeSessions.length === 0 ? (
                  <tr>
                    <td colSpan="5" style={{ textAlign: 'center', padding: '30px', color: 'var(--text-dim)' }}>
                      Loading authenticated session telemetry...
                    </td>
                  </tr>
                ) : endpointErrors?.sessions && activeSessions.length === 0 ? (
                  <tr>
                    <td colSpan="5" style={{ textAlign: 'center', padding: '24px', color: '#fcd34d', fontSize: '0.78rem' }}>
                      {endpointErrors.sessions}
                    </td>
                  </tr>
                ) : activeSessions.length === 0 ? (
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
                          <div style={{ fontSize: '0.7rem', color: 'var(--text-dim)' }}>{sess.role} • {sess.status || 'UNKNOWN'}</div>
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
                  <span style={{ color: 'var(--text-muted)' }}>Device Posture Status</span>
                  <span style={{ color: currentSelected.posture_status === 'COMPLIANT' ? '#34d399' : '#fbbf24', fontWeight: 600 }}>
                    {currentSelected.posture_status || 'UNAVAILABLE'}
                  </span>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontSize: '0.8rem', padding: '6px 10px', background: 'rgba(255,255,255,0.02)', borderRadius: '6px' }}>
                  <span style={{ color: 'var(--text-muted)' }}>Session Lifecycle Status</span>
                  <span className="font-mono" style={{ color: currentSelected.status === 'ACTIVE' ? '#34d399' : '#fbbf24', fontWeight: 600 }}>
                    {currentSelected.status || 'UNKNOWN'}
                  </span>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontSize: '0.8rem', padding: '6px 10px', background: 'rgba(255,255,255,0.02)', borderRadius: '6px' }}>
                  <span style={{ color: 'var(--text-muted)' }}>Source Zone &amp; IP</span>
                  <span className="font-mono" style={{ color: 'var(--text-cyan)', fontWeight: 600 }}>
                    {currentSelected.source_zone || 'UNKNOWN'} ({currentSelected.source_ip || 'N/A'})
                  </span>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontSize: '0.8rem', padding: '6px 10px', background: 'rgba(255,255,255,0.02)', borderRadius: '6px' }}>
                  <span style={{ color: 'var(--text-muted)' }}>Last Verified Activity</span>
                  <span className="font-mono" style={{ color: 'var(--text-main)', fontWeight: 600 }}>
                    {currentSelected.last_activity ? new Date(currentSelected.last_activity * 1000).toLocaleTimeString() : 'N/A'}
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
                  Re-elevate trust score for your own active session.
                </div>

                {isOwnSession ? (
                  <div style={{ display: 'flex', gap: '8px' }}>
                    <input
                      type="text"
                      inputMode="numeric"
                      maxLength={6}
                      placeholder="Enter 6-digit TOTP code"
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
                    <button className="btn-primary" onClick={handleVerifyMfa} disabled={verifying}>
                      {verifying ? 'Verifying...' : 'Verify MFA'}
                    </button>
                  </div>
                ) : (
                  <div style={{
                    fontSize: '0.75rem',
                    color: '#94a3b8',
                    padding: '8px 10px',
                    background: 'rgba(15, 23, 42, 0.7)',
                    border: '1px solid rgba(148, 163, 184, 0.25)',
                    borderRadius: '6px'
                  }}>
                    Read-only monitoring view: MFA verification can only be completed by the owner of this session.
                  </div>
                )}

                {mfaErrorMsg && (
                  <div style={{ fontSize: '0.75rem', color: '#f87171', marginTop: '8px', fontWeight: 600 }}>
                    {mfaErrorMsg}
                  </div>
                )}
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

      {lastScenarioResult && (() => {
        const isError = lastScenarioResult.status === 'error';
        return (
        <div className="glass-card" style={{
          background: 'rgba(9, 13, 22, 0.95)',
          border: isError ? '1px solid rgba(244, 63, 94, 0.45)' : '1px solid var(--border-active)',
          padding: '20px'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px' }}>
            <span style={{ fontSize: '0.82rem', fontWeight: 700, color: isError ? '#fda4af' : 'var(--text-cyan)', display: 'flex', alignItems: 'center', gap: '6px' }}>
              <TerminalIcon size={16} /> {isError ? 'Simulation Execution Rejected' : 'Live Simulation Execution Output'}
            </span>
            <span className={isError ? 'badge badge-deny' : 'badge badge-compliant'}>
              {isError ? (lastScenarioResult.simulator_disabled ? 'Simulator Disabled (403)' : `Denied (${lastScenarioResult.status_code || 'Error'})`) : 'Telemetry Dispatched'}
            </span>
          </div>

          <pre className="font-mono" style={{
            fontSize: '0.78rem',
            color: isError ? '#fda4af' : '#34d399',
            background: 'rgba(0,0,0,0.4)',
            padding: '14px',
            borderRadius: '8px',
            overflowX: 'auto'
          }}>
            {JSON.stringify(lastScenarioResult, null, 2)}
          </pre>
        </div>
        );
      })()}
    </div>
  );
}

// Tab 5: Policy Rules Editor
function PolicyRulesEditor() {
  const { policies, telemetryLoading, endpointErrors, refreshData, authFetch } = useZtna();
  const createDefaultPolicy = () => ({
    id: `POL-${Math.floor(Math.random() * 900 + 100)}`,
    resource: '/api/protected/research/vault',
    zone: 'ADMIN_CORE',
    effect: 'ALLOW',
    allowed_actions: ['GET'],
    min_trust: 85,
    required_roles: ['ADMIN'],
    require_mfa: true,
    require_compliant_device: true,
    sensitivity: 'CONFIDENTIAL',
    description: 'R&D Intellectual Property Vault'
  });

  const [modalMode, setModalMode] = useState(null); // null | 'create' | 'edit'
  const [policyForm, setPolicyForm] = useState(createDefaultPolicy);
  const [policyError, setPolicyError] = useState('');
  const [policyActionError, setPolicyActionError] = useState('');
  const [policyActionSuccess, setPolicyActionSuccess] = useState('');
  const [submittingPolicy, setSubmittingPolicy] = useState(false);
  const [deletingPolicyId, setDeletingPolicyId] = useState(null);
  const submittingPolicyRef = useRef(false);
  const deletingPolicyRef = useRef(false);

  const openCreateModal = () => {
    setPolicyError('');
    setPolicyActionError('');
    setPolicyForm(createDefaultPolicy());
    setModalMode('create');
  };

  const openEditModal = (policy) => {
    if (!policy || policy.protected) return;
    setPolicyError('');
    setPolicyActionError('');
    setPolicyForm({
      id: policy.id || '',
      resource: policy.resource || '',
      zone: policy.zone || 'ADMIN_CORE',
      effect: policy.effect || 'ALLOW',
      allowed_actions: Array.isArray(policy.allowed_actions) && policy.allowed_actions.length > 0 ? [...policy.allowed_actions] : ['GET'],
      min_trust: typeof policy.min_trust === 'number' ? policy.min_trust : 85,
      required_roles: Array.isArray(policy.required_roles) && policy.required_roles.length > 0 ? [...policy.required_roles] : ['ADMIN'],
      require_mfa: Boolean(policy.require_mfa),
      require_compliant_device: Boolean(policy.require_compliant_device),
      sensitivity: policy.sensitivity || 'CONFIDENTIAL',
      description: policy.description || '',
    });
    setModalMode('edit');
  };

  const toggleFormArrayItem = (field, item) => {
    setPolicyForm(prev => {
      const current = Array.isArray(prev[field]) ? prev[field] : [];
      const exists = current.includes(item);
      const next = exists ? current.filter(v => v !== item) : [...current, item];
      return { ...prev, [field]: next };
    });
  };

  const handleSubmitPolicy = async (e) => {
    e.preventDefault();
    if (submittingPolicyRef.current) return;
    setPolicyError('');
    setPolicyActionSuccess('');

    const validation = validatePolicyPayload(policyForm);
    if (!validation.ok) {
      setPolicyError(validation.error);
      return;
    }

    const isEdit = modalMode === 'edit';
    const url = isEdit ? `/api/policies/${encodeURIComponent(validation.payload.id)}` : '/api/policies';
    const method = isEdit ? 'PUT' : 'POST';

    submittingPolicyRef.current = true;
    setSubmittingPolicy(true);
    try {
      const res = await authFetch(url, {
        method,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(validation.payload)
      });
      if (res.status === 401) {
        return;
      }
      const data = await res.json().catch(() => null);
      if (res.ok) {
        setModalMode(null);
        setPolicyActionError('');
        setPolicyActionSuccess(
          (data && typeof data.message === 'string' && data.message) ||
          `Policy ${validation.payload.id} ${isEdit ? 'updated' : 'created'} successfully.`
        );
        await refreshData();
      } else {
        setPolicyError(
          formatApiErrorDetail(data, `Policy ${isEdit ? 'update' : 'creation'} rejected (${res.status})`)
        );
      }
    } catch (err) {
      console.error(err);
      setPolicyError(err?.message || `Network error while ${isEdit ? 'updating' : 'creating'} Zero Trust policy.`);
    } finally {
      submittingPolicyRef.current = false;
      setSubmittingPolicy(false);
    }
  };

  const handleDeletePolicy = async (policy) => {
    if (!policy || policy.protected || deletingPolicyRef.current) return;
    setPolicyActionError('');
    setPolicyActionSuccess('');
    deletingPolicyRef.current = true;
    setDeletingPolicyId(policy.id);
    try {
      const res = await authFetch(`/api/policies/${encodeURIComponent(policy.id)}`, { method: 'DELETE' });
      if (res.status === 401) {
        return;
      }
      const data = await res.json().catch(() => null);
      if (res.ok) {
        setPolicyActionSuccess((data && typeof data.message === 'string' && data.message) || `Policy ${policy.id} deleted.`);
        await refreshData();
      } else {
        setPolicyActionError(formatApiErrorDetail(data, `Policy deletion rejected (${res.status})`));
      }
    } catch (err) {
      console.error(err);
      setPolicyActionError(err?.message || `Network error while deleting policy ${policy.id}.`);
    } finally {
      deletingPolicyRef.current = false;
      setDeletingPolicyId(null);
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
          Mandatory system policies are immutable/locked against deletion or weakening; custom policies require ADMIN trust ≥ 90 (POL-ADM-001 / POL-ADM-002).
        </p>
      </div>

      <div className="glass-card">
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px' }}>
          <div>
            <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: '#fff' }}>Active Zero-Trust Security Policies</h4>
            <span style={{ fontSize: '0.72rem', color: 'var(--text-dim)' }}>Default-Deny Model Active</span>
          </div>

          <button className="btn-primary" onClick={openCreateModal}>
            <Plus size={14} />
            <span>Create Zero-Trust Policy</span>
          </button>
        </div>

        {(policyActionError || endpointErrors?.policies) && (
          <div style={{ marginBottom: '12px', padding: '10px 12px', borderRadius: '6px', background: 'rgba(244, 63, 94, 0.1)', border: '1px solid rgba(244, 63, 94, 0.35)', color: '#fda4af', fontSize: '0.78rem' }}>
            {policyActionError || endpointErrors.policies}
          </div>
        )}
        {policyActionSuccess && (
          <div style={{ marginBottom: '12px', padding: '10px 12px', borderRadius: '6px', background: 'rgba(16, 185, 129, 0.1)', border: '1px solid rgba(16, 185, 129, 0.35)', color: '#6ee7b7', fontSize: '0.78rem' }}>
            {policyActionSuccess}
          </div>
        )}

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
                <th>Posture &amp; MFA</th>
                <th>Governance</th>
              </tr>
            </thead>
            <tbody>
              {telemetryLoading && policies.length === 0 ? (
                <tr>
                  <td colSpan="8" style={{ textAlign: 'center', padding: '30px', color: 'var(--text-dim)' }}>
                    Loading authenticated ABAC policies...
                  </td>
                </tr>
              ) : policies.length === 0 ? (
                <tr>
                  <td colSpan="8" style={{ textAlign: 'center', padding: '30px', color: 'var(--text-dim)' }}>
                    No policies available
                  </td>
                </tr>
              ) : (
                policies.map(p => (
                <tr key={p.id}>
                  <td className="font-mono" style={{ fontWeight: 700, color: '#38bdf8' }}>
                    {p.id}
                    {p.effect === 'DENY' && (
                      <span className="badge badge-deny" style={{ marginLeft: '6px', fontSize: '0.6rem', padding: '1px 5px' }}>DENY</span>
                    )}
                  </td>
                  <td className="font-mono" style={{ fontSize: '0.78rem', color: '#fff' }}>
                    <div>{p.resource}</div>
                    {Array.isArray(p.allowed_actions) && (
                      <div style={{ fontSize: '0.66rem', color: 'var(--text-dim)' }}>{p.allowed_actions.join(', ')}</div>
                    )}
                  </td>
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
                      {(p.required_roles || []).map(r => (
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
                  <td>
                    {p.protected ? (
                      <span className="badge badge-stepup" style={{ fontSize: '0.64rem', display: 'inline-flex', alignItems: 'center', gap: '4px' }} title="Mandatory protected system policy cannot be deleted or weakened">
                        <Lock size={10} /> Mandatory (Locked)
                      </span>
                    ) : (
                      <div style={{ display: 'flex', gap: '6px' }}>
                        <button
                          type="button"
                          className="btn-secondary"
                          onClick={() => openEditModal(p)}
                          disabled={deletingPolicyId === p.id}
                          style={{ padding: '4px 8px', fontSize: '0.7rem' }}
                        >
                          Edit
                        </button>
                        <button
                          type="button"
                          className="btn-secondary"
                          onClick={() => handleDeletePolicy(p)}
                          disabled={deletingPolicyId !== null}
                          style={{ padding: '4px 8px', fontSize: '0.7rem', borderColor: 'rgba(244, 63, 94, 0.35)', color: '#fda4af' }}
                        >
                          {deletingPolicyId === p.id ? 'Deleting...' : 'Delete'}
                        </button>
                      </div>
                    )}
                  </td>
                </tr>
              ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {modalMode && (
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
          <div className="glass-card" style={{ width: '540px', maxWidth: '94vw', maxHeight: '90vh', overflowY: 'auto', background: '#0f141f', border: '1px solid var(--border-active)' }}>
            <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#fff', marginBottom: '14px' }}>
              {modalMode === 'edit' ? `Edit Custom Policy (${policyForm.id})` : 'Add Zero Trust ABAC Policy'}
            </h3>
            <form onSubmit={handleSubmitPolicy} style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px' }}>
                <div>
                  <label style={{ fontSize: '0.75rem', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Policy ID (POL-...)</label>
                  <input
                    type="text"
                    value={policyForm.id}
                    disabled={modalMode === 'edit'}
                    onChange={e => setPolicyForm({ ...policyForm, id: e.target.value })}
                    style={{ width: '100%', padding: '8px', background: modalMode === 'edit' ? '#111827' : '#07090e', border: '1px solid var(--border-subtle)', color: '#fff', borderRadius: '6px' }}
                    required
                  />
                </div>
                <div>
                  <label style={{ fontSize: '0.75rem', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Effect</label>
                  <select
                    value={policyForm.effect}
                    onChange={e => setPolicyForm({ ...policyForm, effect: e.target.value })}
                    style={{ width: '100%', padding: '8px', background: '#07090e', border: '1px solid var(--border-subtle)', color: '#fff', borderRadius: '6px' }}
                  >
                    <option value="ALLOW">ALLOW</option>
                    <option value="DENY">DENY</option>
                  </select>
                </div>
              </div>

              <div>
                <label style={{ fontSize: '0.75rem', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Resource URI (/api/...)</label>
                <input 
                  type="text" 
                  value={policyForm.resource}
                  onChange={e => setPolicyForm({ ...policyForm, resource: e.target.value })}
                  style={{ width: '100%', padding: '8px', background: '#07090e', border: '1px solid var(--border-subtle)', color: '#fff', borderRadius: '6px' }}
                  required
                />
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '10px' }}>
                <div>
                  <label style={{ fontSize: '0.75rem', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Zone</label>
                  <select 
                    value={policyForm.zone}
                    onChange={e => setPolicyForm({ ...policyForm, zone: e.target.value })}
                    style={{ width: '100%', padding: '8px', background: '#07090e', border: '1px solid var(--border-subtle)', color: '#fff', borderRadius: '6px' }}
                  >
                    {SUPPORTED_NETWORK_ZONES.map(z => (
                      <option key={z} value={z}>{z}</option>
                    ))}
                  </select>
                </div>

                <div>
                  <label style={{ fontSize: '0.75rem', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Sensitivity</label>
                  <select
                    value={policyForm.sensitivity}
                    onChange={e => setPolicyForm({ ...policyForm, sensitivity: e.target.value })}
                    style={{ width: '100%', padding: '8px', background: '#07090e', border: '1px solid var(--border-subtle)', color: '#fff', borderRadius: '6px' }}
                  >
                    {SUPPORTED_POLICY_SENSITIVITIES.map(s => (
                      <option key={s} value={s}>{s}</option>
                    ))}
                  </select>
                </div>

                <div>
                  <label style={{ fontSize: '0.75rem', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Min Trust (0–100)</label>
                  <input 
                    type="number" 
                    min={0}
                    max={100}
                    value={policyForm.min_trust}
                    onChange={e => setPolicyForm({ ...policyForm, min_trust: e.target.value === '' ? '' : Number(e.target.value) })}
                    style={{ width: '100%', padding: '8px', background: '#07090e', border: '1px solid var(--border-subtle)', color: '#fff', borderRadius: '6px' }}
                    required
                  />
                </div>
              </div>

              <div>
                <label style={{ fontSize: '0.75rem', color: 'var(--text-dim)', display: 'block', marginBottom: '6px' }}>Allowed HTTP Actions</label>
                <div style={{ display: 'flex', gap: '12px', flexWrap: 'wrap' }}>
                  {SUPPORTED_POLICY_ACTIONS.map(act => (
                    <label key={act} style={{ display: 'flex', alignItems: 'center', gap: '5px', fontSize: '0.76rem', color: 'var(--text-muted)' }}>
                      <input
                        type="checkbox"
                        checked={(policyForm.allowed_actions || []).includes(act)}
                        onChange={() => toggleFormArrayItem('allowed_actions', act)}
                      />
                      {act}
                    </label>
                  ))}
                </div>
              </div>

              <div>
                <label style={{ fontSize: '0.75rem', color: 'var(--text-dim)', display: 'block', marginBottom: '6px' }}>Required Roles</label>
                <div style={{ display: 'flex', gap: '12px', flexWrap: 'wrap' }}>
                  {SUPPORTED_POLICY_ROLES.map(role => (
                    <label key={role} style={{ display: 'flex', alignItems: 'center', gap: '5px', fontSize: '0.76rem', color: 'var(--text-muted)' }}>
                      <input
                        type="checkbox"
                        checked={(policyForm.required_roles || []).includes(role)}
                        onChange={() => toggleFormArrayItem('required_roles', role)}
                      />
                      {role}
                    </label>
                  ))}
                </div>
              </div>

              <div>
                <label style={{ fontSize: '0.75rem', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Description</label>
                <input
                  type="text"
                  value={policyForm.description}
                  onChange={e => setPolicyForm({ ...policyForm, description: e.target.value })}
                  style={{ width: '100%', padding: '8px', background: '#07090e', border: '1px solid var(--border-subtle)', color: '#fff', borderRadius: '6px' }}
                />
              </div>

              <div style={{ display: 'flex', gap: '16px', margin: '4px 0' }}>
                <label style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                  <input 
                    type="checkbox" 
                    checked={policyForm.require_compliant_device}
                    onChange={e => setPolicyForm({ ...policyForm, require_compliant_device: e.target.checked })}
                  />
                  Require Compliant Device
                </label>
                <label style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                  <input 
                    type="checkbox" 
                    checked={policyForm.require_mfa}
                    onChange={e => setPolicyForm({ ...policyForm, require_mfa: e.target.checked })}
                  />
                  Require Step-Up MFA
                </label>
              </div>

              {policyError && (
                <div style={{ padding: '8px 10px', borderRadius: '6px', background: 'rgba(244, 63, 94, 0.12)', border: '1px solid rgba(244, 63, 94, 0.35)', color: '#fda4af', fontSize: '0.76rem' }}>
                  {policyError}
                </div>
              )}

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px', marginTop: '10px' }}>
                <button type="button" className="btn-secondary" onClick={() => setModalMode(null)} disabled={submittingPolicy}>
                  Cancel
                </button>
                <button type="submit" className="btn-primary" disabled={submittingPolicy}>
                  {submittingPolicy ? 'Submitting...' : modalMode === 'edit' ? 'Save Policy Changes' : 'Deploy Policy'}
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
  const { authFetch } = useZtna();
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);
  const [reportError, setReportError] = useState('');
  const [downloadingCsv, setDownloadingCsv] = useState(false);
  const [csvNotice, setCsvNotice] = useState({ status: 'idle', message: '' });
  const mountedRef = useRef(true);
  const downloadingCsvRef = useRef(false);

  const loadReport = async () => {
    setLoading(true);
    try {
      const res = await authFetch('/api/reports/nist');
      if (!mountedRef.current || res.status === 401) {
        return;
      }
      const data = await res.json().catch(() => null);
      if (!mountedRef.current) return;
      if (!res.ok) {
        setReport(null);
        setReportError(formatApiErrorDetail(data, `Compliance report access denied (${res.status})`));
        return;
      }
      if (!validateNistReportPayload(data)) {
        setReport(null);
        setReportError('Received malformed NIST compliance report payload from backend.');
        return;
      }
      setReport(data);
      setReportError('');
    } catch (err) {
      console.error(err);
      if (mountedRef.current) {
        setReport(null);
        setReportError(err?.message || 'Failed to fetch NIST compliance report.');
      }
    } finally {
      if (mountedRef.current) setLoading(false);
    }
  };

  useEffect(() => {
    mountedRef.current = true;
    loadReport();
    return () => {
      mountedRef.current = false;
    };
  }, []);

  const handleDownloadCsv = async () => {
    if (downloadingCsvRef.current) return;
    downloadingCsvRef.current = true;
    setDownloadingCsv(true);
    setCsvNotice({ status: 'loading', message: 'Preparing authenticated CSV export...' });
    let objectUrl = null;
    try {
      const res = await authFetch('/api/reports/logs/csv');
      if (res.status === 401) {
        return;
      }
      if (!res.ok) {
        const errData = await res.json().catch(() => null);
        setCsvNotice({
          status: 'error',
          message: formatApiErrorDetail(errData, `CSV export denied (${res.status})`),
        });
        return;
      }
      const contentType = res.headers.get('Content-Type') || '';
      if (!isSafeCsvContentType(contentType)) {
        setCsvNotice({
          status: 'error',
          message: `Unexpected content type '${contentType}' returned instead of CSV.`,
        });
        return;
      }
      const rawBlob = await res.blob();
      if (!rawBlob || rawBlob.size === 0) {
        setCsvNotice({ status: 'error', message: 'Backend returned an empty CSV export.' });
        return;
      }
      const csvBlob = new Blob([rawBlob], { type: 'text/csv;charset=utf-8' });
      const filename = extractCsvFilenameFromHeaders(res.headers, 'ztna_audit_logs.csv');
      objectUrl = window.URL.createObjectURL(csvBlob);
      const a = document.createElement('a');
      a.href = objectUrl;
      a.download = filename;
      a.rel = 'noopener';
      document.body.appendChild(a);
      a.click();
      a.remove();
      if (mountedRef.current) {
        setCsvNotice({ status: 'success', message: `Downloaded ${filename}` });
      }
    } catch (err) {
      console.error(err);
      if (mountedRef.current) {
        setCsvNotice({ status: 'error', message: err?.message || 'Failed to download authenticated CSV audit logs.' });
      }
    } finally {
      if (objectUrl) {
        window.URL.revokeObjectURL(objectUrl);
      }
      downloadingCsvRef.current = false;
      if (mountedRef.current) {
        setDownloadingCsv(false);
      }
    }
  };

  const handlePrint = () => {
    window.print();
  };

  if (loading && !report) {
    return <div style={{ padding: '40px', textAlign: 'center', color: 'var(--text-muted)' }}>Generating Security Audit Report...</div>;
  }

  const tenetsList = Array.isArray(report?.nist_tenets) ? report.nist_tenets : [];
  const evalLatency = report?.telemetry_summary?.avg_policy_evaluation_latency_ms;

  return (
    <div style={{ padding: '24px 28px' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '22px' }}>
        <div>
          <h3 style={{ fontSize: '1.15rem', fontWeight: 700, color: '#fff' }}>
            NIST SP 800-207 Zero Trust Security &amp; Performance Audit
          </h3>
          {report ? (
            <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
              Report ID: <span className="font-mono" style={{ color: 'var(--text-cyan)' }}>{report.report_id}</span> • Generated: {report.generated_at}
            </p>
          ) : (
            <p style={{ fontSize: '0.8rem', color: 'var(--text-dim)' }}>
              Authenticated report unavailable (requires POL-REP-001, trust ≥ 85).
            </p>
          )}
        </div>

        <div style={{ display: 'flex', gap: '10px' }}>
          <button className="btn-secondary" onClick={loadReport} disabled={loading}>
            <RefreshCw size={14} />
            <span>{loading ? 'Refreshing...' : 'Refresh Report'}</span>
          </button>
          <button className="btn-secondary" onClick={handleDownloadCsv} disabled={downloadingCsv}>
            <Download size={14} />
            <span>{downloadingCsv ? 'Exporting CSV...' : 'Export CSV Logs'}</span>
          </button>
          <button className="btn-primary" onClick={handlePrint} disabled={!report}>
            <Printer size={14} />
            <span>Print Compliance Report</span>
          </button>
        </div>
      </div>

      {reportError && (
        <div className="glass-card" style={{ marginBottom: '18px', borderColor: 'rgba(244, 63, 94, 0.45)', background: 'rgba(244, 63, 94, 0.08)', color: '#fda4af', fontSize: '0.82rem' }}>
          {reportError}
        </div>
      )}

      {csvNotice.status !== 'idle' && (
        <div
          className="glass-card"
          style={{
            marginBottom: '18px',
            borderColor: csvNotice.status === 'success'
              ? 'rgba(16, 185, 129, 0.4)'
              : csvNotice.status === 'error'
              ? 'rgba(244, 63, 94, 0.45)'
              : 'rgba(56, 189, 248, 0.35)',
            background: csvNotice.status === 'success'
              ? 'rgba(16, 185, 129, 0.08)'
              : csvNotice.status === 'error'
              ? 'rgba(244, 63, 94, 0.08)'
              : 'rgba(56, 189, 248, 0.08)',
            color: csvNotice.status === 'success'
              ? '#6ee7b7'
              : csvNotice.status === 'error'
              ? '#fda4af'
              : '#7dd3fc',
            fontSize: '0.82rem'
          }}
        >
          {csvNotice.message}
        </div>
      )}

      {!report ? (
        <div className="glass-card" style={{ textAlign: 'center', padding: '40px', color: 'var(--text-dim)', fontSize: '0.84rem' }}>
          {reportError
            ? 'NIST SP 800-207 compliance scorecard cannot be displayed until backend authorization succeeds.'
            : 'No NIST SP 800-207 report data returned.'}
        </div>
      ) : (
      <>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '18px', marginBottom: '24px' }}>
        <div className="glass-card" style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div style={{ width: '48px', height: '48px', borderRadius: '12px', background: 'rgba(16, 185, 129, 0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#10b981' }}>
            <Award size={26} />
          </div>
          <div>
            <div className="kpi-label">NIST SP 800-207 Score</div>
            <div className="kpi-value" style={{ color: '#34d399' }}>{report.overall_compliance_percentage}%</div>
            <div className="kpi-subtext" style={{ color: 'var(--text-emerald)' }}>{report.overall_rating || 'Backend Verified'}</div>
          </div>
        </div>

        <div className="glass-card" style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div style={{ width: '48px', height: '48px', borderRadius: '12px', background: 'rgba(6, 182, 212, 0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#06b6d4' }}>
            <Zap size={26} />
          </div>
          <div>
            <div className="kpi-label">PDP Evaluation Latency</div>
            <div className="kpi-value" style={{ color: '#38bdf8' }}>
              {typeof evalLatency === 'number' ? `${evalLatency} ms` : 'N/A'}
            </div>
            <div className="kpi-subtext">
              {report.telemetry_summary?.total_requests_evaluated ?? 0} evaluated requests
            </div>
          </div>
        </div>

        <div className="glass-card" style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div style={{ width: '48px', height: '48px', borderRadius: '12px', background: 'rgba(139, 92, 246, 0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#8b5cf6' }}>
            <ShieldCheck size={26} />
          </div>
          <div>
            <div className="kpi-label">Enforced Perimeters</div>
            <div className="kpi-value" style={{ color: '#fff' }}>{tenetsList.length} Tenets</div>
            <div className="kpi-subtext">{report.framework || 'NIST SP 800-207'}</div>
          </div>
        </div>
      </div>

      <div className="glass-card">
        <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: '#fff', marginBottom: '14px' }}>
          NIST Special Publication 800-207 Tenet Implementation Scorecard
        </h4>

        {tenetsList.length === 0 ? (
          <div style={{ textAlign: 'center', padding: '24px', color: 'var(--text-dim)', fontSize: '0.8rem' }}>
            No NIST tenets returned by backend report generator.
          </div>
        ) : (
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
              {tenetsList.map(t => (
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
        )}
      </div>
      </>
      )}
    </div>
  );
}

// ==========================================
// 4. Demo Banking Application (Client Side)
// ==========================================
function DemoBankApp({ onSwitchView }) {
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
            <p style={{ fontSize: '0.75rem', color: '#94a3b8', marginTop: '10px' }}>* Transfers require ZTNA Trust Score &gt;= 88.</p>
          </div>
        </div>
        
        {/* Read-Only Zero Trust Enforcement Notice (Simulator Controls Restricted to SOC Admin) */}
        <div style={{ width: '350px', background: '#1e293b', borderLeft: '1px solid #334155', padding: '25px', color: '#fff', display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <h3 style={{ fontSize: '1.1rem', margin: 0, display: 'flex', alignItems: 'center', gap: '8px', color: '#38bdf8' }}>
            <ShieldCheck size={18} /> Zero Trust Session Guard
          </h3>
          <p style={{ fontSize: '0.82rem', color: '#cbd5e1', lineHeight: '1.5', margin: 0 }}>
            Continuous posture, network-zone, and trust enforcement is active on this Client Portal session.
          </p>
          <div style={{ padding: '12px', background: 'rgba(15, 23, 42, 0.75)', border: '1px solid #334155', borderRadius: '8px', fontSize: '0.78rem', color: '#94a3b8', lineHeight: '1.5' }}>
            Attack scenario simulations require an authenticated <strong style={{ color: '#fff' }}>SOC Admin</strong> session with MFA verified (<span style={{ fontFamily: 'monospace', color: '#38bdf8' }}>POL-SIM-001</span>) and cannot be triggered from Finance client sessions.
          </div>
          <button
            onClick={onSwitchView}
            style={{ padding: '10px 14px', background: '#06b6d4', border: 'none', color: '#fff', borderRadius: '6px', cursor: 'pointer', fontWeight: 600 }}
          >
            Open SOC Admin Portal
          </button>
        </div>
      </div>
    </div>
  );
}

// ==========================================
// 5. SOC Admin Authentication Gate & App Shell
// ==========================================
function SocAdminAuthGate({ onBackLanding, onOpenBank }) {
  const { authSession, validatingAuth, authError, loginAdmin, verifyAdminMfa, logoutAdmin } = useZtna();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [mfaCode, setMfaCode] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [formError, setFormError] = useState('');

  const isStepUpPending = Boolean(
    !validatingAuth &&
    authSession &&
    authSession.token &&
    authSession.role === 'ADMIN' &&
    authSession.sessionStatus === 'STEP_UP_REQUIRED'
  );

  const handleLoginSubmit = async (e) => {
    e.preventDefault();
    setFormError('');
    setSubmitting(true);
    try {
      const result = await loginAdmin({ username, password });
      if (!result.ok) {
        setFormError(result.error || 'Authentication failed.');
      } else {
        setPassword('');
      }
    } finally {
      setSubmitting(false);
    }
  };

  const handleMfaSubmit = async (e) => {
    e.preventDefault();
    setFormError('');
    setSubmitting(true);
    try {
      const result = await verifyAdminMfa(mfaCode);
      if (!result.ok) {
        setFormError(result.error || 'MFA verification failed.');
      } else {
        setMfaCode('');
      }
    } finally {
      setSubmitting(false);
    }
  };

  const handleCancelStepUp = async () => {
    setFormError('');
    setMfaCode('');
    await logoutAdmin();
  };

  if (validatingAuth) {
    return (
      <div style={{ display: 'flex', flexDirection: 'column', height: '100vh', width: '100vw', alignItems: 'center', justifyContent: 'center', background: '#050810', gap: '14px' }}>
        <ShieldCheck size={42} color="#06b6d4" />
        <h2 style={{ color: '#fff', fontSize: '1.15rem', margin: 0 }}>Validating Zero Trust SOC Session...</h2>
        <p style={{ color: 'var(--text-muted)', fontSize: '0.84rem', margin: 0 }}>Verifying active token, role clearance, and device binding.</p>
      </div>
    );
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100vh', width: '100vw', alignItems: 'center', justifyContent: 'center', background: '#050810', padding: '24px' }}>
      <div className="glass-card" style={{ width: '430px', maxWidth: '100%', padding: '32px', background: '#0f172a', border: '1px solid #334155' }}>
        <div style={{ textAlign: 'center', marginBottom: '24px' }}>
          <ShieldCheck size={44} color="#06b6d4" style={{ marginBottom: '12px' }} />
          <h2 style={{ color: '#fff', fontSize: '1.35rem', margin: '0 0 6px 0' }}>
            {isStepUpPending ? 'SOC Admin Step-Up MFA' : 'SOC Admin Authentication'}
          </h2>
          <p style={{ color: '#94a3b8', fontSize: '0.82rem', margin: 0, lineHeight: 1.45 }}>
            {isStepUpPending
              ? 'Zero Trust requires verified TOTP MFA before unlocking telemetry streams, SIEM logs, or policy controls.'
              : 'Sign in with an authorized ADMIN identity. Telemetry polling and WebSockets stay locked until MFA is verified.'}
          </p>
        </div>

        {(formError || authError) && (
          <div style={{
            background: 'rgba(239, 68, 68, 0.12)',
            border: '1px solid rgba(239, 68, 68, 0.4)',
            color: '#fca5a5',
            padding: '10px 12px',
            borderRadius: '8px',
            fontSize: '0.8rem',
            marginBottom: '16px',
            lineHeight: 1.4
          }}>
            {formError || authError}
          </div>
        )}

        {isStepUpPending ? (
          <form onSubmit={handleMfaSubmit}>
            <div style={{
              background: 'rgba(2, 132, 199, 0.1)',
              border: '1px solid rgba(56, 189, 248, 0.25)',
              borderRadius: '8px',
              padding: '12px',
              marginBottom: '18px',
              fontSize: '0.78rem',
              color: '#cbd5e1',
              lineHeight: 1.5
            }}>
              <div><strong style={{ color: '#fff' }}>Operator:</strong> <span className="font-mono">{authSession.username}</span> ({authSession.role})</div>
              <div><strong style={{ color: '#fff' }}>Device ID:</strong> <span className="font-mono">{authSession.deviceId || 'N/A'}</span></div>
              <div><strong style={{ color: '#fff' }}>Session Status:</strong> <span className="font-mono" style={{ color: '#fbbf24' }}>{authSession.sessionStatus}</span></div>
            </div>

            <div style={{ marginBottom: '18px' }}>
              <label style={{ display: 'block', color: 'var(--text-dim)', fontSize: '0.8rem', marginBottom: '6px' }}>
                6-Digit TOTP Code
              </label>
              <input
                type="text"
                inputMode="numeric"
                maxLength={6}
                placeholder="Enter 6-digit authenticator code"
                value={mfaCode}
                onChange={e => setMfaCode(e.target.value)}
                style={{ width: '100%', padding: '12px', background: '#070b12', border: '1px solid var(--border-subtle)', borderRadius: '8px', color: '#fff', fontFamily: 'monospace', letterSpacing: '0.2em', textAlign: 'center', fontSize: '1.05rem' }}
                autoFocus
                required
              />
            </div>

            <button
              type="submit"
              disabled={submitting}
              style={{ width: '100%', padding: '12px', background: '#06b6d4', color: '#fff', border: 'none', borderRadius: '8px', fontWeight: 700, cursor: submitting ? 'not-allowed' : 'pointer', fontSize: '0.95rem', marginBottom: '10px' }}
            >
              {submitting ? 'Verifying TOTP...' : 'Verify MFA & Unlock SOC'}
            </button>

            <button
              type="button"
              onClick={handleCancelStepUp}
              disabled={submitting}
              style={{ width: '100%', padding: '10px', background: 'transparent', color: '#94a3b8', border: '1px solid #334155', borderRadius: '8px', cursor: 'pointer', fontSize: '0.84rem' }}
            >
              Cancel & Sign Out
            </button>
          </form>
        ) : (
          <form onSubmit={handleLoginSubmit}>
            <div style={{ marginBottom: '14px' }}>
              <label style={{ display: 'block', color: 'var(--text-dim)', fontSize: '0.8rem', marginBottom: '6px' }}>
                Admin Username
              </label>
              <input
                type="text"
                value={username}
                onChange={e => setUsername(e.target.value)}
                placeholder="e.g. alice_admin"
                style={{ width: '100%', padding: '12px', background: '#070b12', border: '1px solid var(--border-subtle)', borderRadius: '8px', color: '#fff' }}
                autoFocus
                required
              />
            </div>

            <div style={{ marginBottom: '20px' }}>
              <label style={{ display: 'block', color: 'var(--text-dim)', fontSize: '0.8rem', marginBottom: '6px' }}>
                Password
              </label>
              <input
                type="password"
                value={password}
                onChange={e => setPassword(e.target.value)}
                placeholder="Enter password"
                style={{ width: '100%', padding: '12px', background: '#070b12', border: '1px solid var(--border-subtle)', borderRadius: '8px', color: '#fff' }}
                required
              />
            </div>

            <button
              type="submit"
              disabled={submitting}
              style={{ width: '100%', padding: '12px', background: '#06b6d4', color: '#fff', border: 'none', borderRadius: '8px', fontWeight: 700, cursor: submitting ? 'not-allowed' : 'pointer', fontSize: '0.95rem' }}
            >
              {submitting ? 'Authenticating...' : 'Authenticate to SOC'}
            </button>
          </form>
        )}

        <div style={{ marginTop: '20px', paddingTop: '14px', borderTop: '1px solid #1e293b', display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: '0.78rem' }}>
          <button onClick={onBackLanding} style={{ background: 'transparent', border: 'none', color: '#94a3b8', cursor: 'pointer', padding: 0 }}>
            &larr; Mode Selector
          </button>
          <button onClick={onOpenBank} style={{ background: 'transparent', border: 'none', color: '#38bdf8', cursor: 'pointer', padding: 0 }}>
            Open Client Bank Portal &rarr;
          </button>
        </div>
      </div>
    </div>
  );
}

function SocDashboardPortal({ activeTab, setActiveTab, onSwitchView, onBackLanding }) {
  const { isSocAuthenticated, endpointErrors } = useZtna();

  if (!isSocAuthenticated) {
    return <SocAdminAuthGate onBackLanding={onBackLanding} onOpenBank={onSwitchView} />;
  }

  const activeEndpointErrors = Object.entries(endpointErrors || {});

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

  return (
    <div className="app-container">
      <Sidebar activeTab={activeTab} setActiveTab={setActiveTab} />
      <main className="main-content">
        <Topbar activeTab={activeTab} onSwitchView={onSwitchView} />
        {activeEndpointErrors.length > 0 && (
          <div style={{
            margin: '16px 28px 0 28px',
            padding: '10px 14px',
            borderRadius: '8px',
            background: 'rgba(245, 158, 11, 0.1)',
            border: '1px solid rgba(245, 158, 11, 0.35)',
            color: '#fcd34d',
            fontSize: '0.78rem',
            lineHeight: 1.45
          }}>
            <strong>Zero Trust Authorization Notice (403):</strong>{' '}
            {activeEndpointErrors.map(([k, msg]) => `[${k}] ${msg}`).join(' | ')}
          </div>
        )}
        {renderTabContent()}
      </main>
    </div>
  );
}

function App() {
  const [activeTab, setActiveTab] = useState('overview');
  const [viewMode, setViewMode] = useState('landing'); // 'landing', 'soc', 'bank'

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

  return (
    <ZtnaProvider socActive={viewMode === 'soc'}>
      {viewMode === 'bank' ? (
        <DemoBankApp onSwitchView={() => setViewMode('soc')} />
      ) : (
        <SocDashboardPortal
          activeTab={activeTab}
          setActiveTab={setActiveTab}
          onSwitchView={() => setViewMode('bank')}
          onBackLanding={() => setViewMode('landing')}
        />
      )}
    </ZtnaProvider>
  );
}

// Render Root
const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(<App />);
