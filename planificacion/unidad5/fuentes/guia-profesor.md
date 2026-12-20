<div class="cabecera"><span>Metodología DevOps: preparación de entornos</span><span>Unidad 5. Repositorios y calidad del código</span></div>

<p class="etiqueta">Material del profesor</p>

# Guía de la unidad 5

## Cómo encaja

| Sesión | Actividad | Criterios |
|---|---|---|
| 1 | Diapositivas (30 min) y Actividad 1. Analizar un proyecto con herramientas de calidad y seguridad | a, b |
| 2 | Actividad 2. Configurar el acceso a un repositorio en una organización de GitHub | d |
| 3 | Actividad 3. Preparar el acceso a los entornos de revisión y producción en AWS | c |
| 4 | Actividad 4. Validar automáticamente cada cambio de la API | e |
| 5 | Actividad 5. Analizar la seguridad del código y vigilar las dependencias | f, g |
| 6 | Actividad 6. Publicar la imagen y desplegarla en los entornos de revisión y producción | c, g |

El examen práctico es conjunto con la unidad 6 y va en la sesión siguiente a esa unidad, con una parte y una nota separadas para cada RA.

Evaluación según la programación: 60 % examen y 40 % actividades. Las actividades 2 a 6 son individuales y van sobre el mismo repositorio, así que cada una necesita la anterior terminada. Cada alumno tiene un compañero revisor, y él hace de revisor del suyo: está en el equipo `operaciones` de su organización, aprueba los cambios del `Dockerfile` y de `.github` y la salida a producción, y con su cuenta se prueban las restricciones. La nota es individual.

Cada actividad termina con una ampliación para quien acabe antes, de forma que nadie se quede parado.

Qué no repite de Integración continua: allí trabajaron GitLab, Python, ruff, pre-commit, pytest, bandit, gitleaks y pip-audit. Aquí cambian la forja (GitHub), el lenguaje (Node), el ámbito (organización y entornos) y las herramientas (hadolint, Semgrep, Trivy, CodeQL, Dependabot). gitleaks solo aparece en la Actividad 1 como ejemplo dentro de la clasificación.

## Antes de la primera sesión

**1. La plantilla `api-citas`**

1. Cread un repositorio público `api-citas` en vuestra cuenta de GitHub y subid el contenido de la carpeta `api-citas` del zip.
2. En vuestro ordenador, con Node 22 o superior, dentro de la carpeta:

```bash
npm install
npm test
```

`npm install` genera `package-lock.json`, que no va en el zip y es obligatorio: sin él fallan `npm ci` y el `Dockerfile`. Las pruebas deben salir en verde. Subid el `package-lock.json` al repositorio.

3. *Settings* > marcad *Template repository*.

La plantilla lleva dos fallos a propósito que no hay que corregir: la imagen base `node:16-bullseye` y `lodash 4.17.15`. Son los que Trivy y Dependabot detectan en la Actividad 5.

**2. El laboratorio**

Subid `laboratorio-herramientas.zip` a Aules. El token de `config.py` es inventado.

**3. AWS Academy**

Cread la clase del Learner Lab y dad de alta al alumnado. Cada alumno tiene su propio laboratorio y su propio presupuesto.

**4. La red del aula**

Probad el día antes que el aula deja descargar estas imágenes y, si podéis, descargadlas ya en los portátiles:

```bash
docker pull hadolint/hadolint
docker pull semgrep/semgrep
docker pull zricethezav/gitleaks:latest
docker pull aquasec/trivy
```

Semgrep y Trivy son las más pesadas. La primera vez que se ejecuta, Trivy además descarga su base de datos de vulnerabilidades.

## Actividad 1

- Semgrep usa las reglas `p/python` del registro. Necesita Internet. No uséis `--config auto`, que no funciona con las métricas desactivadas.
- gitleaks y Trivy terminan con código de error cuando encuentran algo. Es lo esperado.
- Códigos de salida esperados en el paso 3: hadolint 1 con `warning` y 0 con `error` (todos sus hallazgos son avisos), Trivy 1 en los dos casos (PyYAML 5.3 tiene una vulnerabilidad crítica con solución), Semgrep 0 sin `--error` y 1 con él, gitleaks 1 por defecto y 0 con `--exit-code 0`.
- Política razonable: bloquear secretos, vulnerabilidades críticas con solución y los hallazgos de Semgrep de severidad alta. Dejar como aviso el estilo de hadolint y las vulnerabilidades sin solución.
- Hallazgos que deben salir: hadolint (`python:latest`, `apt-get` sin versión ni limpieza, `CMD` sin formato JSON), Semgrep (`shell=True` y `yaml.load`), gitleaks (token de `config.py`), Trivy fs (`PyYAML`, `requests` y `flask`), Trivy config (contenedor como root y puerto 22).

