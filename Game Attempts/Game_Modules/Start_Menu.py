# imports and initialises modules and creates display
import pygame, Global_Assets
pygame.init()
Screen = pygame.display.set_mode((1280,720))
pygame.display.set_caption("Start Menu")

# creates all variables
Background = pygame.image.load("Game Attempts\\Images\\Start_Menu\\Background\\Background Pixel.png").convert_alpha()
AkaKnight = pygame.image.load("Game Attempts\\Images\\Start_Menu\\\\Title\\AkaKnight Pixel.png").convert_alpha()
Title_Rect = AkaKnight.get_rect(center = (640, 165))
Knight = pygame.image.load("Game Attempts\\Images\\Start_Menu\\Knight Display\\Knight Pixel.png").convert_alpha()
Knight_Rect = Knight.get_rect(center = (935, 465))

Button_Hover = Global_Assets.Button_Hover()

# start button class
class Start_Button(pygame.sprite.Sprite):

    # initialising method
    def __init__(self):
        super().__init__()
        self.image = pygame.image.load("Game Attempts\\Images\\Start_Menu\\Start Button\\Start Pixel.png").convert_alpha()
        self.rect = self.image.get_rect(center = (520,400))
        self.Still_Image = pygame.image.load("Game Attempts\\Images\\Start_Menu\\Start Button\\Start Pixel.png").convert_alpha()
        self.Mouse_Sprite_Collision = False
        self.Hover_Image = pygame.image.load("Game Attempts\\Images\\Start_Menu\\Start Button\\Start Pixel Hover.png").convert_alpha()
        self.center = (520,400)

    # update method, calls button hover function
    def update(self):
        Button_Hover(start_button)

start_button = pygame.sprite.GroupSingle()
start_button.add(Start_Button())

# exit button class
class Exit_Button(pygame.sprite.Sprite):

    # initialising method
    def __init__(self):
        super().__init__()
        self.image = pygame.image.load("Game Attempts\\Images\\Start_Menu\\Exit Button\\Exit Pixel.png").convert_alpha()
        self.rect = self.image.get_rect(center = (545,520)) #445,
        self.Still_Image = pygame.image.load("Game Attempts\\Images\\Start_Menu\\Exit Button\\Exit Pixel.png").convert_alpha()
        self.Mouse_Sprite_Collision = False
        self.Hover_Image = pygame.image.load("Game Attempts\\Images\\Start_Menu\\Exit Button\\Exit Pixel Hover.png").convert_alpha()
        self.center = (545,520)
    
    # update method, calls button hover function
    def update(self):
        Button_Hover(exit_button)
        
exit_button = pygame.sprite.GroupSingle()
exit_button.add(Exit_Button())
