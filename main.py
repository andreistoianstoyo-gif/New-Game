import pygame
import pygame_gui
from entities.player import Player
from states.LobbyState import LobbyState
from settings import WIDTH,HEIGHT

pygame.init()
screen = pygame.display.set_mode((WIDTH,HEIGHT),pygame.SCALED | pygame.FULLSCREEN)
clock = pygame.time.Clock()
manager = pygame_gui.UIManager((WIDTH,HEIGHT),"theme.json")

player = Player((WIDTH // 2),(HEIGHT // 2))

coin_surface = pygame.transform.scale_by(pygame.image.load("assets/coin.png").convert_alpha(),2)
hud_panel = pygame_gui.elements.UIPanel(
    relative_rect=pygame.Rect((20,20),(220,48)),
    object_id="#hud_panel",
)
gold_label = pygame_gui.elements.UILabel(
    pygame.Rect((10,10),(200,40)),
    text=f"Gold: {player.gold}",
    container=hud_panel,
    object_id="#gold_label",
)
coin = pygame_gui.elements.UIImage(
    pygame.Rect((0,0),(48,48)),
    image_surface=coin_surface,
    container=hud_panel,
    object_id="#coin",
)

current_state = LobbyState(manager,player,gold_label)

dt = 0
running = True
while running:
    for event in pygame.event.get():
        manager.process_events(event)
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False

        current_state.handle_events(event)

    manager.update(dt)
    current_state.update(dt)
    if current_state.next_state is not None:
        current_state.cleanup()
        current_state = current_state.next_state

    screen.fill("black")
    current_state.draw(screen)
    manager.draw_ui(screen)

    pygame.display.flip()
    dt = clock.tick(60)/1000

pygame.quit()