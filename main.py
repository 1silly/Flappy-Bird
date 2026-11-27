import pygame
from pygame.locals import *
import random

pygame.init()
clock = pygame.time.Clock()
FPS = 60
WIDTH = 864
HEIGHT = 936
CENTER_X = WIDTH/2
CENTER_Y = HEIGHT/2
SCREEN = pygame.display.set_mode((WIDTH,HEIGHT))
pygame.display.set_caption("Flappy Bird")
font = pygame.font.SysFont("Verdana",60)
# game variables
ground_scroll = 0
scroll_speed = 4
flying = False
game_over = False
pipe_gap = 150
pipe_frequency = 1500
last_pipe = pygame.time.get_ticks()-pipe_frequency
score = 0
pass_pipe = False

# Load Images
bg = pygame.image.load("background.png")
ground_img = pygame.image.load("ground.png")
restart_img = pygame.image.load("restart.png")
# add text to the screen
def score_text(txt,font,clr,x,y):
    score_txt = font.render(txt,True,clr)
    SCREEN.blit(score_txt,(x,y))
def reset():
    pipe_group.empty()
    flappy.rect.x = 100
    flappy.rect.y = int(HEIGHT / 2)
    score = 0 
    return score

# Bird Sprite
class Bird(pygame.sprite.Sprite):
    def __init__(self,x,y):
        pygame.sprite.Sprite.__init__(self)
        self.images = []
        self.index = 0
        self.counter = 0
        for num in range(1,4):
            img = pygame.image.load(f"bird{num}.png")
            self.images.append(img)
        self.image = self.images[self.index]
        self.rect = self.image.get_rect()
        self.rect.center = [x,y]
        self.vel = 0
        self.clicked = False
        
    def update(self):
        if flying == True:
            self.vel += 0.5
            if self.vel > 8:
                self.vel = 8
            
            if self.rect.bottom < 768:
                self.rect.y += self.vel
        if game_over == False:
            # jump
            if pygame.mouse.get_pressed()[0] == 1 and self.clicked == False:
                self.clicked = True
                self.vel = -10 
            if pygame.mouse.get_pressed()[0] == 0:
                self.clicked = False

            # Animation handle
            flap_cooldown = 5
            self.counter == +1 
            if self.counter > flap_cooldown:
                self.counter = 0
                self.index +=1
                if self.index >= len(self.images):
                    self.index = 0
                self.image = self.images[self.index]
                
            self.image = pygame.transform.rotate(self.images[self.index],self.vel *-2)
        else:
            # point the bird towards the ground
            self.image = pygame.transform.rotate(self.images[self.index],-90)


# pipe class
class Pipe(pygame.sprite.Sprite):
    def __init__(self,x,y,position):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.image.load("pole.png")
        self.rect = self.image.get_rect()
        if position == 1:
            self.image = pygame.transform.flip(self.image,False,True)
            self.rect.bottomleft = [x,y-int(pipe_gap / 2)]
        elif position == -1:
            self.rect.topleft = [x,y+int(pipe_gap / 2)]
    def update(self):
        self.rect.x -= scroll_speed
        if self.rect.right < 0:
            self.kill()
  
                
class Button:
    def __init__(self,x,y,image):
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.topleft = (x,y)

    def draw(self):
        action = False
        # fetch the mouse position
        pos = pygame.mouse.get_pos()
        # check mouse over and clicked postition
        if self.rect.collidepoint(pos):
           if pygame.mouse.get_pressed()[0] == 1:
               action = True 
        SCREEN.blit(self.image,(self.rect.x,self.rect.y))
        return action


pipe_group = pygame.sprite.Group()
bird_group = pygame.sprite.Group()

flappy = Bird(100,int(HEIGHT / 2))
bird_group.add(flappy)

restart_Button = Button(WIDTH / 2,HEIGHT / 2,restart_img)

run = True
while run:
    clock.tick(FPS)
    SCREEN.blit(bg,(0,0))
    pipe_group.draw(SCREEN)
    bird_group.draw(SCREEN)
    bird_group.update()
    # draw and scroll the ground
    SCREEN.blit(ground_img,(ground_scroll,768))
    
    # check the score
    if len(pipe_group) > 0:
        if bird_group.sprites()[0].rect.left > pipe_group.sprites()[0].rect.left and bird_group.sprites()[0].rect.right < pipe_group.sprites()[0].rect.right and pass_pipe == False:
            pass_pipe = True
        if pass_pipe == True:
            if bird_group.sprites()[0].rect.left > pipe_group.sprites()[0].rect.right:
                score += 1
                pass_pipe = False
    score_text(str(score),font , "white", int(CENTER_X),30 )
    
    # look for collision
    if pygame.sprite.groupcollide(bird_group, pipe_group, False, False) or flappy.rect.top < 0:
        game_over = True
        flying = False
    if flappy.rect.bottom >= 768:
        game_over = True
        flying = False
        
    # generate new pipes
    if flying == True and game_over == False:
        time_now = pygame.time.get_ticks()
        if time_now - last_pipe > pipe_frequency:
            pipe_height = random.randint(-100,100)
            btm_pipe = Pipe(WIDTH, int(HEIGHT /2) + pipe_height, -1)
            top_pipe = Pipe(WIDTH, int(HEIGHT /2) + pipe_height, 1)
            pipe_group.add(btm_pipe)
            pipe_group.add(top_pipe)
            last_pipe = time_now
        
        pipe_group.update()
        
        ground_scroll -= scroll_speed
        if abs(ground_scroll) > 35:
            ground_scroll = 0
    # check for game over and reset
    if game_over == True:
        if restart_Button.draw():
            game_over = False 
            score = reset()
            flying = True
            
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
            pygame.quit()
        if event.type == pygame.MOUSEBUTTONDOWN and flying == False and game_over == False:
            flying = True
    pygame.display.update()
pygame.quit()