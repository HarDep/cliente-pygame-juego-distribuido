import pygame
import sys
from client.game_client import GameClient
from client.ui_manager import UIManager
from client.config import WIDTH, HEIGHT, FPS

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Legend of the Shadow Slayer - Online")
    clock = pygame.time.Clock()
    
    # Crear cliente y UI manager
    game_client = GameClient()
    ui_manager = UIManager(screen, game_client)
    
    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            ui_manager.handle_event(event)
        
        # Actualizar
        ui_manager.update(dt)
        
        # Dibujar
        screen.fill((0, 0, 0))
        ui_manager.draw()
        
        pygame.display.flip()
    
    # Desconectar antes de salir
    game_client.disconnect()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
