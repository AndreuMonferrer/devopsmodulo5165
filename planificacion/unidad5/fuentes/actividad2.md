<div class="cabecera"><span>Metodología DevOps: preparación de entornos</span><span>Unidad 5. Repositorios y calidad del código</span></div>

<p class="etiqueta">Actividad 2</p>

# Configurar el acceso a un repositorio en una organización de GitHub

<p class="criterios">Criterios de evaluación: d</p>

Cada uno monta su propia organización de GitHub para la API `api-citas`, con equipos, reglas y permisos mínimos. Un compañero de clase hace de revisor: está en el equipo `operaciones`, aprueba vuestros cambios delicados y con su cuenta se prueban las restricciones, porque nadie puede comprobar sus propios límites. Vosotros hacéis lo mismo en su organización.

## Requisitos

**Organización**

- Cread una organización gratuita con un nombre en minúsculas, por ejemplo `citas-garcia`, e invitad a vuestro compañero revisor y al profesor. Como propietarios de la organización, vosotros tenéis todos los permisos (Admin).
- Permiso base de los miembros: ninguno (*No permission*).
- Verificación en dos pasos obligatoria para todos los miembros.

**Equipos**

| Equipo | Miembros | Rol en `api-citas` |
|---|---|---|
| `desarrollo` | Vosotros | Write |
| `operaciones` | Vuestro compañero revisor | Maintain |
| `externos` | Profesor | Read |

**Repositorio**

- Cread `api-citas` dentro de la organización desde la plantilla del profesor (*Use this template*), como repositorio público.

**Reglas (rulesets), sin nadie en la lista de excepciones salvo donde se indica**

- Rama `main`: solo se cambia por pull request, con una aprobación como mínimo y la revisión obligatoria de los propietarios del código. No se puede borrar ni forzar (*force push*).
- Etiquetas `v*`: solo pueden crearlas los administradores del repositorio (poned el rol *Repository admin* en la lista de excepciones).

**Propietarios del código**

Fichero `.github/CODEOWNERS`, que también entra por pull request:

```text
/Dockerfile  @nombre-organizacion/operaciones
/.github/    @nombre-organizacion/operaciones
```

A partir de aquí, los cambios del `Dockerfile` y de `.github` los proponéis vosotros y los aprueba vuestro compañero.

**Token con permisos mínimos**

- Vuestro compañero crea un token *fine-grained* que solo da acceso a `api-citas`, con permiso de solo lectura sobre el contenido y caducidad de 7 días.
- Vosotros aprobáis la solicitud del token en la configuración de la organización (*Personal access tokens*).

## Comprobaciones

Intentad cada una de estas acciones y anotad qué pasa:

1. Con la cuenta de vuestro compañero, hacer push directamente a `main`.
2. Con su cuenta, fusionar una pull request suya sin aprobación.
3. Con su cuenta, crear la etiqueta `v1.0.0`.
4. Con su token, clonar el repositorio y luego hacer push.
5. Con vuestra cuenta, fusionar una pull request vuestra que cambia el `Dockerfile` antes de que la apruebe `operaciones`.

Después, abrid el registro de auditoría de la organización (*Audit log*) y localizad las acciones de vuestro compañero.

## Incidentes

Resolved estas dos situaciones como lo haríais en una empresa. En cada una, anotad qué habéis hecho, cómo habéis comprobado que ha funcionado y qué ha quedado en el registro de auditoría.

1. El token de vuestro compañero aparece pegado en un issue público. Dejadlo sin efecto, comprobad que ya no sirve y reconstruid con el registro cuándo se pidió, se aprobó y se revocó.
2. Vuestro compañero deja la empresa. Quitadle todo el acceso a `api-citas` sin tocar la configuración del resto y comprobad que ya no puede escribir. Después, devolvedle el acceso, porque lo seguís necesitando como revisor.

<div class="ampliacion">

## Ampliación

1. Añadid a la regla de `main` la obligación de que los commits estén firmados y de que el historial sea lineal. Comprobad que un commit sin firmar no entra.
2. Proteged también las versiones publicadas: que nadie pueda borrar ni mover una etiqueta `v*` una vez creada. Comprobadlo con vuestra cuenta.
3. Revisad los ajustes de seguridad de la organización y apuntad tres que cambiaríais en una empresa real, con el motivo.

</div>

## Entrega

- Matriz de permisos: una fila por persona y una columna por acción (leer, crear rama, abrir pull request, aprobar, fusionar en `main`, cambiar el `Dockerfile`, crear etiquetas, cambiar la configuración).
- Captura de cada una de las cinco comprobaciones con el resultado.
- Captura del registro de auditoría y lo que habéis hecho en cada incidente.
