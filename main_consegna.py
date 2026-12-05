import pygame
import random

#@Patrick
#@S2600934
#Configuration initiale

#1. IMPORTATIONS ET CONSTANTES GLOBALES

#Size
WIDTH = 800
HEIGHT = 500
FPS = 60

# Entities
SQUARE_SIZE = 50 # Sostituisci con la grandezza reale del tuo quadrato

# Boundaries
LIMIT_TOP = 0.0
LIMIT_LEFT = 0.0
LIMIT_RIGHT = float(WIDTH - SQUARE_SIZE)

#Colors
BLACK = (0, 0, 0)
GRAY = (20,20,20)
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

LIGNES_ALIENS = 2
COLONNE_ALIENS = 3

TEMP_TIR_ALIENS = 5.0

GAME_OVER = "GAME OVER"

# Boucliers du joueur - Ousmane
SHIELD_CELL_SIZE = 6
SHIELD_Y = 330
SHIELD_COUNT = 4
SHIELD_WIDTH = 60

STARFIELD_IMAGE = 8
STARFIELD_INTERVAL = 0.10

# Tout autre choses
EXPLOSION_LARGEUR = 32
EXPLOSION_HAUTEUR = 32
EXPLOSION_IMAGE = 8

POWER_UP_LARGEUR = 16
POWER_UP_HAUTEUR = 20

INTERVALLE_FRAME = 0.10
LISTE_POWER_UPS = ["tir_rapide", "vitesse_x2"]

FONT_TAILLE_LOBBY = HEIGHT // 18

VITESSE_TIR_DEFAULT = 180
VITESSE_ALIENS_DEFAULT = 45

#Définition des entités - dict{}
#Player
#Patrick - S2600934

# 2. INITIALISATION DES ENTITÉS (MODÈLES)
def player(x,y):
    #Hadjer fait le système de score, commence par ici.
    return {
        "v_x": 0.0,
        "v_y": 0.0,
        "x": x,
        "y": y,
        "is_alive": True,
        "power_up": None,
        "is_exploding": False,
    }
def laser(x,y):
    return {
        "v_x": 0.0,
        "v_y": 0.0,
        "x": x,
        "y": y,
        # @Patrick
        # État du laser : True = en vol/visible, False (au sommet) = rechargé.
        "is_fired": False
    }
def aliens(x,y, points):
    return {
        "v_x": 25.0,
        "v_y": 0.0,
        "x": x,
        "y": y,
        "points": points,
        #Si le laser touche l'alien, l'alien change état en "is_exploding"
        "is_exploding": False,
        "explosion_frame": 0,
        "temp_animation": 0.0
    }

#Patrick et Hadjer, creation powerups
def power_ups(x):
    return {
        "v_x": 0.0,
        "v_y": 0.0,
        "x": x,
        "y": 0,
        "is_present": False,
        "tipo": ""
    }

#Creation des aliens
#@Hadjer (S2402826) - Attribution des points selon la rangée de l'alien (5, 3, 2 ou 1 point)
def create_aliens(niveau):
    v_aliens = get_level(niveau)[0]
    alien_list = []
    espace_x = 0
    espace_y = 0
    for i in range(LIGNES_ALIENS):
        for j in range(COLONNE_ALIENS):
            if i == 0:
                points = 5
            elif i == 1:
                points = 3
            elif i == 2:
                points = 2
            else:
                points = 1
            new_alien = aliens(100 + espace_x, 100 + espace_y, points)
            new_alien["v_x"] = v_aliens 
            alien_list.append(new_alien)
            espace_x += 50
        espace_y += 35
        espace_x = 0
    return alien_list


# Ousmane - crÃ©e les blocs qui forment les boucliers.
def create_shields():
    shields = []
    spacing = (WIDTH - SHIELD_COUNT * SHIELD_WIDTH) // (SHIELD_COUNT + 1)
    for shield_index in range(SHIELD_COUNT):
        origin_x = spacing + shield_index * (SHIELD_WIDTH + spacing)
        for row in range(8):
            for column in range(10):
                # Forme de maison avec une ouverture au centre en bas.
                if row >= 4 and 3 <= column <= 6:
                    continue #Enlever ça apres
                shields.append({"x": origin_x + column * SHIELD_CELL_SIZE,
                "y": SHIELD_Y + row * SHIELD_CELL_SIZE})
    return shields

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

