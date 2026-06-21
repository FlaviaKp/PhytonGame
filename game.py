import random
import sys
import pygame

pygame.init()

LARGURA, ALTURA = 800, 600
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Shoot 'm Up")
relogio = pygame.time.Clock()

#cores de teste
BRANCO = (255,255,255)
VERMELHO = (255, 0, 0)
VERDE = (0, 255, 0)

img_tiro_boss_1 = pygame.image.load("img/ovo.png").convert_alpha()
img_tiro_boss_1 = pygame.transform.scale(img_tiro_boss_1, (35,25))

img_tiro_boss_2 = pygame.image.load("img/rosquinha.png").convert_alpha()
img_tiro_boss_2 = pygame.transform.scale(img_tiro_boss_2, (35,25))

img_tiro_jogador = pygame.image.load("img/noz.png").convert_alpha()
img_tiro_jogador = pygame.transform.scale(img_tiro_jogador, (30, 20))

fonte = pygame.font.SysFont("arial", 28) #Fonte do HUD
fonte_grande = pygame.font.SysFont("arial", 50)

img_fundo = pygame.image.load("img/ceu.jpg").convert()
img_fundo = pygame.transform.scale(img_fundo, (LARGURA, ALTURA))

class Pato(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        imagem_original = pygame.image.load("img/Pato.png").convert_alpha()
        self.image = pygame.transform.scale(imagem_original, (150,120))
        self.rect = self.image.get_rect()
        self.rect.center = (100, ALTURA // 2)
        self.velocidade = 5
        self.vida = 3

        self.ultimo_tiro = 0
        self.tempo_espera = 300  #(tiros por s)

        self.ultimo_dano = 0
        self.tempo_invulneravel = 1000 #1 segundo sem poder tomar dano em seguida

    def update(self):
        teclas = pygame.key.get_pressed()
        if teclas[pygame.K_UP] or teclas[pygame.K_w]:
            self.rect.y -= self.velocidade
        if teclas[pygame.K_DOWN] or teclas[pygame.K_s]:
            self.rect.y += self.velocidade
        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            self.rect.x -= self.velocidade
        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            self.rect.x += self.velocidade

        self.rect.clamp_ip(tela.get_rect())

        if teclas[pygame.K_SPACE]:
            self.atirar()

    def atirar(self):
        tempo_atual = pygame.time.get_ticks()

        if tempo_atual - self.ultimo_tiro > self.tempo_espera:
            novo_tiro = Tiro(self.rect.right, self.rect.centery)
            grupo_tiros_jogador.add(novo_tiro)
            self.ultimo_tiro = tempo_atual

    def receber_dano(self):
        tempo_atual = pygame.time.get_ticks()
        if tempo_atual - self.ultimo_dano > self.tempo_invulneravel:
            self.vida -= 1
            self.ultimo_dano = tempo_atual

class Tiro(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = img_tiro_jogador
        self.rect = self.image.get_rect()
        self.rect.midleft = (x, y)
        self.velocidade = 10

    def update(self):
        self.rect.x += self.velocidade
        if self.rect.left > LARGURA:
            self.kill()

class Gaviao(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        imagem_fase1 = pygame.image.load("img/gaviao.png").convert_alpha()
        self.img_normal = pygame.transform.scale(imagem_fase1, (300,300))
        imagem_fase2 = pygame.image.load("img/gaviao2.png").convert_alpha()
        self.img_bravo = pygame.transform.scale(imagem_fase2, (300,300))

        self.image = self.img_normal

        self.rect = self.image.get_rect()
        self.rect.center = (LARGURA - 100, ALTURA // 2)
        self.velocidade_y = 3
        self.vida = 40

        self.ultimo_tiro = 0
        self.tempo_espera = 800

    def update(self):
        self.rect.y += self.velocidade_y
        if self.rect.top <= 10 or self.rect.bottom >= ALTURA - 10:
            self.velocidade_y *= -1

        if self.vida <=20:
            if self.image != self.img_bravo:
                posicao_atual = self.rect.center
                self.image = self.img_bravo
                self.rect = self.image.get_rect()
                self.rect.center = posicao_atual
                self.velocidade_y = 5
        else:
            if self.image != self.img_normal:
                posicao_atual = self.rect.center
                self.image = self.img_normal
                self.rect = self.image.get_rect()
                self.rect.center = posicao_atual

        self.atirar_obj() #atirar os objetos no pato

    def atirar_obj(self):
        tempo_atual = pygame.time.get_ticks()

        if tempo_atual - self.ultimo_tiro > self.tempo_espera:
            if random.randint(1,10) <= 3:
                img_sorteada = random.choice ([img_tiro_boss_1, img_tiro_boss_2])

                novo_tiro = Tiro_inimigo (self.rect.left, self.rect.centery, img_sorteada)
                grupo_tiros_inimigo.add(novo_tiro)

                self.ultimo_tiro = tempo_atual

class Tiro_inimigo(pygame.sprite.Sprite):
    def __init__(self, x, y, imagem):
        super().__init__()
        self.image = imagem
        self.rect = self.image.get_rect()
        self.rect.midright = (x,y)
        self.velocidade = 7

    def update(self):
        self.rect.x -= self.velocidade
        if self.rect.right < 0:
            self.kill()

grupo_jogador = pygame.sprite.GroupSingle()
grupo_tiros_jogador = pygame.sprite.Group()
grupo_tiros_inimigo = pygame.sprite.Group()
grupo_boss = pygame.sprite.Group()

pato_jogador = Pato()
grupo_jogador.add(pato_jogador)

chefe = Gaviao()
grupo_boss.add(chefe)

def resetar_jogo(): #para resetar o jogo quando morre ou vence
    global pato_jogador, chefe


    grupo_tiros_jogador.empty()  # limpa todos os tiros antigos da tela
    grupo_tiros_inimigo.empty()
    grupo_jogador.empty()
    grupo_boss.empty()

    pato_jogador = Pato() # recria o pato e o gavião com a vida cheia
    chefe = Gaviao()

    grupo_jogador.add(pato_jogador)
    grupo_boss.add(chefe)
resetar_jogo()
estado_jogo = "jogando"

fundo_x = 0
velocidade_cenario = 2

jogando = True
while jogando:
    relogio.tick(60)

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            jogando = False
        if evento.type == pygame.KEYDOWN:
            if estado_jogo != "jogando" and evento.key == pygame.K_r:
                resetar_jogo()
                estado_jogo = "jogando"

    if estado_jogo == "jogando":
        fundo_x -= velocidade_cenario
        if fundo_x <= -LARGURA:
            fundo_x = 0

        grupo_jogador.update()
        grupo_tiros_jogador.update()
        grupo_tiros_inimigo.update()
        grupo_boss.update()

        colisoes = pygame.sprite.spritecollide(chefe, grupo_tiros_jogador, True)
        for colisao in colisoes:
            chefe.vida -= 1
            print(f"Vida do Boss: {chefe.vida}")
            if chefe.vida <= 0:
                estado_jogo = "vitoria"

        if pygame.sprite.spritecollide(pato_jogador, grupo_boss, False):
            pato_jogador.receber_dano()
            if pato_jogador.vida <= 0:
                jogando = "game_over"

        if pygame.sprite.spritecollide(pato_jogador, grupo_tiros_inimigo, True):
            pato_jogador.receber_dano()
            if pato_jogador.vida <= 0:
                estado_jogo = "game_over"

    tela.blit(img_fundo, (fundo_x, 0))
    tela.blit(img_fundo, (fundo_x + LARGURA, 0))

    grupo_jogador.draw(tela)
    grupo_tiros_jogador.draw(tela)
    grupo_tiros_inimigo.draw(tela)
    grupo_boss.draw(tela)

    if estado_jogo == "jogando": # HUD da vida do pato
        texto_vida = fonte.render(f"Vidas: {pato_jogador.vida}", True, BRANCO)
        tela.blit(texto_vida, (10, 10))

        fundo_x -= velocidade_cenario
        if fundo_x <= -LARGURA:
            fundo_x = 0

    elif estado_jogo == "game_over":
        overlay = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        tela.blit(overlay, (0, 0))

        texto_go = fonte_grande.render("GAME OVER", True, VERMELHO)
        texto_sub = fonte.render("Pressione [ R ] para Recomeçar", True, BRANCO)

        tela.blit(texto_go, (LARGURA // 2 - texto_go.get_width() // 2, ALTURA // 2 - 50))
        tela.blit(texto_sub, (LARGURA // 2 - texto_sub.get_width() // 2, ALTURA // 2 + 20))

    elif estado_jogo == "vitoria":
        overlay = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        tela.blit(overlay, (0, 0))

        texto_win = fonte_grande.render("VOCÊ VENCEU!", True, VERDE)
        texto_sub = fonte.render("Pressione [ R ] para Jogar Novamente", True, BRANCO)

        tela.blit(texto_win, (LARGURA // 2 - texto_win.get_width() // 2, ALTURA // 2 - 50))
        tela.blit(texto_sub, (LARGURA // 2 - texto_sub.get_width() // 2, ALTURA // 2 + 20))

    pygame.display.flip()
pygame.quit()
sys.exit()
