<div class="cabecera"><span>Metodología DevOps: preparación de entornos</span><span>Unidad 6. Infraestructura como código</span></div>

<p class="etiqueta">Actividad 2</p>

# Definir los entornos de revisión y producción con parámetros y reglas de seguridad

<p class="criterios">Criterios de evaluación: a, c</p>

Revisión y producción deben ser iguales en su forma y distintos solo en lo que se decide: tamaño, quién entra y cómo se protegen los datos. Para eso se usan los mismos ficheros con un fichero de parámetros por entorno. Al terminar, estos servidores sustituyen a los que creasteis a mano en la unidad 5.

## 1. Estado compartido

El estado no puede quedarse en un portátil: lo necesita cualquiera que trabaje en la infraestructura y, en la próxima actividad, GitHub Actions.

- Cread a mano en la consola un bucket de S3 para el estado, por ejemplo `tfstate-NOMBRE-ORGANIZACION`, con el acceso público bloqueado y el control de versiones activado.
- Añadid a `versions.tf`, dentro del bloque `terraform`:

```hcl
  backend "s3" {
    bucket       = "tfstate-NOMBRE-ORGANIZACION"
    key          = "citas/terraform.tfstate"
    region       = "us-east-1"
    use_lockfile = true
  }
```

- Cread un espacio de trabajo por entorno:

```bash
terraform init
terraform workspace new revision
terraform workspace new produccion
```

## 2. Parámetros

`variables.tf` con estas variables: `entorno`, `tipo_instancia`, `clave_despliegue` (ruta del fichero `.pub`) y `versionado_copias` (verdadero o falso).

| Parámetro | `revision.tfvars` | `produccion.tfvars` |
|---|---|---|
| `entorno` | `revision` | `produccion` |
| `tipo_instancia` | `t3.micro` | `t3.small` |
| `clave_despliegue` | `claves/despliegue_revision.pub` | `claves/despliegue_produccion.pub` |
| `versionado_copias` | `false` | `true` |

Sustituid en `main.tf` todos los valores fijos por variables. Los nombres de los recursos deben llevar el entorno, por ejemplo `citas-${var.entorno}`, y todos los recursos la etiqueta `Entorno`.

## 3. Seguridad de cada entorno

Añadid a `main.tf`:

- **Acceso a la API de metadatos:** la instancia solo admite IMDSv2, la versión con token, que impide que una petición falsificada robe credenciales.

```hcl
  metadata_options {
    http_tokens = "required"
  }
```

- **Almacenamiento:** un bucket `citas-copias-ENTORNO-NOMBRE` para las copias de seguridad de cada entorno, con el acceso público bloqueado, cifrado y, solo en producción, con versiones. Recursos: `aws_s3_bucket`, `aws_s3_bucket_public_access_block`, `aws_s3_bucket_server_side_encryption_configuration` y `aws_s3_bucket_versioning`.
- **Red:** cada entorno con su propio grupo de seguridad.

Y cread `SEGURIDAD.md` en la raíz del repositorio con una tabla por entorno que recoja:

| Recurso | Quién o qué accede | Con qué permiso | Dónde está definido |
|---|---|---|---|
| Código (`api-citas`) | | | |
| Servidor por SSH | | | |
| Docker del servidor | | | |
| Bucket de copias | | | |
| API de AWS | | | |
| Despliegue | | | |

En la columna «Dónde está definido», indicad el fichero o la pantalla exacta: la regla de GitHub, el entorno de GitHub, `main.tf`, el script de arranque.

## 4. Crear los dos entornos

```bash
terraform workspace select revision
terraform apply -var-file=revision.tfvars
terraform workspace select produccion
terraform apply -var-file=produccion.tfvars
```

Después:

1. Actualizad la variable `HOST` de cada entorno de GitHub con las IP nuevas y lanzad el flujo de despliegue de la unidad 5 para comprobar que todo sigue funcionando.
2. Borrad desde la consola las instancias creadas a mano en la unidad 5 y liberad sus IP elásticas.

<div class="ampliacion">

## Ampliación

1. Añadid a cada bucket una regla de ciclo de vida que borre las copias de más de 30 días en revisión y de más de 90 en producción.
2. Pasad Trivy en modo `config` sobre `infra/` y corregid lo que encuentre o justificad por qué no.
3. ¿Qué pasaría si alguien lanzara `apply` con `produccion.tfvars` estando en el espacio de trabajo `revision`? Proponed una forma de evitarlo con una `validation` en la variable `entorno`.

</div>

## Entrega

- Ficheros `variables.tf`, `revision.tfvars`, `produccion.tfvars` y `SEGURIDAD.md`.
- Captura del bucket de estado con los dos ficheros de estado.
- Captura de las dos instancias y de los dos buckets de copias en la consola.
- Captura del despliegue de la API funcionando en las IP nuevas.
