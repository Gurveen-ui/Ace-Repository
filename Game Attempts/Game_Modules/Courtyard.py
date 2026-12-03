# import and initialise all modules
import pygame
import math, random, Global_Assets
from pytmx.util_pygame import load_pygame
pygame.init()

# create display and vector variables
Screen = pygame.display.set_mode((1280,720))
pygame.display.set_caption("Courtyard")
vector = pygame.math.Vector2

#left = 1198
#top = 402

# create all constants
PLAYER_SIZE = (67,67)
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
MAP_WIDTH = 80 * 45
MAP_HEIGHT = 80 * 45
WALL_NPC_DIALOGUE_1 = ["Hey.. Welcome to my wall.  ","Y-You remember me right?","I'm the advice guy for the knights","And boy do I have advice for you."]
WALL_NPC_DIALOGUE_2 = ["Well as you know, ","The princess is getting married.","And we don't want ANYTHING","Getting in the way."]
WALL_NPC_DIALOGUE_3 = ["Though in all honestly","And dont tell anyone I said this,","when I last saw her, she...","looked somewhat... displeased"]
WALL_NPC_DIALOGUE_4 = ["But oh well, that has nothing","to do with.... us","We have only one duty as knights,","To follow the kings orders."]
WALL_NPC_DIALOGUE_5 = ["Enemies are gathering outside,","Any second now they will attack.","You must protect the princess","And her.... lover"]
WALL_NPC_DIALOGUE_6 = ["Here they come!!"]

# create all variables
wall_dialogues = [WALL_NPC_DIALOGUE_1, WALL_NPC_DIALOGUE_2, WALL_NPC_DIALOGUE_3, WALL_NPC_DIALOGUE_4, WALL_NPC_DIALOGUE_5, WALL_NPC_DIALOGUE_6]
tmx_data = load_pygame("Game Attempts\\Tiled\\tmx\\Courtyard Map Small.tmx")
top_bound = 80
bottom_bound = 640
right_bound = 1200
left_bound = 80
Highscore = 0
current_time = 0
camera_offset = vector(0,0)
Movement_Stopped = False
enemy_spawns = []
grid = dict()
for x in range(45):
    for y in range(45):
        grid[(x,y)] = {"accessible": True,
                       "cost": 1 }

def end_courtyard():
    global Highscore
    File = open("Game Attempts\\save file.txt","a")
    File.close()
    save_file = open("Game Attempts\\save file.txt","r")
    first_line = save_file.readline()
    if len(first_line) > 10:
        print(first_line[11::])
        Highscore = str(first_line[11::])
        if int(Highscore) > player.sprite.coins:
            save_file.close()
        else:
            Highscore = player.sprite.coins
            save_file.close()
            save_file = open("Game Attempts\\save file.txt","w")
            save_file.write("Highscore: " + str(Highscore))
            save_file.close()

    else: 
        save_file.close()
        save_file = open("Game Attempts\\save file.txt","w")
        save_file.write("Highscore: " + str(player.sprite.coins))
        Highscore = str(player.sprite.coins)
        save_file.close()
    


# initialise function for death game reset
def initialise():
    global camera_offset, player, levels, wall_npc, gui, enemies, Coin_list
    camera_offset = vector(0,0)
    player = pygame.sprite.GroupSingle()
    player.add(Player())
    levels = Levels()
    wall_npc = pygame.sprite.GroupSingle()
    Extract_Tiles(Wall_NPC, "Wall_NPC", wall_npc, 80, "Object")
    gui = pygame.sprite.GroupSingle()
    gui.add(Gui())
    enemies = pygame.sprite.Group()
    Coin_list = pygame.sprite.Group()

# extract tiles function for tiled extraction
def Extract_Tiles(Class, Layer_Name, Group, Side_length, Type = None, List = None):
    if Type == "Object":
        for layer in tmx_data:
            if layer.name == Layer_Name:
                if Layer_Name == "Wall_NPC":
                    for obj in layer:
                        world_pos = vector(int(obj.x) , int(obj.y - 2880))
                        Class(world_pos, obj.image, Group)
                else:
                    for obj in layer:
                        world_pos = vector(int(obj.x + 40) , int(obj.y - 2880 + 40)) # -200, -3000
                        List.append(tuple(world_pos))
    else:
        for layer in tmx_data:
            if hasattr(layer, "data") and layer.name == Layer_Name:
                for x, y, surf in layer.tiles():
                    world_pos = vector(x * Side_length, (y * Side_length - 2880)) # -200, -3000
                    Class(world_pos, (x,y), surf, Group)
                    if Layer_Name == "Wall_Hit":
                        grid[(x, y)] = {"accessible": False,
                                        "cost": 1}

Extract_Tiles(None,"Spawnpoints", None, 80, "Object", enemy_spawns)

Health_markers = []
Coin_list = pygame.sprite.Group()

def Floating_numbers(Number, Colour, Velocity, Pos):
    marker = {"Text": Number,
              "Colour": Colour,
              "Velocity": Velocity, 
              "Center": Pos,
              "Started": current_time,
              "Pos": Pos - camera_offset}
    Health_markers.append(marker)


# draw functions

# draws all map tiles while on display

def draw_front_attacks(type = None):
    player.sprite.Wind_Ball(type)
    player.sprite.bean(type)
    for sprite in enemies.sprites():
        if sprite.type == "Ninja_Slime":
            sprite.Shuriken_blit(type)
        elif sprite.type == "Wizard":
            sprite.Fireball_blit(type)
        elif sprite.type == "Witch":
            sprite.Heal_blit(type)

def draw_courtyard(surface, layer):
    offset = (round(camera_offset.x),round(camera_offset.y))
    for tile in layer:
        screen_rect = tile.world_rect.move(offset)
        if screen_rect.colliderect(surface.get_rect()):
            surface.blit(tile.image, screen_rect)

def draw_health_markers(Surface, type):
    for marker in Health_markers:
        if type == "functional":
            marker["Pos"] += marker["Velocity"]
            marker["Center"] = marker["Pos"] + camera_offset
            marker["Velocity"] += vector(0, 0.2)
            if marker["Started"] + 700 < current_time:
                Health_markers.remove(marker)
        Screen.blit(Global_Assets.Royal_Font.render(str(marker["Text"]), False, marker["Colour"]),tuple(marker["Center"]))

def draw_coins(surface, type = None):
    for coin in Coin_list:
            if type == "functional":
                if coin.Started + 800 > current_time:
                    coin.Pos += coin.Velocity
                    coin.Velocity += vector(0, 0.3)
            coin.rect.center = coin.Pos + camera_offset
            Screen.blit(coin.image, coin.rect)
    

# calls background attack methods, which draw or update depending on what is wanted
def background_attacks(type):
    player.sprite.swirl(type)
    player.sprite.heal(type)
    for sprite in enemies.sprites():
        if sprite.type == "Wizard":
            sprite.Swirl_blit(type)

