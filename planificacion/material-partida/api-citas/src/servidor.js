const http = require('node:http');
const { manejar } = require('./app');

const puerto = process.env.PORT || 3000;

http.createServer(manejar).listen(puerto, () => {
  console.log(`API de citas escuchando en el puerto ${puerto}`);
});
