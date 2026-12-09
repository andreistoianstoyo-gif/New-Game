import pygame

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

    def update(self,dt):
        self.direction = pygame.math.Vector2(0,0)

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
            self.player_pos += self.direction * self.speed * dt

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


    def draw(self,screen):
        if self.is_moving:
            screen.blit((pygame.transform.flip(self.frames[self.index_run],self.is_turning_left,False)),(self.player_pos))     
        else:
            screen.blit((pygame.transform.flip(self.frames[self.index_idle],self.is_turning_left,False)),(self.player_pos))