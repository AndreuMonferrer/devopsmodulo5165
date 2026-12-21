<div class="cabecera"><span>Metodología DevOps: preparación de entornos</span><span>Unidad 6. Infraestructura como código</span></div>

<p class="etiqueta">Actividad 3</p>

# Crear la infraestructura desde un flujo de trabajo con credenciales

<p class="criterios">Criterios de evaluación: b, d</p>

Hasta ahora `apply` se lanza desde un portátil. En un equipo eso no vale: nadie sabe qué se ha aplicado ni quién lo ha revisado. A partir de aquí la infraestructura solo cambia por pull request: en la pull request se ve el plan y al fusionar se aplica, primero en revisión y, con aprobación, en producción.

## 1. Credenciales

El flujo usa las credenciales del Learner Lab, guardadas como secretos del repositorio: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` y `AWS_SESSION_TOKEN`.

Caducan con cada sesión, así que al empezar cada clase hay que actualizarlas. Desde la carpeta del repositorio, con la CLI de GitHub (`gh`):

```bash
gh secret set AWS_ACCESS_KEY_ID --body "VALOR"
gh secret set AWS_SECRET_ACCESS_KEY --body "VALOR"
gh secret set AWS_SESSION_TOKEN --body "VALOR"
```

## 2. El flujo

`.github/workflows/infraestructura.yml`:

```yaml
name: Infraestructura
on:
  pull_request:
    paths: ["infra/**"]
  push:
    branches: [main]
    paths: ["infra/**"]

env:
  AWS_ACCESS_KEY_ID: ${{ secrets.AWS_ACCESS_KEY_ID }}
  AWS_SECRET_ACCESS_KEY: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
  AWS_SESSION_TOKEN: ${{ secrets.AWS_SESSION_TOKEN }}
  AWS_REGION: us-east-1

concurrency:
  group: infraestructura
  cancel-in-progress: false

defaults:
  run:
    working-directory: infra

jobs:
  plan:
    if: github.event_name == 'pull_request'
    runs-on: ubuntu-latest
    strategy:
      matrix:
        entorno: [revision, produccion]
    steps:
      - uses: actions/checkout@v7
      - uses: hashicorp/setup-terraform@v4
        with:
          terraform_wrapper: false
      - run: terraform fmt -check
      - run: terraform init -input=false
      - run: terraform workspace select ${{ matrix.entorno }}
      - run: terraform validate
      - run: terraform plan -var-file=${{ matrix.entorno }}.tfvars
```

## 3. Aplicar al fusionar

Añadid dos trabajos que solo se ejecuten en el push a `main`:

- `aplicar-revision`, con `environment: revision`, que lanza `terraform apply -auto-approve -var-file=revision.tfvars` en su espacio de trabajo.
- `aplicar-produccion`, con `needs: aplicar-revision` y `environment: produccion`, igual pero con producción. Se queda esperando la aprobación de `operaciones`.

La condición para que un trabajo solo se ejecute al fusionar es `if: github.event_name == 'push'`. El bloque `concurrency` del principio hace que dos ejecuciones nunca apliquen a la vez: la segunda espera a que acabe la primera, como haría un equipo con un solo estado compartido.

## 4. Comprobarlo

1. En una rama, cambiad en `revision.tfvars` el tipo de instancia a `t3.small` y abrid la pull request. Leed el plan de los dos entornos: ¿por qué en producción no cambia nada?
2. Fusionadla y seguid la ejecución hasta el final.
3. Volved a `t3.micro` por el mismo camino.
4. Probad a lanzar el flujo con las credenciales caducadas: ¿qué error da y dónde se ve?

<div class="ampliacion">

## Ampliación

1. Haced que el plan se publique como comentario en la pull request, para revisarlo sin abrir el registro del flujo.
2. Guardad el plan como fichero (`-out`) en el trabajo de la pull request y explicad por qué en un equipo real se aplica ese plan exacto y no uno nuevo.
3. Añadid al trabajo `plan` el análisis de Trivy sobre `infra/` y haced que bloquee la pull request si encuentra algo grave.

</div>

## Entrega

- Fichero `infraestructura.yml` final.
- Captura del plan de los dos entornos en la pull request.
- Captura de la ejecución completa con la aprobación de producción.
- Respuestas a las preguntas del apartado 4.
