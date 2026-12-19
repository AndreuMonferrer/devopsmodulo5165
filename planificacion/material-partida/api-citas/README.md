# api-citas

API mínima de citas previas.

| Ruta | Qué hace |
|---|---|
| `GET /salud` | Comprueba que la API responde |
| `GET /citas` | Lista las citas |
| `POST /citas` | Crea una cita con `{"nombre": "...", "fecha": "AAAA-MM-DD"}` |

```bash
npm ci          # instala las dependencias
npm run lint    # revisa el código con ESLint
npm test        # pruebas con cobertura mínima del 80 %
npm start       # arranca en el puerto 3000
```
