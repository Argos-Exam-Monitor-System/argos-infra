"""Observação em Chromium com a UI real, sem persistir traços de navegação."""

from contextlib import contextmanager
import re
import threading
import time
from urllib.parse import parse_qs, urlsplit

from common import Blocked, millis, origin, require

DOM_PROBE = r"""
() => {
  const events = {};
  const online = new Set();
  const states = new Map();
  const disconnected = {};
  let pending = false;
  const sample = () => {
    pending = false;
    const at = Date.now();
    for (const event of document.querySelectorAll('.live-event small')) {
      const key = event.textContent.match(/T38:([0-9a-f-]{36})/)?.[1];
      if (key && event.getClientRects().length && !(key in events)) events[key] = at;
    }
    for (const item of document.querySelectorAll('.live-student small')) {
      const [host, state] = item.textContent.split(' · ');
      if (!host.startsWith('T38-') || !item.getClientRects().length) continue;
      if (state === 'Em prova') online.add(host);
      if (state === 'Desconectado' && states.get(host) === 'Em prova') {
        (disconnected[host] ??= []).push(at);
      }
      states.set(host, state);
    }
  };
  const observer = new MutationObserver(() => {
    if (!pending) {
      pending = true;
      requestAnimationFrame(() => requestAnimationFrame(sample));
    }
  });
  observer.observe(document, {subtree: true, childList: true, characterData: true, attributes: true});
  window.__argosT38 = {events, disconnected, online};
}
"""


@contextmanager
def start_browser(playwright, allowed):
    bypass = "<-loopback>;" + ";".join(urlsplit(address).netloc for address in allowed)
    browser = playwright.chromium.launch(args=[
        "--proxy-server=http://127.0.0.1:1", "--proxy-bypass-list=" + bypass,
        "--host-resolver-rules=MAP localhost 127.0.0.1, MAP * ~NOTFOUND",
        "--disable-background-networking", "--disable-component-update", "--disable-quic",
        "--disable-background-timer-throttling", "--disable-renderer-backgrounding",
        "--disable-backgrounding-occluded-windows",
    ])
    try:
        yield browser
    finally:
        browser.close()


def guarded_context(browser, allowed, violations):
    context = browser.new_context(service_workers="block")
    context.set_default_timeout(8000)

    def guard(route):
        try:
            allowed_url = origin(route.request.url) in allowed
        except Blocked:
            allowed_url = False
        if allowed_url:
            route.continue_()
        else:
            violations.append("Destino de navegador rejeitado")
            route.abort()

    context.route("**/*", guard)
    # O HMR da Vite não faz parte do protocolo de atualização do ARGOS (SSE).
    context.route_web_socket(re.compile(".*"), lambda connection: connection.close())
    return context


def admin_login(cfg, username, password):
    from playwright.sync_api import sync_playwright

    root = cfg["keycloak"]
    callback = root + "/admin/master/console/"
    token_path = root + "/realms/master/protocol/openid-connect/token"
    violations = []
    auth = []
    with sync_playwright() as pw:
        with start_browser(pw, [root]) as browser:
            page = guarded_context(browser, [root], violations).new_page()
            page.on("request", lambda request: auth.append(parse_qs(urlsplit(request.url).query))
                    if request.url.startswith(root + "/realms/master/protocol/openid-connect/auth?") else None)
            page.goto(callback, wait_until="domcontentloaded")
            page.locator("#username").fill(username)
            page.locator("#password").fill(password)
            with page.expect_response(lambda response: response.url == token_path and response.status == 200) as response:
                page.locator("#kc-login").click()
            exchange = parse_qs(response.value.request.post_data or "")
            require(not violations and any(query.get("client_id") == ["security-admin-console"]
                                           and query.get("code_challenge_method") == ["S256"] for query in auth)
                    and exchange.get("grant_type") == ["authorization_code"] and exchange.get("code_verifier"),
                    "Console administrativo local sem fluxo Authorization Code/PKCE S256.")
            return response.value.json()


