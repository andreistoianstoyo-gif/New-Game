import pygame
import math
import os

def load_slash_animation(path,number_frames = 9,scale = 2):
    sprite = pygame.image.load(path).convert_alpha()
    if sprite.get_at((0,0)) == (0,0,0,255):
        if sprite.get_at((0, 0)) == (0, 0, 0, 255):
            sprite = sprite.convert()
            sprite.set_colorkey((0, 0, 0))

    frames_w = sprite.get_width() // number_frames
    frames_h = sprite.get_height()
    frames = []

    for i in range(number_frames):
        frame = sprite.subsurface(pygame.Rect(i * frames_w,0,frames_w,frames_h))
        frames.append(pygame.transform.scale_by(frame,scale))
    return frames

class Weapon:
    def __init__(self,image_path = "assets/weapons/training_sword.png",slash_path = "assets/slash.png",scale = 1.5):
        if os.path.exists(image_path):
            raw = pygame.image.load(image_path).convert_alpha()
            self.base_image = pygame.transform.scale_by(raw,scale)
        else:
            self.base_image = pygame.Surface((32,32),pygame.SRCALPHA)
            pygame.draw.line(self.base_image, "saddlebrown",(4,28),(28,4),5)
            pygame.draw.line(self.base_image, "gray",(8,16),(16,24), 4)
            self.base_image = pygame.transform.scale_by(self.base_image,scale)

        self.slash_frames = load_slash_animation(slash_path,number_frames=9,scale=2) if os.path.exists(slash_path) else []
        self.slash_fps = 40.0

        self.is_attacking = False
        self.slash_index = 0.0
        self.attack_angle = 0.0
        self.attack_direction = pygame.math.Vector2(0,0)
        self.cooldown = 0.0

        self.hit_offset = 38
        self.hit_radius = 55
        self.hit_target = set()

    def start_attack(self,player_screen_pos,mouse_pos):
        if self.is_attacking or self.cooldown > 0:
            return False

        diff = pygame.math.Vector2(mouse_pos) - pygame.math.Vector2(player_screen_pos)
        if diff.length() > 0:
            self.attack_direction = diff.normalize()
        else:
            self.attack_direction = pygame.math.Vector2(1,0)

        self.attack_angle = math.degrees(math.atan2(-self.attack_direction.y,self.attack_direction.x))
        self.is_attacking = True
        self.slash_index = 0.0
        self.hit_target.clear()
        return True

    def hit_is_active(self):
        return self.is_attacking and 2 <= int(self.slash_index) <= 6

    def hit_get_center(self,player_center):
        return player_center + self.attack_direction * self.hit_offset

    def can_hit(self,target):
        target_id = id(target)
        if target_id not in self.hit_target:
            self.hit_target.add(target_id)
            return True
        return False

    def update(self,dt):
        if self.cooldown > 0:
            self.cooldown -=dt

        if self.is_attacking:
            total_frames = max(1, len(self.slash_frames))
            self.slash_index += self.slash_fps * dt
            if self.slash_index >= total_frames:
                self.is_attacking = False
                self.slash_index = 0.0
                self.cooldown = 0.15

    def draw(self,screen,player_pos,camera_offset= (0,0),facing_left = False):
        center_x = player_pos.x - camera_offset[0]
        center_y = player_pos.y - camera_offset[1]

        if self.is_attacking:
            total = max(1,len(self.slash_frames))
            progress = min(1.0,self.slash_index / total)
            swing_angle = self.attack_angle + 75 - (150 * progress)

            radius = math.radians(swing_angle)
            sword_x = center_x + math.cos (radius) * 22
            sword_y = center_y - math.sin (radius) * 22

            rotated_sword = pygame.transform.rotate(self.base_image,swing_angle - 45)
            screen.blit(rotated_sword,rotated_sword.get_rect(center = (sword_x,sword_y)))

            
            if self.slash_frames:
                frame_idx = min(int(self.slash_index), len(self.slash_frames) - 1)
                slash_img = pygame.transform.rotate(self.slash_frames[frame_idx], self.attack_angle)
                slash_pos = (
                    center_x + self.attack_direction.x * self.hit_offset,
                    center_y + self.attack_direction.y * self.hit_offset,
                )
                screen.blit(slash_img, slash_img.get_rect(center=slash_pos))
        else:
            hand_x = center_x - 16 if facing_left else center_x + 16
            hand_y = center_y + 2
            sword_img = pygame.transform.flip(self.base_image, facing_left, False)
            screen.blit(sword_img, sword_img.get_rect(center=(hand_x, hand_y)))