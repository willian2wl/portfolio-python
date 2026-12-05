"""Mineiro das Cavernas - jogo feito com Pygame Zero.

Ajude o mineiro a coletar todos os cristais de cada caverna
sem ser pego pelos slimes e morcegos que vigiam o lugar.

Controles: setas ou WASD para andar, ESC para voltar ao menu.
Como rodar: py main.py   (ou: pgzrun main.py)
"""

import math
import random

import pgzrun
from pgzero.builtins import Actor, Rect, keyboard, keys, sounds

WIDTH = 800
HEIGHT = 600
TITLE = "Mineiro das Cavernas"
TILE = 40

COR_FUNDO = (20, 16, 24)
COR_BOTAO = (70, 60, 90)
COR_BOTAO_HOVER = (110, 95, 140)
COR_TEXTO = (240, 235, 220)
COR_DESTAQUE = (80, 220, 240)

# Legenda dos mapas:
# # parede   P jogador   C cristal   S slime   B morcego   . chao
FASES = [
    [
        "####################",
        "#P.......#.........#",
        "#..C.....#....C....#",
        "#........#.........#",
        "#...###......S.....#",
        "#...#..............#",
        "#...#...C.....###..#",
        "#........S.......#.#",
        "#..###...........#C#",
        "#....#.....C.......#",
        "#....#.............#",
        "#.C..........###...#",
        "#.......S....#.....#",
        "#............#..C..#",
        "####################",
    ],
    [
        "####################",
        "#P..#.......#....C.#",
        "#...#..C....#......#",
        "#...#.......#..B...#",
        "#...####..###......#",
        "#.........S........#",
        "#..C...........C...#",
        "######....####.....#",
        "#.....B...#....S...#",
        "#..C......#........#",
        "#.........#..####..#",
        "#...S.........#C...#",
        "#.............#....#",
        "#..C.....B.........#",
        "####################",
    ],
    [
        "####################",
        "#P.......#....C....#",
        "#.####...#..S......#",
        "#.#..C...#.....B...#",
        "#.#......####......#",
        "#.#..S.........#...#",
        "#......B.......#.C.#",
        "###..#####..####...#",
        "#C...#.........S...#",
        "#....#..C...B......#",
        "#..S.#.....####....#",
        "#....#.....#..C#...#",
        "#..........#...#.S.#",
        "#..C.......#.......#",
        "####################",
    ],
]