# 3. LOGIQUE DE JEU (CONTRÔLE ET PHYSIQUE)

def game_start(event):
    return event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE

def sous_ecran(window, starfield_frames, frame_index):
    pygame.draw.rect(window, BLACK, (0, 0, WIDTH, HEIGHT))
    window.blit(starfield_frames[frame_index], (0, 0))

#Mechanique du clavier
def input_handler(player_1, laser_1, is_started):
    running = True
    for event in pygame.event.get():
        if event_quit(event):
            running = False
        elif not is_started:
            if game_start(event):
                is_started = True
        elif event.type == pygame.KEYDOWN:
            # 1. Vitesse horizontale du joueur doublée
            if player_1["power_up"] == "vitesse_x2":
                v_joueur = 540
            else:
                v_joueur = 270
            if event.key == pygame.K_a:
                player_1["v_x"] = -v_joueur
            if event.key == pygame.K_d:
                player_1["v_x"] = v_joueur
        # @Patrick
        # Activation de l'état du laser et assignation de la vitesse verticale lors de l'appui sur la touche G.
            if event.key == pygame.K_g:
                if laser_1["is_fired"] == False:
                    sons['joueur_touche'].play()
                    laser_1["is_fired"] = True
                    if player_1["power_up"] == "tir_rapide":
                        laser_1["v_y"] = -700
                    else:
                        laser_1["v_y"] = -300
        elif event.type == pygame.KEYUP:
            if event.key in (pygame.K_a, pygame.K_d):
                player_1["v_x"] = 0.0
    return running, is_started

#@Patrick
#Initialise et retourne la fenêtre principale de Pygame avec les dimensions spécifiées.
def create_window(width, height):
    pygame.init()
    #pygame.mixer.init() #@Hadjer fait le son
    #@Hadjer (S2402826) - Initialisation du module audio Mixer
    pygame.mixer.init()
    return pygame.display.set_mode((width, height))

#@Patrick
#Vérifie si l'événement actuel correspond à la fermeture de la fenêtre (clic sur la croix).
def event_quit(event):
    return event.type == pygame.QUIT

#Physique de jeu
# s = s0 + v * dt
def mru_1D_horizontal_player(player_1,dt):
    player_1["x"] += player_1["v_x"] * dt

def mru_1D_horizontal_aliens(aliens_1,dt):
    aliens_1["x"] += aliens_1["v_x"] * dt

def mru_1D_vertical(laser_1,dt_laser):
    #@Patrick
    #ça c'est pour les laser. Mouvement verical
    laser_1["y"] += laser_1["v_y"] * dt_laser

def best_shooter(alien_list):
    for alien in alien_list:
        if not alien["is_exploding"]:
            #Patrick
            #S2600934
            #Calcule la distance horizontale entre la position de l'alien et la position du player
            #Mettons pour simplicité que l'alien soit à la droite du player
            #Quand les 2 se rapprochemt, dist arrive à etre plus petit de la largeur du rect
            #Quand il est plus petite, donc quand ils arrivent à la meme position, il tir
            dist = alien["x"] - player_1["x"]
            #Valore absolue dans le cas où l'alien est à la gauche du player
            if dist < 0:
                dist = -dist

            #Quand la distance est plus petite de la largeur du rect, tir
            if dist < WIDTH_RECT // 4:
                return alien
    return None


