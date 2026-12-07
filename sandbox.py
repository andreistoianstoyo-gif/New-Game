import pygame
from settings import TILE_SIZE
import pygame_gui

WIDTH = 1280
HEIGHT = 720
pygame.init()
screen = pygame.display.set_mode((WIDTH,HEIGHT))
clock = pygame.time.Clock()
dt = 0
running = True
is_moving = False
is_turning_left = False

gold = 30
wait_timer = 0

player_pos = pygame.math.Vector2(screen.get_width()/2,screen.get_height()/2)
##########################################
##########################################
manager = pygame_gui.UIManager((WIDTH,HEIGHT))


coin_surface_1 = pygame.transform.scale_by(pygame.image.load("assets/coin.png").convert_alpha(),2)

Text = pygame_gui.elements.UITextBox(
    html_text="NOT ENOUGH",
    relative_rect=pygame.Rect((WIDTH//2,100),(200,200)),
)

hud_panel = pygame_gui.elements.UIPanel(
    relative_rect=pygame.Rect((20,20),(220,50)),
    
)

gold_label = pygame_gui.elements.UILabel(
    pygame.Rect((32,0),(200,40)),
    text=f"Gold: {gold}",
    container=hud_panel,
)

coin = pygame_gui.elements.UIImage(
    pygame.Rect((0,0),(32,32)),
    image_surface=coin_surface_1,
    container=hud_panel
)

hello_button = pygame_gui.elements.UIButton(
    relative_rect=pygame.Rect((WIDTH//2,HEIGHT/2 - 100),(100,50)),
    text = "Shop",
    manager=manager
)
shop_panel = pygame_gui.elements.UIPanel(
    relative_rect=pygame.Rect(WIDTH//2,HEIGHT//2,500,200),
    manager=manager,
)
x_button = pygame_gui.elements.UIButton(
    relative_rect=pygame.Rect((450,5),(40,40)),
    text = "X",
    manager=manager,
    container=shop_panel,
)
buy_button = pygame_gui.elements.UIButton(
    pygame.Rect((100,100),(100,100)),
    text="Buy",
    manager=manager,
    container=shop_panel,
)
shop_panel.hide()
Text.hide()
##########################################
##########################################
frames = []
for i in pygame.image.load_animation("assets/player.gif"):
    frames.append(pygame.transform.scale_by(i[0],4).convert_alpha())

index_idle = 0
index_run = 4
timer = 0
not_enough_coins = False
while running:
    
    for event in pygame.event.get():
        manager.process_events(event)
        if event.type == pygame.QUIT:
            running = False
        
                

        if event.type == pygame_gui.UI_BUTTON_PRESSED:
            if event.ui_element == hello_button:
               if shop_panel.visible:
                   shop_panel.hide()
               else:
                   shop_panel.show()
            if event.ui_element == x_button:
                shop_panel.hide()
            elif shop_panel.visible and event.ui_element == buy_button:
                if gold >= 50:
                    gold -= 50
                    gold_label.set_text(f"Gold: {gold}")
                else:
                    not_enough_coins = True
                    


    manager.update(dt)
    if not_enough_coins:
        wait_timer += dt
        Text.show()
        if wait_timer > 2:
            wait_timer = 0
            Text.hide()
            not_enough_coins = False


    direction = pygame.math.Vector2(0,0)

    is_moving= False
    keys = pygame.key.get_pressed()
    if keys[pygame.K_ESCAPE]:
        running = False
    if keys[pygame.K_w]:
        direction.y -= 1
    if keys[pygame.K_s]:
        direction.y += 1
    if keys[pygame.K_d]:
        direction.x += 1
        is_turning_left = False
    if keys[pygame.K_a]:
        direction.x -= 1
        is_turning_left = True

    if direction.length()>0:
        direction.normalize_ip()
        is_moving = True
        player_pos += direction * 250 * dt

    
    
    screen.fill("black")
    

    timer += dt
    if timer > 0.25:
        timer = 0 
        index_idle +=1
        if index_idle == len(frames[:4]):
            index_idle = 0
        index_run += 1
        if index_run == len(frames):
            index_run = 4 

    
    if is_moving:
        screen.blit((pygame.transform.flip(frames[index_run],is_turning_left,False)),(player_pos.x,player_pos.y))
           
    else:
        screen.blit((pygame.transform.flip(frames[index_idle],is_turning_left,False)),(player_pos.x,player_pos.y))
    manager.draw_ui(screen)
    pygame.display.flip()
    dt = clock.tick(60)/1000
pygame.quit()   