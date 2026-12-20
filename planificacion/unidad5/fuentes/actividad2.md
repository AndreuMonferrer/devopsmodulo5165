<div class="cabecera"><span>Metodología DevOps: preparación de entornos</span><span>Unidad 5. Repositorios y calidad del código</span></div>

<p class="etiqueta">Actividad 2</p>

# Configurar el acceso a un repositorio en una organización de GitHub

<p class="criterios">Criterios de evaluación: d</p>

En una empresa los permisos no se dan persona a persona en cada repositorio: se dan a equipos dentro de una organización, y las reglas se aplican igual para todos. En esta actividad cada uno monta esa estructura sobre la API `api-citas` en su propia organización. Necesitáis la cuenta de un compañero de clase que hace de revisor: forma parte del equipo `operaciones`, aprueba vuestros cambios delicados y con su cuenta comprobáis las restricciones, porque nadie puede probar sus propios límites. Vosotros hacéis lo mismo en su organización.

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

<div class="ampliacion">

## Ampliación

1. Añadid a la regla de `main` la obligación de que los commits estén firmados y de que el historial sea lineal. Comprobad que un commit sin firmar no entra.
2. Simulad la baja de un trabajador: sacad a vuestro compañero del equipo `operaciones` y comprobad que pierde el acceso de escritura al momento. Volved a añadirlo.
3. Localizad las dos acciones anteriores en el registro de auditoría.

</div>

## Entrega

- Matriz de permisos: una fila por persona y una columna por acción (leer, crear rama, abrir pull request, aprobar, fusionar en `main`, cambiar el `Dockerfile`, crear etiquetas, cambiar la configuración).
- Captura de cada una de las cinco comprobaciones con el resultado.
- Captura del registro de auditoría.
