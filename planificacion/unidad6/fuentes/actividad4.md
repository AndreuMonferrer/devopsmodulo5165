<div class="cabecera"><span>Metodología DevOps: preparación de entornos</span><span>Unidad 6. Infraestructura como código</span></div>

<p class="etiqueta">Actividad 4</p>

# Verificar la infraestructura después de cada despliegue

<p class="criterios">Criterios de evaluación: e</p>

Que `apply` termine bien no significa que la infraestructura sirva: puede haberse creado un servidor al que nadie puede entrar o un bucket abierto a Internet. Después de cada despliegue hay que comprobar que se llega a todos los recursos y que están como se definieron.

## 1. El script de verificación

Cread `infra/verificar.sh`. Recibe el entorno y la IP, hace cada comprobación, muestra `OK` o `FALLO` y termina con error si alguna falla.

| Comprobación | Cómo |
|---|---|
| El servidor responde por SSH con `despliegue` | `ssh despliegue@IP true` |
| `despliegue` puede usar Docker | `ssh despliegue@IP docker ps` |
| `despliegue` no puede usar `sudo` | `ssh despliegue@IP sudo -n true` debe fallar |
| La API responde | `curl --fail http://IP/salud` |
| El grupo de seguridad solo abre el 22 y el 80 | `aws ec2 describe-security-groups` |
| La instancia exige IMDSv2 | `aws ec2 describe-instances`, campo `HttpTokens` |
| El bucket de copias no es público | `aws s3api get-public-access-block` |
| El bucket de copias está cifrado | `aws s3api get-bucket-encryption` |

Para leer un campo concreto de la respuesta de AWS se usa `--query`, por ejemplo:

```bash
aws ec2 describe-instances --filters "Name=tag:Name,Values=citas-revision" \
  --query "Reservations[].Instances[].MetadataOptions.HttpTokens" --output text
```

Probadlo primero desde el portátil. La CLI de AWS también se usa como contenedor:

```bash
alias aws='docker run --rm -it -e AWS_SHARED_CREDENTIALS_FILE=/aws/credentials \
  -e AWS_CONFIG_FILE=/aws/config -v "$HOME/.aws:/aws:ro" amazon/aws-cli'
```

## 2. Dentro del flujo

Añadid a `infraestructura.yml` un paso al final de cada trabajo de aplicar que:

1. Lea la IP con `terraform output -raw ip`.
2. Prepare la clave de despliegue del entorno, igual que en el flujo de despliegue.
3. Ejecute `verificar.sh`.

Si la verificación falla, el trabajo falla y producción no llega a aplicarse.

## 3. Romperlo a propósito

Comprobad que el script detecta cada uno de estos fallos y deshacedlos después:

1. Abrid a mano en la consola el puerto 3000 en el grupo de seguridad de revisión.
2. Quitad desde la consola el bloqueo de acceso público del bucket de copias de revisión.
3. Parad el contenedor de la API en revisión.

Lanzad `terraform plan`: ¿cuáles de los tres cambios detecta Terraform y cuáles solo detecta el script? ¿Por qué?

<div class="ampliacion">

## Ampliación

1. Cread un flujo programado que lance cada noche `terraform plan -detailed-exitcode` en los dos entornos y falle si alguien ha cambiado algo a mano (deriva).
2. Haced que el script guarde un informe en Markdown y que el flujo lo muestre en el resumen de la ejecución (`$GITHUB_STEP_SUMMARY`).
3. Añadid la comprobación de que la clave de despliegue de revisión no entra en producción.

</div>

## Entrega

- Fichero `verificar.sh`.
- Captura de la verificación en verde dentro del flujo.
- Captura del script detectando cada uno de los tres fallos.
- Respuesta a la pregunta del apartado 3.