## Actividad 2

- Las reglas (rulesets), la revisión obligatoria de propietarios y los entornos con aprobación solo están en el plan gratuito para repositorios públicos. Por eso todo es público.
- Antes de exigir 2FA en la organización, comprobad que el compañero revisor ya la tiene activa. Si no, GitHub lo expulsa.
- Las reglas también se aplican al propietario de la organización salvo que esté en la lista de excepciones. Dejadla vacía, excepto en la regla de etiquetas (rol *Repository admin*). Así el revisor, con Maintain, no puede crear etiquetas.
- Los cambios del `Dockerfile` y de `.github` los propone el alumno y los aprueba su revisor. Si el revisor falta un día, el alumno os puede añadir a `operaciones` temporalmente para desbloquearlo.
- Los tokens *fine-grained* de una organización necesitan aprobación por defecto: el alumno la da en *Settings* > *Personal access tokens* > *Pending requests*.
- Los nombres de organización en minúsculas evitan problemas en la Actividad 5 con el registro de imágenes.

## Actividad 3

- Learner Lab: región `us-east-1`, sesiones de 4 horas. Al terminar la sesión las instancias se paran. Al volver, arrancar el laboratorio y, si hace falta, las instancias tarda unos 5 minutos. La IP elástica no cambia.
- Una IP elástica asociada a una instancia parada consume presupuesto. Poco, pero al acabar el curso hay que liberarlas.
- El puerto 22 se abre a cualquier origen porque los servidores de GitHub Actions no tienen una IP fija. La protección es que solo se entra con clave, sin contraseña y sin root.
- Pertenecer al grupo `docker` equivale en la práctica a tener permisos de root en la máquina. Es la forma habitual de desplegar con Docker y para la práctica es suficiente, pero conviene comentarlo: el mínimo privilegio aquí es relativo.
- Se mantiene el usuario `ubuntu` (clave `vockey`) como acceso de rescate si alguien se equivoca con sus claves.
- El *User data* solo se ejecuta en el primer arranque. Si está mal, lo más rápido es borrar la instancia y crearla de nuevo.
- Al pegar la clave privada en el secreto `SSH_KEY` hay que copiarla entera, con las líneas `BEGIN` y `END`.
- El aprobador de producción no puede ser quien lanzó el flujo: lo lanza el alumno y lo aprueba su revisor. Si el revisor falta, se resuelve igual: el alumno os añade a `operaciones` y lo aprobáis vosotros.

## Actividad 4

- Las comprobaciones obligatorias de la regla de `main` solo se pueden elegir después de que el flujo se haya ejecutado una vez.
- Con la matriz, los nombres son `codigo (22)` y `codigo (24)`. Hay que marcar los dos.
- `npm test` usa el ejecutor de pruebas de Node con un mínimo del 80 % de cobertura. Necesita Node 22.8 o superior, por eso la matriz es 22 y 24.
- Solución de la prueba de fuego: ESLint marca la variable sin usar, la prueba del `201` falla y hadolint avisa de `latest` (DL3007).

## Actividad 5

- CodeQL, la protección de secretos y Dependabot son gratuitos en repositorios públicos.
- La protección de secretos solo reconoce tokens con formato real. Por eso se prueba con un token *fine-grained* sin permisos, que hay que revocar en cuanto acaba la prueba.
- El análisis de Trivy en la pull request falla por la imagen base y por `lodash`. Si se arregla solo una de las dos cosas sigue fallando, por eso el enunciado pide arreglar las dos en la misma pull request.
- Revisad antes de la sesión la última versión de `aquasecurity/trivy-action` y actualizad el número si ha cambiado.
- Si `node:22-alpine` todavía muestra alguna vulnerabilidad alta con solución, se resuelve con la etiqueta de la última versión de Node 22 (por ejemplo `node:22.x-alpine`).

## Actividad 6

- Para que el paquete se pueda hacer público, la organización debe permitir paquetes públicos (*Settings* > *Packages*).
- El nombre de la imagen se pasa a minúsculas en el flujo (`${GITHUB_REPOSITORY,,}`) porque GHCR no admite mayúsculas.
- Si se acaba la sesión de AWS en mitad del despliegue, basta con volver a arrancar el laboratorio y relanzar el flujo.
- Esta actividad deja montado el recorrido completo que se reutiliza en las unidades 6 y 7: allí las máquinas se crean con Terraform y el despliegue se hace con Ansible.

## Pendiente

- Diapositivas de la sesión 1 (máximo 30 minutos).
- Examen práctico conjunto con la unidad 6.
