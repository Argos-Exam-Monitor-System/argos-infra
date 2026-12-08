export const uuid = /^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/;

export function localOrigin(value) {
  const match = /^http:\/\/(?:127\.0\.0\.1|localhost):([1-9]\d{0,4})$/.exec(value);
  return Boolean(match && Number(match[1]) <= 65535);
}

export function slots(start, end, period, offset) {
  const count = Math.max(0, Math.ceil((end - start - offset) / period));
  return Array.from({ length: count }, (_, index) => start + offset + index * period);
}

export function validatePlan(plan) {
  const modes = {
    smoke: [1, 2, 20, 20],
    'LOAD-001': [1, 50, 1800, 1800],
    'LOAD-002': [3, 50, 60, 1800],
    'LOAD-003': [1, 50, 20, 20],
    'LOAD-004': [1, 50, 60, 60],
  };
  const mode = modes[plan.mode];
  const validNumber = (n, lo, hi) => Number.isInteger(n) && n >= lo && n <= hi;
  if (!mode || plan.groups !== mode[0] || plan.members !== mode[1] ||
      !validNumber(plan.seconds, mode[2], mode[3]) ||
      !validNumber(plan.batch_seconds, 5, 60) || !validNumber(plan.events_per_batch, 1, 5) ||
      plan.heartbeat_ms !== 4000 || !localOrigin(plan.api) ||
      (plan.evidence !== null && !localOrigin(plan.evidence)) ||
      !['clients', 'reports'].includes(plan.phase) ||
      (plan.phase === 'reports' && plan.mode !== 'LOAD-004')) throw new Error('Plano T38 inválido.');
  if (plan.clients.length !== plan.groups * plan.members) throw new Error('Total de clientes inválido.');
  for (const key of ['subject', 'connection', 'participation']) {
    if (new Set(plan.clients.map((c) => c[key])).size !== plan.clients.length) {
      throw new Error('Identidade ou associação repetida.');
    }
  }
  if (plan.sessions.length !== plan.groups || new Set(plan.sessions).size !== plan.groups ||
      plan.sessions.some((id) => !uuid.test(id)) ||
      plan.clients.some((c, i) =>
        c.session !== plan.sessions[Math.floor(i / plan.members)] ||
        !['subject', 'connection', 'participation'].every((key) => uuid.test(c[key])))) {
    throw new Error('Associação entre cliente e sessão inválida.');
  }
  if (!Number.isInteger(plan.start) || Math.abs(plan.start - Date.now()) > 60_000) {
    throw new Error('Barreira da T38 fora da janela.');
  }
  return plan;
}
