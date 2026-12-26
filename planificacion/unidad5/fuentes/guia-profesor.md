<div class="cabecera"><span>Metodología DevOps: preparación de entornos</span><span>Unidad 5. Repositorios y calidad del código</span></div>

<p class="etiqueta">Material del profesor</p>

# Guía de la unidad 5

## Cómo encaja

Las actividades no están atadas a una sesión. Son una lista de trabajo en orden, sobre el mismo repositorio, y cada una tiene más material del que cabe en 2 horas: lo que no se acaba se sigue en la clase siguiente. Así nadie se queda sin nada que hacer y quien va más lento no se pierde, porque continúa donde lo dejó.

| Orden | Actividad | Criterios | Ritmo orientativo |
|---|---|---|---|
| 1 | Analizar un proyecto con herramientas de calidad y seguridad | a, b | Sesión 1, tras las diapositivas |
| 2 | Configurar el acceso a un repositorio en una organización de GitHub | d | Sesión 2 |
| 3 | Preparar el acceso a los entornos de revisión y producción en AWS | c | Sesión 3 |
| 4 | Validar automáticamente cada cambio de la API | e | Sesión 4 |
| 5 | Analizar la seguridad del código y vigilar las dependencias | f, g | Sesión 5 |
| 6 | Publicar la imagen y desplegarla en los entornos de revisión y producción | c, g | Sesión 6 |

Cada sesión empieza con unos 15 minutos de diapositivas de la actividad que toca, aunque haya quien todavía esté terminando la anterior. Lo único que no puede quedar pendiente es lo que necesita la actividad siguiente:

- Antes de la 3: la organización, el repositorio y la regla de `main` (Actividad 2, apartado de requisitos).
- Antes de la 6: los dos servidores funcionando y los entornos de GitHub (Actividad 3) y el trabajo `imagen` del flujo (Actividad 4).

Lo demás (incidentes, ampliaciones, decidir qué se arregla) se puede ir cerrando en cualquier momento antes del examen.

El examen práctico es conjunto con la unidad 6 y va en la sesión siguiente a esa unidad, con una parte y una nota separadas para cada RA.

Evaluación según la programación: 60 % examen y 40 % actividades. Las actividades 2 a 6 son individuales y van sobre el mismo repositorio, así que cada una necesita la anterior terminada. Cada alumno tiene un compañero revisor, y él hace de revisor del suyo: está en el equipo `operaciones` de su organización, aprueba los cambios del `Dockerfile` y de `.github` y la salida a producción, y con su cuenta se prueban las restricciones. La nota es individual.

Cada actividad termina con una ampliación para quien acabe antes, de forma que nadie se quede parado.

Qué no repite de Integración continua: allí trabajaron GitLab, Python, ruff, pre-commit, pytest, bandit, gitleaks y pip-audit. Aquí cambian la forja (GitHub), el lenguaje (Node), el ámbito (organización y entornos) y las herramientas (hadolint, Semgrep, Trivy, CodeQL, Dependabot). gitleaks solo aparece en la Actividad 1 como ejemplo dentro de la clasificación.

## Antes de la primera sesión

**1. La plantilla `api-citas`**

1. Cread un repositorio público `api-citas` en vuestra cuenta de GitHub y subid el contenido de la carpeta `api-citas` del zip, incluido `package-lock.json` (sin él fallan `npm ci` y el `Dockerfile`).
2. *Settings* > marcad *Template repository*.

El proyecto ya está comprobado: ESLint 10 sin errores y 7 pruebas en verde con el 100 % de las líneas cubiertas.

La plantilla lleva dos fallos a propósito que no hay que corregir: la imagen base `node:16-bullseye` y `lodash 4.17.15`. Son los que Trivy y Dependabot detectan en la Actividad 5.

**2. El laboratorio**

Subid `laboratorio-herramientas.zip` a Aules. El token de `config.py` es inventado.