def tir_alien(alien_list, laser_alien, player_1, niveau, temp_parcouru, cooldown_ai, dt):

    #Les attributes sont geré par le niveau du jeu mis ò jour
    v_tir = get_level(niveau)[1]
    alien_intelligent = get_level(niveau)[2]


    # Quand le laser il a touché la barrier en bas, reste 1.5 immobile
    if not laser_alien["is_fired"]:
        cooldown_ai += dt
    #Mets ensemble tout les conditions
    #Quand l'alien est intelligent, donc à partir de niveau 4
    #Quand le laser il est pas tiré
    #Quand le cooldown est encore plus petit 1.5
    #Quand le player n'est pas au-dessous des boucliers
    #L'alien tir directement vers nous   
    temp_parcouru += dt
    if alien_intelligent and not laser_alien["is_fired"] and cooldown_ai >= 1 and player_in_open_space(player_1["x"]):
        alien_tir = best_shooter(alien_list)
        if alien_tir is not None:
            laser_alien["x"] = alien_tir["x"] + WIDTH_ALIEN // 2
            laser_alien["y"] = alien_tir["y"] + HEIGHT_ALIEN
            laser_alien["v_y"] = v_tir
            laser_alien["is_fired"] = True
            temp_parcouru = 0.0
            cooldown_ai = 0.0

    #Cambiare nome a temp_tir
    elif temp_parcouru > TEMP_TIR_ALIENS and not laser_alien["is_fired"] and len(alien_list) > 0:
    #Patrick
    #@S2600934
    #Selection aléatoire de l'alien qui tir
        n = random.randint(0, len(alien_list) - 1)
        alien_tir = alien_list[n]
        laser_alien["x"] = alien_tir["x"]
        laser_alien["y"] = alien_tir["y"]
        laser_alien["v_y"] = v_tir
        laser_alien["is_fired"] = True
        temp_parcouru = 0.0
    return temp_parcouru, cooldown_ai

#Patrick
#S2600934
#Définit les limites (barrières) de jeu.
#Le joueur est limité sur toute la largeur de la fenêtre de jeu.
def set_barriers(player_1, laser_1):
    if player_1["x"] >= LIMIT_RIGHT:
        player_1["x"] = LIMIT_RIGHT
        player_1["v_x"] = 0.0
    elif player_1["x"] <= 0.0:
        player_1["x"] = 0.0
        player_1["v_x"] = 0.0
    # @Patrick
    # Réinitialisation du laser (machine à états) lorsqu'il atteint la limite supérieure de la fenêtre.
    if laser_1["y"] <= 0.0:
        bruitages.play(sons['barriere_touche'])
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
    if right_alien + WIDTH_ALIEN >=WIDTH or left_alien <= 0:
        for alien in alien_list:
            alien["v_x"] = -alien["v_x"]
            alien["y"] += 20

#Patrick
#S2600934
# En utilisant la formule de create_shields(), cette fonction détermine les zones non couvertes par les boucliers.
# Retourne True si le joueur se trouve à découvert dans l'une de ces zones.
# Utilisée dans tir_alien() pour permettre le tir ciblé de l'IA.
def player_in_open_space(x):
    spacing = (WIDTH - SHIELD_COUNT * SHIELD_WIDTH) // (SHIELD_COUNT + 1)
    for shield_index in range(SHIELD_COUNT):
        origin_x = spacing + shield_index * (SHIELD_WIDTH + spacing)
        if origin_x <= x <= origin_x + SHIELD_WIDTH:
            return False
    return True 
    

# @Patrick
# @S2600934
# Vérifie les conditions de défaite (joueur touché ou aliens atteignant la ligne du joueur).
def game_over(player_1, alien_list):
    # Le joueur n'est plus vivant
    if not player_1["is_alive"]:
        return True
    for alien in alien_list:
        if alien["y"] + HEIGHT_ALIEN >= player_1["y"]:
            return True
    return False


# 4. RENDU GRAPHIQUE (AFFICHAGE)


#@Patrick
#S2600934
#Fonction dediées à la creation de toute objet qui viens sur écran.
def draw_aliens(window,x,y):
    pygame.draw.rect(window, WHITE,(int(x),int(y), WIDTH_ALIEN, HEIGHT_ALIEN))

def draw_laser(window,x,y):
    pygame.draw.rect(window, RED,(int(x),int(y), WIDTH_LASER, HEIGHT_LASER))

# Ousmane - dessine les blocs de bouclier encore prÃ©sents.
def draw_shields(window, shields):
    for block in shields:
        pygame.draw.rect(window, GREEN, (block["x"], block["y"],
                        SHIELD_CELL_SIZE, SHIELD_CELL_SIZE))

# Ousmane - affiche le sprite du canon à la position du joueur.
def draw_player_cannon(window, player_image, x, y):
    window.blit(player_image, (int(x), int(y)))

