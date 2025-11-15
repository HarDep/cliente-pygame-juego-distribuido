import os

# Configuración de pantalla
WIDTH = 1360
HEIGHT = 765
FPS = 60

# URLs de los servicios backend
USERS_API_URL = os.getenv("USERS_API_URL", "http://localhost:8000/api/v1")
GAMES_API_URL = os.getenv("GAMES_API_URL", "http://localhost:8001/api/v1")
GAME_LOGIC_WS_URL = os.getenv("GAME_LOGIC_WS_URL", "http://localhost:8002")

# Carpeta de recursos
RESOURCES_FOLDER = "resources"

# Colores
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 100, 255)

# Estados de la aplicación
STATE_LOGIN = "login"
STATE_REGISTER = "register"
STATE_PROFILE_SELECT = "profile_select"
STATE_PROFILE_CREATE = "profile_create"
STATE_MENU = "menu"
STATE_LOBBY = "lobby"
STATE_GAME = "game"
STATE_GAME_OVER = "game_over"
