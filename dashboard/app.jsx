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
const SunIcon = (props) => (
  <IconBase {...props}><circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/></IconBase>
);
const MoonIcon = (props) => (
  <IconBase {...props}><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></IconBase>
);

// ==========================================
// 2. Global State Context
// ==========================================
const ZtnaContext = createContext();

<<<<<<< HEAD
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
  'behavioral_anomaly',
  'suspicious_access',
  'coordinated_attack',
  'password_spray',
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
=======
const ZtnaProvider = ({ children }) => {
  const [theme, setTheme] = useState(() => {
    try {
      return localStorage.getItem('ztna-color-mode') || 'light';
    } catch (e) {
      return 'light';
    }
  });
>>>>>>> kaustubh
  const [connected, setConnected] = useState(false);
  const [stats, setStats] = useState(INITIAL_SOC_STATS);
  const [auditLogs, setAuditLogs] = useState([]);
  const [activeSessions, setActiveSessions] = useState([]);
  const [threatAlerts, setThreatAlerts] = useState([]);
  const [trafficFlows, setTrafficFlows] = useState([]);
  const [networkTopology, setNetworkTopology] = useState(INITIAL_NETWORK_TOPOLOGY);
  const [policies, setPolicies] = useState([]);
  const [quarantined, setQuarantined] = useState({ ips: [], devices: [] });
  const [nftablesStatus, setNftablesStatus] = useState(null);
  const [zoneMatrix, setZoneMatrix] = useState(null);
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
    setNftablesStatus(null);
    setZoneMatrix(null);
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
        apply: (d) => {
          setNetworkTopology(d);
          if (isPlainObject(d.nftables)) setNftablesStatus(d.nftables);
          if (isPlainObject(d.zone_matrix)) setZoneMatrix(d.zone_matrix);
        }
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
          } catch {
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
              if (isPlainObject(msg.payload.network_topology?.nftables)) setNftablesStatus(msg.payload.network_topology.nftables);
              if (isPlainObject(msg.payload.network_topology?.zone_matrix)) setZoneMatrix(msg.payload.network_topology.zone_matrix);
            } else if (msg.type === "AUDIT_EVENT" && isPlainObject(msg.payload) && typeof msg.payload.decision === 'string') {
              setAuditLogs(prev => [msg.payload, ...prev.slice(0, 49)]);
              setStats(prev => ({
                ...prev,
                total_requests: prev.total_requests + 1,
                allowed_requests: msg.payload.decision === "ALLOW" ? prev.allowed_requests + 1 : prev.allowed_requests,
                blocked_attacks: msg.payload.decision !== "ALLOW" ? prev.blocked_attacks + 1 : prev.blocked_attacks
              }));
            } else if (msg.type === "TRAFFIC_FLOW" && isPlainObject(msg.payload)) {
              setTrafficFlows(prev => [msg.payload, ...prev.slice(0, 99)]);
            } else if (msg.type === "NFTABLES_UPDATED" && isPlainObject(msg.payload)) {
              setNftablesStatus(msg.payload);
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

<<<<<<< HEAD
  const clearQuarantineFeedback = () => {
    setQuarantineActionState({ status: 'idle', message: '', entity: '', cleared: null });
=======
  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
    try {
      localStorage.setItem('ztna-color-mode', theme);
    } catch (e) {}
  }, [theme]);

  const toggleTheme = () => {
    setTheme(prev => (prev === 'light' ? 'dark' : 'light'));
>>>>>>> kaustubh
  };

  return (
    <ZtnaContext.Provider
      value={{
        theme,
        toggleTheme,
        connected,
        stats,
        auditLogs,
        activeSessions,
        threatAlerts,
        trafficFlows,
        networkTopology,
        policies,
        quarantined,
        nftablesStatus,
        zoneMatrix,
        telemetryLoading,
        scenarioRunning,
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

function ThemeToggle({ compact = false }) {
  const { theme, toggleTheme } = useZtna();
  const isLight = theme === 'light';
  return (
    <button
      type="button"
      className="theme-toggle-btn"
      onClick={toggleTheme}
      title={isLight ? 'Switch to Obsidian Dark Mode' : 'Switch to Clean Light Mode'}
    >
      {isLight ? <MoonIcon size={13} /> : <SunIcon size={13} />}
      {!compact && <span>{isLight ? 'Dark' : 'Light'}</span>}
    </button>
  );
}

// ==========================================
// 3. Modern UI Components & Animation Helpers
// ==========================================
function SpotlightCard({ children, className = '', style = {}, onClick }) {
  const ref = useRef(null);
  const [pos, setPos] = useState({ x: -200, y: -200 });
  const [hovered, setHovered] = useState(false);

  const handleMove = (e) => {
    if (!ref.current) return;
    const rect = ref.current.getBoundingClientRect();
    setPos({ x: e.clientX - rect.left, y: e.clientY - rect.top });
  };

  return (
    <div
      ref={ref}
      onClick={onClick}
      onMouseMove={handleMove}
      onMouseEnter={() => setHovered(true)}
      onMouseLeave={() => setHovered(false)}
      className={`glass-card spotlight-card ${className}`}
      style={style}
    >
      <div
        style={{
          pointerEvents: 'none',
          position: 'absolute',
          inset: '-1px',
          opacity: hovered ? 1 : 0,
          transition: 'opacity 0.28s ease',
          background: `radial-gradient(420px circle at ${pos.x}px ${pos.y}px, var(--spotlight-glow), transparent 45%)`,
          zIndex: 0
        }}
      />
      <div style={{ position: 'relative', zIndex: 1, height: '100%' }}>
        {children}
      </div>
    </div>
  );
}

function OrangeSparkline({ data = [], height = 42 }) {
  const values = data.length >= 2 ? data : [72, 78, 84, 80, 91, 88, 95, 92];
  const width = 220;
  const min = Math.min(...values, 0);
  const max = Math.max(...values, 100);
  const range = Math.max(1, max - min);
  const pts = values.map((v, i) => {
    const x = (i / (values.length - 1)) * width;
    const y = height - ((v - min) / range) * (height - 8) - 4;
    return `${x.toFixed(1)},${y.toFixed(1)}`;
  });
  const linePath = `M ${pts.join(' L ')}`;
  const areaPath = `${linePath} L ${width},${height} L 0,${height} Z`;

  return (
    <svg width="100%" height={height} viewBox={`0 0 ${width} ${height}`} preserveAspectRatio="none" style={{ display: 'block' }}>
      <defs>
        <linearGradient id="orangeSparkGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#f97316" stopOpacity="0.42" />
          <stop offset="100%" stopColor="#f97316" stopOpacity="0.0" />
        </linearGradient>
      </defs>
      <path d={areaPath} fill="url(#orangeSparkGrad)" />
      <path d={linePath} fill="none" stroke="var(--sparkline-stroke)" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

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

function CircularGauge({ value = 0, max = 100, size = 104, stroke = 8, color = 'var(--orange-primary)', label, sublabel }) {
  const pct = Math.max(0, Math.min(100, (Number(value) / max) * 100));
  const r = (size - stroke) / 2;
  const circ = 2 * Math.PI * r;
  const offset = circ - (pct / 100) * circ;

  return (
    <div style={{ position: 'relative', width: size, height: size, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>
      <svg width={size} height={size} style={{ transform: 'rotate(-90deg)' }}>
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="var(--border-subtle)" strokeWidth={stroke} />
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
            filter: 'drop-shadow(0 0 8px var(--orange-glow))'
          }}
        />
      </svg>
      <div style={{ position: 'absolute', textAlign: 'center' }}>
        <div className="kpi-value" style={{ fontSize: size * 0.23, color: 'var(--text-strong)', lineHeight: 1 }}>
          {label !== undefined ? label : Math.round(value)}
        </div>
        {sublabel && (
          <div style={{ fontSize: '0.62rem', color: 'var(--text-orange-accent)', fontWeight: 700, marginTop: '2px' }}>{sublabel}</div>
        )}
      </div>
    </div>
  );
}

// Navigation Sidebar
function Sidebar({ activeTab, setActiveTab }) {
  const { stats, threatAlerts, nftablesStatus } = useZtna();
  const navItems = [
    { id: 'overview', label: 'Live Security Overview', icon: Activity },
    { id: 'topology', label: 'Network Zones & Firewall', icon: Network, badge: stats.blocked_attacks > 0 ? stats.blocked_attacks : null },
    { id: 'auth_posture', label: 'Users & Device Health', icon: Laptop, badge: stats.active_sessions > 0 ? stats.active_sessions : null },
    { id: 'simulator', label: 'Attack Simulator', icon: TerminalIcon },
    { id: 'policies', label: 'Access Rules', icon: Sliders },
    { id: 'reports', label: 'Security Scorecard', icon: FileText }
  ];

  const elevated = threatAlerts.length > 0 || (nftablesStatus?.quarantined_ips || []).length > 0;

  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <div className="logo-icon-wrapper">
          <ShieldCheck size={20} color="var(--text-orange-accent)" />
        </div>
        <div className="logo-text">
          <h1>ZTNA SENTINEL</h1>
          <p>Zero Trust Security</p>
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
              <Icon size={16} color={isActive ? 'var(--text-orange-accent)' : 'var(--text-dim)'} />
              <span style={{ flex: 1 }}>{item.label}</span>
              {item.badge && (
                <span style={{
                  fontSize: '0.66rem',
                  padding: '2px 7px',
                  borderRadius: '9999px',
                  background: item.id === 'topology' ? 'var(--danger-chip-bg)' : 'var(--orange-chip-bg)',
                  color: item.id === 'topology' ? 'var(--text-danger)' : 'var(--text-orange-strong)',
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
        borderRadius: '10px',
        background: 'var(--bg-inset-soft)',
        border: '1px solid var(--border-subtle)'
      }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '7px' }}>
          <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '5px' }}>
            <AlertTriangle size={12} color={elevated ? 'var(--status-danger)' : 'var(--text-orange)'} /> System Status
          </span>
          <span style={{
            fontSize: '0.66rem',
            fontWeight: 700,
            letterSpacing: '0.04em',
            color: elevated ? 'var(--text-danger)' : 'var(--text-orange-accent)'
          }}>
            {elevated ? 'ALERT ACTIVE' : 'ALL SAFE'}
          </span>
        </div>
        <div style={{ height: '5px', background: 'var(--track-muted)', borderRadius: '999px', overflow: 'hidden', marginBottom: '10px' }}>
          <div style={{
            width: elevated ? '82%' : '26%',
            height: '100%',
            borderRadius: '999px',
            background: elevated ? 'linear-gradient(90deg, var(--orange-bright), var(--status-danger))' : 'linear-gradient(90deg, var(--orange-primary), var(--orange-light))',
            transition: 'width 0.45s cubic-bezier(0.22, 1, 0.36, 1)'
          }} />
        </div>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontSize: '0.68rem', color: 'var(--text-dim)' }}>
          <span style={{ display: 'flex', alignItems: 'center', gap: '5px' }}>
            <span className="live-pulse" style={{ width: '5px', height: '5px' }} />
            Firewall Locked
          </span>
          <span className="font-mono" style={{ color: 'var(--text-orange)' }}>5 Zones</span>
        </div>
      </div>
    </aside>
  );
}

// Topbar Header
<<<<<<< HEAD
function Topbar({ activeTab, onSwitchView, theme, setTheme }) {
  const { connected, refreshData, authSession, logoutAdmin } = useZtna();
=======
function Topbar({ activeTab, onSwitchView }) {
  const { connected, refreshData } = useZtna();
>>>>>>> kaustubh
  const [syncing, setSyncing] = useState(false);
  const [loggingOut, setLoggingOut] = useState(false);
  const titles = {
    overview: 'Live Security Overview',
    topology: 'Network Zones & Firewall Isolation',
    auth_posture: 'Active Users & Device Health',
    simulator: 'Attack & Access Simulator',
    policies: 'Zero Trust Access Rules',
    reports: 'Security Compliance Scorecard'
  };

  const handleSync = async () => {
    setSyncing(true);
    try {
      await refreshData();
    } finally {
      setTimeout(() => setSyncing(false), 600);
    }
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
          <span>{connected ? 'LIVE MONITOR' : 'SYNCING'}</span>
        </div>
      </div>

      <div className="topbar-right">
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '6px',
          background: 'var(--orange-chip-bg)',
          border: '1px solid var(--orange-chip-border)',
          padding: '6px 12px',
          borderRadius: '10px',
          fontSize: '0.74rem',
          color: 'var(--text-muted)'
        }}>
          <Lock size={12} color="var(--text-orange)" />
          <span>Protection: <strong style={{ color: 'var(--text-orange-strong)' }}>Active</strong></span>
        </div>

        <ThemeToggle />

        <button className="btn-secondary" onClick={handleSync} title="Refresh live data">
          <span className={syncing ? 'spin-icon' : ''} style={{ display: 'inline-flex' }}>
            <RefreshCw size={13} />
          </span>
          <span>Refresh</span>
        </button>

        <button
          className="btn-secondary"
          onClick={onSwitchView}
          style={{ borderColor: 'var(--border-active)', color: 'var(--text-orange-accent)' }}
          title="Open Employee Banking App"
        >
          <ExternalLink size={13} />
          <span>Open Bank App</span>
        </button>

        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', paddingLeft: '8px', borderLeft: '1px solid var(--border-subtle)' }}>
          <div style={{
            width: '30px',
            height: '30px',
            borderRadius: '50%',
            background: 'var(--btn-primary-bg)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontWeight: 800,
            fontSize: '0.72rem',
            color: 'var(--text-btn-primary)'
          }}>
            {initials}
          </div>
<<<<<<< HEAD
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
=======
          <span style={{ fontSize: '0.78rem', fontWeight: 600, color: 'var(--text-main)' }}>Security Admin</span>
>>>>>>> kaustubh
        </div>
      </div>
    </header>
  );
}

