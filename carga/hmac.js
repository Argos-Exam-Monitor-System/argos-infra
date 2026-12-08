import crypto from 'k6/crypto';
import encoding from 'k6/encoding';

export const emptyChain = '0'.repeat(64);

// RFC 8785 para dados JSON do contrato. As chaves são ordenadas por unidades UTF-16.
export function canonicalJson(value) {
  if (Array.isArray(value)) return '[' + value.map(canonicalJson).join(',') + ']';
  if (value === null || typeof value !== 'object') return JSON.stringify(value);
  return '{' + Object.keys(value).sort().map(
    (key) => JSON.stringify(key) + ':' + canonicalJson(value[key]),
  ).join(',') + '}';
}

export function canonicalEvent(event, previous) {
  return [
    previous, event.id, event.connection_id, event.sequence, event.occurred_at,
    event.type, event.classification, event.blacklist_item ?? '', event.blacklist_version ?? '',
    canonicalJson(event.data), event.evidence_id ?? '', event.evidence_sha256 ?? '',
  ].join('\n');
}

export function sign(key, event, previous) {
  return crypto.hmac('sha256', encoding.b64decode(key), canonicalEvent(event, previous), 'hex');
}

export function chainBatch(state, specifications, makeId, at) {
  let previous = state.previous;
  return specifications.map((spec, index) => {
    const id = makeId();
    const event = {
      id, connection_id: state.connection, sequence: state.sequence + index + 1,
      occurred_at: at, blacklist_version: state.blacklistVersion,
      ...spec, data: { ...spec.data, description: 'T38:' + id },
    };
    event.hmac = sign(state.key, event, previous);
    previous = event.hmac;
    return event;
  });
}

export function commitBatch(state, events) {
  const last = events[events.length - 1];
  state.sequence = last.sequence;
  state.previous = last.hmac;
}
