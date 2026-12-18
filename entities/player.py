import pygame
import json
from settings import WIDTH,HEIGHT

def load_sprite(path,frame_w = 32,frame_h = 32, scale = 2):
    sprite = pygame.image.load(path).convert_alpha()
    frames = []
    number_frames = sprite.get_width() // frame_w

    for i in range(number_frames):
        frame = sprite.subsurface(pygame.Rect(i * frame_w, 0, frame_w,frame_h))
        frames.append(pygame.transform.scale_by(frame,scale))

    return frames

class Player:
    def __init__(self,x,y):
        self.player_pos = pygame.math.Vector2(x,y)
        self.speed = 250
        self.rect = pygame.Rect(x,y,48,48)

        self.gold = 500
        self.max_hp = 100
        self.hp = self.max_hp
        self.damage = 35
        self.invulnerability_timer = 0

        self.is_moving = False
        self.is_turning_left = False

        self.animations = {
            "idle": load_sprite("assets/player_idle.png",scale=2),
            "run" : load_sprite("assets/player_run.png",scale=2)
        }

        self.animations_speed = {"idle":5,"run":10,}
        self.state = "idle"
        self.frame_index = 0.0

        self.shadow = pygame.Surface((36,12),pygame.SRCALPHA)
        pygame.draw.ellipse(self.shadow,(0,0,0,95), self.shadow.get_rect())

    def update(self,dt,walls=()):
        if self.invulnerability_timer > 0:
            self.invulnerability_timer -= dt
        
        self.direction = pygame.math.Vector2(0,0)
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
            for wall in walls:
                if self.rect.colliderect(wall):
                    if self.direction.x > 0:
                        self.rect.right = wall.left
                    if self.direction.x < 0:
                        self.rect.left = wall.right
                    self.player_pos.x = self.rect.x

            self.player_pos.y += self.direction.y * self.speed * dt
            self.rect.y = round(self.player_pos.y)
            for wall in walls:
                if self.rect.colliderect(wall):
                    if self.direction.y > 0:
                        self.rect.bottom = wall.top
                    if self.direction.y < 0:
                        self.rect.top = wall.bottom
                    self.player_pos.y = self.rect.y

        new_state = "run" if self.is_moving else "idle":
        if new_state != self.state:
            self.state = new_state
            self.frame_index = 0.0

        frames = self.animations[self.state]
        self.frame_index = (self.frame_index + self.animations_speed[self.state] * dt) % len(frames)

    def take_damage(self,amount):
        if self.invulnerability_timer <= 0:
            self.hp = max(0,self.hp - amount)
            self.invulnerability_timer = 1.0

    def draw(self,screen,camera_offset = (0,0)):
        if self.invulnerability_timer > 0 and int(self.invulnerability_timer * 10) % 2 == 0:
            return

        frame = self.animations[self.state][int(self.frame_index)]
        if self.is_turning_left:
            frame = pygame.transform.flip(frame,True,False)

        foot_x = self.rect.centerx - camera_offset[0]
        foot_y = self.rect.bottom - camera_offset[1]

        screen.blit(self.shadow,self.shadow.get_rect(center = (foot_x,foot_y - 2)))
        screen.blit(frame,frame.get_rect(midbottom =(foot_x,foot_y)))