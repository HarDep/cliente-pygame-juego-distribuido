# Legend of the Shadow Slayer - Online

Este proyecto es el cliente de un juego distribuido. El juego utiliza tecnologías como Pygame para la interfaz gráfica, SocketIO para la comunicación en tiempo real y Python para el desarrollo.

## Requisitos

- Python 3.x
- Pygame
- Python-socketio[client]
- Requests
- Python-dotenv
- Pillow

Puedes instalar todas las dependencias necesarias ejecutando el siguiente comando en tu terminal:

```bash
pip install -r requirements.txt
```

## Instrucciones de uso

1. Configura las variables de entorno en el archivo .env.
```
USERS_API_URL=url de la API de usuarios
GAMES_API_URL=url de la API de control de juegos
GAME_LOGIC_WS_URL=url del servidor de logica de juegos
```

2. Ejecuta el script principal:
```
python main.py
```