# draws gui
def draw_gui(Surface):
    pygame.draw.rect(Surface, (45,45,45), gui.sprite.total_health_rect, 0)
    pygame.draw.rect(Surface, "black", gui.sprite.total_health_rect, 5)
    pygame.draw.rect(Surface, "red", gui.sprite.health_rect, 0)
    pygame.draw.rect(Surface, "black", gui.sprite.health_rect, 5)
    Screen.blit(gui.sprite.heart_image, gui.sprite.heart_rect)
    Screen.blit(gui.sprite.skill_bar_image, gui.sprite.skill_bar_rect)
    pygame.draw.rect(Surface, (150, 150, 150), gui.sprite.swirl_cooldown, 0)
    pygame.draw.rect(Surface, (150, 150, 150), gui.sprite.wind_cooldown, 0)
    pygame.draw.rect(Surface, (150, 150, 150), gui.sprite.heal_cooldown, 0)
    pygame.draw.rect(Surface, (150, 150, 150), gui.sprite.bean_cooldown, 0)
    Screen.blit(Global_Assets.Royal_Font.render("Current Wave: " + str(levels.wave), False, (0,0,0)),(640 - 40, 20))
    Screen.blit(Global_Assets.Royal_Font.render("Coins: " + str(player.sprite.coins), False, (0,0,0)),(100, 70))
    if levels.wave_completed == True: Screen.blit(Global_Assets.Royal_Font.render("Next Wave In: " + str(int((levels.completed_time + 8000 - current_time) / 1000)), False, (0,0,0)),(640 - 40, 50))
    if levels.wave > 0 and levels.wave_completed == False : Screen.blit(Global_Assets.Royal_Font.render(("Enemies Remaining: " + str(levels.enemy_count)), False, (0,0,0)),(640 - 40, 50))

# draws all enemies if they are on screen
def draw_enemies(surface, enemy_group):
    for enemy in enemy_group:
        if enemy.rect.colliderect(surface.get_rect()):
            surface.blit(enemy.image, enemy.rect)
            # pygame.draw.rect(Screen, "red", enemy.rect, 5)

# draws wall npc if on screen
def draw_wall_npc(surface, object):
    offset = (round(camera_offset.x),round(camera_offset.y))
    screen_rect = object.world_rect.move(offset)
    if screen_rect.colliderect(surface.get_rect()):
        surface.blit(object.image, screen_rect)

# draws damage flashes, currently only player
def draw_flashes(surface):
    if player.sprite.hit_flash == True:
                    pygame.draw.rect(surface, "red", player.sprite.rect)

# a* algorithm functions

# returns the player's grid position when called
def get_player_grid_pos(object):
    world_rect = object.rect.center - camera_offset
    grid_x = int(world_rect.x / 80)
    grid_y = int((world_rect.y + 2880) / 80)
    return vector(grid_x, grid_y)

# returns grid positions of non player objects when called
def get_grid_pos(world_rect):
    grid_x = int(vector(world_rect.center).x / 80)
    grid_y = int((vector(world_rect.center).y + 2880) / 80)
    return vector(grid_x, grid_y)

# returns hueristic value of distance between 2 grid value
def h_value(start, target):
    start = vector(start)
    target = vector(target)
    h = math.sqrt((target.x - start.x)**2 + (target.y - start.y)**2)
    return h

# finds distance in pixels between 2 grid values
def find_pixel_distance(start, target):
    x_distance = target.x * 80 - start.x * 80
    y_distance =  ((target.y * 80) + 2880) - ((start.y * 80) + 2880)
    return vector(x_distance, y_distance)

# function for entire a* pathfinding algorithm
def A_Star(start, target):
    # ensures inputed values are tuples with integers
    start = tuple((int(start.x),int(start.y)))
    target = tuple((int(target.x),int(target.y)))
    # prevents contnueing with function if inputted values arent in the map grid or accessible
    if start not in grid or target not in grid:
        return[]
    if not grid[start]["accessible"] or not grid[target]["accessible"]:
        return []
    # defines dictionaries for different values of the nodes, such as cost and parent
    # also defines start and closed arrays
    open = [start]
    g_cost = {start: 0}
    f_cost = {start: h_value(start, target)}
    parent = {start: None}
    closed = set()
    while open:
        # finds open node with smallest cost
        q = min(open, key=lambda pos: f_cost[pos])
        open.remove(q)
        # checks all valid neighbors to the "q" node
        for i in range(-1,2):
            for j in range(-1,2):
                child = (q[0] + i, q[1] + j)
                if child == q or child not in grid or not grid[child]["accessible"]:
                    continue
                if i != 0 and j != 0:
                        continue
                else: movement_cost = 1
                # sets the attributes of the neightbors of q (if accessible) 
                # such as distance from target and cost to move there
                child_g = g_cost[q] + movement_cost
                child_h = h_value(child, target)
                child_cost = child_g + child_h
                # checks if current child node's path is larger than a past path 
                # or if it already in closed and skips if true
                if child in closed:
                    continue
                if child in g_cost and child_g >= g_cost[child]:
                    continue
                # ends while loop if target found (in child node)
                if child == target:
                    parent[child] = q
                    path = []
                    current = child
                    while current != None:
                        path.insert(0,current)
                        current = parent[current]
                    return path
                # if all past things are false, new fastest path found to child and it is set in the dictionaries
                parent[child] = q
                g_cost[child] = child_g
                f_cost[child] = child_cost
                # adds child to open list if not already there
                if child not in open:
                    open.append(child)
        # adds q to closed list (explored nodes)
        closed.add(q)
    return[]