**3. AWS Academy**

Cread la clase del Learner Lab y dad de alta al alumnado. Cada alumno tiene su propio laboratorio y su propio presupuesto.

**4. El Learner Lab**

- Clase creada como «AWS Academy Learner Lab» (es el antiguo «Learner Lab – Foundation Services»). La fecha de fin tiene que ser posterior al final del RA7: lo que crea el alumnado se conserva hasta esa fecha.
- Invitad a los cinco alumnos con su correo antes de la sesión 1. Se dan de alta en el último apartado de la Actividad 1.
- Las clases duran 2 horas y la sesión del laboratorio 4, así que nunca se corta en mitad de una clase. Aun así, que pulsen *End Lab* al acabar: si no, las instancias siguen encendidas hasta completar las 4 horas.
- Desde vuestro panel del curso se ve el gasto y el tiempo de cada alumno. Lo que más consume es cada IP elástica, que cobra las 24 horas del día aunque la instancia esté parada.
- El alumnado tiene la *Guía del Learner Lab* (PDF aparte) con la rutina de cada clase y las normas.

**5. La red del aula**

Comprobado el 21 de diciembre de 2026 desde un portátil del alumnado (Ubuntu MATE) en la red del instituto: el SSH saliente por el puerto 22 funciona, se llega a Docker Hub y a GHCR, y el SSH por el 443 está cortado (no hace falta). Las órdenes de las actividades se escriben tal cual en la terminal de Ubuntu.

Lo único lento son las descargas: unos 4 minutos solo para Semgrep, Trivy y la base de datos de vulnerabilidades, con la red para un único portátil. Con todo el grupo a la vez puede llevarse media sesión, así que conviene que las imágenes estén descargadas antes de la sesión 1. Se quedan guardadas en el portátil:

```bash
docker pull hadolint/hadolint:v2.17.0
docker pull semgrep/semgrep:1.190.0
docker pull zricethezav/gitleaks:v8.30.1
docker pull aquasec/trivy:0.77.0
docker run --rm -v trivy-cache:/root/.cache/trivy aquasec/trivy:0.77.0 image --download-db-only
```

Las órdenes de Trivy de la Actividad 1 llevan un volumen `trivy-cache` para que la base de datos se descargue una vez y se reutilice. Sin él, se volvería a bajar en cada análisis.

**6. Versiones**

Todas las imágenes y acciones van con versión fija. En marzo de 2026 atacaron la cadena de suministro de Trivy: publicaron una versión con malware (0.69.4) y movieron casi todas las etiquetas de `aquasecurity/trivy-action` hasta la 0.34.2 a código que robaba credenciales. Por eso las acciones de terceros se fijan por commit (SHA) y se usan versiones posteriores al incidente (Trivy 0.77.0 y `trivy-action` 0.36.0). Versiones a fecha de diciembre de 2026: `actions/checkout` y `actions/setup-node` v7, `hadolint-action` v3.5.0, `trivy-action` v0.36.0, Node 24 y 26 (las dos LTS). GitHub retiró Node 20 de sus runners en septiembre de 2026, así que las versiones antiguas de las acciones (`@v4`) ya no se deben usar.

## Actividad 1

