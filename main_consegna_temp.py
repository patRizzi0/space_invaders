import pygame
from pathlib import Path

#@Patrick
#@S2600934
#Configuration initiale

#Size
WIDTH = 800
HEIGHT = 500
FPS = 60

# Entities
SQUARE_SIZE = 50 # Sostituisci con la grandezza reale del tuo quadrato

# Boundaries
LIMIT_TOP = 0.0
LIMIT_LEFT = 0.0
LIMIT_BOTTOM = float(HEIGHT - SQUARE_SIZE)
LIMIT_RIGHT = float(WIDTH - SQUARE_SIZE)

LIMIT_LEFT_ALIENS = 100
LIMIT_RIGHT_ALIENS = float(WIDTH - 100)

#Colors
BLACK = (0, 0, 0)
RED = (100, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 180, 0)

#Grandezze
WIDTH_ALIEN = 25
HEIGHT_ALIEN = 25

WIDTH_LASER = 5
HEIGHT_LASER = 10

WIDTH_RECT = 50
HEIGHT_RECT = 30

# Boucliers du joueur - Ousmane
SHIELD_CELL_SIZE = 6
SHIELD_Y = 330
SHIELD_COUNT = 4

STARFIELD_IMAGE = 8
STARFIELD_INTERVAL = 0.10
DOSSIER_ANIMATIONS = Path(__file__).resolve().parent / 'animations'

EXPLOSION_LARGEUR = 32
EXPLOSION_HAUTEUR = 32

#Physique de jeu
# s = s0 + v * dt
def mru_1D_horizontal_player(player_1,dt):
    player_1["x"] += player_1["v_x"] * dt

def mru_1D_horizontal_aliens(aliens_1,dt):
    aliens_1["x"] += aliens_1["v_x"] * dt

def mru_1D_vertical(laser_1,dt_laser):
    #@Patrick
    #Ã§a c'est pour les laser. Mouvement verical
    laser_1["y"] += laser_1["v_y"] * dt_laser

    #Mechanique du clavier
def input_handler(player_1, laser_1):
    running = True
    for event in pygame.event.get():
        if event_quit(event):
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_a:
                player_1["v_x"] = -270
                if event.key == pygame.K_d:
                    player_1["v_x"] = 270
                    # @Patrick
                    # Activation de l'Ã©tat du laser et assignation de la vitesse verticale lors de l'appui sur la touche G.
                    if event.key == pygame.K_g:
                        if laser_1["is_fired"] == False:
                            laser_1["is_fired"] = True
                            laser_1["v_y"] = -300

                        elif event.type == pygame.KEYUP:
                            if event.key in (pygame.K_a, pygame.K_d):
                                player_1["v_x"] = 0.0
                                return running

                            # @Patrick
                            # Initialise et retourne la fenÃªtre principale de Pygame avec les dimensions spÃ©cifiÃ©es.
def create_window(width, height):
    pygame.init()
    return pygame.display.set_mode((width, height))

# @Patrick
# VÃ©rifie si l'Ã©vÃ©nement actuel correspond Ã la fermeture de la fenÃªtre (clic sur la croix).
def event_quit(event):
    return event.type == pygame.QUIT

# @Patrick
# S2600934
#Fonction dediÃ©es Ã la creation de toute objet qui viens sur Ã©cran.
def draw_aliens(window,x,y):
    pygame.draw.rect(window, WHITE,(int(x),int(y), WIDTH_ALIEN, HEIGHT_ALIEN))

def draw_laser(window,x,y):
    pygame.draw.rect(window, WHITE,(int(x),int(y), WIDTH_LASER, HEIGHT_LASER))

def draw_rect(window,x,y):
    pygame.draw.rect(window, RED,(int(x),int(y), WIDTH_RECT, HEIGHT_RECT))

    # Ousmane - affiche une image de l'arrière-plan animé.
def sous_ecran(window, starfield_frames, frame_index):
    pygame.draw.rect(window, BLACK, (0, 0, WIDTH, HEIGHT))
    window.blit(starfield_frames[frame_index], (0, 0))

    # Ousmane - affiche le sprite du canon à la position du joueur.
