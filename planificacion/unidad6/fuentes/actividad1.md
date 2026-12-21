<div class="cabecera"><span>Metodología DevOps: preparación de entornos</span><span>Unidad 6. Infraestructura como código</span></div>

<p class="etiqueta">Actividad 1</p>

# Crear un servidor en AWS con Terraform

<p class="criterios">Criterios de evaluación: a, d</p>

En la unidad anterior creasteis los servidores a mano desde la consola. Ahora el mismo servidor se describe en ficheros, y Terraform lo crea, lo cambia y lo destruye. Todo se guarda en una carpeta `infra/` dentro de `api-citas`.

## 1. Preparar el portátil

Terraform se ejecuta como contenedor, sin instalarlo. Añadid este alias a `~/.bashrc` y abrid una terminal nueva:

```bash
alias terraform='docker run --rm -it -u "$(id -u):$(id -g)" -e HOME=/tmp \
  -e AWS_SHARED_CREDENTIALS_FILE=/aws/credentials -e AWS_CONFIG_FILE=/aws/config \
  -v "$HOME/.aws:/aws:ro" -v "$PWD:/work" -w /work hashicorp/terraform:1.17'
```

Arrancad el Learner Lab, abrid *AWS Details* > *AWS CLI: Show* y copiad su contenido en `~/.aws/credentials`. En `~/.aws/config`:

```ini
[default]
region = us-east-1
```

Las credenciales caducan al terminar la sesión del laboratorio. Hay que copiarlas de nuevo cada vez.

## 2. Los ficheros

```text
infra/
├── versions.tf
├── main.tf
├── outputs.tf
├── arranque.sh.tftpl
└── claves/
    ├── administrador.pub
    └── despliegue_revision.pub
```

Copiad en `claves/` las claves públicas que generasteis en la unidad 5. Las públicas se pueden subir al repositorio. Las privadas, nunca.

`arranque.sh.tftpl` es el `infra/arranque.sh` que ya tenéis en el repositorio, renombrado con `git mv`. Sus tres partes en mayúsculas pasan a ser huecos que rellena Terraform: `${entorno}`, `${clave_administrador}` y `${clave_despliegue}`.

`versions.tf`:

```hcl
terraform {
  required_version = ">= 1.10"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = "us-east-1"
}
```

`main.tf`:

```hcl
data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"]
  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd-gp3/ubuntu-noble-24.04-amd64-server-*"]
  }
}

resource "aws_security_group" "web" {
  name = "citas-prueba"

  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_instance" "servidor" {
  ami                    = data.aws_ami.ubuntu.id
  instance_type          = "t3.micro"
  key_name               = "vockey"
  vpc_security_group_ids = [aws_security_group.web.id]
  user_data = templatefile("${path.module}/arranque.sh.tftpl", {
    entorno             = "prueba"
    clave_administrador = file("${path.module}/claves/administrador.pub")
    clave_despliegue    = file("${path.module}/claves/despliegue_revision.pub")
  })
  tags = { Name = "citas-prueba" }
}

resource "aws_eip" "ip" {
  instance = aws_instance.servidor.id
  domain   = "vpc"
}
```

`outputs.tf`:

```hcl
output "ip" {
  value = aws_eip.ip.public_ip
}
```

## 3. El ciclo de Terraform

Dentro de `infra/`:

```bash
terraform init       # descarga el proveedor de AWS
terraform fmt        # da formato a los ficheros
terraform validate   # comprueba la sintaxis
terraform plan       # muestra qué va a crear, sin tocar nada
terraform apply      # lo crea
```

Cuando termine, entrad por SSH con `administrador` y con `despliegue` a la IP que muestra la salida, igual que en la unidad 5.

## 4. Cambiar y destruir

1. Añadid la etiqueta `Entorno = "prueba"` a la instancia. Lanzad `plan` y fijaos en si la va a modificar o a sustituir.
2. Cambiad el tipo a `t3.small`. ¿Qué dice ahora el plan? Aplicadlo.
3. Abrid el fichero `terraform.tfstate`. ¿Qué guarda y por qué no se debe subir al repositorio?
4. Destruid todo con `terraform destroy` y comprobad en la consola que no queda nada.

Añadid al `.gitignore` las líneas `.terraform/`, `*.tfstate` y `*.tfstate.backup`, y subid la carpeta `infra/` por pull request. El fichero `.terraform.lock.hcl` que crea `init` sí se sube: fija la versión exacta del proveedor, igual que `package-lock.json` en la API.

<div class="ampliacion">

## Ampliación

1. Añadid una salida con el comando SSH completo para entrar como administrador.
2. Lanzad `terraform graph` y explicad en qué orden crea Terraform los recursos y por qué.
3. Borrad a mano el grupo de seguridad desde la consola (si os deja) o cambiadle una regla, y lanzad `terraform plan`. ¿Qué detecta?

</div>

## Entrega

- Captura de `plan` y `apply` de la creación.
- Respuestas a las preguntas del apartado 4.
- Captura del `destroy` y de la consola vacía.
- Enlace a la pull request con la carpeta `infra/`.
