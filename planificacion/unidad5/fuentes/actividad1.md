<div class="cabecera"><span>Metodología DevOps: preparación de entornos</span><span>Unidad 5. Repositorios y calidad del código</span></div>

<p class="etiqueta">Actividad 1</p>

# Analizar un proyecto con herramientas de calidad y seguridad

<p class="criterios">Criterios de evaluación: a, b</p>

El proyecto `laboratorio-herramientas` (en Aules) es una pequeña aplicación web en Python con fallos metidos a propósito. Hay que pasarle cuatro herramientas, una de ellas dos veces, sin instalar ninguna: todas se ejecutan como contenedores de Docker. Cada imagen va con su versión fijada, nunca `latest`: en marzo de 2026 unos atacantes publicaron una versión de Trivy con malware, y quien descargaba `latest` esos días se la llevó. Trivy guarda además su base de datos de vulnerabilidades en un volumen (`trivy-cache`) para no descargarla en cada análisis.

Descomprimid el proyecto y abrid una terminal dentro de la carpeta. Todas las órdenes se lanzan desde ahí.

## Las herramientas

Pegad primero estas cuatro funciones en la terminal. Cada una lanza el contenedor de su herramienta con la carpeta actual montada, y así las órdenes quedan cortas. Duran mientras la terminal esté abierta:

```bash
hadolint() { docker run --rm -v "$PWD:/w" -w /w hadolint/hadolint:v2.17.0 hadolint "$@"; }
semgrep()  { docker run --rm -v "$PWD:/src" semgrep/semgrep:1.190.0 semgrep "$@"; }
gitleaks() { docker run --rm -v "$PWD:/repo" zricethezav/gitleaks:v8.30.1 "$@"; }
trivy()    { docker run --rm -v trivy-cache:/root/.cache/trivy -v "$PWD:/proyecto" aquasec/trivy:0.77.0 "$@"; }
```

| Herramienta | Qué analiza | Orden |
|---|---|---|
| hadolint | El Dockerfile (linter) | `hadolint Dockerfile` |
| Semgrep | El código, en busca de patrones peligrosos (SAST) | `semgrep scan --config p/python --metrics off` |
| gitleaks | Secretos escritos en los ficheros | `gitleaks dir /repo -v` |
| Trivy fs | Dependencias con vulnerabilidades conocidas (SCA) | `trivy fs --scanners vuln /proyecto` |
| Trivy config | Errores de configuración del Dockerfile | `trivy config /proyecto` |

## Qué hay que hacer

1. Ejecutad los cinco análisis y leed la salida de cada uno.
2. Completad esta tabla con un hallazgo concreto de cada herramienta:

| Herramienta | Tipo de herramienta | Un hallazgo (fichero, línea y qué es) | Cuándo la ejecutaríais |
|---|---|---|---|
| hadolint | | | |
| Semgrep | | | |
| gitleaks | | | |
| Trivy fs | | | |
| Trivy config | | | |

En la última columna elegid uno o varios momentos: en el portátil antes del commit, en cada pull request, de forma programada o antes de publicar la imagen. Justificadlo en una línea.

## Decidir qué bloquea el cambio

En la integración continua, una herramienta bloquea el cambio cuando termina con un código de salida distinto de 0. Cada herramienta tiene opciones para decidir cuándo ocurre.

3. Ejecutad cada pareja de órdenes y anotad el código de salida con `echo $?` justo después de cada una:

```bash
# hadolint: fallar con cualquier aviso o solo con errores
hadolint --failure-threshold warning Dockerfile
hadolint --failure-threshold error Dockerfile

# Trivy: fallar con cualquier vulnerabilidad o solo con las críticas que ya tienen solución
trivy fs --scanners vuln --exit-code 1 /proyecto
trivy fs --scanners vuln --exit-code 1 --severity CRITICAL --ignore-unfixed /proyecto

# Semgrep: sin --error solo informa, con --error falla si encuentra algo
semgrep scan --config p/python --metrics off
semgrep scan --config p/python --metrics off --error

# gitleaks: por defecto falla, con --exit-code 0 solo avisa
gitleaks dir /repo
gitleaks dir /repo --exit-code 0
```