#Populer les liste des animations
def explosion():
    explosion_list_frames = []
    for i in range(EXPLOSION_IMAGE):
        #Patrick
        #@S2600934
        #Entrer toutes les images en une seule fois avec une simple boucle qui retourne la liste des images.
        chemin = f'animations/explosion_frames/explosion_frames/explosion_{i}.png'
        image = pygame.image.load(chemin).convert_alpha()
        image = pygame.transform.scale(image, (EXPLOSION_LARGEUR, EXPLOSION_HAUTEUR))
        explosion_list_frames.append(image)
    return explosion_list_frames

#@Patrick
#@S2600934
# Génère aléatoirement un power-up en haut de l'écran uniquement s'il n'y en a pas déjà un présent.
# La position x du power-up est completement aleatoire
def generate_power_ups(power_up):
    if not power_up["is_present"]:
        x = random.randint(1,800) 
        if x == 1:
            index = random.randint(0, len(LISTE_POWER_UPS) - 1)
            power_up["tipo"] = LISTE_POWER_UPS[index]
            power_up["x"] = random.randint(0, WIDTH - POWER_UP_LARGEUR)
            power_up["y"] = 0.0
            power_up["is_present"] = True
            power_up["v_y"] = 70

def starfield():
    # Ousmane - charge les images du fond animé et le sprite du canon après la création de la fenêtre.
    starfield_frames = []
    for i in range(STARFIELD_IMAGE):
        chemin_starfield = f'animations/starfield_frames/starfield_{i}.png'
        image = pygame.image.load(str(chemin_starfield)).convert()
        image = pygame.transform.scale(image, (WIDTH, HEIGHT))
        starfield_frames.append(image)
    return starfield_frames

#En donnant un niveau, qui commence à 1, on peut augmenter la difficulté etc..
#Le niveau vaut comme un entier
def get_level(niveau):
    aliens_intelligent = False
    if niveau < 3:
        vitesse_aliens = VITESSE_ALIENS_DEFAULT * (niveau - 0.35)
        rapidite_tir = VITESSE_TIR_DEFAULT * (niveau - 0.20)
    else:
        vitesse_aliens = VITESSE_ALIENS_DEFAULT * 2.15   + 100.0 * (1.0 - 3.0 / niveau)
        rapidite_tir = VITESSE_TIR_DEFAULT * 1.95
    if niveau >= 4:
        aliens_intelligent = True
    return vitesse_aliens, rapidite_tir, aliens_intelligent


#Initialisation de la fenetre
window = create_window(WIDTH, HEIGHT)


starfield_frames = starfield()

#Ousmane - Dessine la texture du player
chemin_player =  f'animations/player/player_cannon_x8.png'
player_image = pygame.image.load(str(chemin_player)).convert_alpha()
player_image = pygame.transform.scale(player_image, (WIDTH_RECT, HEIGHT_RECT))

#dictionnaire pour les power_ups images
#Patrick
powerup_images = {
    "tir_rapide": pygame.transform.scale(
        pygame.image.load("animations/power_ups/powerup_rapid_fire.png").convert_alpha(),
        (POWER_UP_LARGEUR, POWER_UP_HAUTEUR)
    ),
    "vitesse_x2": pygame.transform.scale(
        pygame.image.load("animations/power_ups/powerup_speed.png").convert_alpha(),
        (POWER_UP_LARGEUR, POWER_UP_HAUTEUR)
    )
}

# Crea l'oggetto power_up iniziale (invisibile finché non viene attivato)
power_up = power_ups(0.0)

#@Hadjer (S2402826) - Création du dictionnaire des sons et chargement des fichiers .wav (chemins relatifs)
sons = {}
sons['musique'] = pygame.mixer.Sound("sons/musique.wav")
sons['alien_touche'] = pygame.mixer.Sound("sons/alien_touche.wav")
sons['joueur_touche'] = pygame.mixer.Sound("sons/joueur_touche.wav")
sons['barriere_touche'] = pygame.mixer.Sound("sons/barriere_touche.wav")
sons['powerup'] = pygame.mixer.Sound("sons/powerup.wav")
sons['boss'] = pygame.mixer.Sound("sons/boss.wav")
sons['lobby'] = pygame.mixer.Sound("sons/lobby.wav")

