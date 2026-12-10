# SamuX: API REST de suscripciones

Proyecto de **Backend con Framework Django** (INACAP, Primavera 2026), Cuarta Evaluación.

**SamuX** es una plataforma de suscripciones con tres planes: **Gratis**, **Plus** y **Pro**. En las evaluaciones anteriores se construyó la página web (CRUD de suscriptores, registro, login y contratación de planes). En esta evaluación se agregó una **API RESTful** con **Django REST Framework**, que ofrece el CRUD de suscripciones en formato **JSON**, con **autenticación por Token** y conectada a la misma base de datos **MySQL**.

---

## Tecnologías

| Herramienta | Versión | Para qué |
|---|---|---|
| Python | 3.12 | Lenguaje |
| Django | 6.1.1 | Framework web |
| Django REST Framework | 3.18.3 | API REST, serializers, Token |
| PyMySQL | 1.2.3 | Conexión con MySQL/MariaDB |
| Pillow | 13.0.0 | Campo de imagen (`ImageField`) |
| python-dotenv | 1.2.4 | Leer la contraseña de la BD desde el archivo `.env` |
| MySQL / MariaDB | — | Base de datos `samux` |
| Postman y Bruno | — | Clientes HTTP para probar la API |

---

## Instrucciones de ejecución

1. **Clonar** el repositorio y entrar a la carpeta del proyecto.
2. **Instalar las librerías:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Crear la base de datos** vacía `samux` en MySQL (por ejemplo, con HeidiSQL).
4. **Contraseña de MySQL:** copiar `.env.example` con el nombre **`.env`** y escribir la contraseña:
   ```
   DB_PASSWORD=tu_contraseña
   ```
5. **Crear las tablas:**
   ```bash
   python manage.py migrate
   ```
6. **Crear un usuario del personal** (será el que use la API):
   ```bash
   python manage.py createsuperuser
   ```
7. **Levantar el servidor:**
   ```bash
   python manage.py runserver
   ```
8. **Crear los planes** en el Admin (`http://127.0.0.1:8000/admin/` → Planes):

   | id | Nombre | Precio mensual |
   |---|---|---|
   | 1 | Gratis | 0 |
   | 2 | Plus | 9990 |
   | 3 | Pro | 19990 |

---

## Autenticación

La API usa **TokenAuthentication** de Django REST Framework (`rest_framework.authtoken`).

1. Se pide el token con usuario y contraseña del personal:
   ```
   POST /api-token-auth/
   form-data: username, password
   ```
   Respuesta `200`:
   ```json
   { "token": "e8d82ef8415aa5fc..." }
   ```
2. En cada petición a la API se envía el header:
   ```
   Authorization: Token e8d82ef8415aa5fc...
   ```
3. Solo el **personal** (`is_staff = True`) puede usar la API, mediante `@permission_classes([IsAdminUser])`.

---

## Endpoints

Base: `http://127.0.0.1:8000`

| Método | Ruta | Qué hace | Éxito |
|---|---|---|---|
| POST | `/api-token-auth/` | Entrega el token del usuario | 200 |
| GET | `/api/suscripciones/` | Lista todas las suscripciones | 200 |
| POST | `/api/suscripciones/` | Crea una suscripción (con foto) | 201 |
| GET | `/api/suscripciones/<id>` | Muestra una suscripción | 200 |
| PUT | `/api/suscripciones/<id>` | Reemplaza todos los datos de una suscripción | 200 |
| DELETE | `/api/suscripciones/<id>` | Elimina una suscripción y su foto | 204 |

> La ruta de detalle va **sin `/` al final**: `/api/suscripciones/33`.

### Campos de una suscripción

POST y PUT se envían como **form-data** (multipart), porque incluyen una imagen.

| Campo | Tipo | Regla |
|---|---|---|
| `usuario` | texto | obligatorio, máximo 30, único |
| `gmail` | correo | obligatorio, único, debe terminar en `@gmail.com` |
| `fecha_nacimiento` | fecha `AAAA-MM-DD` | debe tener al menos 18 años |
| `telefono` | texto | `+569` seguido de 8 dígitos |
| `medio_pago` | `credito`, `debito`, `paypal` o `transferencia` | obligatorio si el plan es pagado |
| `plan` | id del plan | 1 = Gratis, 2 = Plus, 3 = Pro |
| `foto` | archivo | `.jpg` o `.png`, máximo 2 MB |
| `fecha_inicio` | fecha | obligatoria |
| `fecha_caducidad` | fecha | posterior a `fecha_inicio` |