4. Con lo que habéis visto, completad vuestra política para este proyecto:

| Herramienta | Bloquea el cambio si... | Solo avisa de... | Opciones que usaríais |
|---|---|---|---|
| hadolint | | | |
| Semgrep | | | |
| gitleaks | | | |
| Trivy fs | | | |
| Trivy config | | | |

Justificad cada fila en una línea: un bloqueo de más frena al equipo sin motivo y uno de menos deja pasar problemas reales.

## Corregir

5. Corregid en el proyecto tres de los hallazgos, uno de ellos el secreto, y volved a pasar la herramienta para comprobar que ya no aparece.

## Reconocer la cuenta de AWS

Antes de desplegar nada en una cuenta que no conocéis, hay que saber con qué identidad se trabaja, qué hay ya creado y qué está permitido. Daos de alta en el Learner Lab con la invitación del correo, arrancad el laboratorio y abrid AWS CloudShell (el icono de terminal de la barra superior de la consola) en us-east-1.

6. Averiguad con la CLI de AWS (`aws <servicio> <acción>`, y `aws <servicio> help` para ver qué acciones hay):
    - Con qué identidad trabajáis y en qué cuenta.
    - El rango de direcciones (CIDR) de la VPC por defecto y en cuántas zonas de disponibilidad tiene subred.
    - Qué pares de claves hay ya creados.
    - El identificador (AMI) de la imagen más reciente de Ubuntu 24.04 que publica Canonical (propietario `099720109477`).
    - Si os dejarían lanzar una `t3.micro` y una `c5.24xlarge` con esa AMI, sin crear ninguna (`--dry-run`), y si podéis crear un usuario de IAM.

| Pregunta | Respuesta | Orden que la da |
|---|---|---|
| Identidad y cuenta | | |
| CIDR y zonas de la VPC por defecto | | |
| Pares de claves | | |
| AMI de Ubuntu 24.04 | | |
| `t3.micro`, `c5.24xlarge` y usuario de IAM | | |

Pistas:

- Las acciones que consultan empiezan por `describe-` o `get-`: `aws sts get-caller-identity`, `aws ec2 describe-vpcs`, `aws ec2 describe-subnets`, `aws ec2 describe-key-pairs`, `aws ec2 describe-images`.
- La respuesta es un JSON largo. Con `--query` os quedáis con lo que interesa y con `--output table` se lee mejor:

```bash
aws ec2 describe-vpcs --filters Name=is-default,Values=true --query "Vpcs[].CidrBlock"
```

- Para la AMI, filtrad por propietario y nombre (`--owners 099720109477 --filters "Name=name,Values=ubuntu/images/hvm-ssd-gp3/ubuntu-noble-24.04-amd64-server-*"`) y ordenad por fecha (`sort_by(Images,&CreationDate)[-1].ImageId`).
- `aws ec2 run-instances --dry-run --image-id AMI --instance-type t3.micro` no crea nada: solo contesta si os dejaría. Para el usuario de IAM, probad `aws iam create-user --user-name prueba`.

En la última fila, explicad qué significa cada respuesta de AWS y qué consecuencias tiene para lo que vais a montar.

7. Activad la verificación en dos pasos (2FA) en vuestra cuenta de GitHub.

<div class="ampliacion">

## Ampliación

1. Comparad dos imágenes base con Trivy y anotad cuántas vulnerabilidades críticas y altas tiene cada una:

```bash
trivy image --severity CRITICAL,HIGH python:3.8-slim-buster
trivy image --severity CRITICAL,HIGH python:3.13-slim
```

¿Por qué hay tanta diferencia? ¿Qué imagen base pondríais en el `Dockerfile`?

2. hadolint avisa de algo que en este proyecto decidís aceptar. Cread un fichero `.hadolint.yaml` que ignore esa regla concreta y escribid en un comentario por qué.
3. Marcad un hallazgo de Semgrep como falso positivo con un comentario `# nosemgrep` y justificad en el documento por qué lo es o por qué no deberíais hacerlo.

</div>

## Entrega

Documento con las tres tablas, el código de salida de cada orden del paso 3 y las capturas de las tres correcciones (antes y después).