# player class
class Player(pygame.sprite.Sprite):

    # initialising method
    def __init__(self):
        super().__init__()
        self.image = pygame.image.load("Game Attempts\\Images\\Courtyard\\Player\\Small Top Down Knight.png").convert_alpha()
        # self.image = pygame.transform.rotozoom(self.image, 0, 0.5)
        self.Pre_rotation_image = self.image
        self.rect = self.image.get_rect(bottomleft = (90, 220))
        self.max_health = 100
        self.coins = 0 
        self.enemies_killed = 0
        self.health = 100
        self.health_gained = 0
        self.player_dead = False
        self.position = vector(self.rect.center)
        self.velocity = vector(0,0)
        self.prior_velocity_x = 0
        self.prior_velocity_y = 0
        self.acceleration = vector(0,0)
        self.ACCELERATION = 1.4
        self.FRICTION = -0.15
        self.current_angle = 0
        self.rotation_speed = 10
        self.grid_pos = get_player_grid_pos(self)
        self.hit_flash = False
        self.got_hit = False
        self.got_hit_time = 0
        self.heal_amount = 2
        self.heal_time = 0

        self.swirl_image = pygame.image.load("Game Attempts\\Images\\Courtyard\\Player\\Swirl Pixel.png").convert_alpha()
        self.swirl_rect = self.swirl_image.get_rect(center = self.rect.center)
        self.swirl_attributes = {"active": False, "last_used": -10000, "damage": 25, "pos": (0,0), "cooldown": 1500}

        self.wind_projectiles = []
        self.wind_available = True
        self.wind_thrown = -10000
        self.wind_damage = 45
        self.wind_cooldown = 1000
        self.wind_projectile = pygame.image.load("Game Attempts\\Images\\Courtyard\\Enemies\\Projectiles\\Wind Ball.png").convert_alpha()

        self.heal_image = pygame.image.load("Game Attempts\\Images\\Courtyard\\Player\\Heal.png").convert_alpha()
        self.heal_rect = self.heal_image.get_rect(center = self.rect.center)
        self.heal_attributes = {"active": False, "last_used": -10000, "heal": 15, "pos": (0,0), "cooldown": 8000}

        self.bean_projectiles = []
        self.bean_available = True
        self.bean_thrown = -10000
        self.bean_damage = 60
        self.bean_cooldown = 1500
        self.bean_image = pygame.image.load("Game Attempts\\Images\\Courtyard\\Enemies\\Projectiles\\Evil Bean.png").convert_alpha()

    # movement method, checks player inputs and affects acceleration
    def Movement(self):
        self.acceleration = vector(0,0)
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w] and keys[pygame.K_s]:
            self.acceleration.y = 0
        elif keys[pygame.K_w]:
            self.acceleration.y = -self.ACCELERATION
        elif keys[pygame.K_s]:
            self.acceleration.y = self.ACCELERATION
        else:
            self.acceleration.y = 0
        if keys[pygame.K_a] and keys[pygame.K_d]:
            self.acceleration.x = 0
        elif keys[pygame.K_a]:
            self.acceleration.x = -self.ACCELERATION
        elif keys[pygame.K_d]:
            self.acceleration.x = self.ACCELERATION
        else:
            self.acceleration.x = 0

    # apply movement method, affects player velocity and position sin gcurrent acceleration, 
    # calls collision check immediately after to prevent wall phasing
    def Apply_Movement(self):
        self.velocity.x *= (1 + self.FRICTION)
        self.velocity.x += self.acceleration.x
        if abs(self.velocity.x) < 0.1:
            self.velocity.x = 0
        if abs(self.acceleration.x) < 0.1:
            self.acceleration.x = 0
        self.position.x += self.velocity.x
        self.rect.center = self.position  
        self.Collision_Check("Horizontal",collision_tiles)
        
        self.velocity.y *= (1 + self.FRICTION)
        self.velocity.y += self.acceleration.y
        if abs(self.velocity.y) < 0.1:
            self.velocity.y = 0
        if abs(self.acceleration.y) < 0.1:
            self.acceleration.y = 0
        self.position.y += self.velocity.y
        self.rect.center = self.position
        self.Collision_Check("Vertical",collision_tiles)

    # check boundaries method, changes camera offset if player moves past bounds
    def Check_Boundaries(self):
        global camera_offset
        if self.rect.centerx > right_bound:
            depth = self.rect.centerx - right_bound
            camera_offset.x -= depth
            self.rect.centerx = right_bound
        elif self.rect.centerx < left_bound:
            depth = left_bound - self.rect.centerx
            camera_offset.x += depth
            self.rect.centerx = left_bound
        if self.rect.centery < top_bound:
            depth = top_bound - self.rect.centery
            camera_offset.y += depth
            self.rect.centery = top_bound
        elif self.rect.centery > bottom_bound:
            depth = self.rect.centery - bottom_bound
            camera_offset.y -= depth
            self.rect.centery = bottom_bound

        camera_offset.x = max(SCREEN_WIDTH - MAP_WIDTH, min(0, camera_offset.x))
        camera_offset.y = max(0, min(2880, camera_offset.y))
        self.position = vector(self.rect.center)
        self.grid_pos = get_player_grid_pos(self)

    # rotate method, points player image towards movement direction and reinitialises rect
    def Rotate(self):
        if self.acceleration.length_squared() == 0 or self.velocity.length_squared() == 0: pass
        else:
            y_distance = -self.prior_velocity_y
            x_distance = self.prior_velocity_x
            target_angle = math.degrees(math.atan2(y_distance,x_distance)) - 90

            angle_diff = (target_angle - self.current_angle) % 360
            if angle_diff > 180:
                angle_diff -= 360
            if abs(angle_diff) < self.rotation_speed:
                self.current_angle = target_angle
            else:
                self.current_angle += self.rotation_speed * (1 if angle_diff > 0 else -1)

            rotated_image = pygame.transform.rotate(self.Pre_rotation_image, self.current_angle)
            self.image = rotated_image
            self.rect = self.image.get_rect(center= self.position, size = PLAYER_SIZE)

    # collision check, prevents player from moving into walls (collision tiles)
    def Collision_Check(self, type, tiles):
        if type == "Horizontal": self.prior_velocity_x = self.velocity.x
        else: self.prior_velocity_y = self.velocity.y

        self.world_rect = self.rect.move(-round(camera_offset.x), -round(camera_offset.y))

        for tile in tiles:
            if not self.world_rect.colliderect(tile.world_rect):
                continue

            if type == "Horizontal":
                if self.velocity.x > 0:
                    self.world_rect.right = tile.world_rect.left
                    self.velocity.x = 0
                elif self.velocity.x < 0:
                    self.world_rect.left = tile.world_rect.right
                    self.velocity.x = 0
            elif type == "Vertical":
                if self.velocity.y > 0:
                    self.world_rect.bottom = tile.world_rect.top
                    self.velocity.y = 0
                elif self.velocity.y < 0:
                    self.world_rect.top = tile.world_rect.bottom
                    self.velocity.y = 0
        self.rect.topleft = (self.world_rect.left + round(camera_offset.x),
                             self.world_rect.top + round(camera_offset.y))
        self.position = vector(self.rect.center)

    # apply damage functions, currently functions as hit immunity after taking damage
    def apply_damage(self):
        if self.got_hit == True and self.got_hit_time + 200 < current_time:
            self.got_hit = False

    # player swirl attack, handles all functionality and drawing of the attack
    # new method for each attack
    def swirl(self, type):
        if self.swirl_attributes["active"] == True:
            if type == "functional":
                if self.swirl_attributes["last_used"] + 200 > current_time:
                    self.swirl_rect.center = self.swirl_attributes["pos"] + camera_offset
                    Screen.blit(self.swirl_image, self.swirl_rect)
                    for enemy in enemies:
                        if self.swirl_rect.colliderect(enemy.rect) and enemy.last_got_hit + 500 <= current_time:
                            enemy.health -= self.swirl_attributes["damage"]
                            enemy.last_got_hit = current_time
                            x = random.randint(-30, 30)
                            y = random.randint(-30, 30)
                            Floating_numbers(self.swirl_attributes["damage"], "black", vector(x/10, -5), vector((enemy.rect.centerx + x, enemy.rect.centery + y)))
                            if enemy.knockback != 0:
                                pixel_distance = find_pixel_distance(self.grid_pos, enemy.grid_pos)
                                if pixel_distance.x != 0 or pixel_distance.y != 0:
                                    enemy.velocity = (pixel_distance).normalize() * enemy.knockback
                                else: enemy.velocity = vector(1,0) * enemy.knockback
                if self.swirl_attributes["last_used"] + self.swirl_attributes["cooldown"] < current_time:
                    self.swirl_attributes["active"] = False
            else: 
                if self.swirl_attributes["last_used"] + 200 > current_time:
                    Screen.blit(self.swirl_image, self.swirl_rect)

    def Wind_Ball(self, type):
        if type == None:
            if self.wind_projectiles:
                for projectile in self.wind_projectiles:
                    if projectile["rect"].colliderect(Screen.get_rect()):
                        Screen.blit(projectile["surface"], projectile["rect"])
        elif type == "functional":
            if self.wind_projectiles:
                for projectile in self.wind_projectiles:
                    projectile["pos"] += projectile["velocity"]
                    projectile["velocity"] += vector(0, 0.6)
                    projectile["rect"].center = projectile["pos"] + camera_offset
                    if projectile["rect"].colliderect(Screen.get_rect()):
                        Screen.blit(projectile["surface"], projectile["rect"].center)
                    for enemy in enemies:
                        if projectile["rect"].colliderect(enemy.rect) and enemy.last_got_hit + 500 <= current_time:
                            enemy.health -= self.wind_damage
                            enemy.last_got_hit = current_time
                            x = random.randint(-30, 30)
                            y = random.randint(-30, 30)
                            Floating_numbers(self.wind_damage, "black", vector(x/10, -5), vector((enemy.rect.centerx + x, enemy.rect.centery + y)))
                            if enemy.knockback != 0:
                                pixel_distance = find_pixel_distance(self.grid_pos, enemy.grid_pos)
                                if pixel_distance.x != 0 or pixel_distance.y != 0:
                                    enemy.velocity = (pixel_distance).normalize() * enemy.knockback
                                else: enemy.velocity = vector(1,0) * enemy.knockback
                    if self.wind_thrown + self.wind_cooldown < current_time and self.wind_available == False:
                        self.wind_available = True 
                    if projectile["thrown"] + 3000 < current_time:
                        self.wind_projectiles.remove(projectile)

    def heal(self, type):
        if self.heal_attributes["active"] == True:
            if type == "functional":
                if self.heal_attributes["last_used"] + 200 > current_time:
                    self.heal_rect.center = self.heal_attributes["pos"] + camera_offset
                    Screen.blit(self.heal_image, self.heal_rect)
                if self.heal_attributes["last_used"] + self.heal_attributes["cooldown"] < current_time:
                    self.heal_attributes["active"] = False
            else: 
                if self.heal_attributes["last_used"] + 200 > current_time:
                    Screen.blit(self.heal_image, self.heal_rect)       

    def bean(self, type):
        if type == None:
            if self.bean_projectiles:
                for projectile in self.bean_projectiles:
                    if projectile["rect"].colliderect(Screen.get_rect()):
                        Screen.blit(projectile["surface"], projectile["rect"])
        elif type == "functional":
            if self.bean_thrown + self.bean_cooldown < current_time and self.bean_available == False:
                self.bean_available = True 
            if self.bean_projectiles:
                for projectile in self.bean_projectiles:
                    projectile["pos"] += projectile["velocity"]
                    projectile["rect"].center = projectile["pos"] + camera_offset
                    if projectile["rect"].colliderect(Screen.get_rect()):
                        Screen.blit(projectile["surface"], projectile["rect"].center)
                    for enemy in enemies:
                        if projectile["rect"].colliderect(enemy.rect) and enemy.last_got_hit + 500 <= current_time:
                            enemy.health -= self.bean_damage
                            enemy.last_got_hit = current_time
                            x = random.randint(-30, 30)
                            y = random.randint(-30, 30)
                            Floating_numbers(self.bean_damage, "black", vector(x/10, -5), vector((enemy.rect.centerx + x, enemy.rect.centery + y)))
                            if enemy.knockback != 0:
                                pixel_distance = find_pixel_distance(self.grid_pos, enemy.grid_pos)
                                if pixel_distance.x != 0 or pixel_distance.y != 0:
                                    enemy.velocity = (pixel_distance).normalize() * enemy.knockback
                                else: enemy.velocity = vector(1,0) * enemy.knockback
                            self.bean_projectiles.remove(projectile)
                            break
                    if projectile["thrown"] + 3000 < current_time and projectile in self.bean_projectiles:
                        self.bean_projectiles.remove(projectile)

    def passive_heal(self):
        if self.got_hit_time + 5000 < current_time:
            if self.heal_time + 200 < current_time:
                self.heal_time = current_time
                self.health += self.heal_amount
                self.health_gained += self.heal_amount
                if self.health <= self.max_health:
                    x = random.randint(-30, 30)
                    y = random.randint(-30, 30)
                    Floating_numbers(self.heal_amount, "green", vector(x/10, -5), vector((self.rect.centerx + x, self.rect.centery + y)))
        if self.health > self.max_health:
            self.health_gained -= self.health - self.max_health
            self.health = self.max_health


    def coin_collect(self):
        for coin in Coin_list:
            if self.rect.colliderect(coin.rect):
                self.coins += 1
                coin.kill()

    # update method, updates nessesary variables and calls player methods
    def update(self):
        global current_time, right_bound, left_bound, top_bound, bottom_bound
        self.hit_flash = False
        if self.health <= 0: self.player_dead = True
        current_time = pygame.time.get_ticks() - Global_Assets.paused_time
        if camera_offset.x <= SCREEN_WIDTH - MAP_WIDTH:
            right_bound = 1200
        else: right_bound = 640
        if camera_offset.x >= 0:
            left_bound = 80
        else: left_bound = 640
        if camera_offset.y <= 0:
            bottom_bound = 640
        else: bottom_bound = 400
        if camera_offset.y >= 2880:
            top_bound = 80
        else: top_bound = 400
        self.Movement()
        self.Apply_Movement()
        self.Check_Boundaries()
        self.Rotate()
        self.apply_damage()
        self.passive_heal()
        self.coin_collect()

