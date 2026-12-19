const { test, before, after } = require('node:test');
const assert = require('node:assert');
const http = require('node:http');
const { manejar } = require('../src/app');

let servidor;
let base;

before(async () => {
  servidor = http.createServer(manejar);
  await new Promise((resolver) => servidor.listen(0, resolver));
  base = `http://localhost:${servidor.address().port}`;
});

after(() => servidor.close());

test('GET /salud responde ok', async () => {
  const respuesta = await fetch(`${base}/salud`);
  assert.strictEqual(respuesta.status, 200);
  assert.deepStrictEqual(await respuesta.json(), { estado: 'ok' });
});

test('POST /citas crea una cita', async () => {
  const respuesta = await fetch(`${base}/citas`, {
    method: 'POST',
    body: JSON.stringify({ nombre: 'Ana', fecha: '2027-02-01' }),
  });
  assert.strictEqual(respuesta.status, 201);
  const cita = await respuesta.json();
  assert.strictEqual(cita.nombre, 'Ana');
});

test('POST /citas escapa el HTML del nombre', async () => {
  const respuesta = await fetch(`${base}/citas`, {
    method: 'POST',
    body: JSON.stringify({ nombre: '<b>Luis</b>', fecha: '2027-02-02' }),
  });
  const cita = await respuesta.json();
  assert.strictEqual(cita.nombre, '&lt;b&gt;Luis&lt;/b&gt;');
});

test('POST /citas sin fecha devuelve 400', async () => {
  const respuesta = await fetch(`${base}/citas`, {
    method: 'POST',
    body: JSON.stringify({ nombre: 'Eva' }),
  });
  assert.strictEqual(respuesta.status, 400);
});

test('POST /citas con JSON roto devuelve 400', async () => {
  const respuesta = await fetch(`${base}/citas`, { method: 'POST', body: '{roto' });
  assert.strictEqual(respuesta.status, 400);
});

test('GET /citas devuelve la lista', async () => {
  const respuesta = await fetch(`${base}/citas`);
  const lista = await respuesta.json();
  assert.ok(lista.length >= 2);
});

test('una ruta desconocida devuelve 404', async () => {
  const respuesta = await fetch(`${base}/nada`);
  assert.strictEqual(respuesta.status, 404);
});
