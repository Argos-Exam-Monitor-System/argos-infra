import exec from 'k6/execution';
import { canonicalEvent, chainBatch, commitBatch, emptyChain, sign } from '../hmac.js';
import { localOrigin, slots, validatePlan } from '../plan.js';

const vector = JSON.parse(open('../../docs/project/contratos/vetor-hmac.json'));

function assert(condition, message) {
  if (!condition) exec.test.abort(message);
}

export const options = { iterations: 1, vus: 1 };

export default function () {
  assert(/^[0-9a-f-]{36}$/.test(globalThis.crypto.randomUUID()), 'UUID WebCrypto');
  let previous = emptyChain;
  for (const item of vector.casos) {
    assert(item.hmac_anterior === previous, 'Cadeia do vetor T16');
    assert(canonicalEvent(item.evento, previous) === item.mensagem_canonica, 'Serialização T16');
    previous = sign(vector.chave_base64, item.evento, previous);
    assert(previous === item.hmac, 'HMAC T16');
  }

  const state = {
    previous: emptyChain, sequence: 0, connection: vector.casos[0].evento.connection_id,
    key: vector.chave_base64, blacklistVersion: 1,
  };
  let id = 0;
  const batch = chainBatch(state, vector.casos.slice(0, 2).map(() => ({
    type: 'window_focus_changed', classification: 'record', data: {},
  })), () => 'id-' + (++id), '2026-12-03T13:05:00Z');
  const retry = JSON.parse(JSON.stringify(batch));
  assert(state.sequence === 0 && batch[1].sequence === 2 && JSON.stringify(retry) === JSON.stringify(batch),
    'Reenvio preserva IDs, sequência e assinatura');
  assert(sign(state.key, batch[1], batch[0].hmac) === batch[1].hmac, 'Encadeamento do lote');
  commitBatch(state, batch);
  assert(state.sequence === 2 && state.previous === batch[1].hmac, 'Commit da sequência');

  assert(localOrigin('http://127.0.0.1:8080') && !localOrigin('http://localhost:8080@10.0.0.1:90')
    && !localOrigin('http://localhost:65536') && !localOrigin('https://localhost:443'), 'Destinos loopback');
  assert(JSON.stringify(slots(0, 10, 4, 1)) === '[1,5,9]', 'Cadência finita');
  const ids = vector.casos.map(item => item.evento.id);
  const base = {
    api: 'http://localhost:8080', evidence: null, mode: 'smoke', phase: 'clients', groups: 1,
    members: 2, seconds: 20, batch_seconds: 5, events_per_batch: 1, heartbeat_ms: 4000,
    sessions: [ids[2]], start: Date.now(),
    clients: ids.slice(0, 2).map(id => ({ subject: id, connection: id, participation: id, session: ids[2] })),
  };
  validatePlan(base);
  for (const invalid of [
    { ...base, seconds: 21 }, { ...base, api: 'https://example.org:443' },
    { ...base, clients: [base.clients[0], base.clients[0]] },
    { ...base, clients: [base.clients[0], { ...base.clients[1], session: ids[0] }] },
  ]) {
    let rejected = false;
    try { validatePlan(invalid); } catch (_) { rejected = true; }
    assert(rejected, 'Validação do plano de execução');
  }
}
