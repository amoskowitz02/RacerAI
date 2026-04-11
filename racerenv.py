import pygame, sys
from config import *
from sprites import *
from maps import MAPS
import gymnasium as gym
from gymnasium import spaces
import numpy as np
import random
import time
from collections import deque

MOVES_GOAL = 100

MAX_TICKS = FPS * 120  # 120 seconds per episode

class RacerEnv(gym.Env):
    """Custom Environment that follows gym interface"""

    # Class-level composite display for multi-env training
    _composite_display = None
    _composite_layout = None  # (cols, rows, cell_w, cell_h)
    _composite_count = 0

    @classmethod
    def setup_composite(cls, num_envs):
        """Set up a single shared display for multiple envs in a grid."""
        import math
        cols = math.ceil(math.sqrt(num_envs))
        rows = math.ceil(num_envs / cols)
        cell_w = WIN_WIDTH // cols
        cell_h = WIN_HEIGHT // rows
        pygame.init()
        cls._composite_display = pygame.display.set_mode((WIN_WIDTH, WIN_HEIGHT))
        cls._composite_layout = (cols, rows, cell_w, cell_h)
        cls._composite_count = num_envs
        cls._composite_clock = pygame.time.Clock()

    def __init__(self, map_number=1, composite_id=None, show_probes=True, render_every=1, show_hud=True, fullscreen=False):
        super(RacerEnv, self).__init__()
        self.map_number = map_number
        self.composite_id = composite_id
        self.show_probes = show_probes
        self.render_every = render_every
        self.show_hud = show_hud
        self.fullscreen = fullscreen
        self.pending_map_number = None
        if map_number == 0:
            # Random map mode: pick a random map, will re-pick on each reset()
            self.current_map_number = random.choice(list(MAPS.keys()))
            self.map_config = MAPS[self.current_map_number]
        else:
            self.current_map_number = map_number
            self.map_config = MAPS[map_number]
        self.grass_color = self.map_config["grass_color"]
        # Define action and observation space
        # They must be gym.spaces objects
        # Example when using discrete actions:
        self.action_space = spaces.Discrete(5)  # 0:none, 1:w, 2:a, 3:d, 4:s
        # Example for using image as input (channel-first; channel-last also works):
        self.observation_space = spaces.Box(low=-100, high=500,
                                            shape=(MOVES_GOAL + 8,), dtype=np.float64)

    def createTilemap(self):
        for i, row in enumerate(self.map_config["grid"]):
            for j, col in enumerate(row):
                Block(self, j, i, self.background_spritesheet.get_sprite(int(col)%8, int(col)//8, TILESIZE, TILESIZE))

    def _set_display_mode(self):
        flags = pygame.SCALED
        if self.fullscreen:
            flags |= pygame.FULLSCREEN
        self.screen = pygame.display.set_mode((WIN_WIDTH, WIN_HEIGHT), flags)

    def _switch_map(self, direction):
        keys = sorted(MAPS.keys())
        current = self.current_map_number if self.current_map_number in keys else keys[0]
        new_map = keys[(keys.index(current) + direction) % len(keys)]
        self.pending_map_number = new_map
        self.done = True

    def events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.done = True
            elif event.type == pygame.KEYDOWN and self.composite_id is None:
                if event.key in (pygame.K_F11, pygame.K_f):
                    self.fullscreen = not self.fullscreen
                    self._set_display_mode()
                elif event.key == pygame.K_RIGHT:
                    self._switch_map(1)
                elif event.key == pygame.K_LEFT:
                    self._switch_map(-1)

    def calc_reward(self):
        # 1672345566
        # self.reward = 1
        # if self.car_mo < -0.5:
        #     self.reward += abs(self.car_mo)
        # else:
        #     self.reward -= 1
        # self.score += self.reward

        # 1672379198
        # self.reward = 1
        # if self.car_mo < -1:
        #     self.reward += min(abs(self.car_mo), 4)
        # else:
        #     self.reward -= 1
        # self.score += self.reward

        # Reward: penalize standing still, reward speed, penalize wall proximity
        speed = abs(self.car_mo)
        self.reward = -1  # base penalty — must drive to earn positive reward
        for p in self.ai_player.sprites()[1:]:
            if p.height < 20:
                self.reward -= 1
        self.reward += 5 * min(speed, 8)  # speed bonus always applies (max +40)
        self.score += self.reward


    def gameover(self):
        for p in self.ai_player.sprites()[1:]:
            if p.height < 5:
                self.done = True

    def update(self, action):
        self.all_sprites.update()
        self.ai_player.update(action)
        self.car_mo = self.ai_player.sprites()[0].mo
        self.calc_reward()
        color = (0, 0, 0)

        if self.reward > 0:
            color = (0, 0, 200)
        elif self.reward < 0:
            color = (200, 0, 0)

        total_seconds = self.count // FPS
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60
        self.time = f'Time: {hours:0>2}:{minutes:0>2}:{seconds:0>2}'

        if self.show_hud:
            self.time_surface = self.my_font.render(self.time, False, (0,0,0))
            self.score_surface = self.my_font.render('Score: ' + str(int(self.score)), False, color)
            self.speed_surface = self.my_font.render('Speed: ' + str(round(-self.car_mo, 2)), False, (0,0,0))
            elapsed = time.time() - self.start_time
            sim_fps = int(self.count / elapsed) if elapsed > 0 else 0
            self.fps_surface = self.my_font.render(f'FPS: {sim_fps}', False, (0,0,0))

    def draw(self):
        self.screen.fill(BLACK)
        self.all_sprites.draw(self.screen)
        self.ai_player.draw(self.screen)

        if self.show_hud:
            self.screen.blit(self.fps_surface, (20, WIN_HEIGHT - 4 * TEXTSIZE - 50))
            self.screen.blit(self.speed_surface, (20, WIN_HEIGHT - 3 * TEXTSIZE - 40))
            self.screen.blit(self.time_surface, (20, WIN_HEIGHT - 2 * TEXTSIZE - 30))
            self.screen.blit(self.score_surface, (20, WIN_HEIGHT - TEXTSIZE - 20))

        if self.composite_id is not None and RacerEnv._composite_display is not None:
            cols, rows, cell_w, cell_h = RacerEnv._composite_layout
            col = self.composite_id % cols
            row = self.composite_id // cols
            scaled = pygame.transform.scale(self.screen, (cell_w, cell_h))
            RacerEnv._composite_display.blit(scaled, (col * cell_w, row * cell_h))
            # Only flip display after the last env draws
            if self.composite_id == RacerEnv._composite_count - 1:
                if self.render_every == 1:
                    RacerEnv._composite_clock.tick(FPS)
                pygame.display.update()
        else:
            if self.render_every == 1:
                self.clock.tick(FPS)
            pygame.display.update()

    def step(self, action):

        self.count +=1

        self.prev_actions.append(action)

        self.events()
        self.update(action)
        if self.count % self.render_every == 0:
            self.draw()
        self.gameover()

        if self.count >= MAX_TICKS:
            self.done = True
            print(f"Score: {self.score:.2f} — Timeout — Map {self.current_map_number}: {self.map_config['name']}")
        elif self.done:
            self.reward = -10000
            print(f"Score: {self.score - 10000:.2f} — {self.time} — Map {self.current_map_number}: {self.map_config['name']}")

        info = {}

        car_mo = self.ai_player.sprites()[0].mo

        p1_dist = self.ai_player.sprites()[1].height
        p2_dist = self.ai_player.sprites()[2].height
        p3_dist = self.ai_player.sprites()[3].height
        p4_dist = self.ai_player.sprites()[4].height
        p5_dist = self.ai_player.sprites()[5].height
        p6_dist = self.ai_player.sprites()[6].height
        p7_dist = self.ai_player.sprites()[7].height

        observation = [car_mo, p1_dist, p2_dist, p3_dist, p4_dist, p5_dist, p6_dist, p7_dist] + list(
            self.prev_actions)
        observation = np.array(observation)

        truncated = self.count >= MAX_TICKS
        return observation, self.reward, self.done, truncated, info

    # Racer game init method
    def reset(self, seed=None, options=None):

        self.done = False
        self.score = 0
        self.start_time = time.time()
        self.prev_action = 0
        self.reward = 0
        self.count = 0

        if self.pending_map_number is not None:
            self.map_number = self.pending_map_number
            self.current_map_number = self.pending_map_number
            self.map_config = MAPS[self.pending_map_number]
            self.grass_color = self.map_config["grass_color"]
            self.pending_map_number = None
        elif self.map_number == 0:
            self.current_map_number = random.choice(list(MAPS.keys()))
            self.map_config = MAPS[self.current_map_number]
            self.grass_color = self.map_config["grass_color"]

        pygame.init()
        if self.composite_id is not None:
            self.screen = pygame.Surface((WIN_WIDTH, WIN_HEIGHT))
        else:
            self._set_display_mode()
        self.clock = pygame.time.Clock()

        self.background_spritesheet = SpriteSheet(self.map_config["tileset"])
        self.player_img = pygame.image.load('car1.png').convert()
        self.player_img = pygame.transform.scale(self.player_img, (PLAYERSIZE, PLAYERSIZE))
        self.player_img.set_colorkey(BLACK)

        self.all_sprites = pygame.sprite.LayeredUpdates()
        self.background = pygame.sprite.LayeredUpdates()
        start_x, start_y = self.map_config["start_pos"]
        start_rot = self.map_config.get("start_rotation", 90)
        # In random map mode, 50% chance to flip rotation 180° so the agent
        # trains on both clockwise and counter-clockwise directions
        if self.map_number == 0 and random.random() < 0.5:
            start_rot = (start_rot + 180) % 360
        self.ai_player = AI_Player(self, start_x, start_y, start_rot, show_probes=self.show_probes)
        self.car_mo = 0

        self.createTilemap()

        self.my_font = pygame.font.SysFont('Comic Sans MS', TEXTSIZE)

        # observation: car_mo, p1_dist, p2_dist, p3_dist, p4_dist, p5_dist, p6_dist, p7_dist, prev_actions

        car_mo = self.ai_player.sprites()[0].mo

        p1_dist = self.ai_player.sprites()[1].height
        p2_dist = self.ai_player.sprites()[2].height
        p3_dist = self.ai_player.sprites()[3].height
        p4_dist = self.ai_player.sprites()[4].height
        p5_dist = self.ai_player.sprites()[5].height
        p6_dist = self.ai_player.sprites()[6].height
        p7_dist = self.ai_player.sprites()[7].height

        self.prev_actions = deque(maxlen=MOVES_GOAL)  # however long we aspire the snake to be
        for i in range(MOVES_GOAL):
            self.prev_actions.append(-1)  # to create history

        observation = [car_mo, p1_dist, p2_dist, p3_dist, p4_dist, p5_dist, p6_dist, p7_dist] + list(
            self.prev_actions)
        observation = np.array(observation)

        return observation, {}  # reward, done, info can't be included

    # def render(self, mode='human'):
    #     ...
    #
    # def close(self):
    #     ...