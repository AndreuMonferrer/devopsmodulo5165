const _ = require('lodash');

const citas = [];

function enviar(res, codigo, datos) {
  res.writeHead(codigo, { 'Content-Type': 'application/json; charset=utf-8' });
  res.end(JSON.stringify(datos));
}

function leerCuerpo(req) {
  return new Promise((resolver, rechazar) => {
    let cuerpo = '';
    req.on('data', (trozo) => {
      cuerpo += trozo;
    });
    req.on('end', () => {
      try {
        resolver(cuerpo ? JSON.parse(cuerpo) : {});
      } catch {
        rechazar(new Error('JSON no válido'));
      }
    });
  });
}

async function manejar(req, res) {
  if (req.method === 'GET' && req.url === '/salud') {
    return enviar(res, 200, { estado: 'ok' });
  }

  if (req.method === 'GET' && req.url === '/citas') {
    return enviar(res, 200, citas);
  }

  if (req.method === 'POST' && req.url === '/citas') {
    let datos;
    try {
      datos = await leerCuerpo(req);
    } catch {
      return enviar(res, 400, { error: 'JSON no válido' });
    }
    if (!datos.nombre || !datos.fecha) {
      return enviar(res, 400, { error: 'Faltan el nombre o la fecha' });
    }
    const cita = {
      id: citas.length + 1,
      nombre: _.escape(datos.nombre),
      fecha: datos.fecha,
    };
    citas.push(cita);
    return enviar(res, 201, cita);
  }

  return enviar(res, 404, { error: 'No encontrado' });
}

module.exports = { manejar, citas };
