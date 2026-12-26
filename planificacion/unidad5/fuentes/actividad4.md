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
      - uses: actions/checkout@v7
      - uses: actions/setup-node@v7
        with:
          node-version: 24
      - run: npm ci
      - run: npm run lint
      - run: npm test
```

`npm test` falla si las pruebas no cubren al menos el 80 % de las líneas de `src/app.js`.

## Requisitos

1. El trabajo `codigo` se ejecuta a la vez con Node 24 y Node 26, las dos versiones con soporte a largo plazo (LTS).
2. Las dependencias de npm se guardan en caché entre ejecuciones.
3. Un trabajo `dockerfile` revisa el `Dockerfile` con hadolint.
4. Un trabajo `imagen` construye la imagen, pero solo si `codigo` y `dockerfile` han terminado bien.
5. El token del flujo solo puede leer el código: `permissions: contents: read` al principio del fichero.
6. Una ejecución nueva cancela la anterior de la misma rama (`concurrency`), y cada trabajo tiene un tiempo máximo (`timeout-minutes`).
7. El resumen de cada ejecución muestra el porcentaje de cobertura de las pruebas, sin tener que abrir los registros (`$GITHUB_STEP_SUMMARY`).
8. Las acciones que no publica GitHub (las que no empiezan por `actions/`) se fijan por el identificador de su commit (SHA), con la versión en un comentario. Una etiqueta como `v3.5.0` la puede mover quien controle ese repositorio, y un commit no.
9. La regla de `main` exige que todos estos trabajos pasen antes de fusionar.
10. Cada pull request se abre con esta plantilla, en `.github/pull_request_template.md`:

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
    node: [24, 26]
# ...y en setup-node:
node-version: ${{ matrix.node }}
cache: npm

# hadolint, fijado por commit
- uses: hadolint/hadolint-action@06be81baf89a55ffd0e24b8f04a4185738dd3387 # v3.5.0
  with:
    dockerfile: Dockerfile

# Esperar a otros trabajos
needs: [codigo, dockerfile]

# Construir la imagen
- run: docker build -t api-citas:${{ github.sha }} .

# Al principio del fichero, al nivel de on:
permissions:
  contents: read
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

# En cada trabajo, al nivel de runs-on:
timeout-minutes: 10

# Escribir en el resumen de la ejecución
- run: echo "texto" >> "$GITHUB_STEP_SUMMARY"
```

Para el resumen con la cobertura: `npm test` imprime al final una tabla con la línea `all files`. Guardad la salida en un fichero con `npm test | tee salida.txt` y añadid esa línea al resumen con `grep`.

Los nombres de los trabajos aparecen en la regla de `main` después de la primera ejecución (por ejemplo `codigo (24)`).

## La prueba de fuego

En una rama nueva, haced estos tres cambios y abrid una pull request:

- En `src/app.js`, declarad una variable que no se use.
- En `test/app.test.js`, cambiad el `201` esperado por `200`.
- En el `Dockerfile`, cambiad la primera línea por `FROM node:latest`.

Comprobad que la pull request queda bloqueada, mirad en el registro de cada trabajo qué ha fallado y corregidlo hasta que se pueda fusionar.

<div class="ampliacion">

## Ampliación

1. Activad en la regla de `main` que la rama tenga que estar al día con `main` antes de fusionar y explicad qué problema evita.
2. Medid cuánto tarda el trabajo `codigo` con caché y sin ella, y explicad de dónde sale la diferencia.
3. Añadid al `README.md` la insignia (*badge*) con el estado del flujo.

</div>

## Entrega

- Enlace a la pull request con la plantilla rellenada, donde se vea el bloqueo y la corrección.
- Captura de la regla de `main` con las comprobaciones obligatorias.
- Fichero `validar.yml` final.