def draw_player_cannon(window, player_image, x, y):
    window.blit(player_image, (int(x), int(y)))

    # Ousmane - crÃ©e les blocs qui forment les boucliers.
def create_shields():
    shields = []
    shield_width = 60
    spacing = (WIDTH - SHIELD_COUNT * shield_width) // (SHIELD_COUNT + 1)
    for shield_index in range(SHIELD_COUNT):
        origin_x = spacing + shield_index * (shield_width + spacing)
        for row in range(8):
            for column in range(10):
                # Forme de maison avec une ouverture au centre en bas.
                if row >= 4 and 3 <= column <= 6:
                    continue
                shields.append({"x": origin_x + column * SHIELD_CELL_SIZE,
                "y": SHIELD_Y + row * SHIELD_CELL_SIZE})
                return shields

            # Ousmane - dessine les blocs de bouclier encore prÃ©sents.
def draw_shields(window, shields):
    for block in shields:
        pygame.draw.rect(window, GREEN, (block["x"], block["y"],
        SHIELD_CELL_SIZE, SHIELD_CELL_SIZE))

        # Ousmane - enlÃ¨ve un bloc quand le laser le touche.
def collide_laser_shields(laser_1, shields):
    if not laser_1["is_fired"]:
        return
    for block in shields:
        if (block["x"] + SHIELD_CELL_SIZE > laser_1["x"]
        and block["x"] < laser_1["x"] + WIDTH_LASER
        and block["y"] + SHIELD_CELL_SIZE > laser_1["y"]
        and block["y"] < laser_1["y"] + HEIGHT_LASER):
            shields.remove(block)
            laser_1["is_fired"] = False
            laser_1["v_y"] = 0.0
            break#Attention au break. Voir bien la consigne après!

        #Initialisation de la fenetre
        window = create_window(WIDTH, HEIGHT)

        # Ousmane - charge les images du fond animé et le sprite du canon après la création de la fenêtre.
        starfield_frames = []
        for i in range(STARFIELD_IMAGE):
            chemin_starfield = f'animations/starfield_frames/starfield_{i}.png'
            image = pygame.image.load(str(chemin_starfield)).convert()
            image = pygame.transform.scale(image, (WIDTH, HEIGHT))
            starfield_frames.append(image)

            chemin_player =  f'player/player_cannon_x8.png'
            player_image = pygame.image.load(str(chemin_player)).convert_alpha()
            player_image = pygame.transform.scale(player_image, (WIDTH_RECT, HEIGHT_RECT))



            #DÃ©finition des entitÃ©s - dict{}
            #Player
            #Patrick - S2600934
def player(x,y):
    #Hadjer fait le systÃ¨me de score, commence par ici.
    return {
        "v_x": 0.0,
        "v_y": 0.0,
        "x": x,
        "y": y
    }

def laser(x,y):
    return {
        "v_x": 0.0,
        "v_y": 0.0,
        "x": x,
        "y": y,
        # @Patrick
        # Ã‰tat du laser : True = en vol/visible, False (au sommet) = rechargÃ©.
        "is_fired": False
    }

def aliens(x,y, points):
    return {
        "v_x": 100.0,
        "v_y": 0.0,
        "x": x,
        "y": y,
        "points": points
    }

def set_barriers(player_1, laser_1):
    if player_1["x"] >= LIMIT_RIGHT:
        player_1["x"] = LIMIT_RIGHT
        player_1["v_x"] = 0.0
    elif player_1["x"] <= 0.0:
        player_1["x"] = 0.0
        player_1["v_x"] = 0.0
        # @Patrick
        # RÃ©initialisation du laser (machine Ã Ã©tats) lorsqu'il atteint la limite supÃ©rieure de la fenÃªtre.
        if laser_1["y"] <= 0.0:
            laser_1["is_fired"] = False
            laser_1["v_y"] = 0.0

