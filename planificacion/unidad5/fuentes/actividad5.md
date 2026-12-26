<div class="cabecera"><span>Metodología DevOps: preparación de entornos</span><span>Unidad 5. Repositorios y calidad del código</span></div>

<p class="etiqueta">Actividad 5</p>

# Analizar la seguridad del código y vigilar las dependencias

<p class="criterios">Criterios de evaluación: f, g</p>

La API ya se valida en cada cambio. Ahora falta que se revise su seguridad de forma periódica y que ninguna imagen con vulnerabilidades conocidas pueda pasar a `main`.

## 1. Análisis periódico del código

- Activad CodeQL en *Settings* > *Code security* (o *Advanced Security*) > *Code scanning*, con la configuración por defecto.
- Comprobad en su configuración que se ejecuta en cada pull request y una vez por semana.
- Revisad los resultados en la pestaña *Security*.

## 2. Secretos

- Activad la protección de secretos al hacer push (*Push protection*).
- Comprobadlo: cread un token *fine-grained* sin ningún permiso, pegadlo en un fichero e intentad hacer push. GitHub debe rechazarlo.
- Revocad el token y deshaced el commit (`git reset HEAD~1`).

## 3. Dependencias

- Activad *Dependabot alerts* y *Dependabot security updates*.
- Por pull request, añadid `.github/dependabot.yml` para que revise cada semana las dependencias de npm, la imagen base del `Dockerfile` y las acciones de los flujos:

```yaml
version: 2
updates:
  - package-ecosystem: npm
    directory: /
    schedule:
      interval: weekly
  - package-ecosystem: docker
    directory: /
    schedule:
      interval: weekly
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
```

Dependabot también vigila las acciones fijadas por commit: cuando sale una versión nueva, propone el commit nuevo con su comentario de versión.

- Revisad la alerta de `lodash`: qué vulnerabilidad es y en qué versión se corrige. No fusionéis todavía la pull request que abre Dependabot.

## 4. Analizar la imagen antes de fusionar

Añadid al flujo `validar.yml` un paso al final del trabajo `imagen` que analice con Trivy la imagen recién construida y haga fallar el trabajo si tiene vulnerabilidades altas o críticas con solución:

```yaml
      - uses: aquasecurity/trivy-action@a9c7b0f06e461e9d4b4d1711f154ee024b8d7ab8 # v0.36.0
        with:
          image-ref: api-citas:${{ github.sha }}
          severity: CRITICAL,HIGH
          ignore-unfixed: true
          exit-code: 1
```

La primera ejecución fallará por dos causas. Como cada una por separado sigue haciendo fallar el análisis, arregladlas en la misma pull request:

- La imagen base: cambiad `node:16-bullseye` por `node:24-alpine`.
- La librería: actualizad `lodash` a la versión que propone Dependabot con `npm install lodash@VERSION` y subid también el `package-lock.json`.

Al fusionarla, Dependabot cierra sola su pull request porque ya no hace falta.

## 5. Decidir qué se arregla

Con todo activado aparecerán más avisos de los que se pueden arreglar a la vez, y en una empresa cada uno se decide y se deja por escrito. Las alertas de CodeQL y Dependabot están en la pestaña *Security* (*Code scanning* y *Dependabot*). Las de Trivy, en el registro del trabajo `imagen`. Para verlas todas, aunque no bloqueen, ejecutad Trivy en vuestro portátil sobre la imagen sin filtrar la gravedad:

```bash
docker build -t api-citas .
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock aquasec/trivy:0.77.0 image api-citas
```

Para cada alerta, decidid:

- **Corregir:** se arregla en una pull request.
- **Aceptar el riesgo:** no tiene solución todavía o no afecta a esta API. Va al fichero `.trivyignore` con una fecha de caducidad (`CVE-XXXX-YYYY exp:2027-03-31`) y un comentario con el motivo. Al caducar, vuelve a bloquear.
- **Falso positivo:** se descarta en GitHub con el botón *Dismiss alert* y el motivo.

Para decidir, mirad en cada una si hay versión corregida, si el código vulnerable se usa de verdad en la API (buscad la función con `grep -r` en `src`) y cómo de grave es según su puntuación CVSS (Common Vulnerability Scoring System, de 0 a 10).

Añadid `.trivyignore` a `CODEOWNERS` para que ningún riesgo se acepte sin que lo apruebe `operaciones`. Al menos una alerta tiene que acabar en cada una de las tres decisiones.

<div class="ampliacion">

## Ampliación

1. Haced que Trivy guarde su informe en formato SARIF y subidlo a la pestaña *Security* con `github/codeql-action/upload-sarif`, para tener todos los hallazgos en el mismo sitio.
2. Activad en GitHub que las alertas de Dependabot de gravedad baja se descarten solas (*auto-triage rules*) y explicad qué ganáis y qué arriesgáis.
3. ¿Qué diferencia hay entre una alerta de Dependabot y una de CodeQL? Poned un ejemplo de cada una sacado de vuestro repositorio.

</div>

## Entrega

- Captura de los resultados de CodeQL y de un push rechazado por contener un secreto.
- Captura de la alerta de `lodash` y de cómo queda resuelta.
- Captura del trabajo `imagen` fallando en Trivy y, después, pasando.
- Tabla de alertas: cada una con su decisión (corregir, aceptar o falso positivo) y el motivo, y el fichero `.trivyignore`.
