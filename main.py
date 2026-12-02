import random  # For generating random numbers
import sys  # We will use sys.exit to exit the program
import pygame
from pygame.locals import *  # Basic pygame imports

# Global variables for the game
FPS = 32
SCREENWIDTH = 289
SCREENHEIGHT = 511
SCREEN = pygame.display.set_mode((SCREENWIDTH, SCREENHEIGHT))
GROUNDY = SCREENHEIGHT * 0.8
GAME_SPRITES = {}
GAME_SOUNDS = {}
PLAYER = 'Gallery/Sprites/bluebird-downflap.png'
BACKGROUND = 'Gallery/Sprites/background-day.png'
PIPE = 'Gallery/Sprites/pipe-green.png'


def welcomescreen():
    '''Shows WELCOME SCREEN on the screen'''
    playerx = int(SCREENWIDTH / 5)
    playery = int((SCREENHEIGHT - GAME_SPRITES['player'].get_height()) / 2)
    messagex = int((SCREENWIDTH - GAME_SPRITES['messages'].get_width()) / 2)
    messagey = int(SCREENHEIGHT * 0.13)
    basex = 0
    while True:
        for event in pygame.event.get():
            # If user clicks on the cross button or presses ESC, close the game
            if event.type == QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE):
                pygame.quit()
                sys.exit()
            # If user presses space or up key, start the game
            elif event.type == KEYDOWN and (event.key == K_SPACE or event.key == K_UP):
                return

        SCREEN.blit(GAME_SPRITES['background'], (0, 0))
        SCREEN.blit(GAME_SPRITES['player'], (playerx, playery))
        SCREEN.blit(GAME_SPRITES['messages'], (messagex, messagey))
        SCREEN.blit(GAME_SPRITES['base'], (basex, GROUNDY))
        pygame.display.update()
        FPSCLOCK.tick(FPS)


def maingame():
    score = 0
    playerx = int(SCREENWIDTH / 5)
    playery = int(SCREENHEIGHT / 2)
    basex = 0

    # Create 2 pipes for blitting on screen
    newpipe1 = getRandomPipe()
    newpipe2 = getRandomPipe()

    # List of upper pipes
    upperPipes = [
        {'x': SCREENWIDTH + 200, 'y': newpipe1[0]['y']},
        {'x': SCREENWIDTH + 200 + (SCREENWIDTH / 2), 'y': newpipe2[0]['y']}
    ]
    # List of lower pipes
    lowerPipes = [
        {'x': SCREENWIDTH + 200, 'y': newpipe1[1]['y']},
        {'x': SCREENWIDTH + 200 + (SCREENWIDTH / 2), 'y': newpipe2[1]['y']}
    ]

    pipevelx = -4

    playervely = -9
    playermaxvely = 10
    playeraccv = 1

    playerflapaccv = -8  # Velocity while flapping
    playerflapped = False  # True only when the bird is flapping

    while True:
        for event in pygame.event.get():
            if event.type == QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE):
                pygame.quit()
                sys.exit()
            if event.type == KEYDOWN and (event.key == K_SPACE or event.key == K_UP):
                if playery > 0:
                    playervely = playerflapaccv
                    playerflapped = True
                    GAME_SOUNDS['wing'].play()

        # Returns True if the player has crashed
        if isCollide(playerx, playery, upperPipes, lowerPipes):
            return

        # Check for score
        playermidpos = playerx + GAME_SPRITES['player'].get_width() / 2
        for pipe in upperPipes:
            pipemidpos = pipe['x'] + GAME_SPRITES['pipe'][0].get_width() / 2
            if pipemidpos <= playermidpos < pipemidpos + 4:
                score += 1
                print(f"Your score is: {score}")
                GAME_SOUNDS['point'].play()

        # Player movement
        if playervely < playermaxvely and not playerflapped:
            playervely += playeraccv
        if playerflapped:
            playerflapped = False
        playerheight = GAME_SPRITES['player'].get_height()
        playery = playery + min(playervely, GROUNDY - playery - playerheight)

        # Move pipes to the left
        for up, lp in zip(upperPipes, lowerPipes):
            up['x'] += pipevelx
            lp['x'] += pipevelx

        # Add a new pipe when the first one is about to cross the left of the screen
        if 0 < upperPipes[0]['x'] < 5:
            newpipe = getRandomPipe()
            upperPipes.append(newpipe[0])
            lowerPipes.append(newpipe[1])

        # If the pipe is out of the screen, remove it
        if upperPipes[0]['x'] < -GAME_SPRITES['pipe'][0].get_width():
            upperPipes.pop(0)
            lowerPipes.pop(0)

        # Blit our sprites
        SCREEN.blit(GAME_SPRITES['background'], (0, 0))
        for up, lp in zip(upperPipes, lowerPipes):
            SCREEN.blit(GAME_SPRITES['pipe'][0], (up['x'], up['y']))
            SCREEN.blit(GAME_SPRITES['pipe'][1], (lp['x'], lp['y']))

        SCREEN.blit(GAME_SPRITES['base'], (basex, GROUNDY))
        SCREEN.blit(GAME_SPRITES['player'], (playerx, playery))

        # Draw the score
        mydigits = [int(x) for x in str(score)]
        width = 0
        for digit in mydigits:
            width += GAME_SPRITES['NUMBERS'][digit].get_width()
        Xoffset = (SCREENWIDTH - width) / 2
        for digit in mydigits:
            SCREEN.blit(GAME_SPRITES['NUMBERS'][digit], (Xoffset, SCREENHEIGHT * 0.12))
            Xoffset += GAME_SPRITES['NUMBERS'][digit].get_width()

        pygame.display.update()
        FPSCLOCK.tick(FPS)


