import assert from 'node:assert/strict';
import test from 'node:test';
import { act, createElement, StrictMode, App, FakeSocket, mount, json } from './reactHarness.mjs';

for (const [path, heading, expectedPath] of [
  ['/', 'PIR \\+ CSI', '/'],
  ['/comparison', 'Historial de muestras', '/comparison'],
  ['/case/pir', 'PIR \\+ CSI', '/'],
  ['/case/csi_router', 'PIR \\+ CSI', '/'],
  ['/case/combined', 'PIR \\+ CSI', '/'],
  ['/ensayos', 'PIR \\+ CSI', '/'],
  ['/system', 'PIR \\+ CSI', '/'],
  ['/ruta-inexistente', 'PIR \\+ CSI', '/'],
]) {
  test(`la ruta ${path} carga sus componentes en StrictMode`, async () => {
    window.history.replaceState(null, '', path);
    globalThis.fetch = async (url) => {
      if (url.endsWith('/health')) return json({
        status: 'healthy', version: '1', data_source: 'mqtt', mqtt_connected: true, active_ws_clients: 1,
      });
      if (url.includes('/telemetry/history?')) return json({ samples: [], next_cursor: null });
      return json({});
    };
    await mount(createElement(StrictMode, null, createElement(App)));
    assert.match(document.body.textContent, new RegExp(heading));
    assert.equal(window.location.pathname, expectedPath);
    const navLinks = [...document.querySelectorAll('nav a')];
    assert.deepEqual(
      navLinks.map((link) => [link.getAttribute('href'), link.textContent]),
      [['/', 'PIR + CSI'], ['/comparison', 'Comparación']],
    );
    const activeLinks = navLinks.filter((link) => link.getAttribute('aria-current') === 'page');
    assert.deepEqual(activeLinks.map((link) => link.getAttribute('href')), [expectedPath]);
    assert.doesNotMatch(document.querySelector('nav').textContent, /Resumen General|Caso 1|Caso 2|Caso 3/);
    assert.equal(FakeSocket.instances.filter((socket) => socket.readyState !== 3).length, 1);
  });
}

test('navegar entre PIR + CSI y Comparación mantiene un solo enlace activo', async () => {
  window.history.replaceState(null, '', '/');
  globalThis.fetch = async (url) => {
    if (url.includes('/telemetry/history?')) return json({ samples: [], next_cursor: null });
    return json({ data_source: 'mqtt' });
  };
  await mount(createElement(App));
  const comparisonLink = document.querySelector('nav a[href="/comparison"]');
  const mainLink = document.querySelector('nav a[href="/"]');
  assert.equal(mainLink.getAttribute('aria-current'), 'page');
  assert.equal(comparisonLink.getAttribute('aria-current'), null);

  await act(async () => comparisonLink.click());
  assert.equal(window.location.pathname, '/comparison');
  assert.equal(mainLink.getAttribute('aria-current'), null);
  assert.equal(comparisonLink.getAttribute('aria-current'), 'page');
});
