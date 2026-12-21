<div class="cabecera"><span>Metodología DevOps: preparación de entornos</span><span>Unidad 6. Infraestructura como código</span></div>

<p class="etiqueta">Material del profesor</p>

# Guía de la unidad 6

## Cómo encaja

| Sesión | Actividad | Criterios |
|---|---|---|
| 1 | Diapositivas (máximo 30 min) y Actividad 1. Crear un servidor en AWS con Terraform | a, d |
| 2 | Actividad 2. Definir los entornos de revisión y producción con parámetros y reglas de seguridad | a, c |
| 3 | Actividad 3. Crear la infraestructura desde un flujo de trabajo con credenciales | b, d |
| 4 | Actividad 4. Verificar la infraestructura después de cada despliegue | e |
| 5 | Examen práctico conjunto de las unidades 5 y 6 | Todos |

Todo se trabaja sobre el repositorio `api-citas` de la unidad 5, de forma individual y con el mismo compañero revisor. La cadena continúa: la Actividad 1 parte del `infra/arranque.sh` que se guardó en la unidad 5, y al final de la Actividad 2 las máquinas creadas a mano se sustituyen por las de Terraform, sin tocar el flujo de despliegue (solo cambia la variable `HOST`).

Qué no repite de Plataformas de ejecución de contenedores: allí escriben infraestructura como código para montar la plataforma. Aquí lo importante es lo que diferencia un entorno de otro (parámetros, seguridad, aprobaciones) y que se cree y se verifique desde un flujo.

## AWS Academy: lo que hay que saber

- **Credenciales:** cada sesión del Learner Lab genera tres valores (clave, secreto y token de sesión) que caducan al cerrarse la sesión, como mucho en 4 horas. Hay que copiarlos en `~/.aws/credentials` y en los secretos de GitHub al empezar cada clase.
- **Región:** solo `us-east-1`.
- **IAM:** no se pueden crear usuarios ni roles. Por eso la seguridad de la API de AWS se trabaja con IMDSv2 y documentada en `SEGURIDAD.md`, sin roles propios.
- **Al terminar la sesión** las instancias se paran solas. Al volver hay que arrancar el laboratorio y, si hace falta, las instancias.
- **No pulsar nunca *Reset*** en el Learner Lab: borra todos los recursos, incluido el bucket del estado de Terraform.
- **Presupuesto:** dos instancias pequeñas y dos IP elásticas por alumno no dan problemas, pero al acabar el curso hay que destruirlo todo con Terraform.
- **Nombres de bucket:** son únicos en todo AWS. Si el nombre está cogido, añadid las iniciales o un número.

## Antes de la primera sesión

- Comprobad en un portátil del aula que los alias de Terraform y de la CLI de AWS funcionan y que la red deja descargar las imágenes `hashicorp/terraform:1.17` y `amazon/aws-cli`.
- Revisad la última versión 6.x del proveedor `hashicorp/aws`. Si ha salido la 7, mantened `~> 6.0` en el material.
- Para la actividad 3, el alumnado necesita la CLI de GitHub (`gh`). Si no se puede instalar en los portátiles, los secretos se cambian a mano en *Settings* > *Secrets and variables* > *Actions*.

## Actividad 1

- El alias ejecuta Terraform con el usuario del portátil para que la carpeta `.terraform` no quede a nombre de root.
- Terraform 1.17 es la versión actual (diciembre de 2026). `required_version = ">= 1.10"` se mantiene porque `use_lockfile` necesita al menos la 1.10.
- `.terraform.lock.hcl` se sube al repositorio: es lo que garantiza que el flujo de la Actividad 3 use la misma versión del proveedor que el portátil.
- El script de arranque se convierte en plantilla: en `templatefile`, todo lo que va entre `${}` lo rellena Terraform. El script de la unidad 5 no usa `${}`, así que solo cambian los tres huecos.
- Cambiar la etiqueta modifica la instancia sin pararla. Cambiar el tipo también la modifica sin sustituirla, pero AWS tiene que pararla y volver a arrancarla, así que hay un corte breve. Es un buen momento para explicar `~` (modificar) frente a `-/+` (sustituir) en el plan.
- El estado local guarda los datos de todos los recursos, a veces con valores sensibles. Por eso no va al repositorio.

## Actividad 2

- El bloqueo con `use_lockfile` necesita Terraform 1.10 o posterior. Evita que dos personas apliquen a la vez sobre el mismo estado.
- Con espacios de trabajo, el estado de cada entorno se guarda en `env:/NOMBRE/citas/terraform.tfstate` dentro del bucket.
- `SEGURIDAD.md` es la evidencia principal del criterio c. Debe recoger los accesos de usuarios (equipos de GitHub, usuarios SSH), del código (token del flujo, clave de despliegue), del almacenamiento (bucket cifrado y privado) y de las API (IMDSv2, credenciales de AWS solo en secretos).
- Recordad que hay que actualizar `HOST` en los entornos de GitHub con las IP nuevas.

## Actividad 3

- `terraform_wrapper: false` es necesario para que `terraform output -raw` devuelva solo el valor y se pueda usar en la actividad 4.
- El filtro `paths` hace que el flujo solo se lance cuando cambia `infra/`. Como el fichero del flujo está en `.github/`, el primer cambio necesita tocar algo de `infra/` para probarlo.
- Si un alumno olvida actualizar los secretos, el error es `ExpiredToken` en `terraform init`. Es la pregunta 4.
- Producción espera aprobación: la fusiona el alumno y la aprueba su revisor, como en la unidad 5.
- `concurrency` evita que dos `apply` choquen. El bloqueo de `use_lockfile` también lo impediría, pero el trabajo fallaría en vez de esperar.
- No se usa OIDC (lo habitual en empresa para no guardar credenciales de AWS en GitHub) porque el Learner Lab no deja crear roles de IAM. Conviene contarlo: en un entorno real las credenciales serían temporales y sin copiar a mano.

## Actividad 4

- Pregunta del apartado 3: Terraform detecta el puerto 3000 y el bloqueo público quitado porque son parte de lo que gestiona. El contenedor parado no, porque Terraform no gestiona lo que corre dentro del servidor. Para eso está el script (y en la unidad 7, Ansible y la monitorización).
- El script se ejecuta en el runner de GitHub, que ya trae la CLI de AWS y `curl`.

## Pendiente

- Diapositivas de la sesión 1 (Terraform: recursos, proveedores, estado, plan y apply).
- Examen práctico conjunto con la unidad 5.
