import { sleep } from 'k6';
import encoding from 'k6/encoding';
import exec from 'k6/execution';
import http from 'k6/http';
import { Counter } from 'k6/metrics';

const pollIntervalMs = 5_000;
const readyDeadlineMs = 300_000;
const httpTimeoutMs = 5_000;
const uuid = /^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/;
const api = __ENV.T39_API || 'http://127.0.0.1:18080';
const fixture = JSON.parse(open(__ENV.T39_MANIFEST || './.env.mass50-manifest.json'));
const sessionId = fixture.session_id;
const token = __ENV.T39_TOKEN;
const tokenEndpoint = __ENV.T39_TOKEN_ENDPOINT;
const tokenNonce = __ENV.T39_TOKEN_NONCE;
const runId = __ENV.T39_RUN_ID;
const requests = positiveInteger('T39_REQUESTS', 60);
const arrivalSeconds = positiveInteger('T39_ARRIVAL_SECONDS', 60);
const vus = positiveInteger('T39_VUS', requests);
const excessIterations = new Counter('t39_excess_iterations');
let credential;

if (!/^https?:\/\/(?:127\.0\.0\.1|localhost|\[::1\])(?::[0-9]+)?$/.test(api)) {
  throw new Error('T39_API deve ser uma origem HTTP(S) de loopback');
}
if (fixture.fixture_version !== 'argos-t48-mass50-v1' || !uuid.test(sessionId) ||
    fixture.counts?.participants !== 50 || fixture.counts?.events !== 280 ||
    fixture.counts?.jpegs !== 80) {
  throw new Error('T39_MANIFEST deve apontar para o manifesto da massa T48 de 50 participantes');
}
if (!/^[A-Za-z0-9][A-Za-z0-9._-]{0,99}$/.test(runId || '')) {
  throw new Error('Defina T39_RUN_ID com um identificador de tentativa');
}
if (tokenEndpoint && (!/^http:\/\/127\.0\.0\.1:[0-9]+\/token$/.test(tokenEndpoint) || !tokenNonce)) {
  throw new Error('O provedor local de token precisa de loopback e de uma chave efêmera');
}

export const options = {
  throw: false,
  systemTags: ['status', 'method', 'name', 'scenario', 'expected_response', 'error_code'],
  scenarios: {
    reports: {
      executor: 'constant-arrival-rate',
      rate: requests,
      timeUnit: `${arrivalSeconds}s`,
      duration: `${arrivalSeconds}s`,
      preAllocatedVUs: vus,
      gracefulStop: '305s',
    },
  },
};

function validateCredential(accessToken) {
  let claims;
  try {
    const parts = (accessToken || '').split('.');
    if (parts.length !== 3) throw new Error();
    claims = JSON.parse(encoding.b64decode(parts[1], 'rawurl', 's'));
  } catch {
    throw new Error('Forneça T39_TOKEN com o access token do professor obtido por PKCE');
  }
  if (claims.azp !== 'argos-dashboard' || claims.iss !== __ENV.T39_ISSUER ||
      !claims.iss?.endsWith('/realms/argos-dev') ||
      !claims.realm_access?.roles?.includes('professor') || !Number.isFinite(claims.exp) ||
      claims.exp * 1_000 <= Date.now()) {
    throw new Error('Confira emissor argos-dev, client argos-dashboard, papel professor e validade do token');
  }
  return { accessToken, expiresAt: claims.exp * 1_000 };
}

export function setup() {
  const initial = validateCredential(token);
  const requiredMs = tokenEndpoint ? 15_000 : arrivalSeconds * 1_000 + readyDeadlineMs;
  if (initial.expiresAt <= Date.now() + requiredMs) {
    throw new Error('O token inicial não cobre a janela necessária. Use a renovação local aprovada.');
  }
  return initial;
}

export default function (initial) {
  const iteration = exec.scenario.iterationInTest;
  // O executor pode iniciar uma iteração no limite temporal. O lote tem tamanho fixo.
  if (iteration >= requests) {
    excessIterations.add(1);
    return;
  }
  credential ??= initial;
  const startedAt = Date.now();
  const deadline = startedAt + readyDeadlineMs;
  const created = exchange(iteration, 'create', `${api}/api/v1/sessions/${sessionId}/reports`, {
    body: '{"type":"general"}',
    startedAt,
    timeoutMs: httpTimeoutMs,
  });
  if (!created.valid) {
    recordOutcome(iteration, created.id, startedAt, Date.now(), 'create_error');
    return;
  }

  const url = `${api}/api/v1/reports/${created.id}`;
  let next = startedAt + pollIntervalMs;
  while (next < deadline) {
    const waitMs = next - Date.now();
    if (waitMs > 0) sleep(waitMs / 1_000);
    const pollStartedAt = Date.now();
    if (pollStartedAt >= deadline) break;

    const poll = exchange(iteration, 'poll', url, {
      id: created.id,
      startedAt: pollStartedAt,
      timeoutMs: Math.min(httpTimeoutMs, deadline - pollStartedAt),
    });
    if (poll.valid && poll.receivedAt <= deadline && ['ready', 'failed'].includes(poll.state)) {
      recordOutcome(iteration, created.id, startedAt, poll.receivedAt, poll.state);
      return;
    }
    // Mantenha a grade original e pule horários que passaram durante uma consulta lenta.
    const elapsed = Date.now() - startedAt;
    next = Math.max(next + pollIntervalMs,
      startedAt + Math.ceil(elapsed / pollIntervalMs) * pollIntervalMs);
  }

  const remainingMs = deadline - Date.now();
  if (remainingMs > 0) sleep(remainingMs / 1_000);
  recordOutcome(iteration, created.id, startedAt, Date.now(), 'timeout');
}