def set_barriers_aliens(alien_list):
    #@Patrick
    #@S2600934
    if len(alien_list) == 0:
        return
    left_alien = alien_list[0]["x"]
    right_alien = alien_list[0]["x"]
    for alien in alien_list:
        if alien["x"] < left_alien:
            left_alien = alien["x"]
            if alien["x"] > right_alien:
                right_alien = alien["x"]
                if right_alien + WIDTH_ALIEN >= WIDTH or left_alien <= 0:
                    for alien in alien_list:
                        alien["v_x"] = -alien["v_x"]
                        alien["y"] += 20

                        #Creation de laser - le laser prend les memes valeurs initiales que le player evidemment
                        player_1 = player(100.0, 400.0)
                        laser_1 = laser(player_1["x"], player_1["y"])
                        shields = create_shields()

                        #Creation des aliens
                        alien_list = []
                        espace_x = 0
                        espace_y = 0

                        for i in range(5):
                            for j in range(11):
                                if i == 0:
                                    points = 5
                                elif i == 1:
                                    points = 3
                                elif i == 2:
                                    points = 2
                                else:
                                    points = 1
                                    new_alien = aliens(100 + espace_x, 100 + espace_y, points)
                                    alien_list.append(new_alien)
                                    espace_x += 50
                                    espace_y += 35
                                    espace_x = 0

                                    #Ici on initalise le score
                                    score = 0
                                    time = pygame.time.Clock()
                                    running = True
                                    frame_starfield = 0
                                    temp_starfield = 0.0

                                    while running:
                                        running = input_handler(player_1, laser_1)
                                        dt_ms = time.tick(FPS)
                                        dt = dt_ms / 1000
                                        temp_starfield += dt
                                        if temp_starfield >= STARFIELD_INTERVAL:
                                            temp_starfield -= STARFIELD_INTERVAL
                                            frame_starfield = (frame_starfield + 1) % len(starfield_frames)

                                            #Toute la partie physique
                                            mru_1D_horizontal_player(player_1,dt)
                                            if(laser_1["is_fired"] == False):
                                                laser_1["x"] = player_1["x"]
                                                laser_1["y"] = player_1["y"]
                                            else:
                                                mru_1D_vertical(laser_1,dt)

                                                collide_laser_shields(laser_1, shields)

                                                #Patrick
                                                #@S2600934
                                                #Collisione alieno laser
                                                for alien in alien_list[:]:
                                                    if laser_1["is_fired"] == True:
                                                        if alien["x"] + WIDTH_ALIEN > laser_1["x"] and alien["x"] < laser_1["x"] + WIDTH_LASER and alien["y"] + HEIGHT_ALIEN > laser_1["y"] and alien["y"] < laser_1["y"] + HEIGHT_LASER:
                                                            alien_list.remove(alien)
                                                            score += alien["points"]
                                                            laser_1["is_fired"] = False
                                                            laser_1["v_y"] = 0.0

                                                            set_barriers_aliens(alien_list)
                                                            set_barriers(player_1, laser_1)

                                                            #Remplir la fenetre
                                                            sous_ecran(window, starfield_frames, frame_starfield)
                                                            police = pygame.font.SysFont('monospace', HEIGHT//12, True)

                                                            for alien in alien_list:
                                                                mru_1D_horizontal_aliens(alien, dt)
                                                                draw_aliens(window, alien["x"], alien["y"])

                                                                draw_shields(window, shields)

                                                                #Dessiner les entitÃ©s
                                                                draw_player_cannon(window, player_image, player_1["x"], player_1["y"])
                                                                if(laser_1["is_fired"] == True):
                                                                    draw_laser(window, laser_1["x"], laser_1["y"])

                                                                    #Ici on initialise le score que tu vois dans la partie en haut Ã droite de la fenetre.
                                                                    marquoir = police.render(str(score), True, WHITE)
                                                                    window.blit(marquoir, (7 * WIDTH // 8, HEIGHT // 10))

                                                                    pygame.display.flip()