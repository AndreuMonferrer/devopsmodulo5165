<div class="cabecera"><span>Metodología DevOps: preparación de entornos</span><span>Unidad 5. Repositorios y calidad del código</span></div>

<p class="etiqueta">Actividad 4</p>

# Validar automáticamente cada cambio de la API

<p class="criterios">Criterios de evaluación: e</p>

Ningún cambio debe llegar a `main` sin pasar por las mismas comprobaciones. Lo hacéis con GitHub Actions, que funciona igual que los pipelines de GitLab con otra sintaxis:

| GitLab CI | GitHub Actions |
|---|---|
| `.gitlab-ci.yml` | `.github/workflows/*.yml` |
| `stages` y `needs` | `jobs` y `needs` |
| `image:` | `runs-on:` y `actions/setup-node` |
| `rules:` | `on:` |
| Merge request | Pull request |

## Punto de partida

Este flujo ya ejecuta el linter y las pruebas. Guardadlo como `.github/workflows/validar.yml`:

```yaml
name: Validar cambios
on:
  pull_request:
    branches: [main]
  push:
    branches: [main]

jobs:
  codigo:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: 22
      - run: npm ci
      - run: npm run lint
      - run: npm test
```

`npm test` falla si las pruebas no cubren al menos el 80 % de las líneas de `src/app.js`.

## Requisitos

1. El trabajo `codigo` se ejecuta con Node 22 y con Node 24 a la vez.
2. Las dependencias de npm se guardan en caché entre ejecuciones.
3. Un trabajo `dockerfile` revisa el `Dockerfile` con hadolint.
4. Un trabajo `imagen` construye la imagen, pero solo si `codigo` y `dockerfile` han terminado bien.
5. La regla de `main` exige que todos estos trabajos pasen antes de fusionar.
6. Cada pull request se abre con esta plantilla, en `.github/pull_request_template.md`:

```markdown
## Qué cambia

## Cómo se ha probado

- [ ] Linter sin errores
- [ ] Pruebas en verde
- [ ] Imagen construida
```

## Chuleta

```yaml
# Varias versiones a la vez
strategy:
  matrix:
    node: [22, 24]
# ...y en setup-node:
node-version: ${{ matrix.node }}
cache: npm

# hadolint
- uses: hadolint/hadolint-action@v3.1.0
  with:
    dockerfile: Dockerfile

# Esperar a otros trabajos
needs: [codigo, dockerfile]

# Construir la imagen
- run: docker build -t api-citas:${{ github.sha }} .
```

Los nombres de los trabajos aparecen en la regla de `main` después de la primera ejecución (por ejemplo `codigo (22)`).

## La prueba de fuego

En una rama nueva, haced estos tres cambios y abrid una pull request:

- En `src/app.js`, declarad una variable que no se use.
- En `test/app.test.js`, cambiad el `201` esperado por `200`.
- En el `Dockerfile`, cambiad la primera línea por `FROM node:latest`.

Comprobad que la pull request queda bloqueada, mirad en el registro de cada trabajo qué ha fallado y corregidlo hasta que se pueda fusionar.

<div class="ampliacion">

## Ampliación

1. Limitad los permisos del token del flujo a solo lectura del código, con `permissions: contents: read` al principio del fichero.
2. Haced que una ejecución nueva cancele la anterior de la misma rama (`concurrency`) y poned un tiempo máximo a cada trabajo (`timeout-minutes`).
3. Añadid al `README.md` la insignia (*badge*) con el estado del flujo.

</div>

## Entrega

- Enlace a la pull request con la plantilla rellenada, donde se vea el bloqueo y la corrección.
- Captura de la regla de `main` con las comprobaciones obligatorias.
- Fichero `validar.yml` final.