player = pygame.sprite.GroupSingle()
player.add(Player())
# levels class
class Levels():

    # initialising method
    def __init__(self):
        self.wave = 0
        self.wave_completed = False
        self.total_enemies = 0
        self.completed_time = 0
        self.enemy_count = 0
        self.waves = {1: [0.9, 0.1, 0, 0],
                      2: [0.8, 0.2, 0, 0],
                      3: [0.7, 0.2, 0.1, 0], 
                      4: [0.6, 0.2, 0.2, 0], 
                      5: [0.5, 0.2, 0.3, 0]}

    def Choose_Enemies(self):
        self.wave_completed = False
        self.wave += 1 
        self.total_enemies = 20 + (self.wave * 10)
        enemy_list = self.waves[self.wave]
        difficulty_counter = 0
        for i in enemy_list:
            difficulty_counter += 1
            for j in range(0, int(i* self.total_enemies)):
                enemy_class = random.choice(difficulties[difficulty_counter])
                enemies.add(enemy_class(random.choice(enemy_spawns)))

    # update method, all functional aspects for the wave system (levels)
    def update(self):
        global section
        if self.wave > 0:
            self.enemy_count = len(enemies)
            if self.enemy_count == 0 and self.wave_completed != True:
                self.wave_completed = True
                self.completed_time = current_time
                player.sprite.health += 20
                x = random.randint(-30, 30)
                y = random.randint(-30, 30)
                Floating_numbers(20, "green", vector(x/10, -5), vector((player.sprite.rect.centerx + x, player.sprite.rect.centery + y)))
                if player.sprite.health > player.sprite.max_health:
                    player.sprite.health = player.sprite.max_health
        if self.wave_completed == True:
            if self.wave == 5:
                Global_Assets.section = "End_Menu"
                end_courtyard()
            elif self.completed_time + 8000 < current_time:
                self.Choose_Enemies()
        
levels = Levels()

# courtyard tile class
class Courtyard_Tile(pygame.sprite.Sprite):

    # initialising method
    def __init__(self, world_pos, grid_pos, surface, Group):
        super().__init__(Group)
        self.image = surface
        self.rect = self.image.get_rect(topleft = world_pos)
        self.grid_pos = grid_pos
        self.world_rect = self.image.get_rect(topleft = (round(world_pos.x), round(world_pos.y)))

sand_tiles = pygame.sprite.Group()
wall_tiles = pygame.sprite.Group()
collision_tiles = pygame.sprite.Group()
Extract_Tiles(Courtyard_Tile, "Sand", sand_tiles, 80)
Extract_Tiles(Courtyard_Tile, "Walls", wall_tiles, 80)
Extract_Tiles(Courtyard_Tile, "Wall_Hit", collision_tiles, 80)

