import pygame
from settings import TILE_SIZE
import pygame_gui
import json

WIDTH = 1280
HEIGHT = 720
pygame.init()
screen = pygame.display.set_mode((WIDTH,HEIGHT),pygame.SCALED | pygame.FULLSCREEN)
clock = pygame.time.Clock()
dt = 0
running = True
is_moving = False
is_turning_left = False

gold = 500
wait_timer = 0

player_pos = pygame.math.Vector2(screen.get_width()/2,screen.get_height()/2)

with open("level_1.json") as f:
    level_map = json.load(f)["map"]
walls = []

for row_index,row in enumerate(level_map):
    for col_index,tile in enumerate(row):
        if tile == "#":
            walls.append(pygame.Rect(col_index * 64, row_index * 64,64,64))

print(len(walls))


camera_offset = pygame.math.Vector2(0,0)



##########################################
##########################################
manager = pygame_gui.UIManager((WIDTH,HEIGHT),"theme.json")


random_slider = pygame_gui.elements.UI2DSlider(
    relative_rect=pygame.Rect((100,100),(100,100)),
    start_value_x=
    manager=manager,
)

coin_surface_1 = pygame.transform.scale_by(pygame.image.load("assets/coin.png").convert_alpha(),2)
button = pygame_gui.elements.UITextBox(
    html_text="E",
    relative_rect=pygame.Rect((200,150),(30,30)),
    object_id="#button",
)
Text = pygame_gui.elements.UITextBox(
    html_text="NOT ENOUGH",
    relative_rect=pygame.Rect((WIDTH//2,100),(200,200)),
    object_id="#Text",
)

hud_panel = pygame_gui.elements.UIPanel(
    relative_rect=pygame.Rect((20,20),(220,48)),
    object_id="#hud_panel",
)

gold_label = pygame_gui.elements.UILabel(
    pygame.Rect((10,10),(200,40)),
    text=f"Gold: {gold}",
    container=hud_panel,
    object_id="#gold_label",
)

coin = pygame_gui.elements.UIImage(
    pygame.Rect((0,0),(48,48)),
    image_surface=coin_surface_1,
    container=hud_panel,
    object_id="#coin",
)

hello_button = pygame_gui.elements.UIButton(
    relative_rect=pygame.Rect((WIDTH//2,HEIGHT/2 - 100),(100,50)),
    text = "Shop",
    manager=manager,
    object_id="#hello_button",
    visible=False
)
shop_rect = pygame.Rect(0,0,450,612)
shop_rect.center = (WIDTH//2,HEIGHT//2)
shop_panel = pygame_gui.elements.UIPanel(
    relative_rect=shop_rect,
    manager=manager,
    object_id="#shop_panel",
    visible=False
)

raw_shop_bg = pygame.image.load("assets/shop_bg.png").convert_alpha()
shop_bg_surface = pygame.transform.scale_by(raw_shop_bg,3)

eye_iris_surface = pygame.transform.scale_by(pygame.image.load("assets/iris.png").convert_alpha(),3)
pupil_surface = pygame.transform.scale_by(pygame.image.load("assets/pupil.png").convert_alpha(),3)

shop_bg_image = pygame_gui.elements.UIImage(
    relative_rect=pygame.Rect((0,0),(450,612)),
    image_surface=shop_bg_surface,
    manager=manager,
    container=shop_panel
)
x_button = pygame_gui.elements.UIButton(
    relative_rect=pygame.Rect((306,30),(115,60)),
    text = "",
    manager=manager,
    container=shop_panel,
    object_id="#x_button",
)
buy_button = pygame_gui.elements.UIButton(
    pygame.Rect((900,100),(100,100)),
    text="Buy",
    manager=manager,
    object_id="#buy_button",
)
shop_panel.hide()
Text.hide()
button.hide()
##########################################
##########################################
frames = []
for i in pygame.image.load_animation("assets/player.gif"):
    frames.append(pygame.transform.scale_by(i[0],4).convert_alpha())

index_idle = 0
index_run = 4
timer = 0
not_enough_coins = False

npc_img = pygame.Surface((100,100))
npc_img.fill("red")
npc_rect = pygame.Rect(100,100,100,100)



player_rect = pygame.Rect(player_pos.x,player_pos.y,48,48)


while running:
    player_rect.topleft = (player_pos.x,player_pos.y)
    if npc_rect.colliderect(player_rect):
        button.show()
    else:
        button.hide()
    keys = pygame.key.get_pressed()
    for event in pygame.event.get():
        manager.process_events(event)
        if event.type == pygame.QUIT:
            running = False
        
        if npc_rect.colliderect(player_rect) and event.type == pygame.KEYDOWN:
            if not shop_panel.visible and event.key == pygame.K_e:
                shop_panel.show()
                
            elif shop_panel.visible and event.key == pygame.K_e:
                shop_panel.hide()
    

            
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
    
    if not shop_panel.visible:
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

        player_pos.x += direction.x * 250 * dt
        player_rect.x = round(player_pos.x)
        for wall in walls:
            if player_rect.colliderect(wall):
                if direction.x >0:
                    player_rect.right = wall.left
                elif direction.x <0:
                    player_rect.left = wall.right
                player_pos.x = player_rect.x

        player_pos.y += direction.y * 250 * dt
        player_rect.y = round(player_pos.y)
        for wall in walls:
            if player_rect.colliderect(wall):
                if direction.y > 0:
                    player_rect.bottom = wall.top
                elif direction.y < 0:
                    player_rect.top = wall.bottom
                player_pos.y = player_rect.y

    
    camera_offset.x = player_pos.x - WIDTH//2
    camera_offset.y = player_pos.y - HEIGHT//2


    
    
    screen.fill("black")
    
    for wall in walls:
        pygame.draw.rect(screen,"gray",wall.move(-camera_offset.x,-camera_offset.y))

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
        screen.blit((pygame.transform.flip(frames[index_run],is_turning_left,False)),(player_pos.x  - camera_offset.x,player_pos.y - camera_offset.y))
           
    else:
        screen.blit((pygame.transform.flip(frames[index_idle],is_turning_left,False)),(player_pos.x - camera_offset.x,player_pos.y - camera_offset.y))

    if shop_panel.visible:
        eye_center = pygame.math.Vector2(shop_panel.rect.x + 360, shop_panel.rect.y + 63)

        iris_rect = eye_iris_surface.get_rect(center = eye_center)
        screen.blit(eye_iris_surface,iris_rect)


        
        mouse_pos = pygame.math.Vector2(pygame.mouse.get_pos())
        offset = (mouse_pos - eye_center) * 0.05
        offset.x = max(-100,min(100,offset.x))
        offset.y = max(-200,min(100,offset.y))

        snap_x = round(offset.x/3) * 3
        snap_y = round(offset.y/3) * 3

        pupil_rect = pupil_surface.get_rect(center=(eye_center.x + snap_x,eye_center.y + snap_y))
        screen.blit(pupil_surface,pupil_rect)
    screen.blit(npc_img,npc_rect.move(-camera_offset.x,-camera_offset.y)) 
    manager.draw_ui(screen)
    pygame.display.flip()
    dt = clock.tick(60)/1000
pygame.quit()   