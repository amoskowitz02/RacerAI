import pygame
from config import *
import math
import random

class SpriteSheet():
    def __init__(self, file):
        self.sheet = pygame.image.load(file).convert()

    def get_sprite(self, x, y, width, height):
        image = pygame.Surface((width, height))
        image.blit(self.sheet, (0, 0), (x*width, y*height, width, height))
        image.set_colorkey(BLACK)
        return image

class AI_Player(pygame.sprite.LayeredUpdates):
    def __init__(self, game, x, y, start_rotation=90, show_probes=True):
        self.show_probes = show_probes
        pygame.sprite.LayeredUpdates.__init__(self, (
                                                AI_Player_Car(game, x, y, start_rotation),
                                                Probe(game, x, y, 0, 3, 20, visible=show_probes),
                                                Probe(game, x, y, 20, 3, 18, visible=show_probes),
                                                Probe(game, x, y, 45, 3, 11, visible=show_probes),
                                                Probe(game, x, y, -20, 3, 18, visible=show_probes),
                                                Probe(game, x, y, -45, 3, 11, visible=show_probes),
                                                Probe(game, x, y, 90, 3, 7, visible=show_probes),
                                                Probe(game, x, y, -90, 3, 7, visible=show_probes),
                                                # Probe(game, x, y, 160, 3, 25),
                                            ))

    def update(self, action):
        self.sprites()[0].update(action)
        new_sprite = self.sprites()[0]
        self.sprites()[1].update(new_sprite.real_center_x, new_sprite.real_center_y, new_sprite.rot)
        self.sprites()[2].update(new_sprite.real_center_x, new_sprite.real_center_y, new_sprite.rot)
        self.sprites()[3].update(new_sprite.real_center_x, new_sprite.real_center_y, new_sprite.rot)
        self.sprites()[4].update(new_sprite.real_center_x, new_sprite.real_center_y, new_sprite.rot)
        self.sprites()[5].update(new_sprite.real_center_x, new_sprite.real_center_y, new_sprite.rot)
        self.sprites()[6].update(new_sprite.real_center_x, new_sprite.real_center_y, new_sprite.rot)
        self.sprites()[7].update(new_sprite.real_center_x, new_sprite.real_center_y, new_sprite.rot)
        # self.sprites()[8].update(new_sprite.real_center_x, new_sprite.real_center_y, new_sprite.rot)


class Probe(pygame.sprite.Sprite):
    def __init__(self, game, x, y, rot_offset, width, offset, visible=True):

        self.game = game
        self._layer = AI_LAYER
        self.visible = visible
        pygame.sprite.Sprite.__init__(self)

        self.rot_offset = rot_offset
        self.offset = offset

        self.x = x
        self.y = y
        self.width = width
        self.height = 5

        self.image = pygame.Surface([self.width, self.height])
        self.image.set_colorkey((0,0,0))
        if self.visible:
            self.image.fill((0,0,255))
        self.rect = self.image.get_rect()
        self.rect.centerx = self.x
        self.rect.centery = self.y

    def calc_length(self, x, y, rot):

        # self.height = 5
        # r = self.rot_offset+rot
        #
        # done = False
        #
        # while not done and self.height <= 300:
        #     px = x - (self.offset + self.height) * math.sin(math.radians(r))
        #     py = y - (self.offset + self.height) * math.cos(math.radians(r))
        #
        #     spts = self.game.background.get_sprites_at((px,py))
        #
        #     if len(spts) == 0:
        #         return
        #
        #     spt = spts[0]
        #     pix = spt.image.get_at((int(px) - spt.x, int(py) - spt.y))
        #     if pix == (67, 67, 67, 255):
        #         self.height +=1
        #     else:
        #         if self.height == 5:
        #             self.height = 1
        #         done = True
        self.height = 5

        r = self.rot_offset + rot

        coarse_step = 5  # must be <= boundary strip width to avoid skipping over it
        increment = coarse_step
        done = False

        while not done and self.height <= 300:
            px = x - (self.offset + self.height) * math.sin(math.radians(r))
            py = y - (self.offset + self.height) * math.cos(math.radians(r))

            spts = self.game.background.get_sprites_at((px,py))

            if len(spts) == 0 and increment == coarse_step:
                self.height -= increment
                increment = 1
            elif len(spts) == 0:
                return
            else:
                spt = spts[0]
                pix = spt.image.get_at((int(px) - spt.x, int(py) - spt.y))
                gc = self.game.grass_color
                pr, pg, pb = pix[0], pix[1], pix[2]
                is_land = (abs(pr - gc[0]) <= 20 and abs(pg - gc[1]) <= 20 and abs(pb - gc[2]) <= 20)
                if is_land:
                    if increment == coarse_step:
                        self.height -= increment
                        increment = 1
                    else:
                        if self.height == 5:
                            self.height = 1
                        done = True
                else:
                    self.height += increment
        self.height = min(self.height, 300)




    def update(self, x, y, rot):
        self.calc_length(x, y, rot)
        r = self.rot_offset+rot
        self.rect.centerx = x - (self.offset+self.height/2)*math.sin(math.radians(r))
        self.rect.centery = y - (self.offset+self.height/2)*math.cos(math.radians(r))

        self.image = pygame.Surface([self.width, self.height])
        self.image.set_colorkey((0, 0, 0))
        if self.visible:
            self.image.fill((0, 0, 255))

        self.image = pygame.transform.rotate(self.image, r)
        center = self.rect.center
        self.rect = self.image.get_rect()
        self.rect.center = center