# wall npc class
class Wall_NPC(pygame.sprite.Sprite):

    # initialising method
    def __init__(self, world_pos, surface, Group):
        super().__init__(Group)
        self.image = surface
        self.rect = self.image.get_rect(topleft = (world_pos.x, world_pos.y))#  + 208
        self.text_box = pygame.image.load("Game Attempts\\Images\\Courtyard\\Wall NPC\\Text Box Pixel.png").convert_alpha()
        self.box_rect = self.text_box.get_rect(bottomleft = ((self.rect.centerx + 30, self.rect.centery - 50)))
        self.world_rect = self.rect
        self.display_box = False
        self.dialogue_count = 0
        self.current_text_constant = wall_dialogues[self.dialogue_count]
        self.dialogue = []
        for lines in self.current_text_constant:
            self.dialogue += [""]
        self.text_counter = 0
        self.line_counter = 0
        self.text_paused = False
        self.pause_timer = 0
        self.Box_Displayed = False
        self.Remove_display = False

    # display box method, blits text box nto screen if conditions met
    def Display_Box(self):
        global Movement_Stopped
        if self.display_box == True:
            Movement_Stopped = True
            Screen.blit(self.text_box, self.box_rect)
        
    # update method, calls all functions related to dialogue depending on conditions
    def update(self):
        global Movement_Stopped, game_start_time
        self.box_rect.bottomleft = ((self.rect.centerx + 30 + camera_offset.x, self.rect.centery - 50 + camera_offset.y))
        keys = pygame.key.get_pressed()
        if self.dialogue_count >= len(wall_dialogues) and self.Box_Displayed == False:
            Movement_Stopped = False
            self.display_box = False
            self.Box_Displayed = True
            levels.Choose_Enemies()
            game_start_time = current_time
        if self.Box_Displayed == False:
            self.current_text_constant = wall_dialogues[self.dialogue_count]
            if keys[pygame.K_e] and self.display_box != True:
                offset = (round(camera_offset.x),round(camera_offset.y))
                screen_rect = self.rect.move(offset)
                if player.sprite.rect.colliderect(screen_rect):
                    self.display_box = True
            if self.pause_timer < 20 and self.Remove_display == False:
                self.Display_Box()
                if self.text_paused == False:
                    Global_Assets.dialogue_producer(self, self.current_text_constant, 2.5)
                Global_Assets.Display_Dialogue(self, 72, 58, 20, Global_Assets.Royal_Font_Small, self.box_rect)
            else:
                self.dialogue_count += 1
                self.line_counter = 0
                self.text_counter = 0
                self.pause_timer = 0
                self.text_paused = False
                if self.dialogue_count < len(wall_dialogues):
                    self.current_text_constant = wall_dialogues[self.dialogue_count]
                self.dialogue.clear()
                for lines in self.current_text_constant:
                    self.dialogue += [""]

wall_npc = pygame.sprite.GroupSingle()
Extract_Tiles(Wall_NPC, "Wall_NPC", wall_npc, 80, "Object")

skill_bar = pygame.image.load("Game Attempts\\Images\\Courtyard\\Gui\\Skill Bar.png").convert_alpha()
heart_100 = pygame.image.load("Game Attempts\\Images\\Courtyard\\Gui\\Heart 100.png").convert_alpha()
heart_60 = pygame.image.load("Game Attempts\\Images\\Courtyard\\Gui\\Heart 60.png").convert_alpha()
heart_20 = pygame.image.load("Game Attempts\\Images\\Courtyard\\Gui\\Heart 20.png").convert_alpha()

# gui class
class Gui(pygame.sprite.Sprite):

    # initialising method
    def __init__(self):
        super().__init__()
        self.total_health_rect = pygame.rect.Rect(100,10,player.sprite.max_health *3,40)
        self.health_rect = pygame.rect.Rect(100,10,player.sprite.health *3,40)
        self.heart_image = heart_100
        self.heart_rect = self.heart_image.get_rect(topleft = (15, 10))
        self.skill_bar_image = skill_bar
        self.skill_bar_rect = self.skill_bar_image.get_rect(topleft = (1188, 370))
        self.swirl_cooldown = pygame.rect.Rect(1198,402,62,0)
        self.wind_cooldown = pygame.rect.Rect(1198,472,62,0)
        self.heal_cooldown = pygame.rect.Rect(1198,541,62,0)
        self.bean_cooldown = pygame.rect.Rect(1198,610,62,0)

    # update method for gui
    def update(self):
        self.total_health_rect = pygame.rect.Rect(100,10,player.sprite.max_health *3,40)
        self.health_rect = pygame.rect.Rect(100,10,player.sprite.health *3,40)
        if player.sprite.swirl_attributes["active"] == True:
            self.swirl_cooldown = pygame.rect.Rect(1198,402,62,(1 - (current_time - player.sprite.swirl_attributes["last_used"]) / player.sprite.swirl_attributes["cooldown"]) * 64)
        if player.sprite.wind_available == False:
            self.wind_cooldown = pygame.rect.Rect(1198,472,62,(1 - (current_time - player.sprite.wind_thrown) / player.sprite.wind_cooldown) * 64)
        if player.sprite.heal_attributes["active"] == True:
            self.heal_cooldown = pygame.rect.Rect(1198,541,62,(1 - (current_time - player.sprite.heal_attributes["last_used"]) / player.sprite.heal_attributes["cooldown"]) * 64)
        if player.sprite.bean_available == False:
            self.bean_cooldown = pygame.rect.Rect(1198,610,62,(1 - (current_time - player.sprite.bean_thrown) / player.sprite.bean_cooldown) * 64)
        if (player.sprite.health / player.sprite.max_health)* 100 > 60:
            self.heart_image = heart_100
        elif (player.sprite.health / player.sprite.max_health)* 100 < 20:
                    self.heart_image = heart_20
        else:
            self.heart_image = heart_60

gui = pygame.sprite.GroupSingle()
gui.add(Gui())

goof_slime = pygame.image.load("Game Attempts\\Images\\Courtyard\\Enemies\\Goof Slime.png").convert_alpha()
dash_slime = pygame.image.load("Game Attempts\\Images\\Courtyard\\Enemies\\Angry Slime.png").convert_alpha()
ninja_slime = pygame.image.load("Game Attempts\\Images\\Courtyard\\Enemies\\Ninja Slime.png").convert_alpha()
wizard = pygame.image.load("Game Attempts\\Images\\Courtyard\\Enemies\\Wizard.png").convert_alpha()
witch = pygame.image.load("Game Attempts\\Images\\Courtyard\\Enemies\\Healing Witch Slime.png").convert_alpha()

ninja_projectile = pygame.image.load("Game Attempts\\Images\\Courtyard\\Enemies\\Projectiles\\Ink Blob.png").convert_alpha()
wizard_swirl = pygame.image.load("Game Attempts\\Images\\Courtyard\\Enemies\\Aoe Attacks\\Magic Swirl.png").convert_alpha()
wizard_projectile = pygame.image.load("Game Attempts\\Images\\Courtyard\\Enemies\\Projectiles\\Fire Ball.png").convert_alpha()
witch_projectile = pygame.image.load("Game Attempts\\Images\\Courtyard\\Enemies\\Projectiles\\Yin And Yang.png").convert_alpha()

coin = pygame.image.load("Game Attempts\\Images\\Courtyard\\Coin.png").convert_alpha()
game_start_time = 0

