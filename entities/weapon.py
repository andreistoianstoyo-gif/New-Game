import pygame
import math
import os

class Weapon:
    def __init__(self,image_path = "assets/weapons/training_sword.png",scale = 2):
        if os.path.exists(image_path):
            raw = pygame.image.load(image_path).convert_alpha()
            self.base_image = pygame.transform.scale_by(raw,scale)
        else:
            self.base_image = pygame.Surface((32,32),pygame.SRCALPHA)
            pygame.draw.line(self.base_image, "saddlebrown",(4,28),(28,4),5)
            pygame.draw.line(self.base_image, "gray",(8,16),(16,24), 4)
            self.base_image = pygame.transform.scale_by(self.base_image,scale)

        self.angle = 0.0
        self.orbit_radius = 42
        self.spin_range = 150

        self.is_spinning = False
        self.spin_progress = 0.0
        self.spin_speed = 1100.0
        self.cooldown = 0.0
        self.hit_target = set()

    def start_spin(self):
        if not self.is_spinning and self.cooldown <= 0:
            self.is_spinning = True
            self.spin_progress = 0.0
            self.hit_target.clear()
            return True
        return False

    def can_hit(self,target):
        target_id = id(target)
        if target_id not in self.hit_target:
            self.hit_target.add(target_id)
            return True
        return False

    def update(self,dt):
        if self.cooldown > 0:
            self.cooldown -=dt

        if self.is_spinning:
            step = self.spin_speed * dt
            self.angle = (self.angle + step) % 360
            self.spin_progress += step

            if self.spin_progress >= 360:
                self.is_spinning = False
                self.cooldown = 0.6

    def draw(self,screen,player_pos,camera_offset= (0,0)):
        center_x = player_pos.x - camera_offset[0]
        center_y = player_pos.y - camera_offset[1]

        if self.is_spinning:
            ring_surface = pygame.Surface((self.spin_range * 2, self.spin_range * 2), pygame.SRCALPHA)
            pygame.draw.circle(ring_surface,(255,255,255,70),(self.spin_range,self.spin_range),self.spin_range,6)
            screen.blit(ring_surface, (center_x -self.spin_range,center_y - self.spin_range))

        rad = math.radians(self.angle)
        weapon_x = center_x + math.cos(rad) * self.orbit_radius
        weapon_y = center_y - math.sin(rad) * self.orbit_radius

        rotated = pygame.transform.rotate(self.base_image, self.angle -45)
        rect = rotated.get_rect(center = (weapon_x,weapon_y))
        screen.blit(rotated,rect)