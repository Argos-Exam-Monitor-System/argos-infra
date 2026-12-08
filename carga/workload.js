import http from 'k6/http';
import { sleep } from 'k6';
import exec from 'k6/execution';
import crypto from 'k6/crypto';
import { Trend } from 'k6/metrics';
import { chainBatch, commitBatch, emptyChain } from './hmac.js';
import { slots, uuid, validatePlan } from './plan.js';

const input = __ENV.T38_INPUT ? validatePlan(JSON.parse(open(__ENV.T38_INPUT))) : null;
const jpeg = open('./synthetic.jpg', 'b');
const jpegHash = crypto.sha256(jpeg, 'hex');
const durations = Object.fromEntries(
  ['heartbeat', 'events', 'async_probe', 'evidence_upload', 'report_request']
    .map(name => [name, new Trend(name + '_http_ms', true)]),
);
export const options = {
  maxRedirects: 0,
  hosts: { localhost: '127.0.0.1' },
  discardResponseBodies: true,
  summaryTrendStats: ['count', 'min', 'med', 'p(95)', 'p(99)', 'max'],
  scenarios: input ? {
    t38: {
      executor: 'per-vu-iterations',
      vus: input.phase === 'reports' ? 51 : input.clients.length,
      iterations: 1,
      maxDuration: (input.phase === 'reports' ? 45 : input.seconds + 90) + 's',
      gracefulStop: '0s',
      exec: input.phase === 'reports' ? 'reports' : 'clients',
    },
  } : {},
};

function emit(kind, fields) {
  console.log(JSON.stringify({ kind, ...fields }));
}

function json(response) {
  try {
    return response.json();
  } catch (_) {
    return {};
  }
}

function request(method, path, token, body, operation, timeout = '5s') {
  const response = http.request(method, input.api + '/api/v1/' + path,
    body == null ? null : JSON.stringify(body), {
      headers: { Authorization: 'Bearer ' + token, 'Content-Type': 'application/json' },
      redirects: 0, responseType: 'text', timeout, tags: { name: operation },
    });
  durations[operation].add(response.timings.duration);
  return response;
}

function waitUntil(at) {
  const remaining = at - Date.now();
  if (remaining > 0) sleep(remaining / 1000);
}

function heartbeat(client, state) {
  const response = request('POST', 'connections/' + client.connection + '/heartbeat', client.token, {
    last_sequence: state.sequence, blacklist_version: state.blacklistVersion,
    has_credentials: Boolean(state.key),
  }, 'heartbeat', '2s');
  const body = json(response);
  if (response.status === 200 && body.hmac_key) {
    state.key = body.hmac_key;
    state.previous = emptyChain;
  }
  if (response.status === 200 && Number.isInteger(body.blacklist_version)) {
    state.blacklistVersion = body.blacklist_version;
    state.proof = body.proof_token;
  }
  const accepted = response.status === 200 && body.session_status === 'in_progress' &&
    body.participation_status === 'approved' && state.key && state.proof && Date.parse(body.server_time);
  if (!accepted) emit('operation_error', { op: 'heartbeat', status: response.status });
  return accepted ? body.server_time : null;
}

function eventId() {
  return globalThis.crypto.randomUUID();
}

function makeEvents(index, position, size, alert) {
  const records = Array.from({ length: size - Number(alert) }, (_, i) => ({
    type: 'window_focus_changed', classification: 'record',
    data: { window_title: 'Avaliação sintética ' + (index + 1) + '/' + (position + i) },
  }));
  if (alert) {
    records.unshift({
      type: 'process_started', classification: 'alert', blacklist_item: input.catalog.name,
      data: { name: input.catalog.executable },
      evidence_id: eventId(), evidence_sha256: jpegHash,
    });
  }
  return records;
}

