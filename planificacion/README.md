# Planificación de las unidades 5, 6 y 7

Base de trabajo del módulo Metodología DevOps: preparación de entornos. Cada unidad tiene sus actividades en PDF, la guía del profesor y las fuentes en Markdown (`fuentes/`) para editarlas.

## Reparto de las 19 sesiones

| Bloque | Sesiones |
|---|---|
| Unidad 5. Repositorios y calidad del código | 6 |
| Unidad 6. Infraestructura como código | 4 |
| Examen práctico de las unidades 5 y 6 | 1 |
| Unidad 7. Automatización de contenedores | 6 |
| Examen práctico de la unidad 7 | 1 |
| Margen | 1 |

## Unidad 5

| Sesión | Actividad | Criterios |
|---|---|---|
| 1 | Diapositivas y Actividad 1. Analizar un proyecto con herramientas de calidad y seguridad | a, b |
| 2 | Actividad 2. Configurar el acceso a un repositorio en una organización de GitHub | d |
| 3 | Actividad 3. Preparar el acceso a los entornos de revisión y producción en AWS | c |
| 4 | Actividad 4. Validar automáticamente cada cambio de la API | e |
| 5 | Actividad 5. Analizar la seguridad del código y vigilar las dependencias | f, g |
| 6 | Actividad 6. Publicar la imagen y desplegarla en los entornos de revisión y producción | c, g |

## Unidad 6

| Sesión | Actividad | Criterios |
|---|---|---|
| 1 | Diapositivas y Actividad 1. Crear un servidor en AWS con Terraform | a, d |
| 2 | Actividad 2. Definir los entornos de revisión y producción con parámetros y reglas de seguridad | a, c |
| 3 | Actividad 3. Crear la infraestructura desde un flujo de trabajo con credenciales | b, d |
| 4 | Actividad 4. Verificar la infraestructura después de cada despliegue | e |

## Unidad 7

| Sesión | Actividad | Criterios |
|---|---|---|
| 1 | Diapositivas y Actividad 1. Instalar el software de los servidores con Ansible | a |
| 2 | Actividad 2. Automatizar el mantenimiento de los servidores con roles de Ansible | b |
| 3 | Actividad 3. Verificar los flujos de mantenimiento y documentar el despliegue | c, f |
| 4 | Actividad 4. Desplegar los contenedores con límites de seguridad y consumo | d |
| 5 | Actividad 5. Monitorizar los servidores y planificar la capacidad | e |
| 6 | Actividad 6. Reaccionar automáticamente ante errores | g |

## Material de partida

- `material-partida/api-citas`: la API en Node que se usa en las tres unidades. Antes de usarla como plantilla hay que generar `package-lock.json` con `npm install`.
- `material-partida/laboratorio-herramientas`: el proyecto con fallos de la Actividad 1 de la unidad 5.

## Pendiente

- Diapositivas de cada unidad (máximo 30 minutos por sesión).
- Exámenes prácticos.
- Revisar y probar cada actividad antes de darla.
