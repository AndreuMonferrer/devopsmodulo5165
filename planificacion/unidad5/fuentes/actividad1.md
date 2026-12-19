<div class="cabecera"><span>Metodología DevOps: preparación de entornos</span><span>Unidad 5. Repositorios y calidad del código</span></div>

<p class="etiqueta">Actividad 1</p>

# Analizar un proyecto con herramientas de calidad y seguridad

<p class="criterios">Criterios de evaluación: a, b</p>

El proyecto `laboratorio-herramientas` (en Aules) es una pequeña aplicación web en Python con fallos metidos a propósito. Hay que pasarle cinco herramientas, sin instalar ninguna: todas se ejecutan como contenedores de Docker.

Descomprimid el proyecto y abrid una terminal dentro de la carpeta. Todas las órdenes se lanzan desde ahí.

## Las herramientas

**hadolint**, linter de Dockerfile:

```bash
docker run --rm -i hadolint/hadolint < Dockerfile
```

**Semgrep**, análisis estático del código (SAST):

```bash
docker run --rm -v "$PWD:/src" semgrep/semgrep semgrep scan --config p/python --metrics off
```

**gitleaks**, búsqueda de secretos:

```bash
docker run --rm -v "$PWD:/repo" zricethezav/gitleaks:latest dir /repo -v
```

**Trivy**, dependencias con vulnerabilidades conocidas (SCA):

```bash
docker run --rm -v "$PWD:/proyecto" aquasec/trivy fs --scanners vuln /proyecto
```

**Trivy**, errores de configuración del Dockerfile:

```bash
docker run --rm -v "$PWD:/proyecto" aquasec/trivy config /proyecto
```

## Qué hay que hacer

1. Ejecutad las cinco órdenes y leed la salida de cada una.
2. Completad esta tabla con un hallazgo concreto de cada herramienta:

| Herramienta | Tipo de herramienta | Un hallazgo (fichero, línea y qué es) | Cuándo la ejecutaríais |
|---|---|---|---|
| hadolint | | | |
| Semgrep | | | |
| gitleaks | | | |
| Trivy fs | | | |
| Trivy config | | | |

En la última columna elegid uno o varios momentos: en el portátil antes del commit, en cada pull request, de forma programada o antes de publicar la imagen. Justificadlo en una línea.

3. Corregid en el proyecto tres de los hallazgos, uno de ellos el secreto, y volved a pasar la herramienta para comprobar que ya no aparece.
4. Responded: ¿cuál de estas herramientas pondríais para que bloquee una fusión en `main` y cuál dejaríais solo como aviso? ¿Por qué?

## Antes de terminar

- Activad la verificación en dos pasos (2FA) en vuestra cuenta de GitHub.
- Entrad en el Learner Lab de AWS Academy y comprobad que podéis arrancar el laboratorio.

<div class="ampliacion">

## Ampliación

1. Comparad dos imágenes base con Trivy y anotad cuántas vulnerabilidades críticas y altas tiene cada una:

```bash
docker run --rm aquasec/trivy image --severity CRITICAL,HIGH python:3.8-slim-buster
docker run --rm aquasec/trivy image --severity CRITICAL,HIGH python:3.13-slim
```

¿Por qué hay tanta diferencia? ¿Qué imagen base pondríais en el `Dockerfile`?

2. hadolint avisa de algo que en este proyecto decidís aceptar. Cread un fichero `.hadolint.yaml` que ignore esa regla concreta y escribid en un comentario por qué.
3. Marcad un hallazgo de Semgrep como falso positivo con un comentario `# nosemgrep` y justificad en el documento por qué lo es o por qué no deberíais hacerlo.

</div>

## Entrega

Documento con la tabla, la respuesta a la pregunta y las capturas de las tres correcciones (antes y después).