- Semgrep usa las reglas `p/python` del registro. Necesita Internet. No uséis `--config auto`, que no funciona con las métricas desactivadas.
- Las cuatro funciones (`hadolint`, `semgrep`, `gitleaks`, `trivy`) solo existen en la terminal donde se pegan. Si alguien abre otra terminal y le sale `orden no encontrada`, tiene que volver a pegarlas.
- hadolint monta la carpeta (no lee el `Dockerfile` por la entrada) para que vea el `.hadolint.yaml` de la ampliación.
- gitleaks y Trivy terminan con código de error cuando encuentran algo. Es lo esperado.
- Códigos de salida esperados en el paso 3 (sacados de la documentación de cada herramienta, pendientes de comprobar en un portátil del aula): hadolint 1 con `warning` y 0 con `error` (todos sus hallazgos son avisos), Trivy 1 en los dos casos (PyYAML 5.3 tiene una vulnerabilidad crítica con solución), Semgrep 0 sin `--error` y 1 con él, gitleaks 1 por defecto y 0 con `--exit-code 0`.
- Reconocimiento de la cuenta (paso 6). Lo importante es que interpreten las respuestas, no la orden exacta:
  - `aws sts get-caller-identity`: un rol asumido (`assumed-role/voclabs/...`), no un usuario. Por eso las credenciales caducan con la sesión.
  - `aws ec2 describe-vpcs --filters Name=is-default,Values=true` y `aws ec2 describe-subnets`: 172.31.0.0/16, con una subred por zona (seis en us-east-1).
  - `aws ec2 describe-key-pairs`: `vockey`.
  - `aws ec2 describe-images --owners 099720109477 --filters "Name=name,Values=ubuntu/images/hvm-ssd-gp3/ubuntu-noble-24.04-amd64-server-*" --query 'sort_by(Images,&CreationDate)[-1].ImageId'`
  - `aws ec2 run-instances --dry-run --image-id <AMI> --instance-type t3.micro`: `DryRunOperation`, es decir, estaría permitido. Con `c5.24xlarge`: `UnauthorizedOperation`, porque el Learner Lab limita los tipos de instancia. `aws iam create-user`: `AccessDenied`. Consecuencia: en la unidad 6 no se puede usar OIDC ni un usuario propio para GitHub Actions.
  - Si CloudShell no estuviera disponible, la misma CLI funciona desde el portátil con Docker y las credenciales de *AWS Details*: `docker run --rm -e AWS_ACCESS_KEY_ID -e AWS_SECRET_ACCESS_KEY -e AWS_SESSION_TOKEN -e AWS_DEFAULT_REGION=us-east-1 amazon/aws-cli sts get-caller-identity`.
- Política razonable: bloquear secretos, vulnerabilidades críticas con solución y los hallazgos de Semgrep de severidad alta. Dejar como aviso el estilo de hadolint y las vulnerabilidades sin solución.
- Hallazgos que deben salir: hadolint (`python:latest`, `apt-get` sin versión ni limpieza, `CMD` sin formato JSON), Semgrep (`shell=True` y `yaml.load`), gitleaks (token de `config.py`), Trivy fs (`PyYAML`, `requests` y `flask`), Trivy config (contenedor como root y puerto 22).

## Actividad 2

- Las reglas (rulesets), la revisión obligatoria de propietarios y los entornos con aprobación solo están en el plan gratuito para repositorios públicos. Por eso todo es público.
- Antes de exigir 2FA en la organización, comprobad que el compañero revisor ya la tiene activa. Si no, GitHub lo expulsa.
- Las reglas también se aplican al propietario de la organización salvo que esté en la lista de excepciones. Dejadla vacía, excepto en la regla de etiquetas (rol *Repository admin*). Así el revisor, con Maintain, no puede crear etiquetas.
- Los cambios del `Dockerfile` y de `.github` los propone el alumno y los aprueba su revisor. Si el revisor falta un día, el alumno os puede añadir a `operaciones` temporalmente para desbloquearlo.
- Los tokens *fine-grained* de una organización necesitan aprobación por defecto: el alumno la da en *Settings* > *Personal access tokens* > *Pending requests*.
- Los nombres de organización en minúsculas evitan problemas en la Actividad 5 con el registro de imágenes.
- Incidente del token: revocarlo en la organización corta el acceso a sus repositorios privados, pero el token sigue existiendo. Como el repositorio es público, la comprobación fiable es que el dueño lo borre y `api.github.com/user` responda `Bad credentials`. En el registro aparecen la petición, la aprobación y la revocación (`personal_access_token.request_created`, `.request_approved`, `.access_revoked`). Lo que se busca es que no se limiten a borrar el issue: el token sigue siendo válido aunque ya no se vea.
- Incidente de la baja: lo limpio es sacarlo de la organización (pierde todo de una vez) y volver a invitarlo. Sacarlo solo del equipo también vale si comprueban que no le queda acceso por otro lado.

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
- Con la matriz, los nombres son `codigo (24)` y `codigo (26)`. Hay que marcar los dos.
- `npm test` usa el ejecutor de pruebas de Node con un mínimo del 80 % de cobertura. Necesita Node 22.8 o superior. La matriz usa las dos LTS actuales, 24 y 26.
- Para fijar una acción por commit, el SHA de cada versión está en la página *Releases* o *Tags* de su repositorio. Dependabot (Actividad 5) los actualiza después.
- Solución de la prueba de fuego: ESLint marca la variable sin usar, la prueba del `201` falla y hadolint avisa de `latest` (DL3007).
- Resumen con la cobertura: basta con guardar la salida de `npm test` y añadir la línea `all files` a `$GITHUB_STEP_SUMMARY`. GitHub ejecuta los pasos con `bash -eo pipefail`, así que un `npm test | tee salida.txt` sigue fallando si fallan las pruebas.

