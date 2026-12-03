# Subtotal distribuido (entrada + procesador)

Dos servicios HTTP en Python (solo biblioteca estándar), cada uno en su propio contenedor:

| Servicio     | Puerto interno | Publicado al host | Función                                   |
|--------------|----------------|-------------------|-------------------------------------------|
| `entrada`    | 5000           | **8000**          | Recibe la solicitud del cliente           |
| `procesador` | 5001           | no                | Calcula `subtotal = cantidad × precio`    |

## Estructura

```
compose.yaml
entrada/     app.py, Dockerfile
procesador/  app.py, Dockerfile
```

## Ejecutar

```bash
docker compose up --build
```

## Probar (cantidad 3, precio 4)

```bash
curl "http://localhost:8000/subtotal?cantidad=3&precio=4"
```

Respuesta:

```json
{"cantidad": 3.0, "precio": 4.0, "subtotal": 12}
```

También se puede abrir esa URL en el navegador.

### Repetir con otros valores

Cambie los parámetros `cantidad` y `precio` en la URL:

```bash
curl "http://localhost:8000/subtotal?cantidad=5&precio=2.5"   # subtotal 12.5
curl "http://localhost:8000/subtotal?cantidad=10&precio=7"    # subtotal 70
```

En PowerShell use `curl.exe` (o `Invoke-RestMethod`) y mantenga las comillas, porque `&` es un carácter especial.

Valores no numéricos devuelven `400` con un mensaje de error.

Para detener: `docker compose down`.

## Recorrido de la solicitud

1. El cliente (curl/navegador) envía `GET http://localhost:8000/subtotal?cantidad=3&precio=4`.
2. Docker redirige el puerto 8000 del host al puerto 5000 del contenedor `entrada`.
3. `entrada` lee los parámetros y llama por HTTP a `http://procesador:5001/calcular?cantidad=3&precio=4`.
   El nombre `procesador` lo resuelve el DNS interno de la red que crea Compose.
4. `procesador` calcula `3 × 4 = 12` y responde JSON a `entrada`.
5. `entrada` devuelve ese JSON al cliente.

`procesador` solo usa `expose`, por lo que no es accesible desde el host; solo desde la red de Compose.

## Pregunta: ¿por qué falla si entrada llama a `localhost`?

Cada contenedor tiene su propio espacio de red. Dentro del contenedor `entrada`, `localhost` (127.0.0.1)
apunta al **propio contenedor `entrada`**, no al host ni a `procesador`. En `entrada` no hay nada
escuchando en el puerto 5001, así que la conexión se rechaza (`Connection refused`).
Tampoco serviría el puerto del host, porque `procesador` no está publicado.

**Corrección:** usar el nombre del servicio de Compose y su puerto interno:
`http://procesador:5001`. Compose conecta ambos contenedores a la misma red y su DNS
resuelve `procesador` a la IP del contenedor correcto. En este proyecto la URL se
configura con la variable `PROCESADOR_URL` en `compose.yaml`, para no dejarla fija en el código.