class Dashboard(threading.Thread):
    def __init__(self, cfg, sessions, mode):
        super().__init__(daemon=True)
        self.cfg, self.sessions, self.mode = cfg, sessions, mode
        self.ready = threading.Event()
        self.stop = threading.Event()
        self.probe_reports = threading.Event()
        self.result = {"events": {}, "disconnected": {}, "online": set(), "probes": [],
                       "stream_http": {}, "snapshot_http": {}, "violations": []}
        self.error = None

    def run(self):
        try:
            self.observe()
        except Blocked as error:
            self.error = str(error)
        except Exception as error:
            self.error = f"Observador Dashboard interrompido ({type(error).__name__})."
        finally:
            self.ready.set()

    def observe(self):
        from playwright.sync_api import sync_playwright

        cfg = self.cfg
        allowed = [cfg["dashboard"], cfg["keycloak"], cfg["api"]]
        with sync_playwright() as pw:
            with start_browser(pw, allowed) as browser:
                self.result["chromium"] = browser.version
                pages = [self.open_session(browser, allowed, session) for session in self.sessions]
                self.ready.set()
                next_probe = time.monotonic()
                while not self.stop.is_set():
                    for page in pages:
                        self.sample(page)
                    if self.probe_reports.is_set() and time.monotonic() >= next_probe:
                        self.probe(pages[0])
                        next_probe = time.monotonic() + 0.5
                    pages[0].wait_for_timeout(250)
                for page in pages:
                    self.sample(page)

    def open_session(self, browser, allowed, session):
        context = guarded_context(browser, allowed, self.result["violations"])
        context.add_init_script(f"({DOM_PROBE})()")
        page = context.new_page()
        path = "/api/v1/sessions/" + session["id"]

        def capture(response):
            request_path = urlsplit(response.url).path
            if request_path == path + "/stream":
                self.result["stream_http"][session["id"]] = response.status
            if request_path == path + "/participations":
                self.result["snapshot_http"][session["id"]] = response.status

        page.on("response", capture)
        page.goto(self.cfg["dashboard"] + "/sessoes/" + session["id"] + "/ao-vivo",
                  wait_until="domcontentloaded")
        page.locator("#username").or_(page.get_by_role("button", name=re.compile(r"Entrar", re.I))).first.wait_for()
        if not page.locator("#username").is_visible():
            page.get_by_role("button", name=re.compile(r"Entrar", re.I)).first.click()
        page.locator("#username").fill(session["teacher"]["username"])
        page.locator("#password").fill(session["teacher"]["password"])
        page.locator("#kc-login").click()
        page.get_by_role("heading", name=session["title"], exact=True).wait_for(timeout=15000)
        page.get_by_text("Acompanhamento conectado.", exact=True).wait_for(timeout=15000)
        require(self.result["stream_http"].get(session["id"]) == 200
                and self.result["snapshot_http"].get(session["id"]) == 200,
                "Dashboard sem snapshot e SSE da API real. Confira VITE_DATA_SOURCE=api e o proxy.")
        return page

    def sample(self, page):
        sample = page.evaluate("() => ({...window.__argosT38, online: [...window.__argosT38.online]})")
        self.result["events"].update(sample["events"])
        self.result["disconnected"].update(sample["disconnected"])
        self.result["online"].update(sample["online"])

    def probe(self, page):
        start = millis()
        ok = False
        try:
            button = page.get_by_role("button", name="Informativos", exact=True)
            button.click(timeout=700)
            ok = button.get_attribute("aria-pressed", timeout=700) == "true"
            page.get_by_role("button", name="Todos", exact=True).click(timeout=700)
            ok = ok and page.locator(".live-status").inner_text(timeout=700) == "Acompanhamento conectado."
        except Exception:
            pass
        self.result["probes"].append({"at": start, "ms": millis() - start, "ok": ok})