### Ejemplo de respuesta (`GET /api/suscripciones/33`)
```json
{
    "id": 33,
    "usuario": "demo12",
    "gmail": "demo12@gmail.com",
    "fecha_nacimiento": "2001-06-11",
    "telefono": "+56987654312",
    "medio_pago": "paypal",
    "plan": 2,
    "foto": "/imagenes/imagenes/imagen_1_z2jkhpc.jpg",
    "fecha_inicio": "2026-12-07",
    "fecha_caducidad": "2027-01-07"
}
```

### Códigos de respuesta

| Código | Cuándo |
|---|---|
| **200 OK** | GET o PUT correctos, o token entregado |
| **201 Created** | POST correcto |
| **204 No Content** | DELETE correcto |
| **400 Bad Request** | Datos inválidos: campos faltantes, repetidos o que no cumplen las reglas |
| **401 Unauthorized** | Sin token o con un token inválido |
| **403 Forbidden** | Token válido, pero el usuario no es del personal |
| **404 Not Found** | La suscripción con ese id no existe |
| **405 Method Not Allowed** | Método no permitido (por ejemplo, PATCH) |

### Validación en dos capas
1. **`serializer.is_valid()`** (Django REST Framework y el modelo): campos obligatorios, formato, `unique` e imagen válida. Los errores salen como lista: `"usuario": ["Ya existe..."]`.
2. **`validar(serializer.validated_data)`** (reglas propias en `forms.py`): @gmail.com, teléfono chileno, 18 años, foto de máximo 2 MB, medio de pago y fechas. Los errores salen como texto: `"gmail": "El correo debe terminar en @gmail.com."`.

---

## Pruebas con clientes HTTP

- **Postman** (cliente ligero, sin cuenta): las 16 peticiones se probaron a mano.
- **Bruno**: la colección está en [`documentacion/bruno_samux`](documentacion/bruno_samux).
  1. En Bruno: **Open Collection** → elegir la carpeta `documentacion/bruno_samux`.
  2. Elegir el entorno **`local`** y escribir la contraseña del personal en el secreto `password`.
  3. **Run Collection** ejecuta las 16 pruebas en orden y comprueba cada código HTTP con `assert`.

| # | Prueba | Esperado |
|---|---|---|
| 01 | Obtener token | 200 |
| 02 | Token con clave incorrecta | 400 |
| 03 | Listar sin token | 401 |
| 04 | Listar con token inventado | 401 |
| 05 | Listar suscripciones | 200 |
| 06 | Crear suscripción | 201 |
| 07 | Crear con datos inválidos | 400 |
| 08 | Crear con campos faltantes | 400 |
| 09 | Crear usuario repetido | 400 |
| 10 | Ver una suscripción | 200 |
| 11 | Ver una que no existe | 404 |
| 12 | Editar suscripción | 200 |
| 13 | Editar sin medio de pago | 400 |
| 14 | Editar con PATCH | 405 |
| 15 | Eliminar suscripción | 204 |
| 16 | Ver la eliminada | 404 |

---

## Recomendaciones de seguridad aplicadas

Recomendaciones de seguridad (algunas sugeridas con apoyo de herramientas de IA) y cómo se aplicaron:

| Recomendación | Cómo se aplicó |
|---|---|
| No guardar contraseñas en el código | La contraseña de MySQL se lee desde `.env` con `os.environ.get('DB_PASSWORD')`. El `.env` está en `.gitignore` |
| El token va en el header, no en la URL | `TokenAuthentication` solo lee `Authorization: Token ...`. Las URLs quedan en historiales y logs |
| Autorización por rol | `IsAdminUser`: solo el personal administra suscripciones (403 para los demás) |
| Contraseñas encriptadas | Django guarda las contraseñas con hash (pbkdf2_sha256) |
| Validar todo lo que llega | Dos capas de validación (serializer + `validar()`) |
| No subir datos personales | La carpeta `imagenes/` (fotos de usuarios) está en `.gitignore` |
| Secretos de los clientes HTTP | En Bruno, la contraseña es una variable **secreta** y no se guarda en los archivos de la colección |

**Pendiente para producción** (fuera del alcance de esta evaluación): `DEBUG = False`, mover `SECRET_KEY` a `.env`, definir `ALLOWED_HOSTS` y usar HTTPS.

---

## Estructura del proyecto (lo nuevo de la Eva4)

```
eva2/
├── aplicacion/
│   ├── serializer.py      ← SuscripcionSerializer (ModelSerializer)
│   ├── views.py           ← suscripcion_list y suscripcion_detail (@api_view)
│   ├── urls.py            ← rutas api/suscripciones/
│   └── forms.py           ← validar() reutilizada por la API
├── samux/
│   ├── settings.py        ← rest_framework, authtoken, REST_FRAMEWORK, .env
│   └── urls.py            ← api-token-auth/
├── documentacion/
│   └── bruno_samux/       ← colección de Bruno (16 pruebas)
├── requirements.txt
├── .env.example
└── README.md
```