# ---------------------------------------------------------------------------
# Classes auxiliares
# ---------------------------------------------------------------------------
class Animacao:
    """Percorre uma lista de imagens trocando de quadro a cada N frames."""

    def __init__(self, quadros, frames_por_quadro):
        self.quadros = quadros
        self.frames_por_quadro = frames_por_quadro
        self.contador = 0

    def atualizar(self):
        self.contador += 1

    def quadro_atual(self):
        indice = (self.contador // self.frames_por_quadro) % len(self.quadros)
        return self.quadros[indice]


class Botao:
    """Botao retangular clicavel do menu."""

    def __init__(self, texto, centro, largura=260, altura=56):
        self.texto = texto
        self.rect = Rect(0, 0, largura, altura)
        self.rect.center = centro
        self.em_cima = False

    def desenhar(self):
        cor = COR_BOTAO_HOVER if self.em_cima else COR_BOTAO
        screen.draw.filled_rect(self.rect, cor)
        screen.draw.rect(self.rect, COR_DESTAQUE)
        screen.draw.text(self.texto, center=self.rect.center,
                         fontsize=34, color=COR_TEXTO)

    def atualizar_hover(self, pos):
        self.em_cima = self.rect.collidepoint(pos)

    def foi_clicado(self, pos):
        return self.rect.collidepoint(pos)


# ---------------------------------------------------------------------------
# Personagens
# ---------------------------------------------------------------------------
class Heroi:
    VELOCIDADE = 3
    TEMPO_INVENCIVEL = 90

    def __init__(self, x, y):
        self.ator = Actor("heroi_parado_0_dir", (x, y))
        self.direcao = "dir"
        self.andando = False
        self.vidas = 3
        self.invencivel = 0
        self.anim_parado = Animacao(
            ["heroi_parado_0", "heroi_parado_0",
             "heroi_parado_0", "heroi_parado_1"], 14)
        self.anim_andando = Animacao(
            ["heroi_andando_%d" % i for i in range(4)], 7)

    def hitbox(self):
        return Rect(self.ator.x - 14, self.ator.y - 16, 28, 34)

    def ler_teclado(self):
        dx = 0
        dy = 0
        if keyboard.left or keyboard.a:
            dx -= 1
        if keyboard.right or keyboard.d:
            dx += 1
        if keyboard.up or keyboard.w:
            dy -= 1
        if keyboard.down or keyboard.s:
            dy += 1
        if dx and dy:
            dx *= math.sqrt(0.5)
            dy *= math.sqrt(0.5)
        return dx * self.VELOCIDADE, dy * self.VELOCIDADE

    def mover(self, dx, dy, paredes):
        self.ator.x += dx
        self.ator.y += dy
        if self.hitbox().collidelist(paredes) != -1:
            self.ator.x -= dx
            self.ator.y -= dy

    def atualizar(self, paredes):
        dx, dy = self.ler_teclado()
        self.mover(dx, 0, paredes)
        self.mover(0, dy, paredes)

        self.andando = dx != 0 or dy != 0
        if dx > 0:
            self.direcao = "dir"
        elif dx < 0:
            self.direcao = "esq"

        animacao = self.anim_andando if self.andando else self.anim_parado
        animacao.atualizar()
        self.ator.image = animacao.quadro_atual() + "_" + self.direcao

        if self.invencivel > 0:
            self.invencivel -= 1

    def levar_dano(self):
        if self.invencivel > 0:
            return False
        self.vidas -= 1
        self.invencivel = self.TEMPO_INVENCIVEL
        return True

    def desenhar(self):
        # Pisca enquanto esta invencivel
        if self.invencivel and (self.invencivel // 5) % 2 == 0:
            return
        self.ator.draw()


class Inimigo:
    """Base dos inimigos: andam ate pontos sorteados dentro do territorio,
    param um pouco e escolhem um novo destino."""

    PREFIXO = ""
    QUADROS_MOVENDO = []
    VELOCIDADE = 1.5
    RAIO_TERRITORIO = 3
    ATRAVESSA_PAREDE = False

    def __init__(self, x, y):
        self.ator = Actor(self.PREFIXO + "_parado_0", (x, y))
        raio = self.RAIO_TERRITORIO * TILE
        area = Rect(TILE, TILE, WIDTH - 2 * TILE, HEIGHT - 2 * TILE)
        self.territorio = Rect(x - raio, y - raio,
                               2 * raio, 2 * raio).clip(area)
        self.anim_parado = Animacao(
            [self.PREFIXO + "_parado_0", self.PREFIXO + "_parado_1"], 16)
        self.anim_movendo = Animacao(self.QUADROS_MOVENDO, 8)
        self.alvo = None
        self.espera = random.randint(20, 80)

    def hitbox(self):
        return Rect(self.ator.x - 14, self.ator.y - 12, 28, 26)

    def sortear_alvo(self):
        self.alvo = (
            random.randint(self.territorio.left + 20,
                           self.territorio.right - 20),
            random.randint(self.territorio.top + 20,
                           self.territorio.bottom - 20),
        )

    def parar(self):
        self.alvo = None
        self.espera = random.randint(40, 110)

    def atualizar(self, paredes):
        if self.alvo is None:
            self.anim_parado.atualizar()
            self.ator.image = self.anim_parado.quadro_atual()
            self.espera -= 1
            if self.espera <= 0:
                self.sortear_alvo()
            return

        distancia_x = self.alvo[0] - self.ator.x
        distancia_y = self.alvo[1] - self.ator.y
        distancia = math.hypot(distancia_x, distancia_y)
        if distancia <= self.VELOCIDADE:
            self.parar()
            return

        dx = distancia_x / distancia * self.VELOCIDADE
        dy = distancia_y / distancia * self.VELOCIDADE
        self.ator.x += dx
        self.ator.y += dy
        if not self.ATRAVESSA_PAREDE and \
                self.hitbox().collidelist(paredes) != -1:
            self.ator.x -= dx
            self.ator.y -= dy
            self.parar()
            return

        self.anim_movendo.atualizar()
        self.ator.image = self.anim_movendo.quadro_atual()

    def desenhar(self):
        self.ator.draw()


class Slime(Inimigo):
    PREFIXO = "slime"
    QUADROS_MOVENDO = ["slime_andando_0", "slime_andando_1"]
    VELOCIDADE = 1.4
    RAIO_TERRITORIO = 3


class Morcego(Inimigo):
    PREFIXO = "morcego"
    QUADROS_MOVENDO = ["morcego_voando_0", "morcego_voando_1"]
    VELOCIDADE = 2.2
    RAIO_TERRITORIO = 4
    ATRAVESSA_PAREDE = True

    def hitbox(self):
        return Rect(self.ator.x - 12, self.ator.y - 14, 24, 20)


class Cristal:
    def __init__(self, x, y):
        self.ator = Actor("cristal_0", (x, y))
        self.base_y = y
        self.animacao = Animacao(["cristal_0", "cristal_1"], 20)
        self.fase_balanco = random.uniform(0, math.tau)

    def atualizar(self):
        self.animacao.atualizar()
        self.ator.image = self.animacao.quadro_atual()
        tempo = self.animacao.contador / 15 + self.fase_balanco
        self.ator.y = self.base_y + math.sin(tempo) * 3

    def desenhar(self):
        self.ator.draw()


# ---------------------------------------------------------------------------
# Estado do jogo
# ---------------------------------------------------------------------------
class Jogo:
    def __init__(self):
        self.estado = "menu"      # menu, jogando, transicao, vitoria, derrota
        self.som_ligado = True
        self.fase = 0
        self.heroi = None
        self.paredes = []
        self.blocos = []
        self.inimigos = []
        self.cristais = []
        self.total_cristais = 0
        self.timer_transicao = 0
        self.decoracao = Cristal(WIDTH // 2, 150)

        self.botao_jogar = Botao("Começar", (WIDTH // 2, 300))
        self.botao_som = Botao("", (WIDTH // 2, 375))
        self.botao_sair = Botao("Sair", (WIDTH // 2, 450))
        self.botao_menu = Botao("Voltar ao menu", (WIDTH // 2, 430), 300)
        self.atualizar_texto_som()

    # ----- sons -----
    def tocar(self, nome):
        if self.som_ligado:
            getattr(sounds, nome).play()

    def iniciar_musica(self):
        if self.som_ligado:
            sounds.musica.set_volume(0.5)
            sounds.musica.play(-1)

    def alternar_som(self):
        self.som_ligado = not self.som_ligado
        if self.som_ligado:
            self.iniciar_musica()
        else:
            sounds.musica.stop()
        self.atualizar_texto_som()

    def atualizar_texto_som(self):
        estado = "Ligado" if self.som_ligado else "Desligado"
        self.botao_som.texto = "Som: " + estado

    # ----- fases -----
    def carregar_fase(self, numero):
        self.fase = numero
        self.paredes = []
        self.blocos = []
        self.inimigos = []
        self.cristais = []
        vidas = self.heroi.vidas if self.heroi else 3

        for linha, texto in enumerate(FASES[numero]):
            for coluna, simbolo in enumerate(texto):
                x = coluna * TILE
                y = linha * TILE
                centro = (x + TILE // 2, y + TILE // 2)
                if simbolo == "#":
                    self.paredes.append(Rect(x, y, TILE, TILE))
                    self.blocos.append(("parede", (x, y)))
                    continue
                self.blocos.append(("chao", (x, y)))
                if simbolo == "P":
                    self.heroi = Heroi(*centro)
                elif simbolo == "C":
                    self.cristais.append(Cristal(*centro))
                elif simbolo == "S":
                    self.inimigos.append(Slime(*centro))
                elif simbolo == "B":
                    self.inimigos.append(Morcego(*centro))

        self.heroi.vidas = vidas
        self.total_cristais = len(self.cristais)
        self.estado = "jogando"

    def novo_jogo(self):
        self.heroi = None
        self.carregar_fase(0)

    # ----- loop -----
    def atualizar(self):
        if self.estado == "menu":
            self.decoracao.atualizar()
        elif self.estado == "jogando":
            self.atualizar_partida()
        elif self.estado == "transicao":
            self.timer_transicao -= 1
            if self.timer_transicao <= 0:
                self.carregar_fase(self.fase + 1)

    def atualizar_partida(self):
        self.heroi.atualizar(self.paredes)
        for inimigo in self.inimigos:
            inimigo.atualizar(self.paredes)
        for cristal in self.cristais:
            cristal.atualizar()

        corpo = self.heroi.hitbox()
        for cristal in list(self.cristais):
            if cristal.ator.colliderect(corpo):
                self.cristais.remove(cristal)
                self.tocar("cristal")

        for inimigo in self.inimigos:
            if corpo.colliderect(inimigo.hitbox()):
                if self.heroi.levar_dano():
                    self.tocar("dano")
                break

        if self.heroi.vidas <= 0:
            self.estado = "derrota"
            self.tocar("derrota")
        elif not self.cristais:
            self.tocar("fase")
            if self.fase + 1 < len(FASES):
                self.estado = "transicao"
                self.timer_transicao = 120
            else:
                self.estado = "vitoria"

    # ----- desenho -----
    def desenhar(self):
        screen.fill(COR_FUNDO)
        if self.estado == "menu":
            self.desenhar_menu()
            return
        self.desenhar_partida()
        if self.estado == "transicao":
            self.desenhar_aviso("Fase %d concluída!" % (self.fase + 1),
                                "Prepare-se para a próxima caverna...")
        elif self.estado == "vitoria":
            self.desenhar_aviso("Vitória!", "Você coletou todos os cristais!")
            self.botao_menu.desenhar()
        elif self.estado == "derrota":
            self.desenhar_aviso("Fim de jogo", "Os monstros da caverna "
                                "te pegaram...")
            self.botao_menu.desenhar()

    def desenhar_menu(self):
        self.decoracao.desenhar()
        screen.draw.text(TITLE, center=(WIDTH // 2, 210), fontsize=70,
                         color=COR_DESTAQUE, owidth=1.5, ocolor="black")
        self.botao_jogar.desenhar()
        self.botao_som.desenhar()
        self.botao_sair.desenhar()
        screen.draw.text("Setas/WASD: andar    ESC: menu",
                         center=(WIDTH // 2, 540), fontsize=26,
                         color=(170, 160, 180))

    def desenhar_partida(self):
        for imagem, posicao in self.blocos:
            screen.blit(imagem, posicao)
        for cristal in self.cristais:
            cristal.desenhar()
        for inimigo in self.inimigos:
            inimigo.desenhar()
        self.heroi.desenhar()
        self.desenhar_hud()

    def desenhar_hud(self):
        for i in range(self.heroi.vidas):
            screen.blit("coracao", (8 + i * 36, 2))
        coletados = self.total_cristais - len(self.cristais)
        screen.draw.text(
            "Fase %d/%d" % (self.fase + 1, len(FASES)),
            center=(WIDTH // 2, 20), fontsize=30, color=COR_TEXTO,
            owidth=1, ocolor="black")
        screen.draw.text(
            "Cristais: %d/%d" % (coletados, self.total_cristais),
            topright=(WIDTH - 10, 8), fontsize=30, color=COR_DESTAQUE,
            owidth=1, ocolor="black")

    def desenhar_aviso(self, titulo, subtitulo):
        caixa = Rect(0, 0, 520, 200)
        caixa.center = (WIDTH // 2, HEIGHT // 2 - 30)
        screen.draw.filled_rect(caixa, (30, 24, 40))
        screen.draw.rect(caixa, COR_DESTAQUE)
        screen.draw.text(titulo, center=(WIDTH // 2, caixa.top + 55),
                         fontsize=56, color=COR_DESTAQUE)
        screen.draw.text(subtitulo, center=(WIDTH // 2, caixa.top + 115),
                         fontsize=30, color=COR_TEXTO)

    # ----- entrada -----
    def mouse_movido(self, pos):
        for botao in (self.botao_jogar, self.botao_som,
                      self.botao_sair, self.botao_menu):
            botao.atualizar_hover(pos)

    def mouse_clicado(self, pos):
        if self.estado == "menu":
            if self.botao_jogar.foi_clicado(pos):
                self.tocar("clique")
                self.novo_jogo()
            elif self.botao_som.foi_clicado(pos):
                self.alternar_som()
                self.tocar("clique")
            elif self.botao_sair.foi_clicado(pos):
                exit()
        elif self.estado in ("vitoria", "derrota"):
            if self.botao_menu.foi_clicado(pos):
                self.tocar("clique")
                self.estado = "menu"

    def tecla_pressionada(self, tecla):
        if tecla == keys.ESCAPE and self.estado != "menu":
            self.estado = "menu"


jogo = Jogo()


# ---------------------------------------------------------------------------
# Funcoes chamadas pelo Pygame Zero
# ---------------------------------------------------------------------------
def update():
    jogo.atualizar()


def draw():
    jogo.desenhar()


def on_mouse_move(pos):
    jogo.mouse_movido(pos)


def on_mouse_down(pos):
    jogo.mouse_clicado(pos)


def on_key_down(key):
    jogo.tecla_pressionada(key)


jogo.iniciar_musica()
pgzrun.go()
