import pygame
from settings import TILE_SIZE

pygame.init()
screen = pygame.display.set_mode((2560,1440))
clock = pygame.time.Clock()
dt = 0
running = True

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

    
    keys = pygame.key.get_pressed()
    if keys[pygame.K_ESCAPE]:
        running = False

    screen.fill((200,20,20))
    
    screen.blit(player_1_image,player_rect.move(300,300))
    screen.blit(player_2_image,player_rect.move(400,300))
    screen.blit(player_3_image,player_rect.move(500,300))
    screen.blit(player_4_image,player_rect.move(600,300))

    timer += dt
    if timer > 0.25:
        timer = 0 
        index_idle +=1
        if index_idle == len(frames[:4]):
            index_idle = 0
        index_run += 1
        if index_run == len(frames):
            index_run = 4  
            

    screen.blit(frames[index_idle],(300,500))
    screen.blit(frames[index_run],(600,500))
    pygame.display.flip()
    dt = clock.tick(60)/1000
pygame.quit()   