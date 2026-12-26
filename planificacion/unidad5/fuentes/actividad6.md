<div class="cabecera"><span>Metodología DevOps: preparación de entornos</span><span>Unidad 5. Repositorios y calidad del código</span></div>

<p class="etiqueta">Actividad 6</p>

# Publicar la imagen y desplegarla en los entornos de revisión y producción

<p class="criterios">Criterios de evaluación: c, g</p>

Falta el último tramo: publicar la imagen en el registro de GitHub (GHCR) y desplegarla sola en revisión y, con aprobación, en producción. Antes de publicar se vuelve a analizar la imagen, porque entre la pull request y la fusión pueden haber aparecido vulnerabilidades nuevas.

## 1. Publicar la imagen

Cread `.github/workflows/desplegar.yml`:

```yaml
name: Publicar y desplegar
on:
  push:
    branches: [main]

jobs:
  publicar:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      packages: write
    outputs:
      imagen: ${{ steps.nombre.outputs.imagen }}
    steps:
      - uses: actions/checkout@v7
      - id: nombre
        run: echo "imagen=ghcr.io/${GITHUB_REPOSITORY,,}:${GITHUB_SHA::7}" >> "$GITHUB_OUTPUT"
      - run: docker build -t ${{ steps.nombre.outputs.imagen }} .
      - uses: aquasecurity/trivy-action@a9c7b0f06e461e9d4b4d1711f154ee024b8d7ab8 # v0.36.0
        with:
          image-ref: ${{ steps.nombre.outputs.imagen }}
          severity: CRITICAL,HIGH
          ignore-unfixed: true
          exit-code: 1
      - run: echo "${{ secrets.GITHUB_TOKEN }}" | docker login ghcr.io -u ${{ github.actor }} --password-stdin
      - run: docker push ${{ steps.nombre.outputs.imagen }}
```

Cuando se publique la primera vez, entrad en la página del paquete (*Packages*) y cambiad su visibilidad a pública para que los servidores puedan descargarla.

## 2. Desplegar en revisión

Añadid al mismo fichero:

```yaml
  revision:
    needs: publicar
    runs-on: ubuntu-latest
    environment: revision
    steps:
      - name: Preparar la clave
        run: |
          mkdir -p ~/.ssh
          echo "${{ secrets.SSH_KEY }}" > ~/.ssh/id_ed25519
          chmod 600 ~/.ssh/id_ed25519
          ssh-keyscan -H ${{ vars.HOST }} >> ~/.ssh/known_hosts
      - name: Desplegar
        run: |
          ssh ${{ vars.SSH_USER }}@${{ vars.HOST }} bash -s <<FIN
          set -e
          docker pull ${{ needs.publicar.outputs.imagen }}
          docker rm -f api-citas 2>/dev/null || true
          docker run -d --name api-citas --restart unless-stopped \
            --memory 256m -p 80:3000 ${{ needs.publicar.outputs.imagen }}
          FIN
      - name: Comprobar
        run: curl --fail --retry 10 --retry-delay 3 --retry-all-errors http://${{ vars.HOST }}/salud
```

## 3. Desplegar en producción

Añadid un trabajo `produccion` igual que `revision`, pero con `needs: revision` y `environment: produccion`. Producción solo se despliega si revisión ha ido bien y alguien de `operaciones` lo aprueba.

Nadie puede aprobar un despliegue que ha lanzado él mismo: la pull request la fusionáis vosotros y producción la aprueba vuestro compañero revisor.

## 4. Comprobar el recorrido completo

1. Cambiad el mensaje de `/salud` para que devuelva también la versión, por ejemplo `{"estado": "ok", "version": "1.1.0"}`, y ajustad su prueba.
2. Abrid la pull request, esperad a que pase la validación y fusionadla.
3. Seguid el flujo: publicación, despliegue en revisión, espera de aprobación y despliegue en producción.
4. Comprobad con `curl http://IP/salud` que cada servidor tiene la versión nueva justo cuando toca: revisión antes de aprobar y producción después.

## 5. Volver atrás

Una versión ha llegado a producción con un fallo que las pruebas no detectaron. Hay que poder volver a la anterior en minutos, sin tocar el código ni esperar a un nuevo despliegue completo.

Cread `.github/workflows/volver.yml`. Se lanza a mano desde la pestaña *Actions* (*Run workflow*) y pide la etiqueta de la imagen:

```yaml
name: Volver a una versión anterior
on:
  workflow_dispatch:
    inputs:
      etiqueta:
        description: Etiqueta de la imagen (los 7 primeros caracteres del commit)
        required: true

jobs:
  produccion:
    runs-on: ubuntu-latest
    environment: produccion
    steps:
      # Completad: preparar la clave, desplegar y comprobar
```

- Completad los pasos a partir del trabajo `produccion` de `desplegar.yml`. La imagen ahora es `ghcr.io/` + el repositorio en minúsculas + `:${{ inputs.etiqueta }}`.
- Las etiquetas publicadas se ven en la página del paquete en GHCR.
- Probadlo: volved a la versión anterior y comprobad con `curl` que producción responde con ella y revisión sigue con la nueva.

<div class="ampliacion">

## Ampliación

1. Publicad también la imagen con su versión cuando se cree una etiqueta `v*` (por ejemplo `ghcr.io/...:v1.0.0`), además de la etiqueta del commit.
2. Generad la lista de componentes de la imagen (SBOM) en formato CycloneDX con Trivy y guardadla como artefacto del flujo.
3. ¿Qué diferencia hay entre desplegar `ghcr.io/...:latest` y la imagen por la etiqueta de su commit? ¿Cuál es más seguro para producción y por qué?

</div>

## Entrega

- Captura de la ejecución completa del flujo, con la aprobación de producción.
- Captura del paquete publicado en GHCR con sus versiones.
- Captura de `curl http://IP/salud` en los dos servidores antes y después de aprobar producción.
- Captura de la vuelta atrás: el flujo `volver.yml` y la respuesta de producción con la versión anterior.