function asyncProbe(client, events, acknowledged) {
  const started = Date.now();
  const response = request('GET', 'sessions/' + client.session +
    '/events?size=200&participation_id=' + client.participation,
  input.probeToken, null, 'async_probe', '1s');
  const rows = json(response).items;
  if (response.status === 200 && Array.isArray(rows)) {
    emit('async_probe', {
      started, checked: Date.now(), acknowledged,
      absent: events.filter(event => !rows.some(row => row.id === event.id)).map(event => event.id),
    });
  }
}

function prepareBatch(state, specs, probe) {
  const occurred = new Date(Date.now() + state.clockOffset).toISOString().replace(/\.\d{3}Z$/, 'Z');
  const events = chainBatch(state, specs, eventId, occurred);
  return {
    events, probe,
    rows: events.map(event => ({
      id: event.id, sequence: event.sequence, type: event.type, classification: event.classification,
      ...(event.evidence_id ? { evidence: event.evidence_id, sha256: event.evidence_sha256 } : {}),
    })),
  };
}

function submit(client, state, batch, attempt) {
  const sent = Date.now();
  emit('event_send', { index: client.index, sent, attempt, rows: batch.rows });
  const response = request('POST', 'connections/' + client.connection + '/events',
    client.token, { events: batch.events }, 'events', '3s');
  const acknowledged = Date.now();
  const value = json(response);
  const accepted = response.status === 202 && value.accepted === batch.events.length;
  emit('event_ack', { index: client.index, ids: batch.rows.map(event => event.id), attempt,
    acknowledged, status: response.status, accepted,
    received: Number.isFinite(Date.parse(value.received_at)) ? Date.parse(value.received_at) : null });
  if (accepted) {
    commitBatch(state, batch.events);
    if (batch.probe) asyncProbe(client, batch.events, acknowledged);
    return { accepted, evidence: batch.events[0].evidence_id };
  }
  if (attempt === 1 && (response.status === 0 || response.status === 429 || response.status >= 500)) {
    const backoff = Number(response.headers['Retry-After']);
    const fallback = response.status === 429 ? 5 : response.status === 503 ? 10 : 0.5;
    return { accepted, retryAt: acknowledged + 1000 * (backoff > 0 ? backoff : fallback) };
  }
  return { accepted };
}

function upload(client, state, evidence, attempt) {
  const result = http.post(input.evidence + '/evidence/' + evidence, jpeg, {
    headers: {
      Authorization: 'Bearer ' + state.proof, 'Content-Type': 'image/jpeg', 'X-Argos-Sha256': jpegHash,
    },
    redirects: 0, responseType: 'text', timeout: '7s', tags: { name: 'evidence_upload' },
  });
  durations.evidence_upload.add(result.timings.duration);
  const ok = [200, 201].includes(result.status) && json(result).evidence_id === evidence;
  emit('upload', { index: client.index, id: evidence, status: result.status, attempt, ok });
  return ok || ![0, 503].includes(result.status);
}