## Actividad 5

- CodeQL, la protección de secretos y Dependabot son gratuitos en repositorios públicos.
- La protección de secretos solo reconoce tokens con formato real. Por eso se prueba con un token *fine-grained* sin permisos, que hay que revocar en cuanto acaba la prueba.
- El análisis de Trivy en la pull request falla por la imagen base y por `lodash`. Si se arregla solo una de las dos cosas sigue fallando, por eso el enunciado pide arreglar las dos en la misma pull request.
- Revisad antes de la sesión la última versión de `aquasecurity/trivy-action` y, si ha cambiado, actualizad el SHA y el comentario.
- Si `node:24-alpine` todavía muestra alguna vulnerabilidad alta con solución, se resuelve con la etiqueta de la última versión de Node 24 (por ejemplo `node:24.x-alpine`).
- `lodash` 4.17.15 tiene dos vulnerabilidades altas con solución (contaminación de prototipos e inyección de órdenes en `template`). Dependabot propone la última, 4.18.x.
- Decidir qué se arregla: la sintaxis de caducidad de `.trivyignore` es `CVE-XXXX-YYYY exp:AAAA-MM-DD`. Al pasar la fecha, Trivy vuelve a tener en cuenta la vulnerabilidad y el trabajo falla otra vez, que es justo lo que se quiere. Lo importante de la tabla es el motivo de cada decisión, no cuántas alertas cierran.

## Actividad 6

- Para que el paquete se pueda hacer público, la organización debe permitir paquetes públicos (*Settings* > *Packages*).
- El nombre de la imagen se pasa a minúsculas en el flujo (`${GITHUB_REPOSITORY,,}`) porque GHCR no admite mayúsculas.
- Si se acaba la sesión de AWS en mitad del despliegue, basta con volver a arrancar el laboratorio y relanzar el flujo.
- La comprobación final reintenta `/salud` durante unos 30 segundos (`--retry`) en lugar de esperar un tiempo fijo, que es lo que se hace en un despliegue real: el contenedor tarda un poco en arrancar.
- Esta actividad deja montado el recorrido completo que se reutiliza en las unidades 6 y 7: allí las máquinas se crean con Terraform y el despliegue se hace con Ansible.
- Volver atrás: el dato se declara en `on: workflow_dispatch: inputs:` y se usa como `${{ inputs.etiqueta }}`. El trabajo usa `environment: produccion`, así que pide la misma aprobación. Para probarlo hacen falta al menos dos imágenes publicadas: la del cambio de `/salud` y la anterior.

## Pendiente

- Examen práctico conjunto con la unidad 6.
