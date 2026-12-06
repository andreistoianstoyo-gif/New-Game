import pygame
from settings import TILE_SIZE

pygame.init()
screen = pygame.display.set_mode((2560,1440))
clock = pygame.time.Clock()
dt = 0
running = True
is_moving = False
is_turning_left = False

player_pos = pygame.math.Vector2(screen.get_width()/2,screen.get_height()/2)

frames = []
for i in pygame.image.load_animation("assets/player.gif"):
    frames.append(pygame.transform.scale_by(i[0],4).convert_alpha())

index_idle = 0
index_run = 4
timer = 0

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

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

    
    screen.fill((200,20,20))
    
    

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
    
    pygame.display.flip()
    dt = clock.tick(60)/1000
pygame.quit()   