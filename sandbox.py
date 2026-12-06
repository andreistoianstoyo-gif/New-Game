import pygame
from settings import TILE_SIZE

pygame.init()
screen = pygame.display.set_mode((2560,1440))
clock = pygame.time.Clock()
dt = 0
running = True
x = 0
y =0
is_moving = False

player_image = pygame.image.load("assets/player.png")
player_rect = pygame.Surface.get_rect(player_image)
player_1_image = pygame.transform.scale_by(pygame.Surface.subsurface(player_image,(0,0,16,16)),4)
player_2_image = pygame.transform.scale_by(pygame.Surface.subsurface(player_image,(16,0,16,16)),4)
player_3_image = pygame.transform.scale_by(pygame.Surface.subsurface(player_image,(32,0,16,16)),4)
player_4_image = pygame.transform.scale_by(pygame.Surface.subsurface(player_image,(48,0,16,16)),4)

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

    old_x = x
    old_y = y

    keys = pygame.key.get_pressed()
    if keys[pygame.K_ESCAPE]:
        running = False
    if keys[pygame.K_w]:
        y -= 100 * dt
        is_moving = True
    if keys[pygame.K_s]:
        y += 100 * dt
        is_moving = True
    if keys[pygame.K_d]:
        x += 100 * dt
        is_moving = True
    if keys[pygame.K_a]:
        x -= 100 * dt
        is_moving = True

    if x == old_x or y == old_y:
        is_moving == False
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
        screen.blit(frames[index_run],(x,y))
    else:
        screen.blit(frames[index_idle],(300,300))
    
    #pygame.draw.rect(screen,"blue",(x,y,100,100))
    
    
    pygame.display.flip()
    dt = clock.tick(60)/1000
pygame.quit()   