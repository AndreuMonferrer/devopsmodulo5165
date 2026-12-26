<div class="cabecera"><span>Metodología DevOps: preparación de entornos</span><span>Unidad 5. Repositorios y calidad del código</span></div>

<p class="etiqueta">Guía</p>

# Guía del Learner Lab de AWS Academy

El Learner Lab es una cuenta de AWS real, temporal y con un crédito limitado, que dura hasta el final del curso. Lo que creáis en ella se conserva entre clases: no hay que montarlo todo cada día.

## Entrar por primera vez

1. Abrid el correo de invitación de AWS Academy y cread la cuenta con esa misma dirección.
2. En el panel, entrad en el curso del Learner Lab, después en *Modules* y en *Launch AWS Academy Learner Lab*.
3. Aceptad las condiciones de uso. La primera vez el laboratorio tarda varios minutos en estar listo.

## En cada clase

1. *Start Lab* y esperad a que el punto junto a **AWS** se ponga verde.
2. Pulsad **AWS** para abrir la consola y comprobad que estáis en **us-east-1** (Norte de Virginia).
3. Si la clase usa Terraform o GitHub Actions, copiad las credenciales nuevas desde *AWS Details* > *AWS CLI*. Cambian en cada sesión.
4. Al terminar, *End Lab*. Las máquinas se paran y se conservan.

## Normas

- **Nunca pulséis *Reset*.** Borra todo lo que hay en la cuenta y no se puede deshacer.
- **Solo us-east-1.** El Learner Lab solo deja usar us-east-1 y us-west-2, y la clave `vockey` solo existe en us-east-1.
- **La clave del laboratorio** se descarga en *AWS Details* (`labsuser.pem`). Las vuestras las generáis vosotros.
- **No se pueden crear usuarios ni roles de IAM.** Las credenciales son siempre las del laboratorio.

## El crédito

El gasto acumulado aparece arriba, junto al contador, y se actualiza con unas horas de retraso. Si el crédito se acaba, la cuenta deja de funcionar. Lo que funciona solo durante la clase (las instancias) gasta poco. Lo que más gasta es lo que sigue cobrando con el laboratorio apagado:

- **IP elásticas.** Cada dirección IPv4 pública se paga por horas, esté la instancia encendida o parada. Liberad las que no uséis.
- **Volúmenes y buckets** que ya no sirvan. Borradlos.