#@Hadjer (S2402826) - Canal séparé pour les bruitages et lancement en boucle infinie de la musique de fond
bruitages = pygame.mixer.Channel(5)
sons['musique'].set_volume(0.1)
sons['lobby'].set_volume(0.10)
sons['barriere_touche'].set_volume(1.0)
sons['alien_touche'].set_volume(0.6)
sons['lobby'].play(loops=-1)

#Initialisation du font
police = pygame.font.SysFont('monospace', HEIGHT//12, True)
police_lobby = pygame.font.SysFont('monospace', FONT_TAILLE_LOBBY, True)

explosion_frames = explosion()

#Creation de laser - le laser prend les memes valeurs initiales que le player evidemment
player_1 = player(100.0, 400.0)
laser_1 = laser(player_1["x"], player_1["y"])
laser_alien = laser(0.0, 0.0)
shields = create_shields()


# 5. EXÉCUTION ET BOUCLE PRINCIPALE

#@Hadjer (S2402826) - Initialisation du compteur de score
score = 0

temp_parcouru = 0.0

temp_game_over = 0.0
is_game_over = False

temp_power_up = 0.0

son_continue = False

starfield_index = 0
temp_starfield = 0.0

cooldown_ai = 1.0


niveau = 1
alien_list = create_aliens(niveau)  

time = pygame.time.Clock()
running = True
is_started = False
while running:
    running, is_started = input_handler(player_1, laser_1, is_started)
    dt_ms = time.tick(FPS)
    dt = dt_ms / 1000

    temp_starfield += dt
    if temp_starfield >= STARFIELD_INTERVAL:
        temp_starfield -= STARFIELD_INTERVAL
        starfield_index = (starfield_index + 1) % STARFIELD_IMAGE

    #@Patrick
    #@S2600934
    #Écran d'accueil (Lobby) : affiche le message de démarrage tant que le joueur n'a pas appuyé sur Espace.
    if not is_started:
        window.fill(GRAY)
        start_text = police_lobby.render("APPUYEZ SUR ESPACE POUR COMMENCER", True, WHITE)
        window.blit(start_text, (WIDTH // 6, HEIGHT // 2))
        
    #@Patrick
    #@S2600934
    # Lancement de la boucle principale du jeu une fois la partie démarrée.   
    elif not is_game_over:
        sous_ecran(window, starfield_frames, starfield_index)
        #Arrete la musique initiale et demarre le son de sous-écran infini, juste une fois
        sons['lobby'].stop()
        if not son_continue:
            sons['musique'].play(loops=-1)
            son_continue = True
        #Toute la partie physique
        mru_1D_horizontal_aliens(player_1,dt)
        if(laser_1["is_fired"] == False):
            laser_1["x"] = player_1["x"]
            laser_1["y"] = player_1["y"]
        else:
            mru_1D_vertical(laser_1,dt)

        #Patrick
        if len(alien_list) == 0:
            niveau += 1
            
            alien_list = create_aliens(niveau)

        #Ousmane - Collision des boucliers avec les lasers, du player et des aliens
        collide_laser_shields(laser_1, shields)
        collide_laser_shields(laser_alien, shields)

        #Dessiner les entités
        #Patrick
        #@S2600934
        #Si le player il n'est pas vivant, ne le dessiner pas
        if player_1["is_alive"]:
            draw_player_cannon(window, player_image, player_1["x"], player_1["y"])
        if(laser_1["is_fired"] == True):
            draw_laser(window, laser_1["x"], laser_1["y"])
        #Ousmane ...
        draw_shields(window, shields)

        #Patrick
        #@S2600934
        #Collisione alien laser
        for alien in alien_list:
            if laser_1["is_fired"] == True:
                if alien["x"] + WIDTH_ALIEN > laser_1["x"] and alien["x"] < laser_1["x"] + WIDTH_LASER and alien["y"] + HEIGHT_ALIEN > laser_1["y"] and alien["y"] < laser_1["y"] + HEIGHT_LASER:
                    alien["is_exploding"] = True
                    #@Hadjer
                    #Alien score
                    score += alien["points"]                    
                    bruitages.play(sons['alien_touche'])
                    laser_1["is_fired"] = False
                    laser_1["v_y"] = 0.0

        set_barriers_aliens(alien_list)
        set_barriers(player_1, laser_1)

        generate_power_ups(power_up)

        #Tombée du power up
        #Patrick et Hadjer
        if power_up["is_present"]:
            mru_1D_vertical(power_up, dt)                                   

            #Dessine le power_up à écran
            window.blit(powerup_images[power_up["tipo"]], (int(power_up["x"]), int(power_up["y"])))

            if power_up["y"] > HEIGHT:
                power_up["is_present"] = False

            #Quand le power up il touche le player, l'effet s'active. Tout power up durent maximum 4 seconds
            if (player_1["x"] + WIDTH_RECT > power_up["x"] and
                player_1["x"] < power_up["x"] + POWER_UP_LARGEUR  and
                player_1["y"] + HEIGHT_RECT > power_up["y"] and
                player_1["y"] < power_up["y"] + POWER_UP_HAUTEUR):

                bruitages.play(sons['powerup'])
                player_1["power_up"] = power_up["tipo"]
                power_up["is_present"] = False
                temp_power_up = 4.0
        #Si le player il a le power up actif, timer de 4 seconds pour la durée du power up       
        if player_1["power_up"] is not None:
            temp_power_up -= dt
            
        
        if(temp_power_up < 0):
            player_1["power_up"] = None

        temp_parcouru, cooldown_ai  = tir_alien(alien_list, laser_alien, player_1, niveau, temp_parcouru, cooldown_ai, dt)


        #Boucle pour l'animation de l'explosion
        i = 0
        while i < len(alien_list):
            alien = alien_list[i]
            if alien["is_exploding"]:
                alien["temp_animation"] += dt
                #On utilise un intervalle de 0.10 seconde pour prevenir que l'animation aille trop vite. Pour 0.10 second l'animation se bloque.
                if alien["temp_animation"] >= INTERVALLE_FRAME:
                    alien["temp_animation"] = 0.0
                    alien["explosion_frame"] += 1

                if alien["explosion_frame"] < len(explosion_frames):
                    window.blit(explosion_frames[alien["explosion_frame"]], (int(alien["x"]), int(alien["y"])))
                    i += 1
                else:
                    alien_list.pop(i)
            else:
                mru_1D_horizontal_aliens(alien, dt)
                draw_aliens(window, alien["x"], alien["y"])
                i += 1    
            

        if laser_alien["is_fired"]:
            mru_1D_vertical(laser_alien, dt)

        #Player touché par le laser_alien
        if laser_alien["y"] > HEIGHT:
            laser_alien["is_fired"] = False
            laser_alien["v_y"] = 0.0
            temp_parcouru = 0.0
        if player_1["is_alive"]:
            if player_1["x"] + WIDTH_RECT > laser_alien["x"] and player_1["x"] < laser_alien["x"] + WIDTH_LASER and player_1["y"] + HEIGHT_RECT > laser_alien["y"] and player_1["y"] < laser_alien["y"] + HEIGHT_LASER:
                player_1["is_alive"] = False
                laser_alien["is_fired"] = False

        if laser_alien["is_fired"]:
            draw_laser(window, laser_alien["x"], laser_alien["y"])
        
        #Ici on initialise le score que tu vois dans la partie en haut à droite de la fenetre.
        marquoir = police.render(str(score), True, WHITE)
        window.blit(marquoir, (7 * WIDTH // 8, HEIGHT // 10))

        if game_over(player_1, alien_list):
            is_game_over = True

    #@Patrick
    #@S2600934
    #Si game_over(...) est vraie, montre le label "GAME OVER" et fait passer 5 seconds avant de quitter le jeu. 
    else:
        temp_game_over += dt
        game_over_text = police.render(str(GAME_OVER), True, RED)
        window.blit(game_over_text, (WIDTH / 2, HEIGHT // 10))
        

        if temp_game_over > 5.0:
            #@Hadjer (S2402826) - Arrêt propre de la musique à la fermeture du jeu
            sons['musique'].stop()
            running = False   
            
    pygame.display.flip()