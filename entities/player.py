import pygame
import json

class Player:
    def __init__(self,x,y):
        self.index_run = 4
        self.index_idle = 0
        self.timer = 0
        self.is_moving = False
        self.is_turning_left = False
        self.player_pos = pygame.math.Vector2(x,y)
        self.speed = 250
        self.rect = pygame.Rect(x,y,48,48)
        self.gold = 500
        self.frames = []
        for i in pygame.image.load_animation("assets/player.gif"):
            self.frames.append(pygame.transform.scale_by(i[0],4).convert_alpha())
        with open("level_1.json") as self.f:
            self.level_map = json.load(self.f)["map"]
        self.walls = []

        for self.row_index,self.row in enumerate(self.level_map):
            for self.col_index,self.tile in enumerate(self.row):
                if self.tile == "#":
                    self.walls.append(pygame.Rect(self.col_index * 64, self.row_index * 64,64,64))

    def update(self,dt):
        self.direction = pygame.math.Vector2(0,0)

        self.timer += dt
        if self.timer > 0.25:
            self.timer = 0 
            self.index_idle +=1
            if self.index_idle == len(self.frames[:4]):
                self.index_idle = 0
            self.index_run += 1
            if self.index_run == len(self.frames):
                self.index_run = 4 

        self.rect.topleft = (self.player_pos.x, self.player_pos.y)

        self.is_moving= False
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            self.direction.y -= 1
        if keys[pygame.K_s]:
            self.direction.y += 1
        if keys[pygame.K_d]:
            self.direction.x += 1
            self.is_turning_left = False
        if keys[pygame.K_a]:
            self.direction.x -= 1
            self.is_turning_left = True

        if self.direction.length()>0:
            self.direction.normalize_ip()
            self.is_moving = True
            
            self.player_pos.x += self.direction.x * self.speed * dt
            self.rect.x = round(self.player_pos.x)
            for self.wall in self.walls:
                if self.rect.colliderect(self.wall):
                    if self.direction.x > 0:
                        self.rect.right = self.wall.left
                    if self.direction.x < 0:
                        self.rect.left = self.wall.right
                self.player_pos.x = self.rect.x

            self.player_pos.y += self.direction.y * self.speed * dt
            self.rect.y = round(self.player_pos.y)
            for self.wall in self.walls:
                if self.rect.colliderect(self.wall):
                    if self.direction.y > 0:
                        self.rect.bottom = self.wall.top
                    if self.direction.y < 0:
                        self.rect.top = self.wall.bottom
                self.player_pos.y = self.rect.y

    def draw(self,screen):
        if self.is_moving:
            screen.blit((pygame.transform.flip(self.frames[self.index_run],self.is_turning_left,False)),(self.player_pos))     
        else:
            screen.blit((pygame.transform.flip(self.frames[self.index_idle],self.is_turning_left,False)),(self.player_pos))