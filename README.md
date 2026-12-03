# Subtotal distribuido (entrada + procesador)

Dos servicios HTTP en Python (solo biblioteca estándar), cada uno en su propio contenedor:

| Servicio     | Puerto interno | Publicado al host | Función                                   |
| `entrada`    | 5000           | **8000**          | Recibe la solicitud del cliente           |
| `procesador` | 5001           | no                | Calcula `subtotal = cantidad × precio`    |

## Estructura

```
compose.yaml
entrada/     app.py, Dockerfile
procesador/  app.py, Dockerfile
```
![alt text](image.png)




## Ejecutar

```bash
docker compose up --build
```

## Probar (cantidad 3, precio 4)

```bash
curl "http://localhost:8000/subtotal?cantidad=3&precio=4"
```
![alt text](image-1.png)
# Prueba otros valores
```bash
curl "http://localhost:8000/subtotal?cantidad=5&precio=6"

![alt text](image-2.png)