class AI_Player_Car(pygame.sprite.Sprite):
    def __init__(self, game, x, y, start_rotation=90):

        self.game = game
        self._layer = PLAYER_LAYER
        pygame.sprite.Sprite.__init__(self)

        self.mo = 0
        self.rot = start_rotation

        self.x = x * TILESIZE+TILESIZE/2-PLAYERSIZE/2
        self.y = y * TILESIZE+TILESIZE/2-PLAYERSIZE/2
        self.width = PLAYERSIZE
        self.height = PLAYERSIZE

        self.image = game.player_img

        self.rect = self.image.get_rect()
        self.rect.x = self.x
        self.rect.y = self.y

        self.real_center_x = float(self.rect.centerx)
        self.real_center_y = float(self.rect.centery)

    def update(self, action):
        self.movement(action)

        dy = self.mo * math.cos(math.radians(self.rot))
        dx = self.mo * math.sin(math.radians(self.rot))

        self.real_center_x += dx
        self.real_center_y += dy

        self.rect.centerx = self.real_center_x
        self.rect.centery = self.real_center_y

        if self.mo > 0:
            self.mo -= P_MIN_ACC
        elif self.mo < 0:
            self.mo += P_MIN_ACC
        if abs(self.mo) < P_MIN_ACC:
            self.mo = 0

        self.image = pygame.transform.rotate(self.game.player_img, self.rot)
        center = self.rect.center
        self.rect = self.image.get_rect()
        self.rect.center = center

    # 1:w, 2:a, 3:d, 4:s
    def movement(self, action):
        if action == 0:
            self.mo -= P_MAX_ACC / (1 + abs(self.mo))
        if action == 4:
            self.mo += P_MAX_ACC / (1 + abs(self.mo))
            self.mo = min(self.mo, 0)
        if action == 1:
            self.rot += math.pow(abs(self.mo), 1 / 4) * P_ROT_ACC
        if action == 2:
            self.rot -= math.pow(abs(self.mo), 1 / 4) * P_ROT_ACC

class Player(pygame.sprite.Sprite):
    def __init__(self, game, x, y, start_rotation=90):

        self.game = game
        self._layer = PLAYER_LAYER
        self.groups = self.game.all_sprites
        pygame.sprite.Sprite.__init__(self, self.groups)

        self.mo = 0

        self.facing = 'up'

        self.rot = start_rotation
        self.rot_dir = 'left'
        self.is_rot = False

        self.x = x * TILESIZE + TILESIZE/2 - PLAYERSIZE/2
        self.y = y * TILESIZE + TILESIZE/2 - PLAYERSIZE/2
        self.width = PLAYERSIZE
        self.height = PLAYERSIZE

        self.image = game.player_img

        self.rect = self.image.get_rect()
        self.rect.x = self.x
        self.rect.y = self.y

        self.real_center_x = float(self.rect.centerx)
        self.real_center_y = float(self.rect.centery)

    def update(self):
        self.movement()

        dy = self.mo * math.cos(math.radians(self.rot))
        dx = self.mo * math.sin(math.radians(self.rot))

        self.real_center_x += dx
        self.real_center_y += dy

        self.rect.centerx = self.real_center_x
        self.rect.centery = self.real_center_y

        if self.mo > 0:
            self.mo -= P_MIN_ACC
        elif self.mo < 0:
            self.mo += P_MIN_ACC
        if abs(self.mo) < P_MIN_ACC:
            self.mo = 0

        self.image = pygame.transform.rotate(self.game.player_img, self.rot)
        center = self.rect.center
        self.rect = self.image.get_rect()
        self.rect.center = center

    def movement(self):

        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            self.mo -= P_MAX_ACC/(1+abs(self.mo))
        if keys[pygame.K_s]:
            self.mo += P_MAX_ACC/(1+abs(self.mo))
        if keys[pygame.K_a]:
            self.rot += math.pow(abs(self.mo), 1/4) * P_ROT_ACC
        if keys[pygame.K_d]:
            self.rot -= math.pow(abs(self.mo), 1/4) * P_ROT_ACC

    def drawLines(self, bg_sprites):
        pass

class Block(pygame.sprite.Sprite):
    def __init__(self, game, x, y, image):

        self.game = game
        self._layer = BACKGROUND_LAYER
        self.groups = self.game.all_sprites, self.game.background
        pygame.sprite.Sprite.__init__(self, self.groups)

        self.x = x * TILESIZE
        self.y = y * TILESIZE
        self.width = TILESIZE
        self.height = TILESIZE

        # self.image = pygame.Surface([self.width, self.height])
        # self.image.fill((0, 255, 0))
        #
        # self.rect = self.image.get_rect()

        self.image = image
        self.rect = self.image.get_rect()
        self.rect.x = self.x
        self.rect.y = self.y