function exchange(iteration, operation, url, request) {
  const create = operation === 'create';
  const expectedStatus = create ? 202 : 200;
  if (tokenEndpoint && credential.expiresAt - Date.now() <= 15_000) {
    try {
      const renewal = http.get(tokenEndpoint, {
        headers: { 'X-T39-Nonce': tokenNonce }, redirects: 0, timeout: 2_000,
        tags: { name: 'T39 renovação local do token' },
      });
      if (renewal.status !== 200) throw new Error();
      credential = validateCredential(renewal.json().access_token);
    } catch {
      const receivedAt = Date.now();
      log({ event: 'http', iteration, operation, report_id: request.id ?? null,
        started_ms: request.startedAt, received_ms: receivedAt, status: 0,
        elapsed_ms: receivedAt - request.startedAt, error: 'token_refresh_error' });
      return { id: request.id ?? null, receivedAt, valid: false };
    }
  }
  const apiStartedAt = Date.now();
  const timeoutMs = request.timeoutMs - (apiStartedAt - request.startedAt);
  if (timeoutMs <= 0) return { id: request.id ?? null, valid: false };
  const parameters = {
    headers: { Authorization: `Bearer ${credential.accessToken}`, 'Content-Type': 'application/json' },
    redirects: 0,
    responseCallback: http.expectedStatuses(expectedStatus),
    tags: { name: create ? 'POST /api/v1/sessions/:id/reports' : 'GET /api/v1/reports/:id' },
    timeout: timeoutMs,
  };
  const response = create ? http.post(url, request.body, parameters) : http.get(url, parameters);
  const receivedAt = Date.now();
  let payload;
  if (response.status === expectedStatus) {
    try {
      payload = response.json();
    } catch {
      // O evento abaixo registra a violação de contrato sem armazenar a resposta.
    }
  }
  const id = request.id || (typeof payload?.id === 'string' && uuid.test(payload.id) ? payload.id : null);
  const state = ['pending', 'processing', 'ready', 'failed'].includes(payload?.status) ? payload.status : null;
  const generatedAt = /^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,9})?Z$/.test(payload?.generated_at)
    ? payload.generated_at : null;
  const valid = id !== null && id === payload?.id && payload.session_id === sessionId &&
    payload.type === 'general' && (create
      ? state === 'pending' && response.headers.Location === `/api/v1/reports/${id}`
      : state !== null && (state !== 'ready' || generatedAt !== null));

  log({ event: 'http', iteration, operation, report_id: id, state, generated_at: generatedAt,
    started_ms: apiStartedAt, received_ms: receivedAt, status: response.status,
    duration_ms: response.timings.duration, elapsed_ms: receivedAt - apiStartedAt,
    error: valid ? null : response.status === expectedStatus ? 'invalid_response' : 'http_error' });
  return { id, state, receivedAt, valid };
}

function recordOutcome(iteration, id, startedAt, finishedAt, result) {
  log({ event: 'outcome', iteration, report_id: id, started_ms: startedAt,
    finished_ms: finishedAt, elapsed_ms: finishedAt - startedAt, result });
}

function log(fields) {
  console.log(JSON.stringify({ run_id: runId, ...fields }));
}

function positiveInteger(name, fallback) {
  const value = Number(__ENV[name] ?? fallback);
  if (!Number.isSafeInteger(value) || value <= 0) throw new Error(`${name} deve ser inteiro positivo`);
  return value;
}

export function handleSummary(data) {
  const skipped = data.metrics.t39_excess_iterations?.values.count ?? 0;
  const summary = {
    run_id: runId,
    planned: requests,
    arrival_seconds: arrivalSeconds,
    preallocated_vus: vus,
    completed_iterations: (data.metrics.iterations?.values.count ?? 0) - skipped,
    skipped_after_planned: skipped,
    dropped_iterations: data.metrics.dropped_iterations?.values.count ?? 0,
  };
  return { [__ENV.T39_SUMMARY || 'stdout']: `${JSON.stringify(summary)}\n` };
}