export function clients() {
  const index = exec.vu.idInTest - 1;
  const client = { ...input.clients[index], index };
  const state = { sequence: 0, previous: emptyChain, blacklistVersion: 0, clockOffset: 0 };
  const start = input.start;
  const sustainedEnd = start + input.seconds * 1000;
  const peak = input.mode === 'LOAD-003';
  const selected = input.mode === 'LOAD-002' && index % input.members === 0;
  const end = sustainedEnd + (input.mode === 'LOAD-002' ? 23_000 : 0);
  const period = input.heartbeat_ms;
  const stagger = Math.floor(index * period / input.clients.length);
  const report = { index, plannedHeartbeats: 0, heartbeats: 0, planned: 0, slotsMissed: 0,
    heartbeatMissed: 0, maxGap: 0, first: null, last: null, primed: null };
  const hbTimes = slots(start, selected ? sustainedEnd : end, period, stagger);
  const batchPeriod = input.batch_seconds * 1000;
  const eventTimes = peak ? [start] : slots(start, sustainedEnd, batchPeriod,
    Math.floor(index * Math.min(batchPeriod, input.seconds * 1000) / input.clients.length));
  report.plannedHeartbeats = hbTimes.length;
  report.planned = eventTimes.length * (peak ? 1 : input.events_per_batch);
  waitUntil(start + stagger - period);
  const primeSent = Date.now();
  const prime = heartbeat(client, state);
  report.primed = prime ? Date.now() : null;
  if (prime) state.clockOffset = Date.parse(prime) - Math.round((primeSent + report.primed) / 2);
  let last = report.primed;
  let h = 0;
  let b = 0;
  let uploadId = null;
  let uploadAt = Infinity;
  let uploadAttempt = 1;
  let pending = null;
  let retryAt = Infinity;
  function applyResult(batch, attempt) {
    const result = submit(client, state, batch, attempt);
    if (result.accepted) {
      pending = null;
      retryAt = Infinity;
      if (result.evidence && input.evidence) {
        uploadId = result.evidence;
        uploadAt = Math.max(Date.now(), start + 1500 + (index % 10) * 650);
      }
    } else if (result.retryAt < sustainedEnd) {
      pending = batch;
      retryAt = result.retryAt;
    } else {
      pending = null;
      retryAt = Infinity;
      report.slotsMissed += eventTimes.length - b;
      b = eventTimes.length;
    }
  }
  while (h < hbTimes.length || b < eventTimes.length || uploadAt < Infinity || pending) {
    const hb = hbTimes[h] ?? Infinity;
    const batch = eventTimes[b] ?? Infinity;
    const next = Math.min(hb, batch, uploadAt, retryAt);
    waitUntil(next);
    if (next === hb) {
      h++;
      if (Date.now() >= hb + period || Date.now() >= end) {
        report.heartbeatMissed++;
        continue;
      }
      const result = heartbeat(client, state);
      if (result) {
        report.heartbeats++;
        const now = Date.now();
        report.first ??= now;
        report.last = now;
        report.maxGap = Math.max(report.maxGap, now - (last ?? start));
        last = now;
        if (selected) emit('heartbeat_sample', { index, server: Date.parse(result), at: now });
      }
    } else if (next === retryAt) {
      if (Date.now() < sustainedEnd) {
        applyResult(pending, 2);
      } else {
        pending = null;
        retryAt = Infinity;
      }
    } else if (next === batch) {
      b++;
      if (pending || !state.key || Date.now() >= Math.min(batch + batchPeriod, sustainedEnd)) {
        report.slotsMissed++;
        continue;
      }
      const specs = makeEvents(index, state.sequence + 1, peak ? 1 : input.events_per_batch, peak);
      const probe = index < input.members && index % 10 === 0 && b <= 3;
      applyResult(prepareBatch(state, specs, probe), 1);
    } else {
      const done = upload(client, state, uploadId, uploadAttempt);
      uploadAt = !done && uploadAttempt === 1 ? Date.now() + 10_000 : Infinity;
      uploadAttempt++;
    }
  }
  waitUntil(end);
  emit('client_done', { ...report, at: Date.now(), sustainedEnd });
}

export function reports() {
  const i = exec.vu.idInTest - 1;
  const session = input.sessions[0];
  const target = input.clients[i]?.participation;
  const type = target ? 'individual' : 'general';
  waitUntil(input.start);
  const sent = Date.now();
  if (sent > input.start + 5000) {
    emit('operation_error', { op: 'report_barrier', status: 0 });
    return;
  }
  const response = request('POST', 'sessions/' + session + '/reports', input.probeToken,
    { type, ...(target ? { participation_id: target } : {}) }, 'report_request', '10s');
  const acknowledged = Date.now();
  const report = json(response);
  emit('report_request', { index: i, type, target: target ?? null, sent, acknowledged, status: response.status,
    id: uuid.test(report.id) ? report.id : null,
    association: report.session_id === session && report.type === type && (report.participation_id ?? null) === (target ?? null),
    pending: report.status === 'pending',
  });
}