# enemies class
class Courtyard_Enemies(pygame.sprite.Sprite):

    # initialising class
    def __init__(self, world_pos):
        super().__init__()
        self.image = goof_slime
        # self.image = pygame.transform.rotozoom(self.image, 0, 0.5)
        self.rect = self.image.get_rect(center = world_pos)
        self.world_rect = self.rect.copy()
        self.position = vector(self.rect.center)
        self.grid_pos = get_grid_pos(self.world_rect)
        self.max_health = 100
        self.health = 100
        self.coins = 0
        self.velocity = vector(0,0)
        self.acceleration = vector(0,0)
        self.ACCELERATION = 1.5
        self.FRICTION = -0.15
        self.NODE_ARRIVAL_RANGE = 8
        self.knockback = 0
        self.last_target_check = 0
        self.path = [self.grid_pos]
        self.current_target = self.grid_pos
        self.vector_distance = vector(0)
        self.damage = 8
        self.last_hit = 0
        self.last_got_hit = 0

    # movement method, adds acceleration depending on enemy distance from target
    def Movement(self):
        self.acceleration = vector(0,0)
        if self.vector_distance.y < -10:
            self.acceleration.y = -self.ACCELERATION
        elif self.vector_distance.y > 10:
            self.acceleration.y = self.ACCELERATION

        if self.vector_distance.x < -10:
            self.acceleration.x = -self.ACCELERATION
        elif self.vector_distance.x > 10:
            self.acceleration.x = self.ACCELERATION

    # apply movement method, affects velocity and position using acceleration, calls collision check to prevent wall phasing
    def Apply_Movement(self):
        self.velocity.x *= (1 + self.FRICTION)
        self.velocity.x += self.acceleration.x
        if abs(self.velocity.x) < 0.1:
            self.velocity.x = 0
        if abs(self.acceleration.x) < 0.1:
            self.acceleration.x = 0
        self.position.x += self.velocity.x
        self.world_rect.center = self.position
        self.Collision_Check("Horizontal", collision_tiles)  
        
        self.velocity.y *= (1 + self.FRICTION)
        self.velocity.y += self.acceleration.y
        if abs(self.velocity.y) < 0.1:
            self.velocity.y = 0
        if abs(self.acceleration.y) < 0.1:
            self.acceleration.y = 0
        self.position.y += self.velocity.y
        self.world_rect.center = self.position
        self.Collision_Check("Vertical", collision_tiles)

    # collision check method, prevent enemies from clipping into walls (collision checks)
    def Collision_Check(self, type, tiles):
        for tile in tiles:
            if not self.world_rect.colliderect(tile.world_rect):
                continue
            if type == "Horizontal":
                if self.velocity.x > 0:
                    self.world_rect.right = tile.world_rect.left
                    self.velocity.x = 0
                elif self.velocity.x < 0:
                    self.world_rect.left = tile.world_rect.right
                    self.velocity.x = 0
            elif type == "Vertical":
                if self.velocity.y > 0:
                    self.world_rect.bottom = tile.world_rect.top
                    self.velocity.y = 0
                elif self.velocity.y < 0:
                    self.world_rect.top = tile.world_rect.bottom
                    self.velocity.y = 0
        self.position = vector(self.world_rect.center)
        self.world_rect.center = self.position

    # uses a* algorithm to find target in regular intervals, wanders but finds player when in range
    def Find_path(self):
        global current_time
        if h_value(player.sprite.grid_pos, self.grid_pos) < 15 and self.last_target_check + 500 < current_time:
            if not player.sprite.grid_pos == self.grid_pos:
                self.path = A_Star((self.grid_pos), (player.sprite.grid_pos))
                self.last_target_check = current_time
        else:
            if vector.length(self.vector_distance) < 2 and self.last_target_check + 10000 < current_time :
                target_x = self.grid_pos.x + random.randint(-10, 10)
                target_y = self.grid_pos.y + random.randint(-10, 10)
                new_path = [vector(target_x, target_y)]
                if new_path:
                    self.path = new_path
                    self.last_target_check = current_time
                
    # removes current target grid if enemy has arrived
    def Update_Path(self):
        if vector.length(self.vector_distance) < self.NODE_ARRIVAL_RANGE and len(self.path) > 1:
            self.path.remove(self.path[0])
        self.current_target = vector(self.path[0])

    # apply damage method, applies damage to player when in contact with player object
    def Apply_Damage(self):
        screen_rect = self.world_rect.move(round(camera_offset.x),round(camera_offset.y))
        if screen_rect.colliderect(player.sprite.rect) and self.last_hit + 800 <= current_time and player.sprite.got_hit == False:
            player.sprite.health -= self.damage
            player.sprite.hit_flash = True
            player.sprite.got_hit = True
            player.sprite.got_hit_time = current_time
            self.last_hit = current_time
            x = random.randint(-30, 30)
            y = random.randint(-30, 30)
            Floating_numbers(self.damage, "red", vector(x/10, -5), vector((player.sprite.rect.centerx + x, player.sprite.rect.centery + y)))

    # deletes enemy object after depleting health
    def death(self):
        if self.health <= 0:
            levels.enemy_count -= 1
            player.sprite.health += 2
            if player.sprite.health > player.sprite.max_health: player.sprite.health = player.sprite.max_health
            for i in range(self.coins):
                x = random.randint(50, 70)
                y = random.randint(50, 70)
                Coin_list.add(Coin(vector(x/10, -(y/10)), self.rect.center))
            self.kill()
            x = random.randint(-30, 30)
            y = random.randint(-30, 30)
            Floating_numbers(2, "green", vector(x/10, -5), vector((player.sprite.rect.centerx + x, player.sprite.rect.centery + y)))
            player.sprite.enemies_killed += 1
        elif self.health > self.max_health:
            self.health = self.max_health

    # update method, updates nessesary variables and calls enemy methods
    def update(self):
        offset = (round(camera_offset.x),round(camera_offset.y))
        self.rect = self.world_rect.move(offset)
        self.grid_pos = get_grid_pos(self.world_rect)
        self.vector_distance = find_pixel_distance(self.grid_pos, self.current_target)
        self.Find_path()
        self.Update_Path()
        self.Movement()
        self.Apply_Movement()
        self.death()
        self.Apply_Damage()

enemies = pygame.sprite.Group()

class Goofy_Slimes(Courtyard_Enemies):
    def __init__(self,world_pos):
        super().__init__(world_pos)
        self.type = "Goofy_Slime"
        self.damage = 4
        self.knockback = 20
        self.coins = 3

class Dash_Slimes(Courtyard_Enemies):

    def __init__(self, world_pos):
        super().__init__(world_pos)
        self.type = "Dash_Slimes"
        self.image = dash_slime
        # self.image = pygame.transform.rotozoom(self.image, 0, 0.5)
        self.rect = self.image.get_rect(center = world_pos)
        self.world_rect = self.rect.copy()
        self.position = vector(self.rect.center)
        self.grid_pos = get_grid_pos(self.world_rect)
        self.max_health = 120
        self.health = 120
        self.coins = 5
        self.NODE_ARRIVAL_RANGE = 15
        self.knockback = 15
        self.damage = 3
        self.dash = False
        self.dash_damage = 8
        self.dash_time = 0

    def Dash_attack(self):
        if self.dash_time + 3500 <= current_time:
            self.dash = True
            pixel_distance = find_pixel_distance(self.grid_pos, player.sprite.grid_pos)
            if pixel_distance.x != 0 or pixel_distance.y != 0: self.velocity = (pixel_distance).normalize() * 40
            self.dash_time = current_time
        if self.dash == True:
            screen_rect = self.world_rect.move(round(camera_offset.x),round(camera_offset.y))
            if screen_rect.colliderect(player.sprite.rect) and self.last_hit + 1500 <= current_time and player.sprite.got_hit == False:
                player.sprite.health -= self.dash_damage
                player.sprite.hit_flash = True
                player.sprite.got_hit = True
                player.sprite.got_hit_time = current_time
                self.last_hit = current_time
                self.dash = False
                x = random.randint(-30, 30)
                y = random.randint(-30, 30)
                Floating_numbers(self.dash_damage, "red", vector(x/10, -5), vector((player.sprite.rect.centerx + x, player.sprite.rect.centery + y)))
            if self.dash_time + 1000 < current_time:
                self.dash = False
            

    def Find_path(self):
        global current_time
        if h_value(player.sprite.grid_pos, self.grid_pos) <= 3 and self.dash_time + 3500 <= current_time:
            self.path = [self.grid_pos]
            self.Dash_attack()
        elif h_value(player.sprite.grid_pos, self.grid_pos) < 15 and (h_value(player.sprite.grid_pos, self.grid_pos) > 3 or self.dash_time + 7000 > current_time) and self.last_target_check + 500 < current_time:
            if not player.sprite.grid_pos == self.grid_pos:
                self.path = A_Star((self.grid_pos), (player.sprite.grid_pos))
                self.last_target_check = current_time
        else:
            if vector.length(self.vector_distance) < 2 and self.last_target_check + 10000 < current_time :
                target_x = self.grid_pos.x + random.randint(-10, 10)
                target_y = self.grid_pos.y + random.randint(-10, 10)
                new_path = [vector(target_x, target_y)]
                if new_path:
                    self.path = new_path
                    self.last_target_check = current_time