def isCollide(playerx, playery, upperPipes, lowerPipes):
    # Hit the ground or fly off the top
    if playery > GROUNDY - 25 or playery < 0:
        GAME_SOUNDS['hit'].play()
        return True

    pipeheight = GAME_SPRITES['pipe'][0].get_height()
    pipewidth = GAME_SPRITES['pipe'][0].get_width()
    playerheight = GAME_SPRITES['player'].get_height()

    # Hit an upper pipe
    for pipe in upperPipes:
        if (playery < pipeheight + pipe['y'] and
                abs(playerx - pipe['x']) < pipewidth):
            GAME_SOUNDS['hit'].play()
            return True

    # Hit a lower pipe
    for pipe in lowerPipes:
        if (playery + playerheight > pipe['y'] and
                abs(playerx - pipe['x']) < pipewidth):
            GAME_SOUNDS['hit'].play()
            return True

    return False


def getRandomPipe():
    '''
    Generate positions of two pipes (one straight, one upside down) for blitting on screen
    '''
    pipeheight = GAME_SPRITES['pipe'][0].get_height()
    offset = SCREENHEIGHT / 3
    y2 = offset + random.randrange(0, int(SCREENHEIGHT - GAME_SPRITES['base'].get_height() - 1.2 * offset))
    pipex = SCREENWIDTH + 10
    y1 = pipeheight - y2 + offset
    pipe = [
        {'x': pipex, 'y': -y1},  # Upper pipe
        {'x': pipex, 'y': y2}  # Lower pipe
    ]
    return pipe


if __name__ == "__main__":
    # This is the main point from where our game will start
    pygame.init()
    FPSCLOCK = pygame.time.Clock()
    pygame.display.set_caption("Flappy Bird by AKASH")

    # Score digit images: 0.png to 9.png
    GAME_SPRITES['NUMBERS'] = tuple(
        pygame.image.load(f"Gallery/Sprites/{i}.png").convert_alpha() for i in range(0, 10)
    )

    GAME_SPRITES['messages'] = pygame.image.load("Gallery/Sprites/message.png").convert_alpha()
    GAME_SPRITES['base'] = pygame.image.load("Gallery/Sprites/base.png").convert_alpha()

    # Pipes should come from the top as well as the bottom
    GAME_SPRITES['pipe'] = (
        pygame.transform.rotate(pygame.image.load(PIPE).convert_alpha(), 180),
        pygame.image.load(PIPE).convert_alpha()
    )

    # Game sounds
    GAME_SOUNDS['die'] = pygame.mixer.Sound('Gallery/Audio/die.wav')
    GAME_SOUNDS['hit'] = pygame.mixer.Sound('Gallery/Audio/hit.wav')
    GAME_SOUNDS['point'] = pygame.mixer.Sound('Gallery/Audio/point.wav')
    GAME_SOUNDS['swoosh'] = pygame.mixer.Sound('Gallery/Audio/swoosh.wav')
    GAME_SOUNDS['wing'] = pygame.mixer.Sound('Gallery/Audio/wing.wav')

    GAME_SPRITES['background'] = pygame.image.load(BACKGROUND).convert()
    GAME_SPRITES['player'] = pygame.image.load(PLAYER).convert_alpha()

    while True:
        welcomescreen()  # Shows welcome screen until the user presses a key
        maingame()  # This is the main game function