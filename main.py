import pygame, sys, argparse
from config import *
from sprites import *
from maps import MAPS

class Game:
    def __init__(self, map_number=1, show_hud=True):
        pygame.init()
        self.screen = pygame.display.set_mode((WIN_WIDTH, WIN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True
        self.score = 0
        self.reward = 0
        self.show_hud = show_hud

        self.map_config = MAPS[map_number]
        self.background_spritesheet = SpriteSheet(self.map_config["tileset"])
        self.player_img = pygame.image.load('car1.png').convert()
        self.player_img = pygame.transform.scale(self.player_img, (PLAYERSIZE, PLAYERSIZE))
        self.player_img.set_colorkey(BLACK)
        self.my_font = pygame.font.SysFont('Comic Sans MS', TEXTSIZE)

    def createTilemap(self):
        for i, row in enumerate(self.map_config["grid"]):
            for j, col in enumerate(row):
                Block(self, j, i, self.background_spritesheet.get_sprite(int(col)%8, int(col)//8, TILESIZE, TILESIZE))


    def new(self):
        self.playing = True

        self.all_sprites = pygame.sprite.LayeredUpdates()
        self.background = pygame.sprite.LayeredUpdates()
        # self.ai_player = AI_Player(self, 3, 4)
        # self.ai_players = [AI_Player(self, 6, 5)]

        self.createTilemap()

        start_x, start_y = self.map_config["start_pos"]
        start_rot = self.map_config.get("start_rotation", 90)
        self.player = Player(self, start_x, start_y, start_rot)

    def events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.playing = False
                self.running = False

    def update(self):
        self.all_sprites.update()

        if self.player.mo < -0.5:
            self.reward = abs(self.player.mo)
        else:
            self.reward = -2
        self.reward += 1
        self.score += self.reward

        if self.show_hud:
            color = (0, 0, 0)
            if self.reward > 0:
                color = (0, 0, 200)
            elif self.reward < 0:
                color = (200, 0, 0)
            self.score_surface = self.my_font.render('Score: ' +  str(int(self.score)), False, color)
            self.speed_surface = self.my_font.render('Speed: ' + str(round(-self.player.mo, 2)), False, (0,0,0))

    def draw(self):
        self.screen.fill(BLACK)
        self.all_sprites.draw(self.screen)
        # for player in self.ai_players:
        #     player.draw(self.screen)
        # self.ai_players.draw(self.screen)

        if self.show_hud:
            self.screen.blit(self.score_surface, (20, WIN_HEIGHT - 2*TEXTSIZE-30))
            self.screen.blit(self.speed_surface, (20, WIN_HEIGHT - TEXTSIZE-20))
        self.clock.tick(FPS)
        pygame.display.update()

    def main(self):
        while self.playing:
            self.events()
            self.update()
            self.draw()
        self.running = False

    def game_over(self):
        pass

    def intro_screen(self):
        pass

parser = argparse.ArgumentParser()
parser.add_argument("--map", type=int, default=1, help="Map number to load (0 for random)")
parser.add_argument("--no-hud", action="store_true", help="Hide HUD (score, speed)")
args = parser.parse_args()

from maps import MAPS
if args.map == 0:
    import random
    args.map = random.choice(list(MAPS.keys()))

g = Game(args.map, show_hud=not args.no_hud)
g.intro_screen()
g.new()
while g.running:
    g.main()
    g.game_over()

pygame.quit()
sys.exit()