class Ninja_Slimes(Courtyard_Enemies):
    def __init__(self,world_pos):
        super().__init__(world_pos)
        self.type = "Ninja_Slime"
        self.image = ninja_slime
        # self.image = pygame.transform.rotozoom(self.image, 0, 0.5)
        self.max_health = 90
        self.health = 90
        self.coins = 7
        self.NODE_ARRIVAL_RANGE = 15
        self.knockback = 50
        self.damage = 4
        self.projectile_damage = 8
        self.throw_time = 0
        self.projectiles = []

    def Use_shuriken(self):
        if self.throw_time + 1000 <= current_time:
            pixel_distance = find_pixel_distance(self.grid_pos, player.sprite.grid_pos)
            velocity = vector(5, 5)
            if pixel_distance.x != 0 or pixel_distance.y != 0: velocity = (pixel_distance).normalize() * 10
            surface = ninja_projectile
            self.projectiles.append({"surface": surface, 
                                     "rect": surface.get_rect(center = self.rect.center - camera_offset), 
                                     "velocity": velocity,
                                     "pos": self.rect.center - camera_offset, 
                                     "thrown": current_time})
            self.throw_time = current_time

    def Shuriken_blit(self, type):
        if type == None:
            if self.projectiles:
                for projectile in self.projectiles:
                    if projectile["rect"].colliderect(Screen.get_rect()):
                        Screen.blit(projectile["surface"], projectile["rect"])
        elif type == "functional":
            if self.projectiles:
                for projectile in self.projectiles:
                    projectile["pos"] += projectile["velocity"]
                    projectile["rect"].center = projectile["pos"] + camera_offset
                    if projectile["rect"].colliderect(Screen.get_rect()):
                        Screen.blit(projectile["surface"], projectile["rect"].center)
                    if projectile["rect"].colliderect(player.sprite.rect) and self.last_hit + 500 <= current_time and player.sprite.got_hit == False:
                        player.sprite.health -= self.projectile_damage
                        player.sprite.hit_flash = True
                        player.sprite.got_hit = True
                        player.sprite.got_hit_time = current_time
                        self.last_hit = current_time
                        self.projectiles.remove(projectile)
                        x = random.randint(-30, 30)
                        y = random.randint(-30, 30)
                        Floating_numbers(self.projectile_damage, "red", vector(x/10, -5), vector((player.sprite.rect.centerx + x, player.sprite.rect.centery + y)))
                    if projectile["thrown"] + 2000 < current_time:
                        self.projectiles.remove(projectile)

    def Find_path(self):
        global current_time
        if h_value(player.sprite.grid_pos, self.grid_pos) <= 6 and h_value(player.sprite.grid_pos, self.grid_pos) >= 4:
            self.path = [self.grid_pos]
            self.Use_shuriken()
        elif h_value(player.sprite.grid_pos, self.grid_pos) < 4:
            self.path = [self.grid_pos] 
            pixel_distance = find_pixel_distance(self.grid_pos, player.sprite.grid_pos)
            if pixel_distance.x != 0 or pixel_distance.y != 0: self.velocity = (pixel_distance).normalize() * -4
            else:
                target_x = self.grid_pos.x + random.randint(-10, 10)
                target_y = self.grid_pos.y + random.randint(-10, 10)
                new_path = A_Star((self.grid_pos), vector(target_x, target_y))
                if new_path:
                    self.path = new_path
                    self.last_target_check = current_time
            self.Use_shuriken()
        elif h_value(player.sprite.grid_pos, self.grid_pos) < 15 and h_value(player.sprite.grid_pos, self.grid_pos) > 5 and self.last_target_check + 500 < current_time:
            if not player.sprite.grid_pos == self.grid_pos:
                self.path = A_Star((self.grid_pos), (player.sprite.grid_pos))
                self.last_target_check = current_time
        else:
            if vector.length(self.vector_distance) < 2 and self.last_target_check + 10000 < current_time :
                target_x = self.grid_pos.x + random.randint(-10, 10)
                target_y = self.grid_pos.y + random.randint(-10, 10)
                new_path = [vector(target_x, target_y)]
                if new_path:
                    self.path = new_path
                    self.last_target_check = current_time

class Wizard(Courtyard_Enemies):
    def __init__(self,world_pos):
        super().__init__(world_pos)
        self.type = "Wizard"
        self.image = wizard
        # self.image = pygame.transform.rotozoom(self.image, 0, 0.8)
        self.rect = self.image.get_rect(center = world_pos)
        self.world_rect = self.rect.copy()
        self.position = vector(self.rect.center)
        self.grid_pos = get_grid_pos(self.world_rect)
        self.max_health = 90
        self.health = 90
        self.coins = 10
        self.ACCELERATION = 0.6
        self.FRICTION = -0.25
        self.NODE_ARRIVAL_RANGE = 15
        self.knockback = 20
        self.damage = 4
        self.throw = False
        self.projectile_damage = 10
        self.throw_time = 0
        self.projectiles = []

        self.swirl_image = wizard_swirl
        self.swirl_rect = self.swirl_image.get_rect(center = self.rect.center)
        self.swirl_attributes = {"active": False, "last_used": -10000, "damage": 12, "pos": (0,0)}

    def Use_fireball(self):
        if self.throw_time + 1700 <= current_time:
            pixel_distance = find_pixel_distance(self.grid_pos, player.sprite.grid_pos)
            velocity = vector(5, 5)
            if pixel_distance.x != 0 or pixel_distance.y != 0: velocity = (pixel_distance).normalize() * 18
            surface = wizard_projectile
            self.projectiles.append({"surface": surface, 
                                     "rect": surface.get_rect(center = self.rect.center - camera_offset), 
                                     "velocity": velocity,
                                     "pos": self.rect.center - camera_offset, 
                                     "thrown": current_time})
            self.throw_time = current_time

    def Use_swirl(self):
        if self.swirl_attributes["last_used"]  + 4000 <= current_time:
            if self.swirl_attributes["active"] == False:
                self.swirl_attributes["active"] = True
                self.swirl_attributes["last_used"] = current_time
                self.swirl_attributes["pos"] = self.rect.center - camera_offset

    def Swirl_blit(self, type):
        if self.swirl_attributes["active"] == True:
            if type == "functional":
                if self.swirl_attributes["last_used"] + 350 > current_time:
                    self.swirl_rect.center = self.swirl_attributes["pos"] + camera_offset
                    if self.swirl_rect.colliderect(Screen.get_rect()):
                        Screen.blit(self.swirl_image, self.swirl_rect)
                    if self.swirl_rect.colliderect(player.sprite.rect) and player.sprite.got_hit == False:
                        player.sprite.health -= self.swirl_attributes["damage"]
                        player.sprite.got_hit = True
                        player.sprite.got_hit_time = current_time
                        x = random.randint(-30, 30)
                        y = random.randint(-30, 30)
                        Floating_numbers(self.swirl_attributes["damage"], "red", vector(x/10, -5), vector((player.sprite.rect.centerx + x, player.sprite.rect.centery + y)))
                else:
                    self.swirl_attributes["active"] = False
            else: 
                if self.swirl_attributes["last_used"] + 150 > current_time:
                    if self.swirl_rect.colliderect(Screen.get_rect()):
                        Screen.blit(self.swirl_image, self.swirl_rect)

    def Fireball_blit(self, type):
        if type == None:
            if self.projectiles:
                for projectile in self.projectiles:
                    if projectile["rect"].colliderect(Screen.get_rect()):
                        Screen.blit(projectile["surface"], projectile["rect"])
        elif type == "functional":
            if self.projectiles:
                for projectile in self.projectiles:
                    projectile["pos"] += projectile["velocity"]
                    projectile["rect"].center = projectile["pos"] + camera_offset
                    if projectile["rect"].colliderect(Screen.get_rect()):
                        Screen.blit(projectile["surface"], projectile["rect"].center)
                    if projectile["rect"].colliderect(player.sprite.rect) and self.last_hit + 500 <= current_time and player.sprite.got_hit == False:
                        player.sprite.health -= self.projectile_damage
                        player.sprite.hit_flash = True
                        player.sprite.got_hit = True
                        player.sprite.got_hit_time = current_time
                        self.last_hit = current_time
                        self.projectiles.remove(projectile)
                        x = random.randint(-30, 30)
                        y = random.randint(-30, 30)
                        Floating_numbers(self.projectile_damage, "red", vector(x/10, -5), vector((player.sprite.rect.centerx + x, player.sprite.rect.centery + y)))
                    if projectile["thrown"] + 2000 < current_time:
                        self.projectiles.remove(projectile)

    def Find_path(self):
        global current_time
        if h_value(player.sprite.grid_pos, self.grid_pos) <= 12 and h_value(player.sprite.grid_pos, self.grid_pos) >= 8:
            self.path = [self.grid_pos]
            self.Use_fireball()
        elif h_value(player.sprite.grid_pos, self.grid_pos) < 6:
            self.path = [self.grid_pos] 
            pixel_distance = find_pixel_distance(self.grid_pos, player.sprite.grid_pos)
            if pixel_distance.x != 0 or pixel_distance.y != 0: self.velocity = (pixel_distance).normalize() * -2.5
            else:
                target_x = self.grid_pos.x + random.randint(-10, 10)
                target_y = self.grid_pos.y + random.randint(-10, 10)
                new_path = A_Star((self.grid_pos), vector(target_x, target_y))
                if new_path:
                    self.path = new_path
                    self.last_target_check = current_time
            self.Use_fireball()
            self.Use_swirl()
        elif h_value(player.sprite.grid_pos, self.grid_pos) < 18 and h_value(player.sprite.grid_pos, self.grid_pos) > 5 and self.last_target_check + 500 < current_time:
            if not player.sprite.grid_pos == self.grid_pos:
                self.path = A_Star((self.grid_pos), (player.sprite.grid_pos))
                self.last_target_check = current_time
        else:
            if vector.length(self.vector_distance) < 2 and self.last_target_check + 10000 < current_time :
                target_x = self.grid_pos.x + random.randint(-10, 10)
                target_y = self.grid_pos.y + random.randint(-10, 10)
                new_path = [vector(target_x, target_y)]
                if new_path:
                    self.path = new_path
                    self.last_target_check = current_time

