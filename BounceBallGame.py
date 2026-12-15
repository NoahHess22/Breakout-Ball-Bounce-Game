#Noah Hess
#Breakout Ball Bounce Game
import pygame
import random
import math

#Initializing the window, velocity, colors, and music from an mp3 file
from os.path import join
pygame.init()
width,height=800,600
fps=60
window=pygame.display.set_mode((width,height))
player_velocity=10
lives=3
obstacle_colors=[(0, 255, 0),(255, 255, 0),(255, 0, 0),(0, 255, 255),
                 (255, 0, 255),(0, 128, 255),(255, 128, 0),(128, 0, 255)]
used_colors=[]

pygame.mixer.init()
pygame.mixer.music.load(join("assets", "Music", "glitch-sprint.mp3"))
pygame.mixer.music.set_volume(0.5)
pygame.mixer.music.play(-1)#play forever

#Load image from assets folder and for each tile in the window, fill with that image to create background
def get_background(name):
    image=pygame.image.load(join('assets','Background',name))
    _,_,w,h=image.get_rect()
    tiles=[]
    for i in range(width // w+1):
        for j in range(height // h+1):
            pos=(i*w,j*h)
            tiles.append(pos)
    return tiles,image

class Ball:
    speed=650
    def __init__(self,x,y,radius,color):
        self.rect=pygame.Rect(x-radius,y-radius,radius*2,radius*2)#Create ball in pygame
        self.x=x
        self.y=y
        self.radius=radius
        self.color=color
        angle=random.uniform(-math.pi/3,math.pi/3)#Random angle to start
        self.x_vel=Ball.speed*math.sin(angle)#Random x velocity to start
        self.y_vel=-abs(Ball.speed*math.cos(angle))#Random y velocity to start
    def loop(self,fps):
        #Records the last location for help with collisions
        self.last_rect=self.rect.copy()
        dt = 1.0/fps
        self.y+=self.y_vel*dt
        self.x+=self.x_vel*dt
        self.rect.x=int(self.x - self.radius)
        self.rect.y=int(self.y - self.radius)
    def draw(self,window):
        pygame.draw.circle(window,self.color,(self.rect.x+self.radius,self.rect.y+self.radius),self.radius)

class playerPlatform:
    def __init__(self,x,y,width,height):
        self.rect=pygame.Rect(x,y,width,height)
        self.width=width
        self.height=height
        self.x_vel=0
    def loop(self,fps):
        #Update x value based on x_vel
        self.move(self.x_vel)
    def move(self,dx):
        self.rect.x+=dx
    def move_left(self,vel):
        self.x_vel=-vel
    def move_right(self,vel):
        self.x_vel=vel
    def draw(self,window):
        pygame.draw.rect(window,(255,255,255),self.rect)

class Box:
    def __init__(self,x,y,width,height,hits):
        self.rect=pygame.Rect(x,y,width,height)
        self.max_hits=hits
        self.hits_left=hits
    def hit(self):
        self.hits_left-=1
    def is_destroyed(self):
        return self.hits_left<=0
    def draw(self,window):
        stage=self.hits_left-1
        color=used_colors[stage]
        pygame.draw.rect(window,color,self.rect)
    
def obstacle_collision(box_list, ball):
    for box in box_list[:]:
        if ball.rect.colliderect(box.rect):
            #If the ball was above the box in the last frame-top hit
            if ball.last_rect.bottom <= box.rect.top:
                ball.y_vel = -abs(ball.y_vel)
            #If the ball was below the box in the last frame-bottom hit
            elif ball.last_rect.top >= box.rect.bottom:
                ball.y_vel = abs(ball.y_vel)
            #If the ball was to the left in the last frame-left hit
            elif ball.last_rect.right <= box.rect.left:
                ball.x_vel = -abs(ball.x_vel)
            #If the ball was to the right in the last frame-right hit
            elif ball.last_rect.left >= box.rect.right:
                ball.x_vel = abs(ball.x_vel)
            box.hit()
            if box.is_destroyed():
                box_list.remove(box)
                return 100 #100 points for destroying a box
            return 50 #50 points for hitting a box(not destroyed)
    return 0 #returns 0 if a box isn't hit
        
def player_collision(player,ball):
    #Make the ball bounce off the player in the opposite direction
    if ball.rect.colliderect(player.rect):
        #How to make the ball bounce in a direction based on where it hit the player
        offset=(ball.rect.centerx-player.rect.centerx)/(player.rect.width/2)
        max_angle=math.radians(60)
        angle=offset*max_angle
        speed=Ball.speed
        ball.x_vel=speed*math.sin(angle)
        ball.y_vel=-abs(speed*math.cos(angle))
        ball.y=player.rect.top-ball.radius

def border_collision(ball,width,height):
    #The left wall
    if ball.rect.left<=0:
        ball.rect.left=0
        ball.x=ball.rect.x+ball.radius
        ball.x_vel=abs(ball.x_vel)
    #The right wall
    elif ball.rect.right>=width:
        ball.rect.right=width
        ball.x=ball.rect.x+ball.radius
        ball.x_vel=-abs(ball.x_vel)
    #Top wall
    if ball.rect.top<=0:
        ball.rect.top=0
        ball.y=ball.rect.y+ball.radius
        ball.y_vel=abs(ball.y_vel)
def player_border(player,width):
    if player.rect.right<0:
        player.rect.left=width
    elif player.rect.left>width:
        player.rect.right=0    

def generate_level(level):
    boxes=[]
    bg_colors=['Blue.png','Green.png','Brown.png','Gray.png','Pink.png','Purple.png','Yellow.png']
    random_bg=random.choice(bg_colors)
    background,bg_image=get_background(random_bg)

    while(1):
        color=random.choice(obstacle_colors)
        if color not in used_colors:
            used_colors.append(color)
            break
    
    for row in range(3):
        for col in range(7):
            x=50+col*110
            y=100+row*40
            boxes.append(Box(x,y,100,20,hits=level))
    return boxes, background,bg_image

def playermovement(player):
    keys=pygame.key.get_pressed()
    player.x_vel=0
    if keys[pygame.K_LEFT]:
        player.move_left(player_velocity)
    elif keys[pygame.K_RIGHT]:
        player.move_right(player_velocity)

def draw(window,background,bg_image,ball,player,score,boxes=[]):
    for tile in background:
        window.blit(bg_image,tile)
    ball.draw(window)
    player.draw(window)
    for box in boxes:
        box.draw(window)
    font=pygame.font.SysFont('DroidSans',30)
    score_text=font.render(f'Score: {score}',True,(0,0,255))
    level_text=font.render(f'Level: {level}',True,(0,0,255))
    lives_text=font.render(f'Lives: {lives}',True,(0,0,255))
    window.blit(lives_text,(10,70))
    window.blit(level_text,(10,40))
    window.blit(score_text,(10,10))
    pygame.display.update()

def wait_start(message):
    font=pygame.font.SysFont('DroidSans',40)
    waiting=True
    while waiting:
        for event in pygame.event.get():
            if event.type==pygame.QUIT:
                pygame.quit()
                exit()
            if event.type==pygame.KEYDOWN and event.key==pygame.K_SPACE:
                waiting=False
        window.fill((0,0,0))
        points_text=font.render(f'Score : {points}',True,(255,255,255))
        text=font.render(message,True,(255,255,255))
        window.blit(text,(width-780,height-310))
        window.blit(points_text,(width-780,height-280))
        pygame.display.update()

def reset_ball(ball,player):
    ball.x=player.rect.centerx
    ball.y=player.rect.top-ball.radius-5
    ball.rect.center=(ball.x,ball.y)
    #Again referenced AI to find the way to use angles to start the ball
    angle=random.uniform(-math.pi/3,math.pi/3)
    ball.x_vel=Ball.speed*math.sin(angle)
    ball.y_vel=-abs(Ball.speed*math.cos(angle))


#Initialize all variables/game elements
points=0
level=1
clock=pygame.time.Clock()
ball=Ball(400,400,15,(155,30,200))
player=playerPlatform(350,550,100,20)
obstacles,background,bg_image=generate_level(level)
running = True
ball_moving=False
    
#Display message before starting the game
wait_start('Press SPACE to start level '+str(level))
    
while running:
    for event in pygame.event.get():
        if event.type==pygame.QUIT:
            running=False
    clock.tick(fps)
        
    #Update player and ball
    playermovement(player)
    player.loop(fps)
    player_border(player,width)
    if ball_moving:
        ball.loop(fps)
        if ball.y>height:
            lives-=1
            ball_moving=False
            reset_ball(ball,player)
            #Game Over
            if lives<=0:
                wait_start(f'Game Over! | Press SPACE to Continue')
                lives=3
                points=0
                level=1
                obstacles,background,bg_image=generate_level(level)
                ball=Ball(400,400,15,(155,30,200))
                player=playerPlatform(350,550,100,20)
                ball_moving=False
                wait_start('Press SPACE to start new game')
    else:
        ball.x=player.rect.centerx
        ball.y=player.rect.top-ball.radius
        ball.rect.center=(ball.x,ball.y)
        keys=pygame.key.get_pressed()
        if keys[pygame.K_SPACE]:
            ball_moving=True
    player_collision(player,ball)
    points+=obstacle_collision(obstacles,ball)
    if len(obstacles)==0:
        ball_moving=False
        wait_start(f'Level {level} Complete! | Press SPACE to continue')
        level+=1
        obstacles,background,bg_image=generate_level(level)
        ball=Ball(400,400,15,(155,30,200))
        wait_start('Press SPACE to start level '+str(level))
    border_collision(ball,width,height)
    draw(window,background,bg_image,ball,player,points,obstacles)

pygame.quit()