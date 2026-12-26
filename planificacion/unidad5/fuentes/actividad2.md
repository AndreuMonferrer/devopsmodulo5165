<div class="cabecera"><span>Metodología DevOps: preparación de entornos</span><span>Unidad 5. Repositorios y calidad del código</span></div>

<p class="etiqueta">Actividad 2</p>

# Configurar el acceso a un repositorio en una organización de GitHub

<p class="criterios">Criterios de evaluación: d</p>

Cada uno monta su propia organización de GitHub para la API `api-citas`, con equipos, reglas y permisos mínimos. Un compañero de clase hace de revisor: está en el equipo `operaciones`, aprueba vuestros cambios delicados y con su cuenta se prueban las restricciones, porque nadie puede comprobar sus propios límites. Vosotros hacéis lo mismo en su organización.

## Requisitos

**Organización**

- Cread una organización gratuita (vuestra foto > *Your organizations* > *New organization*, plan *Free*) con un nombre en minúsculas, por ejemplo `citas-garcia`, e invitad a vuestro compañero revisor y al profesor (*People* > *Invite member*). Como propietarios de la organización, vosotros tenéis todos los permisos (Admin).
- Permiso base de los miembros: ninguno (*Settings* > *Member privileges* > *Base permissions*: *No permission*).
- Verificación en dos pasos obligatoria para todos los miembros (*Settings* > *Authentication security*).

**Equipos**

| Equipo | Miembros | Rol en `api-citas` |
|---|---|---|
| `desarrollo` | Vosotros | Write |
| `operaciones` | Vuestro compañero revisor | Maintain |
| `externos` | Profesor | Read |

Los equipos se crean en la pestaña *Teams* de la organización. El rol de cada equipo se da en el repositorio, en *Settings* > *Collaborators and teams*.

**Repositorio**

- Cread `api-citas` dentro de la organización desde la plantilla del profesor (*Use this template*), como repositorio público.

**Reglas (rulesets), sin nadie en la lista de excepciones salvo donde se indica**

En el repositorio, *Settings* > *Rules* > *Rulesets*. Una regla para la rama (*New branch ruleset*) y otra para las etiquetas (*New tag ruleset*). Poned *Enforcement status* en *Active*, o no se aplica.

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
- Antes, activad en la organización que los tokens necesiten aprobación (*Settings* > *Personal access tokens* > *Settings*: *Require administrator approval*).
- Vuestro compañero lo crea desde su cuenta (*Settings* > *Developer settings* > *Personal access tokens* > *Fine-grained tokens*), eligiendo vuestra organización como propietaria del recurso (*Resource owner*).
- Vosotros aprobáis la solicitud en *Settings* > *Personal access tokens* > *Pending requests*.

## Comprobaciones

Intentad cada una de estas acciones y anotad qué pasa. Para las que usan el token, clonad con `git clone https://TOKEN@github.com/ORGANIZACION/api-citas.git`.

1. Con la cuenta de vuestro compañero, hacer push directamente a `main`.
2. Con su cuenta, fusionar una pull request suya sin aprobación.
3. Con su cuenta, crear la etiqueta `v1.0.0`.
4. Con su token, clonar el repositorio y luego hacer push.
5. Con vuestra cuenta, fusionar una pull request vuestra que cambia el `Dockerfile` antes de que la apruebe `operaciones`.

Después, abrid el registro de auditoría de la organización (*Settings* > *Archive* > *Logs* > *Audit log*) y localizad las acciones de vuestro compañero filtrando por `actor:SU-USUARIO`.

## Incidentes

Resolved estas dos situaciones como lo haríais en una empresa. En cada una, anotad qué habéis hecho, cómo habéis comprobado que ha funcionado y qué ha quedado en el registro de auditoría.

**1. Token filtrado.** El token de vuestro compañero aparece pegado en un issue público de `api-citas`.

- Pegadlo vosotros en un issue para simular la filtración.
- Cortad su acceso a la organización (*Settings* > *Personal access tokens* > *Active tokens* > *Revoke*) y pedid a vuestro compañero que lo borre de su cuenta. Borrar el issue no basta: quien lo haya copiado lo puede seguir usando.
- Comprobad que el token ya no vale: `curl -H "Authorization: Bearer TOKEN" https://api.github.com/user` debe responder `Bad credentials`.
- En el registro, filtrad por `action:personal_access_token` y apuntad cuándo se pidió, se aprobó y se revocó, y quién lo hizo.

**2. Baja de un trabajador.** Vuestro compañero deja la empresa.

- Quitadle todo el acceso: sacadlo de la organización (*People* > *Remove from organization*).
- Revisad que no le queda ningún acceso por otro lado: colaboradores externos del repositorio (*Settings* > *Collaborators and teams*) y tokens aprobados.
- Comprobad con su cuenta que ya no puede crear ramas ni aprobar pull requests (el repositorio es público, así que leerlo sí puede).
- Volved a invitarlo y ponedlo otra vez en `operaciones`, porque lo seguís necesitando como revisor. Comprobad que recupera los permisos.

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