class Witch(Courtyard_Enemies):
    def __init__(self,world_pos):
        super().__init__(world_pos)
        self.type = "Witch"
        self.image = witch
        self.rect = self.image.get_rect(center = world_pos)
        self.world_rect = self.rect.copy()
        self.position = vector(self.rect.center)
        self.grid_pos = get_grid_pos(self.world_rect)
        self.max_health = 80
        self.health = 80
        self.coins = 15
        self.ACCELERATION = 0.6
        self.FRICTION = -0.25
        self.NODE_ARRIVAL_RANGE = 15
        self.damage = 4
        self.knockback = 35
        self.throw = False
        self.projectile_heal = 1
        self.throw_time = 0
        self.projectiles = []

    def Use_Heal(self):
        if self.throw_time + 2000 <= current_time:
            if enemy_list():
                enemy_list = enemies.copy()
                enemy_list.remove(self)
                enemy = min(enemy_list, key=lambda enemy: h_value(enemy.grid_pos, player.sprite.grid_pos))
                pixel_distance = find_pixel_distance(self.grid_pos, enemy.grid_pos)
                velocity = vector(5,5)
                if pixel_distance.x != 0 or pixel_distance.y != 0: velocity = (pixel_distance).normalize() * 18
                surface = witch_projectile
                self.projectiles.append({"surface": surface, 
                                        "rect": surface.get_rect(center = self.rect.center - camera_offset), 
                                        "velocity": velocity,
                                        "pos": self.rect.center - camera_offset, 
                                        "thrown": current_time})
                self.throw_time = current_time

    def Heal_blit(self, type):
        if type == None:
            if self.projectiles:
                for projectile in self.projectiles:
                    if projectile["rect"].colliderect(Screen.get_rect()):
                        Screen.blit(projectile["surface"], projectile["rect"])
        elif type == "functional":
            if self.projectiles:
                for projectile in self.projectiles:
                    projectile["pos"] += projectile["velocity"]
                    projectile["rect"].center = projectile["pos"] + camera_offset
                    if projectile["rect"].colliderect(Screen.get_rect()):
                        Screen.blit(projectile["surface"], projectile["rect"].center)
                    for enemy in enemies:
                        if enemy.type != "Witch":
                            if projectile["rect"].colliderect(enemy.rect) and self.last_hit + 500 <= current_time and player.sprite.got_hit == False:
                                enemy.health += self.projectile_heal
                                x = random.randint(-30, 30)
                                y = random.randint(-30, 30)
                                Floating_numbers(self.projectile_heal, "green", vector(x/10, -5), vector((enemy.rect.centerx + x, enemy.rect.centery + y)))
                                # if projectile in self.projectiles:
                                #     self.projectiles.remove(projectile)
                    if projectile["thrown"] + 2000 < current_time:
                        self.projectiles.remove(projectile)

    def Find_path(self):
        global current_time
        if h_value(player.sprite.grid_pos, self.grid_pos) <= 13 and h_value(player.sprite.grid_pos, self.grid_pos) >= 9:
            self.path = [self.grid_pos]
            self.Use_Heal()
        elif h_value(player.sprite.grid_pos, self.grid_pos) < 7:
            self.path = [self.grid_pos] 
            pixel_distance = find_pixel_distance(self.grid_pos, player.sprite.grid_pos)
            if pixel_distance.x != 0 or pixel_distance.y != 0: self.velocity = (pixel_distance).normalize() * -2.5
            else:
                target_x = self.grid_pos.x + random.randint(-10, 10)
                target_y = self.grid_pos.y + random.randint(-10, 10)
                new_path = A_Star((self.grid_pos), vector(target_x, target_y))
                if new_path:
                    self.path = new_path
                    self.last_target_check = current_time
            self.Use_Heal()
        elif h_value(player.sprite.grid_pos, self.grid_pos) < 18 and h_value(player.sprite.grid_pos, self.grid_pos) > 5 and self.last_target_check + 500 < current_time:
            if not player.sprite.grid_pos == self.grid_pos:
                self.path = A_Star((self.grid_pos), (player.sprite.grid_pos))
                self.last_target_check = current_time
        else:
            if vector.length(self.vector_distance) < 2 and self.last_target_check + 10000 < current_time :
                target_x = self.grid_pos.x + random.randint(-10, 10)
                target_y = self.grid_pos.y + random.randint(-10, 10)
                new_path = [vector(target_x, target_y)]
                if new_path:
                    self.path = new_path
                    self.last_target_check = current_time

class Coin(pygame.sprite.Sprite):
    def __init__(self, Velocity, Pos):
        super().__init__()
        self.image = coin
        self.rect = self.image.get_rect(center = (Pos - camera_offset))
        self.Started = current_time
        self.Velocity = Velocity
        self.Pos = Pos - camera_offset


difficulties = {1: [Goofy_Slimes, Dash_Slimes], 
                2: [Ninja_Slimes, Wizard],
                3: [Witch]}

# difficulties = {1: [Wizard], 
#                 2: [Wizard]}