// Tab 1: Live Security Overview
function SocOverview({ setActiveTab }) {
  const {
    stats,
    auditLogs,
    threatAlerts,
    nftablesStatus,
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
<<<<<<< HEAD
  const quarantinedIps = Array.isArray(quarantined?.ips) ? quarantined.ips : [];
  const quarantinedDevices = Array.isArray(quarantined?.devices) ? quarantined.devices : [];
  const totalQuarantined = quarantinedIps.length + quarantinedDevices.length;
=======
  const [searchQuery, setSearchQuery] = useState('');
  const [streamPaused, setStreamPaused] = useState(false);
>>>>>>> kaustubh

  const displayedLogs = streamPaused ? auditLogs.slice(0, 40) : auditLogs;
  const filteredLogs = displayedLogs.filter(log => {
    const matchDecision = filterDecision === 'ALL' || log.decision === filterDecision;
    const q = searchQuery.trim().toLowerCase();
    const matchSearch = !q ||
      (log.username || '').toLowerCase().includes(q) ||
      (log.resource || '').toLowerCase().includes(q) ||
      (log.source_ip || '').toLowerCase().includes(q) ||
      (log.reason || '').toLowerCase().includes(q);
    return matchDecision && matchSearch;
  });

  const totalReqs = Math.max(1, stats.total_requests || 0);
  const allowPct = stats.total_requests > 0 ? Math.round((stats.allowed_requests / totalReqs) * 100) : 100;
  const blockPct = stats.total_requests > 0 ? 100 - allowPct : 0;
  const trustSeries = auditLogs.slice(0, 12).reverse().map(l => Number(l.trust_score || 0));

  const getDecisionBadge = (decision) => {
    switch (decision) {
      case 'ALLOW':
        return <span className="badge badge-allow"><CheckCircle2 size={11} /> Allowed</span>;
      case 'DENY':
        return <span className="badge badge-deny"><XCircle size={11} /> Blocked</span>;
      case 'STEP_UP_MFA':
        return <span className="badge badge-stepup"><Clock size={11} /> Needs MFA</span>;
      case 'QUARANTINE':
        return <span className="badge badge-quarantine"><AlertOctagon size={11} /> Isolated</span>;
      default:
        return <span className="badge">{decision}</span>;
    }
  };

  return (
    <div style={{ padding: '22px 26px' }}>
      {/* Plain-English How Zero Trust Works Banner */}
      <div className="glass-card" style={{
        marginBottom: '18px',
        padding: '14px 20px',
        background: 'var(--bg-banner)',
        borderLeft: '4px solid var(--orange-primary)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        flexWrap: 'wrap',
        gap: '12px'
      }}>
        <div>
          <div style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-strong)' }}>
            How Zero Trust Protects Every Request
          </div>
          <div style={{ fontSize: '0.76rem', color: 'var(--text-muted)', marginTop: '2px' }}>
            No user or laptop is trusted automatically — every action checks identity, device health, and network zone rules before allowing traffic.
          </div>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
          <span className="badge badge-orange">1. Check User</span>
          <ArrowRight size={12} color="var(--text-orange)" />
          <span className="badge badge-orange">2. Scan Device</span>
          <ArrowRight size={12} color="var(--text-orange)" />
          <span className="badge badge-orange">3. Enforce Zone Firewall</span>
        </div>
      </div>

      {/* Bento KPI Grid with Cursor Spotlight */}
      <div className="kpi-grid">
        <SpotlightCard className="kpi-card" style={{ animationDelay: '0ms' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: '100%' }}>
            <div>
              <div className="kpi-label">Requests Checked</div>
              <div className="kpi-value"><AnimatedNumber value={stats.total_requests} /></div>
              <div className="kpi-subtext" style={{ color: 'var(--text-orange-accent)' }}>Every login &amp; API call verified</div>
            </div>
            <div className="kpi-icon" style={{ background: 'var(--orange-chip-bg)', color: 'var(--text-orange)' }}>
              <Activity size={20} />
            </div>
          </div>
        </SpotlightCard>

        <SpotlightCard className="kpi-card" style={{ animationDelay: '60ms' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: '100%' }}>
            <div>
              <div className="kpi-label">Threats Blocked</div>
              <div className="kpi-value" style={{ color: stats.blocked_attacks > 0 ? 'var(--text-danger)' : 'var(--text-strong)' }}>
                <AnimatedNumber value={stats.blocked_attacks} />
              </div>
              <div className="kpi-subtext">Bad logins &amp; lateral attacks stopped</div>
            </div>
            <div className="kpi-icon" style={{ background: 'var(--danger-chip-bg)', color: 'var(--text-danger-soft)' }}>
              <ShieldAlert size={20} />
            </div>
          </div>
        </SpotlightCard>

        <SpotlightCard className="kpi-card" style={{ animationDelay: '120ms' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: '100%' }}>
            <div>
              <div className="kpi-label">Average Trust Score</div>
              <div className="kpi-value" style={{ color: stats.avg_trust_score >= 80 ? 'var(--text-safe)' : stats.avg_trust_score >= 60 ? 'var(--text-orange-accent)' : 'var(--text-danger-soft)' }}>
                <AnimatedNumber value={stats.avg_trust_score} decimals={1} /> <span style={{ fontSize: '0.85rem', color: 'var(--text-dim)', fontWeight: 500 }}>/ 100</span>
              </div>
              <div className="kpi-subtext">Lowers automatically on risk</div>
            </div>
            <div className="kpi-icon" style={{ background: 'var(--orange-chip-bg)', color: 'var(--text-orange-accent)' }}>
              <ShieldCheck size={20} />
            </div>
          </div>
        </SpotlightCard>

        <SpotlightCard className="kpi-card" style={{ animationDelay: '180ms', cursor: 'pointer' }} onClick={() => setActiveTab('topology')}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: '100%' }}>
            <div>
              <div className="kpi-label">Locked Network Zones</div>
              <div className="kpi-value">5 <span style={{ fontSize: '0.85rem', color: 'var(--text-dim)', fontWeight: 500 }}>Zones</span></div>
              <div className="kpi-subtext" style={{ color: 'var(--text-orange)' }}>
                {nftablesStatus?.counters?.lateral_block_drops || 0} lateral hops blocked • View Map →
              </div>
            </div>
            <div className="kpi-icon" style={{ background: 'var(--orange-chip-bg)', color: 'var(--orange-primary)' }}>
              <Cpu size={20} />
            </div>
          </div>
        </SpotlightCard>
      </div>

      {/* Bento Telemetry Ribbon with Orange Sparkline */}
      <div className="glass-card" style={{ marginBottom: '18px', padding: '14px 20px', display: 'grid', gridTemplateColumns: '1.3fr 0.9fr auto', alignItems: 'center', gap: '20px' }}>
        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.74rem', marginBottom: '7px' }}>
            <span style={{ color: 'var(--text-muted)', fontWeight: 600 }}>Safe vs. Blocked Traffic Split</span>
            <span className="font-mono" style={{ color: 'var(--text-strong)' }}>
              <span style={{ color: 'var(--text-safe)' }}>{allowPct}% Allowed</span> • <span style={{ color: 'var(--text-orange)' }}>{blockPct}% Blocked / Flagged</span>
            </span>
          </div>
          <div style={{ height: '8px', borderRadius: '999px', background: 'var(--orange-chip-bg)', overflow: 'hidden', display: 'flex' }}>
            <div style={{
              width: `${allowPct}%`,
              background: 'linear-gradient(90deg, var(--status-safe), #22c55e)',
              transition: 'width 0.5s cubic-bezier(0.22, 1, 0.36, 1)'
            }} />
          </div>
        </div>

        <div style={{ borderLeft: '1px solid var(--border-subtle)', paddingLeft: '16px' }}>
          <div style={{ fontSize: '0.68rem', color: 'var(--text-orange-accent)', fontWeight: 700, textTransform: 'uppercase', marginBottom: '2px' }}>
            Recent Trust Trend
          </div>
          <OrangeSparkline data={trustSeries} height={34} />
        </div>

        <div style={{ display: 'flex', gap: '8px', alignItems: 'center', flexWrap: 'wrap' }}>
          <span className="badge badge-orange">Active Passes: {(nftablesStatus?.active_leases || []).length}</span>
          <span className="badge badge-deny">Blocked IPs: {(nftablesStatus?.quarantined_ips || []).length}</span>
          <button className="btn-secondary" style={{ padding: '6px 11px', fontSize: '0.72rem' }} onClick={() => setActiveTab('topology')}>
            <Network size={12} /> Open Zones
          </button>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1.9fr 1.1fr', gap: '18px' }}>
        <div className="glass-card" style={{ padding: '18px 20px' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px', flexWrap: 'wrap', gap: '10px' }}>
            <div>
              <h3 style={{ fontSize: '0.98rem', fontWeight: 700, color: 'var(--text-strong)' }}>Recent Access Decisions</h3>
              <p style={{ fontSize: '0.74rem', color: 'var(--text-dim)' }}>Live log of every user and device checked by the security engine</p>
            </div>
            
            <div style={{ display: 'flex', gap: '8px', alignItems: 'center', flexWrap: 'wrap' }}>
              <button
                className="btn-secondary"
                onClick={() => setStreamPaused(!streamPaused)}
                style={{ padding: '5px 10px', fontSize: '0.71rem', borderColor: streamPaused ? 'var(--orange-primary)' : 'var(--border-subtle)', color: streamPaused ? 'var(--text-orange-accent)' : 'var(--text-muted)' }}
              >
                {streamPaused ? 'Resume Feed' : 'Pause Feed'}
              </button>
              <div className="filter-tabs">
                {[
                  { id: 'ALL', label: 'All' },
                  { id: 'ALLOW', label: 'Allowed' },
                  { id: 'STEP_UP_MFA', label: 'MFA' },
                  { id: 'DENY', label: 'Blocked' },
                  { id: 'QUARANTINE', label: 'Isolated' }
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
          </div>

          {/* Search Filter Bar */}
          <div style={{ marginBottom: '12px' }}>
            <input
              type="text"
              placeholder="Search by username, IP address, resource, or reason..."
              value={searchQuery}
              onChange={e => setSearchQuery(e.target.value)}
              style={{
                width: '100%',
                padding: '8px 12px',
                background: 'var(--bg-inset)',
                border: '1px solid var(--border-subtle)',
                borderRadius: '8px',
                color: 'var(--text-strong)',
                fontSize: '0.78rem'
              }}
            />
          </div>

          <div style={{ overflowX: 'auto', maxHeight: '390px', overflowY: 'auto' }}>
            <table className="ztna-table">
              <thead>
                <tr>
                  <th>Time</th>
                  <th>User &amp; IP</th>
                  <th>Target Resource</th>
                  <th>Result</th>
                  <th>Trust</th>
                  <th>Why</th>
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
                    <td colSpan="6" style={{ textAlign: 'center', padding: '40px', color: 'var(--text-dim)', fontSize: '0.78rem' }}>
                      No matching activity yet — click a Quick Test on the right to see live results.
                    </td>
                  </tr>
                ) : (
                  filteredLogs.map((log, idx) => (
                    <tr key={log.id} className={idx === 0 && !streamPaused ? 'row-animate-in' : ''}>
                      <td className="font-mono" style={{ fontSize: '0.74rem', color: 'var(--text-dim)' }}>
                        {log.time_str || new Date(log.timestamp * 1000).toLocaleTimeString()}
                      </td>
                      <td>
                        <div style={{ fontWeight: 600, color: 'var(--text-strong)' }}>{log.username}</div>
                        <div style={{ fontSize: '0.68rem', color: 'var(--text-dim)' }}>{log.role} • {log.source_ip}</div>
                      </td>
                      <td className="font-mono" style={{ fontSize: '0.74rem', color: 'var(--text-orange-accent)' }}>
                        {log.resource}
                      </td>
                      <td>{getDecisionBadge(log.decision)}</td>
                      <td>
                        <span className="font-mono" style={{
                          fontWeight: 700,
                          fontSize: '0.78rem',
                          color: log.trust_score >= 80 ? 'var(--text-safe)' : log.trust_score >= 60 ? 'var(--text-orange-accent)' : 'var(--text-danger-soft)'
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
          <SpotlightCard>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <TerminalIcon size={15} color="var(--orange-primary)" />
                <h4 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-strong)' }}>Quick Security Tests</h4>
              </div>
              <button 
                onClick={() => setActiveTab('simulator')}
                style={{ background: 'transparent', border: 'none', color: 'var(--text-orange-accent)', fontSize: '0.72rem', cursor: 'pointer', fontWeight: 600 }}
              >
                All Scenarios →
              </button>
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px' }}>
              <button 
                className="btn-secondary" 
                onClick={() => runScenario('impossible_travel')}
                disabled={scenarioRunning}
                style={{ fontSize: '0.74rem', padding: '9px 10px', justifyContent: 'flex-start' }}
              >
                <Globe size={13} color="var(--text-orange-accent)" />
                <span>Impossible Travel</span>
              </button>
              <button 
                className="btn-secondary" 
                onClick={() => runScenario('trust_decay')}
                disabled={scenarioRunning}
                style={{ fontSize: '0.74rem', padding: '9px 10px', justifyContent: 'flex-start' }}
              >
                <Clock size={13} color="var(--text-orange)" />
                <span>Idle Session</span>
              </button>
              <button 
                className="btn-secondary" 
                onClick={() => runScenario('lateral_attack')}
                disabled={scenarioRunning}
                style={{ fontSize: '0.74rem', padding: '9px 10px', justifyContent: 'flex-start' }}
              >
                <Network size={13} color="var(--text-danger-soft)" />
                <span>Zone Break-In</span>
              </button>
              <button 
                className="btn-secondary" 
                onClick={() => runScenario('posture_degrade')}
                disabled={scenarioRunning}
                style={{ fontSize: '0.74rem', padding: '9px 10px', justifyContent: 'flex-start' }}
              >
                <Laptop size={13} color="var(--orange-primary)" />
                <span>Antivirus Off</span>
              </button>
            </div>
          </SpotlightCard>

          <div className="glass-card" style={{ flex: 1 }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <AlertOctagon size={15} color="var(--orange-primary)" />
                <h4 style={{ fontSize: '0.9rem', fontWeight: 700, color: 'var(--text-strong)' }}>Active Threat Alerts</h4>
              </div>
              <span className={`badge ${threatAlerts.length > 0 ? 'badge-deny' : 'badge-allow'}`} style={{ fontSize: '0.64rem' }}>
                {threatAlerts.length} Active
              </span>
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
                  <Check size={22} color="var(--text-safe)" style={{ margin: '0 auto 8px', display: 'block' }} />
                  Everything looks clean. No active attacks detected.
                </div>
              ) : (
                threatAlerts.map(alert => (
                  <div key={alert.id} className="row-animate-in" style={{
                    padding: '10px 12px',
                    borderRadius: '10px',
                    background: 'var(--bg-inset)',
                    border: '1px solid var(--orange-chip-border)'
                  }}>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '4px' }}>
                      <span style={{ fontSize: '0.73rem', fontWeight: 700, color: 'var(--text-orange-strong)' }}>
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
                        From: {alert.source_ip}
                      </span>
                      <button 
                        onClick={() => clearQuarantine(alert.source_ip)}
                        disabled={clearingQuarantine}
                        style={{
                          background: 'transparent',
                          border: 'none',
<<<<<<< HEAD
                          color: clearingQuarantine ? 'var(--text-dim)' : 'var(--text-cyan)',
=======
                          color: 'var(--text-orange-accent)',
>>>>>>> kaustubh
                          fontSize: '0.7rem',
                          cursor: clearingQuarantine ? 'not-allowed' : 'pointer',
                          fontWeight: 600
                        }}
                      >
<<<<<<< HEAD
                        {clearingQuarantine ? 'Lifting...' : 'Lift Quarantine'}
=======
                        Unblock IP
>>>>>>> kaustubh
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

// Tab 2: Micro-Segmentation Topology, Linux nftables & Lateral Movement Workbench
function TopologyMap() {
<<<<<<< HEAD
<<<<<<< HEAD
  const { trafficFlows, nftablesStatus, allowlistRules, zoneMatrix, clearQuarantine, refreshData } = useZtna();
=======
  const { trafficFlows, networkTopology, telemetryLoading, endpointErrors, refreshData, authFetch } = useZtna();
>>>>>>> omkar
=======
  const { theme, trafficFlows, nftablesStatus, allowlistRules, zoneMatrix, clearQuarantine, refreshData } = useZtna();
  const isLight = theme === 'light';
>>>>>>> kaustubh
  const [sourceZone, setSourceZone] = useState('USER_CORPORATE');
  const [destZone, setDestZone] = useState('FINANCE_ZONE');
  const [targetPort, setTargetPort] = useState(443);
  const [userRole, setUserRole] = useState('FINANCE');
  const [trustScore, setTrustScore] = useState(88);
  const [attachToken, setAttachToken] = useState(false);
  const [trustScoreInput, setTrustScoreInput] = useState('88');
  const [simulating, setSimulating] = useState(false);
<<<<<<< HEAD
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
    { id: 'DMZ_PUBLIC', name: 'Public Entry', subnet: '10.0.1.0/24', icon: Globe, color: isLight ? '#b45309' : '#fed7aa', tier: 'Zone 1', x: 100, isolated: false },
    { id: 'USER_CORPORATE', name: 'Employee Laptops', subnet: '10.0.2.0/24', icon: Laptop, color: isLight ? '#d97706' : '#fdba74', tier: 'Zone 2', x: 300, isolated: false },
    { id: 'HR_ZONE', name: 'HR & Payroll', subnet: '10.0.3.0/24', icon: Database, color: isLight ? '#ea580c' : '#fb923c', tier: 'Zone 3', x: 500, isolated: true },
    { id: 'FINANCE_ZONE', name: 'Finance & Bank', subnet: '10.0.4.0/24', icon: Lock, color: isLight ? '#c2410c' : '#f97316', tier: 'Zone 4', x: 700, isolated: true },
    { id: 'ADMIN_CORE', name: 'Core Servers', subnet: '10.0.5.0/24', icon: Server, color: isLight ? '#9a3412' : '#ea580c', tier: 'Zone 5', x: 900, isolated: true }
  ];
=======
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
>>>>>>> omkar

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
<<<<<<< HEAD
      const effectiveTrust = attachToken ? trustScore : 0.0;
      const url = `/api/network/simulate-flow?source_zone=${sourceZone}&dest_zone=${destZone}&port=${targetPort}&has_token=${attachToken}&trust_score=${effectiveTrust}&user_role=${encodeURIComponent(userRole)}`;
      const res = await fetch(url, { method: 'POST' });
      const flow = await res.json();
      triggerPacketAnimation(flow.source_zone, flow.dest_zone, flow.allowed, `TCP:${flow.port}`);
      lastFlowIdRef.current = flow.id;
=======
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
>>>>>>> omkar
      await refreshData();
    } catch (e) {
      console.error(e);
      setFlowError(e?.message || 'Network error during micro-segmentation simulation.');
    } finally {
      simulatingRef.current = false;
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
        <SpotlightCard className="kpi-card">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: '100%' }}>
            <div>
              <div className="kpi-label">Firewall Status</div>
              <div style={{ fontSize: '0.98rem', fontWeight: 700, color: 'var(--text-strong)' }}>
                {nftablesStatus?.kernel_enforced ? 'Linux Kernel nftables' : 'nftables Rules + PEP'}
              </div>
              <div className="kpi-subtext" style={{ color: 'var(--text-orange-accent)' }}>Default-Deny (Block Unless Allowed)</div>
            </div>
<<<<<<< HEAD
            <div className="kpi-subtext" style={{ color: '#34d399' }}>Default-Deny (policy drop)</div>
          </div>
          <div className="kpi-icon" style={{ background: 'rgba(16, 185, 129, 0.12)', color: '#34d399' }}>
            <ShieldCheck size={18} />
          </div>
        </div>

<<<<<<< HEAD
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
=======
            <div className="kpi-icon" style={{ background: 'var(--orange-chip-bg)', color: 'var(--text-orange)' }}>
              <ShieldCheck size={18} />
>>>>>>> kaustubh
            </div>
          </div>
        </SpotlightCard>

        <SpotlightCard className="kpi-card">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: '100%' }}>
            <div>
              <div className="kpi-label">Allowed Connections</div>
              <div className="kpi-value" style={{ color: 'var(--text-safe)' }}><AnimatedNumber value={counters.allow_packets} /></div>
              <div className="kpi-subtext">{counters.pdp_lease_packets} with temporary PDP pass</div>
            </div>
            <div className="kpi-icon" style={{ background: 'var(--safe-chip-bg)', color: 'var(--text-safe)' }}>
              <Activity size={18} />
            </div>
          </div>
        </SpotlightCard>

        <SpotlightCard className="kpi-card">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: '100%' }}>
            <div>
              <div className="kpi-label">Blocked Attacks</div>
              <div className="kpi-value" style={{ color: totalDrops > 0 ? 'var(--text-danger)' : 'var(--text-strong)' }}><AnimatedNumber value={totalDrops} /></div>
              <div className="kpi-subtext">{counters.lateral_block_drops} sideways hops • {counters.quarantine_drops} blocked IPs</div>
            </div>
            <div className="kpi-icon" style={{ background: 'var(--danger-chip-bg)', color: 'var(--text-danger-soft)' }}>
              <ShieldAlert size={18} />
            </div>
          </div>
        </SpotlightCard>

        <SpotlightCard className="kpi-card">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', width: '100%' }}>
            <div>
              <div className="kpi-label">Active Rules &amp; Passes</div>
              <div className="kpi-value" style={{ color: 'var(--text-orange-accent)' }}>
                {allowlistRules.filter(r => r.enabled).length} <span style={{ fontSize: '0.85rem', color: 'var(--text-dim)', fontWeight: 400 }}>rules</span>
              </div>
              <div className="kpi-subtext">{(nftablesStatus?.active_leases || []).length} live user passes</div>
            </div>
            <div className="kpi-icon" style={{ background: 'var(--orange-chip-bg)', color: 'var(--text-orange-accent)' }}>
              <Key size={18} />
            </div>
          </div>
        </SpotlightCard>
      </div>

      {/* Animated 5-Zone Micro-Segmentation Architecture + Live SVG Packet Flow */}
      <div className="glass-card" style={{ padding: '22px 24px', marginBottom: '20px', position: 'relative', overflow: 'hidden' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px', flexWrap: 'wrap', gap: '10px' }}>
          <div>
            <span style={{ fontSize: '0.82rem', fontWeight: 700, textTransform: 'uppercase', color: 'var(--text-orange-accent)', letterSpacing: '0.06em' }}>
              5 Isolated Network Zones — Live Traffic Map
            </span>
            <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '3px' }}>
              Each department lives in a separate locked network box. Click any box to pick From / To, then send a test packet below.
            </p>
          </div>
          <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
            <span className="badge badge-orange">
              <ShieldCheck size={12} /> 5 Separate Zones
            </span>
            <span className="badge badge-deny">
              <Lock size={12} /> Block By Default
            </span>
          </div>
        </div>

        {/* 5 Zone Cards Row */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: '14px', position: 'relative', zIndex: 3 }}>
=======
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
>>>>>>> omkar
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
                    ? 'var(--bg-inset-soft)'
                    : isDest
                    ? 'var(--orange-chip-bg)'
                    : 'var(--bg-zone-card)',
                  border: `1.5px solid ${isSource ? 'var(--orange-bright)' : isDest ? 'var(--orange-primary)' : isAnimHit ? z.color : 'var(--border-subtle)'}`,
                  borderRadius: '12px',
                  padding: '14px 12px',
                  textAlign: 'center',
                  boxShadow: (isSource || isDest)
                    ? '0 8px 24px -8px var(--orange-glow)'
                    : '0 4px 14px -8px rgba(0, 0, 0, 0.08)',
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
                    padding: '2px 6px',
                    borderRadius: '4px',
                    background: isSource ? 'var(--orange-bright)' : 'var(--orange-primary)',
                    color: '#ffffff'
                  }}>
                    {isSource ? 'FROM' : 'TO'}
                  </span>
                )}
                <div style={{
                  width: '38px',
                  height: '38px',
                  borderRadius: '10px',
                  background: 'var(--orange-chip-bg)',
                  border: '1px solid var(--orange-chip-border)',
                  color: z.color,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  margin: '0 auto 8px'
                }}>
                  <Icon size={18} />
                </div>
                <div style={{ fontSize: '0.83rem', fontWeight: 700, color: 'var(--text-strong)', marginBottom: '2px' }}>{z.name}</div>
                <div className="font-mono" style={{ fontSize: '0.7rem', color: z.color, marginBottom: '6px', fontWeight: 600 }}>{z.subnet}</div>
                <div style={{ display: 'flex', justifyContent: 'center', gap: '4px', flexWrap: 'wrap' }}>
                  <span style={{ fontSize: '0.63rem', padding: '2px 6px', borderRadius: '4px', background: 'var(--bg-inset)', color: 'var(--text-dim)', border: '1px solid var(--border-subtle)' }}>
                    {z.tier}
                  </span>
                  {z.isolated && (
                    <span style={{ fontSize: '0.63rem', padding: '2px 6px', borderRadius: '4px', background: 'var(--orange-chip-bg)', color: 'var(--text-orange-strong)', fontWeight: 600 }}>
                      Locked
                    </span>
                  )}
                </div>
              </div>
            );
          })}
        </div>
        )}

        {/* Interactive Animated SVG Routing Mesh -> Central PEP Core */}
        <div style={{ position: 'relative', width: '100%', height: '210px', marginTop: '-4px' }}>
          <svg viewBox="0 0 1000 210" preserveAspectRatio="none" style={{ width: '100%', height: '100%', display: 'block' }}>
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
                    stroke={isSelectedSrc ? 'var(--orange-bright)' : isSelectedDst ? 'var(--orange-primary)' : 'var(--border-medium)'}
                    strokeWidth={isSelectedSrc || isSelectedDst ? 2.6 : 1.5}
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
                stroke={packetAnim.allowed ? 'var(--status-safe)' : 'var(--status-danger)'}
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
                  fill={packetAnim.phase === 'inbound' ? 'var(--orange-bright)' : packetAnim.allowed ? 'var(--status-safe)' : 'var(--status-danger)'}
                />
                <circle
                  cx={packetAnim.x}
                  cy={packetAnim.y}
                  r={14}
                  fill="none"
                  stroke={packetAnim.phase === 'inbound' ? 'var(--orange-bright)' : packetAnim.allowed ? 'var(--status-safe)' : 'var(--status-danger)'}
                  strokeWidth="1.5"
                  opacity="0.7"
                />
                <rect
                  x={packetAnim.x - 48}
                  y={packetAnim.y - 28}
                  width="96"
                  height="18"
                  rx="4"
                  fill="var(--bg-surface-elevated)"
                  stroke={packetAnim.phase === 'inbound' ? 'var(--orange-primary)' : packetAnim.allowed ? 'var(--status-safe)' : 'var(--status-danger)'}
                  strokeWidth="1.2"
                />
                <text
                  x={packetAnim.x}
                  y={packetAnim.y - 16}
                  textAnchor="middle"
                  fill="var(--text-strong)"
                  fontSize="10"
                  fontFamily="JetBrains Mono, monospace"
                  fontWeight="700"
                >
                  {packetAnim.phase === 'blocked' ? 'BLOCKED!' : packetAnim.label}
                </text>
              </g>
            )}
          </svg>

          {/* Central BorderBeam PEP & Linux nftables Firewall Gateway Box */}
          <div
            className="border-beam-wrap pep-core-glow"
            style={{
              position: 'absolute',
              left: '50%',
              bottom: '6px',
              transform: 'translateX(-50%)',
              width: 'min(610px, 94%)',
              borderRadius: '12px',
              padding: '1.5px'
            }}
          >
            <div
              className="border-beam-inner"
              style={{
                padding: '12px 18px',
                borderRadius: '11px',
                background: packetAnim?.phase === 'blocked' ? 'var(--danger-chip-bg)' : 'var(--bg-beam-inner)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                gap: '12px',
                transition: 'background 0.2s ease'
              }}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                {packetAnim?.phase === 'blocked' ? (
                  <ShieldAlert size={22} color="var(--status-danger)" />
                ) : (
                  <ShieldCheck size={22} color="var(--orange-primary)" />
                )}
                <div>
                  <div style={{ fontSize: '0.84rem', fontWeight: 700, color: 'var(--text-strong)' }}>
                    Central Firewall Gateway (<code style={{ color: 'var(--text-orange-accent)' }}>Linux nftables</code>)
                  </div>
                  <div style={{ fontSize: '0.71rem', color: 'var(--text-muted)' }}>
                    {packetAnim?.phase === 'blocked'
                      ? 'ATTACK STOPPED • Unauthorized connection dropped automatically'
                      : 'Checks every packet between zones — only verified users with valid passes get through'}
                  </div>
                </div>
              </div>
              <span className={`badge ${packetAnim?.phase === 'blocked' ? 'badge-deny' : 'badge-orange'}`}>
                {packetAnim?.phase === 'blocked' ? 'BLOCKED' : 'ENFORCED'}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Micro-Segmentation Workbench Sub-Tabs */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px', flexWrap: 'wrap', gap: '10px' }}>
        <div className="filter-tabs" style={{ padding: '4px', gap: '4px' }}>
          {[
            { id: 'inspector', label: '1. Test & Watch Traffic' },
            { id: 'matrix', label: '2. Zone Rules (Who Can Talk)' },
            { id: 'nftables', label: '3. Linux Firewall (nftables)' },
            { id: 'tests', label: '4. Auto-Run Security Tests' }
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
        >
          <Zap size={14} />
          <span>{runningTests ? 'Testing All 8 Attacks...' : 'Run All Security Tests (1-Click)'}</span>
        </button>
      </div>

      {/* SUB-TAB 1: Packet Injector & Live Flow Table */}
      {subTab === 'inspector' && (
        <div style={{ display: 'grid', gridTemplateColumns: '350px 1fr', gap: '18px' }} className="tab-animate">
          <SpotlightCard>
            <h4 style={{ fontSize: '0.94rem', fontWeight: 700, color: 'var(--text-strong)', marginBottom: '4px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Play size={15} color="var(--orange-primary)" /> Test Traffic Between Zones
            </h4>
            <p style={{ fontSize: '0.73rem', color: 'var(--text-dim)', marginBottom: '12px' }}>
              Send a sample packet to verify if the firewall allows or blocks it.
            </p>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px', marginBottom: '10px' }}>
              <div>
                <label style={{ fontSize: '0.72rem', color: 'var(--text-orange-accent)', display: 'block', marginBottom: '4px', fontWeight: 600 }}>From Zone</label>
                <select
                  value={sourceZone}
                  onChange={e => setSourceZone(e.target.value)}
                  style={{ width: '100%', background: 'var(--bg-inset)', border: '1px solid var(--border-subtle)', color: 'var(--text-strong)', padding: '8px', borderRadius: '8px', fontSize: '0.78rem' }}
                >
                  {zones.map(z => <option key={z.id} value={z.id}>{z.name}</option>)}
                </select>
              </div>
              <div>
                <label style={{ fontSize: '0.72rem', color: 'var(--text-orange-accent)', display: 'block', marginBottom: '4px', fontWeight: 600 }}>To Zone</label>
                <select
                  value={destZone}
                  onChange={e => setDestZone(e.target.value)}
                  style={{ width: '100%', background: 'var(--bg-inset)', border: '1px solid var(--border-subtle)', color: 'var(--text-strong)', padding: '8px', borderRadius: '8px', fontSize: '0.78rem' }}
                >
                  {zones.map(z => <option key={z.id} value={z.id}>{z.name}</option>)}
                </select>
              </div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px', marginBottom: '10px' }}>
              <div>
                <label style={{ fontSize: '0.72rem', color: 'var(--text-orange-accent)', display: 'block', marginBottom: '4px', fontWeight: 600 }}>Target Port</label>
                <select
                  value={targetPort}
                  onChange={e => setTargetPort(parseInt(e.target.value, 10))}
                  style={{ width: '100%', background: 'var(--bg-inset)', border: '1px solid var(--border-subtle)', color: 'var(--text-strong)', padding: '8px', borderRadius: '8px', fontSize: '0.78rem' }}
                >
                  <option value={443}>443 (Secure Web)</option>
                  <option value={8090}>8090 (ZTNA API)</option>
                  <option value={5432}>5432 (Database Port)</option>
                  <option value={22}>22 (SSH Remote)</option>
                  <option value={445}>445 (File Share SMB)</option>
                  <option value={3389}>3389 (Remote Desktop)</option>
                  <option value={80}>80 (Public Web)</option>
                </select>
              </div>
              <div>
                <label style={{ fontSize: '0.72rem', color: 'var(--text-orange-accent)', display: 'block', marginBottom: '4px', fontWeight: 600 }}>User Role</label>
                <select
                  value={userRole}
                  onChange={e => setUserRole(e.target.value)}
                  style={{ width: '100%', background: 'var(--bg-inset)', border: '1px solid var(--border-subtle)', color: 'var(--text-strong)', padding: '8px', borderRadius: '8px', fontSize: '0.78rem' }}
                >
                  <option value="ADMIN">Admin</option>
                  <option value="FINANCE">Finance Team</option>
                  <option value="HR">HR Team</option>
                  <option value="EMPLOYEE">Employee</option>
                  <option value="GUEST">Guest</option>
                </select>
              </div>
            </div>

            <div style={{ padding: '10px 12px', background: 'var(--bg-inset)', border: '1px solid var(--border-subtle)', borderRadius: '8px', marginBottom: '12px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: attachToken ? '10px' : '0' }}>
                <input
                  type="checkbox"
                  id="tokenToggle"
                  checked={attachToken}
                  onChange={e => setAttachToken(e.target.checked)}
                />
                <label htmlFor="tokenToggle" style={{ fontSize: '0.78rem', color: 'var(--text-main)', cursor: 'pointer', fontWeight: 600 }}>
                  Include Valid User Security Token
                </label>
              </div>
              {attachToken && (
                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.72rem', color: 'var(--text-dim)', marginBottom: '4px' }}>
                    <span>User Trust Score</span>
                    <span className="font-mono" style={{ color: trustScore >= 80 ? 'var(--text-safe)' : 'var(--text-orange-accent)', fontWeight: 700 }}>{trustScore}/100</span>
                  </div>
                  <input
                    type="range"
                    min="0"
                    max="100"
                    value={trustScore}
                    onChange={e => setTrustScore(parseInt(e.target.value, 10))}
                    style={{ width: '100%', accentColor: 'var(--orange-primary)' }}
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
              <span>{simulating ? 'Checking Firewall...' : 'Send Test Packet'}</span>
            </button>

            <div style={{ display: 'flex', gap: '6px', marginTop: '10px' }}>
              <button
                className="btn-danger"
                style={{ flex: 1, justifyContent: 'center', fontSize: '0.71rem' }}
                onClick={() => {
                  setSourceZone('USER_CORPORATE');
                  setDestZone('FINANCE_ZONE');
                  setTargetPort(5432);
                  setAttachToken(false);
                }}
              >
                Try Blocked Attack
              </button>
              <button
                className="btn-secondary"
                style={{ flex: 1, justifyContent: 'center', fontSize: '0.71rem' }}
                onClick={() => {
                  setSourceZone('USER_CORPORATE');
                  setDestZone('FINANCE_ZONE');
                  setTargetPort(443);
                  setUserRole('FINANCE');
                  setTrustScore(92);
                  setAttachToken(true);
                }}
              >
                Try Valid Finance
              </button>
            </div>
          </SpotlightCard>

          <div className="glass-card">
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px', flexWrap: 'wrap', gap: '8px' }}>
              <h4 style={{ fontSize: '0.94rem', fontWeight: 700, color: 'var(--text-strong)' }}>
                Live Network Traffic Log (Permitted &amp; Blocked)
              </h4>
              <div className="filter-tabs">
                {[
                  { id: 'ALL', label: `All (${trafficFlows.length})` },
                  { id: 'ALLOW', label: 'Allowed' },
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
                    <th>From → To Zone</th>
                    <th>Port</th>
                    <th>Rule</th>
                    <th>Action</th>
                    <th>Reason</th>
                  </tr>
                </thead>
                <tbody>
                  {filteredFlows.length === 0 ? (
                    <tr>
                      <td colSpan="6" style={{ textAlign: 'center', padding: '32px', color: 'var(--text-dim)' }}>
                        No traffic logged yet — click "Send Test Packet" on the left to watch live firewall decisions.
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
                            <span style={{ color: 'var(--text-strong)', fontWeight: 600 }}>{flow.source_zone}</span>
                            <ArrowRight size={11} style={{ margin: '0 4px', color: 'var(--orange-primary)', verticalAlign: 'middle' }} />
                            <span style={{ color: 'var(--text-orange-accent)', fontWeight: 600 }}>{flow.dest_zone}</span>
                          </div>
                          <div className="font-mono" style={{ fontSize: '0.67rem', color: 'var(--text-dim)' }}>
                            {flow.source_ip} → {flow.dest_ip}
                          </div>
                        </td>
                        <td className="font-mono" style={{ fontSize: '0.74rem' }}>
                          {flow.protocol || 'TCP'}:{flow.port}
                        </td>
                        <td className="font-mono" style={{ fontSize: '0.68rem', color: flow.allowed ? 'var(--text-safe)' : 'var(--text-danger)' }}>
                          {flow.rule_id || 'NFT'}
                        </td>
                        <td>
                          {flow.allowed ? (
                            <span className="badge badge-allow"><CheckCircle2 size={10} /> Allowed</span>
                          ) : (
                            <span className="badge badge-deny"><XCircle size={10} /> Blocked</span>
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
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px', flexWrap: 'wrap', gap: '8px' }}>
              <div>
                <h4 style={{ fontSize: '0.96rem', fontWeight: 700, color: 'var(--text-strong)' }}>5×5 Zone Connection Matrix (Who Can Talk to Whom)</h4>
                <p style={{ fontSize: '0.74rem', color: 'var(--text-dim)' }}>Click any box to test that exact connection path.</p>
              </div>
              <span className="badge badge-deny"><Lock size={11} /> Blocked Everywhere Else By Default</span>
            </div>

            {zoneMatrix && (
              <div style={{ overflowX: 'auto' }}>
                <table className="ztna-table">
                  <thead>
                    <tr>
                      <th>From \ To</th>
                      {zoneMatrix.zones.map(z => (
                        <th key={z} style={{ textAlign: 'center' }}>{z}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {zoneMatrix.zones.map(src => (
                      <tr key={src}>
                        <td style={{ fontWeight: 700, color: 'var(--text-strong)', fontSize: '0.76rem' }}>{src}</td>
                        {zoneMatrix.zones.map(dst => {
                          const cell = zoneMatrix.matrix[src]?.[dst] || { posture: 'DEFAULT_DENY' };
                          const postureClass = cell.posture === 'BROKERED_ZTNA'
                            ? 'matrix-brokered'
                            : cell.posture === 'ALLOW_PUBLIC'
                            ? 'matrix-public'
                            : cell.posture === 'INTRA_ZONE'
                            ? 'matrix-intra'
                            : 'matrix-deny';
                          const friendlyLabel = cell.posture === 'BROKERED_ZTNA'
                            ? 'TOKEN REQUIRED'
                            : cell.posture === 'ALLOW_PUBLIC'
                            ? 'PUBLIC ENTRY'
                            : cell.posture === 'INTRA_ZONE'
                            ? 'SAME ZONE'
                            : 'BLOCKED';
                          return (
                            <td
                              key={dst}
                              className={`matrix-cell ${postureClass}`}
                              onClick={() => {
                                setSourceZone(src);
                                setDestZone(dst);
                                setSubTab('inspector');
                              }}
                            >
                              <div style={{ fontSize: '0.68rem', fontWeight: 700 }}>{friendlyLabel}</div>
                              {cell.min_trust !== null && cell.min_trust > 0 && (
                                <div className="font-mono" style={{ fontSize: '0.64rem', opacity: 0.9 }}>Trust ≥ {cell.min_trust}</div>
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
                <h4 style={{ fontSize: '0.96rem', fontWeight: 700, color: 'var(--text-strong)' }}>Allowed Traffic Rules (Allowlist)</h4>
                <span style={{ fontSize: '0.73rem', color: 'var(--text-dim)' }}>Only connections listed here are allowed between zones</span>
              </div>
              <button className="btn-primary" onClick={() => setShowAllowlistModal(true)}>
                <Plus size={14} /> <span>Add Allowed Path</span>
              </button>
            </div>

            <div style={{ overflowX: 'auto' }}>
              <table className="ztna-table">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Rule Name</th>
                    <th>From → To</th>
                    <th>Allowed Ports</th>
                    <th>Trust &amp; Token</th>
                    <th>Roles</th>
                    <th>Controls</th>
                  </tr>
                </thead>
                <tbody>
                  {allowlistRules.map(rule => (
                    <tr key={rule.id} style={{ opacity: rule.enabled ? 1 : 0.52 }}>
                      <td className="font-mono" style={{ fontWeight: 700, color: 'var(--text-orange)' }}>{rule.id}</td>
                      <td style={{ color: 'var(--text-strong)', fontWeight: 600 }}>{rule.name}</td>
                      <td className="font-mono" style={{ fontSize: '0.74rem' }}>
                        {rule.source_zone} → <span style={{ color: 'var(--text-orange-accent)', fontWeight: 600 }}>{rule.dest_zone}</span>
                      </td>
                      <td className="font-mono" style={{ fontSize: '0.74rem' }}>
                        {rule.protocol}:{(rule.ports || []).join(',')}
                      </td>
                      <td style={{ fontSize: '0.74rem' }}>
                        <span style={{ color: 'var(--text-safe)', fontWeight: 700 }}>≥ {rule.min_trust}</span> • {rule.requires_ztna_token ? 'Token Req' : 'Public'}
                      </td>
                      <td>
                        <div style={{ display: 'flex', gap: '4px', flexWrap: 'wrap' }}>
                          {(rule.allowed_roles || []).map(r => (
                            <span key={r} style={{ fontSize: '0.66rem', padding: '1px 6px', background: 'var(--orange-chip-bg)', borderRadius: '4px', color: 'var(--text-orange-strong)', fontWeight: 600 }}>{r}</span>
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
                <h4 style={{ fontSize: '0.94rem', fontWeight: 700, color: 'var(--text-strong)' }}>
                  Temporary Approved Access Passes
                </h4>
                <span className="badge badge-orange">{(nftablesStatus?.active_leases || []).length} Active</span>
              </div>
              <div style={{ maxHeight: '190px', overflowY: 'auto' }}>
                {(nftablesStatus?.active_leases || []).length === 0 ? (
                  <div style={{ padding: '18px', textAlign: 'center', color: 'var(--text-dim)', fontSize: '0.78rem' }}>
                    No temporary passes active right now. Passes are granted automatically when a verified user logs in and accesses a protected resource.
                  </div>
                ) : (
                  <table className="ztna-table">
                    <thead>
                      <tr>
                        <th>User (Role)</th>
                        <th>Allowed Route</th>
                        <th>Trust</th>
                        <th>Expires</th>
                      </tr>
                    </thead>
                    <tbody>
                      {(nftablesStatus?.active_leases || []).map(l => (
                        <tr key={l.lease_id}>
                          <td><strong style={{ color: 'var(--text-strong)' }}>{l.username}</strong> <span style={{ fontSize: '0.68rem', color: 'var(--text-dim)' }}>({l.role})</span></td>
                          <td className="font-mono" style={{ fontSize: '0.72rem', color: 'var(--text-orange-accent)' }}>{l.source_ip} → {l.dest_ip}:{l.port}</td>
                          <td style={{ color: 'var(--text-safe)', fontWeight: 700 }}>{l.trust_score}</td>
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
                <h4 style={{ fontSize: '0.94rem', fontWeight: 700, color: 'var(--text-strong)' }}>
                  Blocked Attacker IPs (Quarantine List)
                </h4>
                <span className="badge badge-deny">{(nftablesStatus?.quarantined_ips || []).length} Blocked</span>
              </div>
              <div style={{ display: 'flex', gap: '8px', marginBottom: '12px' }}>
                <input
                  type="text"
                  placeholder="Block IP address e.g. 10.0.2.199"
                  value={quarantineIpInput}
                  onChange={e => setQuarantineIpInput(e.target.value)}
                  style={{ flex: 1, background: 'var(--bg-inset)', border: '1px solid var(--border-subtle)', color: 'var(--text-strong)', padding: '8px 10px', borderRadius: '8px', fontSize: '0.78rem', fontFamily: 'var(--font-mono)' }}
                />
                <button className="btn-danger" onClick={handleQuarantineIp}>Block IP</button>
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '6px', maxHeight: '150px', overflowY: 'auto' }}>
                {(nftablesStatus?.quarantined_ips || []).length === 0 ? (
                  <div style={{ fontSize: '0.76rem', color: 'var(--text-dim)', textAlign: 'center', padding: '12px' }}>No IPs currently blocked.</div>
                ) : (
                  (nftablesStatus?.quarantined_ips || []).map(q => (
                    <div key={q.ip} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '8px 10px', background: 'var(--danger-chip-bg)', border: '1px solid var(--danger-chip-border)', borderRadius: '8px' }}>
                      <div>
                        <span className="font-mono" style={{ fontWeight: 700, color: 'var(--text-danger)', fontSize: '0.78rem' }}>{q.ip}</span>
                        <span style={{ fontSize: '0.7rem', color: 'var(--text-dim)', marginLeft: '8px' }}>{q.reason} ({q.ttl_remaining_sec}s)</span>
                      </div>
                      <button className="btn-secondary" style={{ padding: '3px 8px', fontSize: '0.7rem' }} onClick={() => clearQuarantine(q.ip)}>
                        Unblock
                      </button>
                    </div>
                  ))
                )}
              </div>
            </div>
          </div>

          <div className="glass-card" style={{ display: 'flex', flexDirection: 'column' }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '10px' }}>
              <h4 style={{ fontSize: '0.94rem', fontWeight: 700, color: 'var(--text-strong)' }}>
                Live Linux <code style={{ color: 'var(--text-orange-accent)' }}>nftables</code> Ruleset
              </h4>
              <span className="badge badge-orange">{nftablesStatus?.mode || 'SDN_PEP'}</span>
            </div>
            <pre className="font-mono" style={{
              flex: 1,
              fontSize: '0.72rem',
              lineHeight: 1.48,
              color: 'var(--text-code)',
              background: 'var(--bg-code)',
              border: '1px solid var(--border-subtle)',
              borderRadius: '10px',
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

<<<<<<< HEAD
      {/* SUB-TAB 4: Automated 8-Vector Lateral Movement Test Suite */}
      {subTab === 'tests' && (
        <div className="glass-card tab-animate">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px', flexWrap: 'wrap', gap: '10px' }}>
            <div>
              <h4 style={{ fontSize: '0.98rem', fontWeight: 700, color: 'var(--text-strong)' }}>
                Automated Firewall &amp; Attack Defense Test Suite
              </h4>
              <p style={{ fontSize: '0.76rem', color: 'var(--text-dim)' }}>
                Automatically tests 8 common cyberattacks (database break-in, SSH/SMB scanning, stolen tokens, wrong role) to prove the zones stay locked.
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
              <ShieldCheck size={42} color="var(--orange-primary)" style={{ marginBottom: '12px', opacity: 0.9 }} />
              <p style={{ marginBottom: '14px', fontSize: '0.86rem', color: 'var(--text-muted)' }}>
                Click the button below to automatically test all 8 security scenarios.
              </p>
              <button className="btn-primary" onClick={handleRunLateralSuite} disabled={runningTests}>
                <Play size={14} /> <span>{runningTests ? 'Running Tests...' : 'Run All 8 Security Tests'}</span>
              </button>
            </div>
          ) : (
            <div style={{ overflowX: 'auto' }}>
              <table className="ztna-table">
                <thead>
=======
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
>>>>>>> omkar
                  <tr>
                    <th>Test #</th>
                    <th>Scenario Tested</th>
                    <th>Expected</th>
                    <th>Firewall Result</th>
                    <th>Rule / Log Tag</th>
                    <th>Outcome</th>
                  </tr>
                </thead>
                <tbody>
                  {testSuiteReport.results.map(r => (
                    <tr key={r.test_id} className="row-animate-in">
                      <td className="font-mono" style={{ fontWeight: 700, color: 'var(--text-orange-accent)' }}>{r.test_id}</td>
                      <td style={{ color: 'var(--text-strong)', fontWeight: 500 }}>{r.name}</td>
                      <td>
                        <span className={`badge ${r.expected_allowed ? 'badge-allow' : 'badge-deny'}`}>
                          {r.expected_allowed ? 'ALLOW' : 'BLOCK'}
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
        <div style={{ position: 'fixed', inset: 0, background: 'var(--bg-overlay)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 100 }}>
          <div className="glass-card tab-animate" style={{ width: '480px', background: 'var(--bg-modal)', border: '1px solid var(--border-active)' }}>
            <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: 'var(--text-strong)', marginBottom: '14px' }}>
              Add Allowed Connection Between Zones
            </h3>
            <form onSubmit={handleAddAllowlistRule} style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <div>
                <label style={{ fontSize: '0.74rem', color: 'var(--text-orange-accent)', display: 'block', marginBottom: '4px', fontWeight: 600 }}>Rule Name</label>
                <input
                  type="text"
                  value={newRule.name}
                  onChange={e => setNewRule({ ...newRule, name: e.target.value })}
                  style={{ width: '100%', padding: '8px', background: 'var(--bg-inset)', border: '1px solid var(--border-subtle)', color: 'var(--text-strong)', borderRadius: '8px' }}
                />
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px' }}>
                <div>
                  <label style={{ fontSize: '0.74rem', color: 'var(--text-orange-accent)', display: 'block', marginBottom: '4px', fontWeight: 600 }}>From Zone</label>
                  <select
                    value={newRule.source_zone}
                    onChange={e => setNewRule({ ...newRule, source_zone: e.target.value })}
                    style={{ width: '100%', padding: '8px', background: 'var(--bg-inset)', border: '1px solid var(--border-subtle)', color: 'var(--text-strong)', borderRadius: '8px' }}
                  >
                    {zones.map(z => <option key={z.id} value={z.id}>{z.id}</option>)}
                    <option value="*">* (Any)</option>
                  </select>
                </div>
                <div>
                  <label style={{ fontSize: '0.74rem', color: 'var(--text-orange-accent)', display: 'block', marginBottom: '4px', fontWeight: 600 }}>To Zone</label>
                  <select
                    value={newRule.dest_zone}
                    onChange={e => setNewRule({ ...newRule, dest_zone: e.target.value })}
                    style={{ width: '100%', padding: '8px', background: 'var(--bg-inset)', border: '1px solid var(--border-subtle)', color: 'var(--text-strong)', borderRadius: '8px' }}
                  >
                    {zones.map(z => <option key={z.id} value={z.id}>{z.id}</option>)}
                  </select>
                </div>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px' }}>
                <div>
                  <label style={{ fontSize: '0.74rem', color: 'var(--text-orange-accent)', display: 'block', marginBottom: '4px', fontWeight: 600 }}>Ports (comma separated)</label>
                  <input
                    type="text"
                    value={newRule.ports}
                    onChange={e => setNewRule({ ...newRule, ports: e.target.value })}
                    style={{ width: '100%', padding: '8px', background: 'var(--bg-inset)', border: '1px solid var(--border-subtle)', color: 'var(--text-strong)', borderRadius: '8px' }}
                  />
                </div>
                <div>
                  <label style={{ fontSize: '0.74rem', color: 'var(--text-orange-accent)', display: 'block', marginBottom: '4px', fontWeight: 600 }}>Minimum Trust Score</label>
                  <input
                    type="number"
                    value={newRule.min_trust}
                    onChange={e => setNewRule({ ...newRule, min_trust: parseInt(e.target.value, 10) || 0 })}
                    style={{ width: '100%', padding: '8px', background: 'var(--bg-inset)', border: '1px solid var(--border-subtle)', color: 'var(--text-strong)', borderRadius: '8px' }}
                  />
                </div>
              </div>
              <label style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                <input
                  type="checkbox"
                  checked={newRule.requires_ztna_token}
                  onChange={e => setNewRule({ ...newRule, requires_ztna_token: e.target.checked })}
                />
                Require Verified User Token (Zero Trust)
              </label>
              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px', marginTop: '8px' }}>
                <button type="button" className="btn-secondary" onClick={() => setShowAllowlistModal(false)}>Cancel</button>
                <button type="submit" className="btn-primary">Save Rule</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

// Tab 3: Users & Device Health Monitor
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
<<<<<<< HEAD
      const data = await res.json().catch(() => ({}));
      if (res.ok && data.access_token) {
        updateAuthToken(data.access_token, data.session_status, data.elevated_trust_score ?? data.trust_score);
        setMfaCode('');
        setMfaSuccessMsg(`Verified! Trust elevated to ${data.elevated_trust_score}`);
=======
      const data = await res.json();
      if (res.ok) {
        setMfaSuccessMsg(`Verified! Trust score raised to ${data.elevated_trust_score}`);
>>>>>>> kaustubh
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
      <div className="glass-card" style={{ marginBottom: '20px', borderLeft: '4px solid var(--orange-primary)' }}>
        <h3 style={{ fontSize: '1rem', fontWeight: 700, color: 'var(--text-strong)', marginBottom: '4px' }}>
          Active Users, Trust Decay &amp; Device Health Check
        </h3>
        <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
          Logins never stay trusted forever. If a user is idle or a laptop's antivirus turns off, their Trust Score drops automatically and asks for MFA again.
        </p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 1fr', gap: '20px' }}>
        <div className="glass-card">
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
            <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: 'var(--text-strong)', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <ShieldCheck size={18} color="var(--orange-primary)" /> Signed-In Users
            </h4>
            <span className="badge badge-orange">
              {activeSessions.length} Online
            </span>
          </div>

          <div style={{ maxHeight: '420px', overflowY: 'auto' }}>
            <table className="ztna-table">
              <thead>
                <tr>
                  <th>User</th>
                  <th>Laptop / Device</th>
                  <th>Trust Score</th>
                  <th>MFA Status</th>
                  <th>Inspect</th>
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
                    <td colSpan="5" style={{ textAlign: 'center', padding: '32px', color: 'var(--text-dim)' }}>
                      No users signed in yet — open the Bank App or run a simulation to see live sessions.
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
                          background: isSelected ? 'var(--orange-chip-bg)' : 'transparent',
                          cursor: 'pointer'
                        }}
                      >
                        <td>
<<<<<<< HEAD
                          <div style={{ fontWeight: 600, color: '#fff' }}>{sess.username}</div>
                          <div style={{ fontSize: '0.7rem', color: 'var(--text-dim)' }}>{sess.role} • {sess.status || 'UNKNOWN'}</div>
=======
                          <div style={{ fontWeight: 600, color: 'var(--text-strong)' }}>{sess.username}</div>
                          <div style={{ fontSize: '0.7rem', color: 'var(--text-dim)' }}>{sess.role}</div>
>>>>>>> kaustubh
                        </td>
                        <td className="font-mono" style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                          {sess.device_id}
                        </td>
                        <td>
                          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                            <span style={{
                              fontWeight: 800,
                              color: sess.current_trust_score >= 80 ? 'var(--text-safe)' : sess.current_trust_score >= 60 ? 'var(--text-orange-accent)' : 'var(--text-danger-soft)'
                            }}>
                              {sess.current_trust_score}
                            </span>
                            <TrendingDown size={12} color="var(--text-dim)" />
                          </div>
                        </td>
                        <td>
                          {sess.mfa_verified ? (
                            <span className="badge badge-allow">VERIFIED</span>
                          ) : (
                            <span className="badge badge-stepup">NEEDS MFA</span>
                          )}
                        </td>
                        <td>
                          <button 
                            className="btn-secondary" 
                            style={{ padding: '4px 9px', fontSize: '0.72rem' }}
                            onClick={(e) => {
                              e.stopPropagation();
                              setSelectedSession(sess);
                            }}
                          >
                            Check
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
            <SpotlightCard>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '14px' }}>
                <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: 'var(--text-strong)' }}>
                  Device Health Inspection
                </h4>
                <span className="badge badge-orange">Device Verified</span>
              </div>

              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '16px', marginBottom: '16px', padding: '14px', background: 'var(--bg-inset)', border: '1px solid var(--border-subtle)', borderRadius: '10px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                  <div style={{ width: '44px', height: '44px', borderRadius: '10px', background: 'var(--orange-chip-bg)', border: '1px solid var(--orange-chip-border)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-orange-accent)' }}>
                    <Laptop size={22} />
                  </div>
                  <div>
                    <div style={{ fontWeight: 700, color: 'var(--text-strong)', fontSize: '0.92rem' }}>{currentSelected.device_id}</div>
                    <div style={{ fontSize: '0.73rem', color: 'var(--text-dim)' }}>User: <strong style={{ color: 'var(--text-strong)' }}>{currentSelected.username}</strong> ({currentSelected.role})</div>
                    <div style={{ fontSize: '0.68rem', color: currentSelected.status === 'ACTIVE' ? 'var(--text-safe)' : 'var(--text-orange-accent)', marginTop: '3px', fontWeight: 600 }}>
                      Status: {currentSelected.status}
                    </div>
                  </div>
                </div>
                <CircularGauge
                  value={currentSelected.current_trust_score}
                  size={84}
                  stroke={7}
                  color={currentSelected.current_trust_score >= 80 ? 'var(--status-safe)' : currentSelected.current_trust_score >= 60 ? 'var(--orange-primary)' : 'var(--status-danger)'}
                  sublabel="TRUST"
                />
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', marginBottom: '18px' }}>
<<<<<<< HEAD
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
=======
                {[
                  { label: 'Hard Drive Encryption (BitLocker)', val: 'Enabled' },
                  { label: 'Antivirus & Threat Protection', val: 'Running' },
                  { label: 'Personal Device Firewall', val: 'Active' },
                  { label: 'Company Managed Device (MDM)', val: 'Registered' }
                ].map(item => (
                  <div key={item.label} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontSize: '0.8rem', padding: '8px 11px', background: 'var(--bg-inset)', border: '1px solid var(--border-subtle)', borderRadius: '8px' }}>
                    <span style={{ color: 'var(--text-muted)' }}>{item.label}</span>
                    <span style={{ color: 'var(--text-safe)', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '4px' }}>
                      <CheckCircle2 size={13} /> {item.val}
                    </span>
                  </div>
                ))}
>>>>>>> kaustubh
              </div>

              <div style={{
                padding: '14px',
                background: 'var(--bg-inset-soft)',
                border: '1px solid var(--orange-chip-border)',
                borderRadius: '10px'
              }}>
                <div style={{ fontSize: '0.84rem', fontWeight: 700, color: 'var(--text-strong)', marginBottom: '4px', display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <Key size={14} color="var(--text-orange-accent)" /> Re-Verify with MFA Code
                </div>
<<<<<<< HEAD
                <div style={{ fontSize: '0.72rem', color: 'var(--text-dim)', marginBottom: '10px' }}>
                  Re-elevate trust score for your own active session.
=======
                <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginBottom: '10px' }}>
                  Boosts trust score back up so the user can access sensitive Finance &amp; Admin tools.
                </div>
                
                <div style={{ display: 'flex', gap: '8px' }}>
                  <input 
                    type="text" 
                    placeholder="Enter code: 123456" 
                    value={mfaCode}
                    onChange={e => setMfaCode(e.target.value)}
                    style={{
                      flex: 1,
                      background: 'var(--bg-surface-elevated)',
                      border: '1px solid var(--border-subtle)',
                      borderRadius: '8px',
                      padding: '8px 10px',
                      color: 'var(--text-strong)',
                      fontSize: '0.82rem',
                      fontFamily: 'var(--font-mono)'
                    }}
                  />
                  <button className="btn-primary" onClick={handleVerifyMfa}>
                    Verify Code
                  </button>
>>>>>>> kaustubh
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
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-safe)', marginTop: '8px', fontWeight: 600 }}>
                    {mfaSuccessMsg}
                  </div>
                )}
              </div>
            </SpotlightCard>
          ) : (
            <div className="glass-card" style={{ textAlign: 'center', padding: '40px', color: 'var(--text-dim)' }}>
              Pick a user on the left to inspect their laptop health and trust score.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

// Tab 4: Attack & Access Simulator
function SimulatorConsole() {
  const { theme, runScenario, scenarioRunning, lastScenarioResult } = useZtna();
  const isLight = theme === 'light';
  const scenarios = [
    {
      id: 'legitimate',
      title: '1. Normal Employee Access',
      subtitle: 'Healthy Laptop + Verified Finance User',
      icon: ShieldCheck,
      color: isLight ? '#15803d' : '#4ade80',
      description: 'Bob (Finance) opens company bank balances from a healthy, encrypted corporate laptop with antivirus running.',
      expected: 'Result: ALLOWED (High Trust). Firewall grants temporary pass to Finance Zone.'
    },
    {
      id: 'trust_decay',
      title: '2. Idle Session Trust Drop',
      subtitle: 'User Inactive for 35 Minutes',
      icon: Clock,
      color: isLight ? '#c2410c' : '#fdba74',
      description: 'Bob leaves his laptop idle for 35 minutes, then tries to send a wire transfer. Trust drops automatically over time.',
      expected: 'Result: MFA REQUIRED. High-risk money transfers paused until re-verified.'
    },
    {
      id: 'lateral_attack',
      title: '3. Sideways Database Hack',
      subtitle: 'Laptop → Direct Finance Database',
      icon: Network,
      color: isLight ? '#dc2626' : '#ef4444',
      description: 'An attacker hijacks a laptop and tries to bypass the app and connect directly to the Finance Database (Port 5432).',
      expected: 'Result: BLOCKED BY FIREWALL. Connection dropped and critical alert logged.'
    },
    {
      id: 'posture_degrade',
      title: '4. Antivirus Turned Off',
      subtitle: 'Device Becomes Unsafe Mid-Session',
      icon: Laptop,
      color: isLight ? '#ea580c' : '#f97316',
      description: 'Endpoint security detects that antivirus and device firewall were turned off or malware/rootkit appeared.',
      expected: 'Result: DEVICE ISOLATED. Trust drops sharply and active session ends immediately.'
    },
    {
      id: 'brute_force',
      title: '5. Password Guessing Flood',
      subtitle: '4 Rapid Failed Admin Logins',
      icon: Flame,
      color: isLight ? '#b91c1c' : '#ef4444',
      description: 'An outside attacker tries 4 wrong passwords rapidly against the Admin account.',
      expected: 'Result: IP BLOCKED. Account locked and attacker IP added to nftables blocklist.'
    },
    {
      id: 'impossible_travel',
      title: '6. Impossible Travel Alert',
      subtitle: 'US → Japan in 2 Minutes',
      icon: Globe,
      color: isLight ? '#d97706' : '#fb923c',
      description: 'User logs in from New York, then 2 minutes later another login comes from Tokyo, Japan.',
      expected: 'Result: BLOCKED / MFA REQUIRED. Trust drops by 50 points immediately.'
    }
  ];

  return (
    <div style={{ padding: '24px 28px' }}>
      <div className="glass-card" style={{ marginBottom: '22px', borderLeft: '4px solid var(--orange-primary)' }}>
        <h3 style={{ fontSize: '1rem', fontWeight: 700, color: 'var(--text-strong)', marginBottom: '4px' }}>
          1-Click Attack &amp; Access Simulator
        </h3>
        <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
          Test real cyberattacks and normal logins in one click. Watch the audit log, zone firewall map, and alerts update instantly.
        </p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '18px', marginBottom: '24px' }}>
        {scenarios.map(sc => {
          const Icon = sc.icon;
          return (
            <SpotlightCard
              key={sc.id}
              className="scenario-card"
              style={{
                padding: '20px',
                border: '1px solid var(--border-subtle)',
                borderTop: `3px solid ${sc.color}`
              }}
            >
              <div style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between', height: '100%' }}>
                <div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '10px' }}>
                    <div style={{
                      width: '40px',
                      height: '40px',
                      borderRadius: '10px',
                      background: `${sc.color}1a`,
                      color: sc.color,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center'
                    }}>
                      <Icon size={20} />
                    </div>
                    <div>
                      <h4 style={{ fontSize: '0.92rem', fontWeight: 700, color: 'var(--text-strong)' }}>{sc.title}</h4>
                      <span style={{ fontSize: '0.72rem', color: 'var(--text-dim)' }}>{sc.subtitle}</span>
                    </div>
                  </div>

                  <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginBottom: '12px', lineHeight: '1.45' }}>
                    {sc.description}
                  </p>

                  <div style={{
                    padding: '9px 11px',
                    background: 'var(--bg-inset)',
                    border: '1px solid var(--border-subtle)',
                    borderRadius: '8px',
                    fontSize: '0.72rem',
                    color: 'var(--text-muted)',
                    marginBottom: '16px'
                  }}>
                    <strong style={{ color: sc.color }}>What happens:</strong> {sc.expected}
                  </div>
                </div>

                <button
                  className="btn-primary"
                  onClick={() => runScenario(sc.id)}
                  disabled={scenarioRunning}
                  style={{
                    width: '100%',
                    justifyContent: 'center'
                  }}
                >
                  <Play size={14} />
                  <span>{scenarioRunning ? 'Running...' : 'Run Scenario'}</span>
                </button>
              </div>
            </SpotlightCard>
          );
        })}
      </div>

<<<<<<< HEAD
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
=======
      {lastScenarioResult && (
        <div className="glass-card tab-animate" style={{
          background: 'var(--bg-inset)',
          border: '1px solid var(--border-active)',
          padding: '20px'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px' }}>
            <span style={{ fontSize: '0.84rem', fontWeight: 700, color: 'var(--text-orange-accent)', display: 'flex', alignItems: 'center', gap: '6px' }}>
              <TerminalIcon size={16} /> Result Output
            </span>
            <span className="badge badge-orange">Completed</span>
>>>>>>> kaustubh
          </div>

          <pre className="font-mono" style={{
            fontSize: '0.78rem',
<<<<<<< HEAD
            color: isError ? '#fda4af' : '#34d399',
            background: 'rgba(0,0,0,0.4)',
=======
            color: 'var(--text-code)',
            background: 'var(--bg-code)',
>>>>>>> kaustubh
            padding: '14px',
            borderRadius: '8px',
            border: '1px solid var(--border-subtle)',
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
      <div className="glass-card" style={{ marginBottom: '22px', borderLeft: '4px solid var(--orange-primary)' }}>
        <h3 style={{ fontSize: '1rem', fontWeight: 700, color: 'var(--text-strong)', marginBottom: '4px' }}>
          Zero Trust Access Rules (Who Can Open What)
        </h3>
        <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
<<<<<<< HEAD
          Zero Trust replaces perimeter firewalls with fine-grained software policies. 
          Mandatory system policies are immutable/locked against deletion or weakening; custom policies require ADMIN trust ≥ 90 (POL-ADM-001 / POL-ADM-002).
=======
          Everything is locked by default. Each protected page or API checks the user's role, healthy laptop status, MFA check, and minimum Trust Score.
>>>>>>> kaustubh
        </p>
      </div>

      <div className="glass-card">
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '16px' }}>
          <div>
            <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: 'var(--text-strong)' }}>Active Security Rules</h4>
            <span style={{ fontSize: '0.72rem', color: 'var(--text-dim)' }}>Block-Unless-Allowed Policy Active</span>
          </div>

          <button className="btn-primary" onClick={openCreateModal}>
            <Plus size={14} />
            <span>Add New Rule</span>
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
                <th>Rule ID</th>
                <th>Protected Resource</th>
                <th>Network Zone</th>
                <th>Sensitivity</th>
<<<<<<< HEAD
                <th>Min Trust Score</th>
                <th>Required Roles</th>
                <th>Posture &amp; MFA</th>
                <th>Governance</th>
=======
                <th>Min Trust</th>
                <th>Allowed Roles</th>
                <th>Device &amp; MFA</th>
>>>>>>> kaustubh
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
<<<<<<< HEAD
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
=======
                  <td className="font-mono" style={{ fontWeight: 700, color: 'var(--text-orange)' }}>{p.id}</td>
                  <td className="font-mono" style={{ fontSize: '0.78rem', color: 'var(--text-strong)' }}>{p.resource}</td>
>>>>>>> kaustubh
                  <td>
                    <span style={{ fontSize: '0.72rem', color: 'var(--text-orange-accent)', fontWeight: 600 }}>
                      {p.zone}
                    </span>
                  </td>
                  <td>
                    <span style={{
                      fontSize: '0.7rem',
                      padding: '2px 8px',
                      borderRadius: '4px',
                      fontWeight: 700,
                      background: p.sensitivity === 'TOP_SECRET' ? 'var(--danger-chip-bg)' : p.sensitivity === 'CRITICAL' ? 'var(--orange-chip-bg)' : 'var(--bg-inset-soft)',
                      color: p.sensitivity === 'TOP_SECRET' ? 'var(--text-danger)' : p.sensitivity === 'CRITICAL' ? 'var(--text-orange)' : 'var(--text-orange-strong)'
                    }}>
                      {p.sensitivity}
                    </span>
                  </td>
                  <td>
                    <span style={{ fontWeight: 800, color: 'var(--text-safe)' }}>≥ {p.min_trust}</span>
                  </td>
                  <td>
                    <div style={{ display: 'flex', gap: '4px', flexWrap: 'wrap' }}>
<<<<<<< HEAD
                      {(p.required_roles || []).map(r => (
                        <span key={r} style={{ fontSize: '0.68rem', padding: '1px 6px', background: 'rgba(255,255,255,0.06)', borderRadius: '4px', color: 'var(--text-main)' }}>
=======
                      {p.required_roles.map(r => (
                        <span key={r} style={{ fontSize: '0.68rem', padding: '1px 6px', background: 'var(--orange-chip-bg)', borderRadius: '4px', color: 'var(--text-orange-strong)', fontWeight: 600 }}>
>>>>>>> kaustubh
                          {r}
                        </span>
                      ))}
                    </div>
                  </td>
                  <td>
                    <div style={{ display: 'flex', gap: '10px', fontSize: '0.72rem' }}>
                      <span style={{ color: p.require_compliant_device ? 'var(--text-safe)' : 'var(--text-dim)', fontWeight: 600 }}>
                        {p.require_compliant_device ? '✓ Healthy Device' : 'Any Device'}
                      </span>
                      <span style={{ color: p.require_mfa ? 'var(--text-orange-accent)' : 'var(--text-dim)', fontWeight: 600 }}>
                        {p.require_mfa ? '✓ MFA Required' : 'No MFA'}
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
          background: 'var(--bg-overlay)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 100
        }}>
<<<<<<< HEAD
          <div className="glass-card" style={{ width: '540px', maxWidth: '94vw', maxHeight: '90vh', overflowY: 'auto', background: '#0f141f', border: '1px solid var(--border-active)' }}>
            <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#fff', marginBottom: '14px' }}>
              {modalMode === 'edit' ? `Edit Custom Policy (${policyForm.id})` : 'Add Zero Trust ABAC Policy'}
=======
          <div className="glass-card tab-animate" style={{ width: '480px', background: 'var(--bg-modal)', border: '1px solid var(--border-active)' }}>
            <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: 'var(--text-strong)', marginBottom: '14px' }}>
              Create Access Rule
>>>>>>> kaustubh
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
<<<<<<< HEAD
                <label style={{ fontSize: '0.75rem', color: 'var(--text-dim)', display: 'block', marginBottom: '4px' }}>Resource URI (/api/...)</label>
                <input 
                  type="text" 
                  value={policyForm.resource}
                  onChange={e => setPolicyForm({ ...policyForm, resource: e.target.value })}
                  style={{ width: '100%', padding: '8px', background: '#07090e', border: '1px solid var(--border-subtle)', color: '#fff', borderRadius: '6px' }}
                  required
=======
                <label style={{ fontSize: '0.75rem', color: 'var(--text-orange-accent)', display: 'block', marginBottom: '4px', fontWeight: 600 }}>Resource Path</label>
                <input 
                  type="text" 
                  value={newPolicy.resource} 
                  onChange={e => setNewPolicy({ ...newPolicy, resource: e.target.value })}
                  style={{ width: '100%', padding: '8px', background: 'var(--bg-inset)', border: '1px solid var(--border-subtle)', color: 'var(--text-strong)', borderRadius: '8px' }}
>>>>>>> kaustubh
                />
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '10px' }}>
                <div>
                  <label style={{ fontSize: '0.75rem', color: 'var(--text-orange-accent)', display: 'block', marginBottom: '4px', fontWeight: 600 }}>Zone</label>
                  <select 
<<<<<<< HEAD
                    value={policyForm.zone}
                    onChange={e => setPolicyForm({ ...policyForm, zone: e.target.value })}
                    style={{ width: '100%', padding: '8px', background: '#07090e', border: '1px solid var(--border-subtle)', color: '#fff', borderRadius: '6px' }}
=======
                    value={newPolicy.zone} 
                    onChange={e => setNewPolicy({ ...newPolicy, zone: e.target.value })}
                    style={{ width: '100%', padding: '8px', background: 'var(--bg-inset)', border: '1px solid var(--border-subtle)', color: 'var(--text-strong)', borderRadius: '8px' }}
>>>>>>> kaustubh
                  >
                    {SUPPORTED_NETWORK_ZONES.map(z => (
                      <option key={z} value={z}>{z}</option>
                    ))}
                  </select>
                </div>

                <div>
<<<<<<< HEAD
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
=======
                  <label style={{ fontSize: '0.75rem', color: 'var(--text-orange-accent)', display: 'block', marginBottom: '4px', fontWeight: 600 }}>Min Trust Score</label>
                  <input 
                    type="number" 
                    value={newPolicy.min_trust} 
                    onChange={e => setNewPolicy({ ...newPolicy, min_trust: parseInt(e.target.value) })}
                    style={{ width: '100%', padding: '8px', background: 'var(--bg-inset)', border: '1px solid var(--border-subtle)', color: 'var(--text-strong)', borderRadius: '8px' }}
>>>>>>> kaustubh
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
                  Require Healthy Device
                </label>
                <label style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                  <input 
                    type="checkbox" 
                    checked={policyForm.require_mfa}
                    onChange={e => setPolicyForm({ ...policyForm, require_mfa: e.target.checked })}
                  />
                  Require MFA Check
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
<<<<<<< HEAD
                <button type="submit" className="btn-primary" disabled={submittingPolicy}>
                  {submittingPolicy ? 'Submitting...' : modalMode === 'edit' ? 'Save Policy Changes' : 'Deploy Policy'}
=======
                <button type="submit" className="btn-primary">
                  Save Rule
>>>>>>> kaustubh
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
<<<<<<< HEAD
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
=======
          <h3 style={{ fontSize: '1.15rem', fontWeight: 700, color: 'var(--text-strong)' }}>
            NIST SP 800-207 Zero Trust Security Scorecard
          </h3>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
            Report ID: <span className="font-mono" style={{ color: 'var(--text-orange-accent)', fontWeight: 600 }}>{report?.report_id}</span> • Generated: {report?.generated_at}
          </p>
>>>>>>> kaustubh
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
            <span>Print Report</span>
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
<<<<<<< HEAD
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
            <div className="kpi-value" style={{ color: '#34d399' }}>{report.overall_compliance_percentage}%</div>
            <div className="kpi-subtext" style={{ color: 'var(--text-emerald)' }}>{report.overall_rating || 'Backend Verified'}</div>
=======
        <SpotlightCard className="kpi-card">
          <div style={{ display: 'flex', alignItems: 'center', gap: '18px' }}>
            <CircularGauge
              value={report?.overall_compliance_percentage || 99}
              size={76}
              stroke={7}
              color="var(--orange-primary)"
              label={`${report?.overall_compliance_percentage || 99}%`}
            />
            <div>
              <div className="kpi-label">Compliance Score</div>
              <div className="kpi-value" style={{ color: 'var(--text-orange-accent)', fontSize: '1.3rem' }}>{report?.overall_rating}</div>
              <div className="kpi-subtext" style={{ color: 'var(--text-safe)' }}>Industry Standard Met</div>
            </div>
>>>>>>> kaustubh
          </div>
        </SpotlightCard>

        <SpotlightCard className="kpi-card">
          <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
            <div style={{ width: '50px', height: '50px', borderRadius: '12px', background: 'var(--orange-chip-bg)', border: '1px solid var(--orange-chip-border)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-orange)' }}>
              <Zap size={24} />
            </div>
            <div>
              <div className="kpi-label">Check Speed</div>
              <div className="kpi-value" style={{ color: 'var(--text-orange-accent)' }}>{report?.telemetry_summary?.avg_policy_evaluation_latency_ms} ms</div>
              <div className="kpi-subtext">Instant decision per request</div>
            </div>
          </div>
<<<<<<< HEAD
          <div>
            <div className="kpi-label">PDP Evaluation Latency</div>
            <div className="kpi-value" style={{ color: 'var(--text-cyan)' }}>
              {typeof evalLatency === 'number' ? `${evalLatency} ms` : 'N/A'}
            </div>
            <div className="kpi-subtext">
              {report.telemetry_summary?.total_requests_evaluated ?? 0} evaluated requests
            </div>
          </div>
        </div>
=======
        </SpotlightCard>
>>>>>>> kaustubh

        <SpotlightCard className="kpi-card">
          <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
            <div style={{ width: '50px', height: '50px', borderRadius: '12px', background: 'var(--orange-chip-bg)', border: '1px solid var(--orange-chip-border)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--text-orange-strong)' }}>
              <ShieldCheck size={24} />
            </div>
            <div>
              <div className="kpi-label">Rules Verified</div>
              <div className="kpi-value" style={{ color: 'var(--text-strong)' }}>7 / 7 Principles</div>
              <div className="kpi-subtext">All Zero Trust checks active</div>
            </div>
          </div>
<<<<<<< HEAD
          <div>
            <div className="kpi-label">Enforced Perimeters</div>
            <div className="kpi-value" style={{ color: '#fff' }}>{tenetsList.length} Tenets</div>
            <div className="kpi-subtext">{report.framework || 'NIST SP 800-207'}</div>
          </div>
        </div>
=======
        </SpotlightCard>
>>>>>>> kaustubh
      </div>

      <div className="glass-card">
        <h4 style={{ fontSize: '0.95rem', fontWeight: 700, color: 'var(--text-strong)', marginBottom: '14px' }}>
          Security Standards Checklist (NIST SP 800-207)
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
                <th>Principle #</th>
                <th>Security Rule</th>
                <th>How It Works</th>
                <th>Status</th>
                <th>Score</th>
              </tr>
            </thead>
            <tbody>
              {tenetsList.map(t => (
                <tr key={t.tenet_number}>
                  <td className="font-mono" style={{ fontWeight: 700, color: 'var(--text-orange)' }}>
                    Rule #{t.tenet_number}
                  </td>
                  <td style={{ fontWeight: 600, color: 'var(--text-strong)' }}>
                    {t.title}
                  </td>
                  <td style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                    {t.implementation}
                  </td>
                  <td>
                    <span className="badge badge-allow">
                      <CheckCircle2 size={12} /> {t.status}
                    </span>
                  </td>
                  <td>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', minWidth: '100px' }}>
                      <div style={{ flex: 1, height: '6px', background: 'var(--track-muted)', borderRadius: '999px', overflow: 'hidden' }}>
                        <div style={{ width: `${t.score}%`, height: '100%', background: 'linear-gradient(90deg, var(--orange-primary), var(--orange-light))', borderRadius: '999px' }} />
                      </div>
                      <span className="font-mono" style={{ fontWeight: 700, color: 'var(--text-orange-accent)', fontSize: '0.76rem' }}>
                        {t.score}%
                      </span>
                    </div>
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
      <div style={{ height: '100vh', background: 'var(--bg-primary)', display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '24px', backgroundImage: 'radial-gradient(circle at 50% 40%, var(--danger-chip-bg), transparent 60%)' }}>
        <div style={{ position: 'absolute', top: 20, right: 24 }}>
          <ThemeToggle />
        </div>
        <div className="glass-card tab-animate" style={{ background: 'var(--bg-surface-card)', border: '1.5px solid var(--status-danger)', boxShadow: '0 20px 50px -12px rgba(220,38,38,0.22)', padding: '40px', borderRadius: '16px', textAlign: 'center', maxWidth: '520px' }}>
          <div className="float-hero" style={{ width: '68px', height: '68px', borderRadius: '50%', background: 'var(--danger-chip-bg)', border: '1px solid var(--danger-chip-border)', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 18px' }}>
            <AlertOctagon size={34} color="var(--status-danger)" />
          </div>
          <span className="badge badge-quarantine" style={{ marginBottom: '12px' }}>SECURITY LOCKDOWN</span>
          <h2 style={{ color: 'var(--text-danger)', fontSize: '1.85rem', marginBottom: '10px', letterSpacing: '-0.02em' }}>ACCESS BLOCKED</h2>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.92rem', marginBottom: '20px' }}>
            ZTNA Sentinel detected suspicious activity and ended your session to keep company money safe.
          </p>
          <div className="font-mono" style={{ padding: '14px', background: 'var(--bg-inset)', border: '1px solid var(--danger-chip-border)', borderRadius: '10px', color: 'var(--text-danger)', fontSize: '0.82rem', marginBottom: '26px', lineHeight: 1.5 }}>
            Reason: {sessionReason}
          </div>
          <div style={{ display: 'flex', gap: '12px', justifyContent: 'center' }}>
            <button className="btn-danger" onClick={() => setSessionTerminated(false)}>
              Back to Sign In
            </button>
            <button className="btn-primary" onClick={onSwitchView}>
              See Security Logs →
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
        background: 'var(--bg-primary)',
        backgroundImage: 'var(--bg-ambient)',
        backgroundSize: '100% 100%, 100% 100%, 100% 100%, 42px 42px, 42px 42px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        padding: '20px'
      }}>
        <div style={{ position: 'absolute', top: 20, right: 24, display: 'flex', gap: '10px', alignItems: 'center' }}>
          <ThemeToggle />
          <button className="btn-secondary" onClick={onSwitchView} style={{ borderColor: 'var(--border-active)', color: 'var(--text-orange-accent)' }}>
            <Activity size={13} /> Open Security Command Center
          </button>
        </div>
        <SpotlightCard style={{ width: '430px', padding: '36px 34px', borderColor: 'var(--border-medium)' }}>
          <div style={{ textAlign: 'center', marginBottom: '24px' }}>
            <div className="float-hero" style={{ width: '58px', height: '58px', background: 'var(--btn-primary-bg)', borderRadius: '16px', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 14px', boxShadow: 'var(--btn-primary-shadow)' }}>
              <Database size={28} color="var(--text-btn-primary)" />
            </div>
            <h2 style={{ color: 'var(--text-strong)', fontSize: '1.48rem', fontWeight: 700 }}>Global Trust Bank</h2>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.82rem', marginTop: '4px' }}>Employee Treasury Portal • Protected by ZTNA Sentinel</p>
          </div>

          <div style={{ marginBottom: '16px' }}>
            <div style={{ fontSize: '0.7rem', color: 'var(--text-orange-accent)', textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: '6px', fontWeight: 700 }}>1-Click Sample Accounts</div>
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
                  style={{ flex: 1, justifyContent: 'center', padding: '6px', fontSize: '0.69rem' }}
                >
                  {acc.label}
                </button>
              ))}
            </div>
          </div>

          <form onSubmit={handleLogin}>
            <div style={{ marginBottom: '14px' }}>
              <label style={{ display: 'block', color: 'var(--text-dim)', fontSize: '0.76rem', marginBottom: '5px', fontWeight: 600 }}>Username</label>
              <input type="text" value={username} onChange={e => setUsername(e.target.value)} style={{ width: '100%', padding: '11px 12px', background: 'var(--bg-inset)', border: '1px solid var(--border-subtle)', borderRadius: '8px', color: 'var(--text-strong)', fontSize: '0.88rem' }} />
            </div>
            <div style={{ marginBottom: '20px' }}>
              <label style={{ display: 'block', color: 'var(--text-dim)', fontSize: '0.76rem', marginBottom: '5px', fontWeight: 600 }}>Password</label>
              <input type="password" value={password} onChange={e => setPassword(e.target.value)} style={{ width: '100%', padding: '11px 12px', background: 'var(--bg-inset)', border: '1px solid var(--border-subtle)', borderRadius: '8px', color: 'var(--text-strong)', fontSize: '0.88rem' }} />
            </div>
            {loginError && <div className="badge badge-deny" style={{ width: '100%', justifyContent: 'center', padding: '8px', marginBottom: '14px' }}>{loginError}</div>}
            <button type="submit" className="btn-primary" style={{ width: '100%', justifyContent: 'center', padding: '11px', fontSize: '0.92rem' }}>
              <Lock size={15} /> <span>Sign In Safely</span>
            </button>
          </form>
          
          <div style={{ marginTop: '18px', textAlign: 'center', fontSize: '0.72rem', color: 'var(--text-dim)', lineHeight: '1.6' }}>
            Device IP Address: <span className="font-mono" style={{ color: 'var(--text-orange-accent)', fontWeight: 600 }}>{clientIp}</span>
          </div>
        </SpotlightCard>
      </div>
    );
  }

  return (
    <div style={{ height: '100vh', background: 'var(--bg-primary)', display: 'flex', flexDirection: 'column', color: 'var(--text-main)' }}>
      <header className="topbar" style={{ padding: '0 28px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <div style={{ width: '34px', height: '34px', borderRadius: '8px', background: 'var(--btn-primary-bg)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <Database size={18} color="var(--text-btn-primary)" />
          </div>
          <div>
            <h1 style={{ color: 'var(--text-strong)', fontSize: '1.05rem', fontWeight: 700, margin: 0 }}>Global Trust Bank</h1>
            <div style={{ fontSize: '0.68rem', color: 'var(--text-dim)' }}>Finance Zone (10.0.4.0/24) • Protected Network</div>
          </div>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <div className="live-badge">
            <div className="live-pulse" />
            <span>SESSION PROTECTED</span>
          </div>
          <ThemeToggle />
          <button className="btn-secondary" onClick={() => setToken(null)}>Sign Out</button>
          <button className="btn-primary" onClick={onSwitchView}>Security Center →</button>
        </div>
      </header>
      
      <div style={{ display: 'flex', flex: 1, overflow: 'hidden' }}>
        <div style={{ flex: 1, padding: '32px 36px', overflowY: 'auto' }} className="main-content tab-animate">
          <div style={{ marginBottom: '26px' }}>
            <h2 style={{ color: 'var(--text-strong)', fontSize: '1.75rem', marginBottom: '4px', fontWeight: 700 }}>Welcome back, {username}</h2>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.88rem' }}>Company Finance Dashboard • Your IP: <span className="font-mono" style={{ color: 'var(--text-orange-accent)', fontWeight: 600 }}>{clientIp}</span></p>
          </div>
          
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '18px', marginBottom: '28px' }}>
            <SpotlightCard className="kpi-card">
              <div>
                <div className="kpi-label">Main Account</div>
                <div className="kpi-value" style={{ fontSize: '1.85rem' }}>$14,250,000</div>
                <div className="kpi-subtext" style={{ color: 'var(--text-safe)' }}>Verified Balance</div>
              </div>
            </SpotlightCard>
            <SpotlightCard className="kpi-card">
              <div>
                <div className="kpi-label">Payroll Fund</div>
                <div className="kpi-value" style={{ fontSize: '1.85rem' }}>$3,500,000</div>
                <div className="kpi-subtext">Escrow Reserve</div>
              </div>
            </SpotlightCard>
            <SpotlightCard className="kpi-card">
              <div>
                <div className="kpi-label">Annual Yield</div>
                <div className="kpi-value" style={{ color: 'var(--text-orange-accent)', fontSize: '1.85rem' }}>+4.2%</div>
                <div className="kpi-subtext">Treasury Growth</div>
              </div>
            </SpotlightCard>
          </div>
          
          <div className="glass-card" style={{ padding: '24px' }}>
            <h3 style={{ color: 'var(--text-strong)', fontSize: '1.1rem', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <ShieldCheck size={18} color="var(--orange-primary)" /> Send Wire Transfer
            </h3>
            <div style={{ display: 'flex', gap: '14px', alignItems: 'flex-end', flexWrap: 'wrap' }}>
              <div style={{ flex: 1, minWidth: '180px' }}>
                <label style={{ display: 'block', color: 'var(--text-orange-accent)', fontSize: '0.76rem', marginBottom: '6px', fontWeight: 600 }}>Recipient</label>
                <input type="text" defaultValue="Federal Reserve" style={{ width: '100%', padding: '10px 12px', background: 'var(--bg-inset)', border: '1px solid var(--border-subtle)', borderRadius: '8px', color: 'var(--text-strong)' }} />
              </div>
              <div style={{ flex: 1, minWidth: '160px' }}>
                <label style={{ display: 'block', color: 'var(--text-orange-accent)', fontSize: '0.76rem', marginBottom: '6px', fontWeight: 600 }}>Amount</label>
                <input type="text" defaultValue="$500,000.00" style={{ width: '100%', padding: '10px 12px', background: 'var(--bg-inset)', border: '1px solid var(--border-subtle)', borderRadius: '8px', color: 'var(--text-strong)', fontFamily: 'var(--font-mono)' }} />
              </div>
              <button className="btn-primary" onClick={handleTransfer} style={{ height: '41px', padding: '0 22px' }}>
                Send Money
              </button>
            </div>
            <p style={{ fontSize: '0.74rem', color: 'var(--text-dim)', marginTop: '12px' }}>* Requires Trust Score &ge; 88, healthy laptop status, and active firewall pass.</p>
          </div>
        </div>
<<<<<<< HEAD

        {/* Read-Only Zero Trust Enforcement Notice (Simulator Controls Restricted to SOC Admin) */}
        <div style={{ width: '350px', background: 'rgba(10,15,28,0.92)', borderLeft: '1px solid var(--border-subtle)', padding: '24px', color: '#fff', display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <h3 style={{ fontSize: '1.05rem', margin: 0, display: 'flex', alignItems: 'center', gap: '8px', color: '#38bdf8' }}>
            <ShieldCheck size={18} /> Zero Trust Session Guard
          </h3>
          <p style={{ fontSize: '0.82rem', color: 'var(--text-muted)', lineHeight: '1.5', margin: 0 }}>
            Continuous posture, network-zone, and trust enforcement is active on this Client Portal session.
          </p>
          <div style={{ padding: '12px', background: 'rgba(15, 23, 42, 0.75)', border: '1px solid var(--border-subtle)', borderRadius: '8px', fontSize: '0.78rem', color: 'var(--text-dim)', lineHeight: '1.5' }}>
            Attack scenario simulations require an authenticated <strong style={{ color: '#fff' }}>SOC Admin</strong> session with MFA verified (<span style={{ fontFamily: 'monospace', color: '#38bdf8' }}>POL-SIM-001</span>) and cannot be triggered from Finance client sessions.
=======
        
        {/* Live Threat Testing Panel */}
        <div style={{ width: '350px', background: 'var(--bg-surface)', borderLeft: '1px solid var(--border-subtle)', padding: '24px', color: 'var(--text-strong)', display: 'flex', flexDirection: 'column' }}>
          <h3 style={{ fontSize: '1.05rem', marginBottom: '10px', display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--text-orange)' }}>
            <Flame size={18} /> Try Simulated Attacks
          </h3>
          <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', marginBottom: '20px', lineHeight: '1.45' }}>
            Click below to simulate suspicious activity. ZTNA Sentinel &amp; the <code style={{ color: 'var(--text-orange-accent)' }}>nftables</code> firewall will block threats immediately.
          </p>
          
          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            <button className="scenario-card" onClick={() => triggerAttack('impossible_travel')} style={{ padding: '14px', background: 'var(--orange-chip-bg)', border: '1px solid var(--orange-chip-border)', borderRadius: '10px', color: 'var(--text-orange-strong)', cursor: 'pointer', textAlign: 'left', display: 'flex', flexDirection: 'column', gap: '4px' }}>
              <span style={{ fontWeight: 700, fontSize: '0.88rem' }}>Test Impossible Travel</span>
              <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>Simulates a sudden login from Japan 2m after US login.</span>
            </button>
            
            <button className="scenario-card" onClick={() => triggerAttack('posture_degrade')} style={{ padding: '14px', background: 'var(--danger-chip-bg)', border: '1px solid var(--danger-chip-border)', borderRadius: '10px', color: 'var(--text-danger)', cursor: 'pointer', textAlign: 'left', display: 'flex', flexDirection: 'column', gap: '4px' }}>
              <span style={{ fontWeight: 700, fontSize: '0.88rem' }}>Turn Off Antivirus</span>
              <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>Drops device safety and kicks out the session instantly.</span>
            </button>
            
            <button className="scenario-card" onClick={() => triggerAttack('lateral_attack')} style={{ padding: '14px', background: 'var(--bg-inset)', border: '1px solid var(--border-medium)', borderRadius: '10px', color: 'var(--text-orange-accent)', cursor: 'pointer', textAlign: 'left', display: 'flex', flexDirection: 'column', gap: '4px' }}>
              <span style={{ fontWeight: 700, fontSize: '0.88rem' }}>Try Database Break-In</span>
              <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>Attempts direct port 5432 access without a firewall pass.</span>
            </button>
>>>>>>> kaustubh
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
<<<<<<< HEAD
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

function SocDashboardPortal({ activeTab, setActiveTab, onSwitchView, onBackLanding, theme, setTheme }) {
  const { isSocAuthenticated, endpointErrors } = useZtna();

  if (!isSocAuthenticated) {
    return <SocAdminAuthGate onBackLanding={onBackLanding} onOpenBank={onSwitchView} />;
  }

  const activeEndpointErrors = Object.entries(endpointErrors || {});
=======
function App() {
  const [activeTab, setActiveTab] = useState('overview');
  const [viewMode, setViewMode] = useState('landing'); // 'landing', 'soc', 'bank'
>>>>>>> kaustubh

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
        <Topbar activeTab={activeTab} onSwitchView={onSwitchView} theme={theme} setTheme={setTheme} />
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
        <div key={activeTab} className="tab-animate">
          {renderTabContent()}
        </div>
      </main>
    </div>
  );
}

function App() {
  const [activeTab, setActiveTab] = useState('overview');
  const [viewMode, setViewMode] = useState('landing'); // 'landing', 'soc', 'bank'
  const [theme, setTheme] = useState('cyan');

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
  }, [theme]);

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
        backgroundColor: 'var(--bg-primary)',
        backgroundImage: 'var(--bg-landing-grid)',
        backgroundSize: '100% 100%, 100% 100%, 42px 42px, 42px 42px',
        overflow: 'hidden',
        gap: '34px',
        padding: '24px'
      }}>
        {/* Top-Right Theme Switcher */}
        <div style={{ position: 'absolute', top: 22, right: 26, zIndex: 5 }}>
          <ThemeToggle />
        </div>

        {/* Ambient Orange Cyber Orbs */}
        <div className="orb-ambient" style={{ position: 'absolute', width: '440px', height: '440px', borderRadius: '50%', background: 'radial-gradient(circle, var(--orange-glow), transparent 70%)', top: '-110px', left: '10%', pointerEvents: 'none' }} />
        <div className="orb-ambient" style={{ position: 'absolute', width: '480px', height: '480px', borderRadius: '50%', background: 'radial-gradient(circle, var(--orange-glow-soft), transparent 70%)', bottom: '-130px', right: '8%', animationDelay: '-4s', pointerEvents: 'none' }} />

        <div style={{ textAlign: 'center', position: 'relative', zIndex: 2 }} className="tab-animate">
          <div style={{ position: 'relative', width: '98px', height: '98px', margin: '0 auto 20px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <div className="orbit-ring" style={{ position: 'absolute', inset: 0, borderRadius: '50%', border: '1.5px dashed var(--border-active)' }} />
            <div className="float-hero" style={{ width: '70px', height: '70px', borderRadius: '18px', background: 'var(--bg-surface-elevated)', border: '1px solid var(--border-active)', display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 10px 30px -6px var(--orange-glow)' }}>
              <ShieldCheck size={36} color="var(--text-orange-accent)" />
            </div>
          </div>

          <div className="live-badge" style={{ display: 'inline-flex', marginBottom: '14px' }}>
            <div className="live-pulse" />
            <span>ZERO TRUST SECURITY • 5 LOCKED NETWORK ZONES • LINUX FIREWALL</span>
          </div>

          <h1 style={{ color: 'var(--text-strong)', fontSize: '2.8rem', marginBottom: '10px', letterSpacing: '-0.03em', fontWeight: 700 }}>
            ZTNA <span style={{ background: 'var(--btn-primary-bg)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>Sentinel</span> Control Plane
          </h1>
          <p style={{ color: 'var(--text-muted)', fontSize: '1.05rem', maxWidth: '640px', margin: '0 auto' }}>
            Verify every user, inspect every laptop, and stop attackers from moving sideways across your network.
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
              background: 'var(--bg-portal-a)',
              border: '1px solid var(--border-medium)',
              borderRadius: '18px',
              color: 'var(--text-strong)',
              cursor: 'pointer',
              width: '340px'
            }}
          >
            <div style={{ width: '58px', height: '58px', borderRadius: '14px', background: 'var(--orange-chip-bg)', border: '1px solid var(--orange-chip-border)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <Database size={30} color="var(--text-orange-accent)" />
            </div>
            <span style={{ fontSize: '1.35rem', fontWeight: 700, fontFamily: 'var(--font-display)' }}>Employee Bank App</span>
            <span style={{ fontSize: '0.84rem', color: 'var(--text-muted)', textAlign: 'center', lineHeight: 1.5 }}>
              Sign into the protected banking portal and test how Zero Trust blocks hackers and unsafe devices in real time.
            </span>
            <span className="badge badge-orange" style={{ marginTop: '4px' }}>Open Bank App →</span>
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
              background: 'var(--bg-portal-b)',
              border: '1px solid var(--border-active)',
              borderRadius: '18px',
              color: 'var(--text-strong)',
              cursor: 'pointer',
              width: '340px'
            }}
          >
            <div style={{ width: '58px', height: '58px', borderRadius: '14px', background: 'var(--orange-chip-bg)', border: '1px solid var(--border-active)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <Activity size={30} color="var(--orange-primary)" />
            </div>
            <span style={{ fontSize: '1.35rem', fontWeight: 700, fontFamily: 'var(--font-display)' }}>Security Command Center</span>
            <span style={{ fontSize: '0.84rem', color: 'var(--text-muted)', textAlign: 'center', lineHeight: 1.5 }}>
              Watch live animated zone routing, Linux nftables firewall rules, active users, and instant threat alerts.
            </span>
            <span className="badge badge-orange" style={{ marginTop: '4px' }}>Open Security Center →</span>
          </button>
        </div>
      </div>
    );
  }

<<<<<<< HEAD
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
          theme={theme}
          setTheme={setTheme}
        />
      )}
    </ZtnaProvider>
=======
  if (viewMode === 'bank') {
    return <DemoBankApp onSwitchView={() => setViewMode('soc')} />;
  }

  return (
    <div className="app-container">
      <Sidebar activeTab={activeTab} setActiveTab={setActiveTab} />
      <main className="main-content">
        <Topbar activeTab={activeTab} onSwitchView={() => setViewMode('bank')} />
        <div key={activeTab} className="tab-animate">
          {renderTabContent()}
        </div>
      </main>
    </div>
>>>>>>> kaustubh
  );
}

// Render Root
const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
  <ZtnaProvider>
    <App />
  </ZtnaProvider>
);
