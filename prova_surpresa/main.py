"""Prova Surpresa - duelo de adivinhacao contra professores (Pygame Zero).

Cada professor pensa em um numero. Acertar tira vida dele; errar faz o
professor te atacar com um dano fixo. Ganhe antes que ele te reprove!

Controles: digite o numero no teclado, ENTER para chutar,
BACKSPACE para apagar. Tambem da para usar os botoes com o mouse.
Como rodar: py main.py   (ou: pgzrun main.py)
"""

import random

import pgzrun
from pgzero.builtins import Actor, Rect, keys, sounds

WIDTH = 800
HEIGHT = 480
TITLE = "Prova Surpresa"

LARANJA = (244, 164, 112)
CREME = (253, 246, 222)
CREME_ESCURO = (241, 229, 200)
MARROM = (110, 52, 70)
ROSA = (224, 96, 104)
ROSA_CLARO = (240, 150, 136)
VERDE = (96, 168, 110)

VIDA_JOGADOR = 10

# Cada professor e um "chefe" com regras diferentes
PROFESSORES = [
    {
        "imagem": "prof1", "nome": "Profª Marta", "placa": "MARTA",
        "materia": "Matemática", "maximo": 10, "vida": 10,
        "dano": 1, "seu_dano": 4,
        "intro": "Aquecimento! Pensei num número de 1 a 10.",
        "provocacoes": ["Errou! Mas não desista, viu?",
                        "Quase... ou não. Tente de novo!",
                        "Hmm, faltou estudar a tabuada?"],
        "dor": ["Ai! Sorte de principiante...",
                "Acertou! Ok, vou pensar em outro."],
        "derrotado": "Parabéns, você passou na minha matéria!",
        "venceu": "Reprovado! Te vejo na recuperação.",
    },
    {
        "imagem": "prof2", "nome": "Prof. Valdo", "placa": "VALDO",
        "materia": "Física", "maximo": 20, "vida": 10,
        "dano": 1, "seu_dano": 5,
        "intro": "A física é exata. Meu número vai de 1 a 20.",
        "provocacoes": ["Errado! Calcule melhor a trajetória.",
                        "Sua resposta tem atrito demais!",
                        "Negativo. A gravidade está contra você."],
        "dor": ["Impossível! Bom, novo experimento...",
                "Acertou?! Recalculando..."],
        "derrotado": "Incrível... você está aprovado em Física!",
        "venceu": "Reprovado! As leis da física são implacáveis.",
    },
    {
        "imagem": "prof3", "nome": "Diretor Bóris", "placa": "BÓRIS",
        "materia": "Prova Final", "maximo": 40, "vida": 10,
        "dano": 2, "seu_dano": 10,
        "intro": "Prova final. De 1 a 40. Cada erro custa caro!",
        "provocacoes": ["Errou. Eu não tenho paciência.",
                        "Errado! Minha sala, depois da aula.",
                        "Hah! Nem perto do que eu queria."],
        "dor": ["Hmpf."],
        "derrotado": "Inacreditável. Você está APROVADO!",
        "venceu": "REPROVADO! Ano que vem tem mais.",
    },
]


def classificar_distancia(diferenca, maximo):
    """Diz se o chute foi perto ou longe, proporcional ao intervalo."""
    proporcao = diferenca / maximo
    if proporcao <= 0.1:
        return "Pelando!", (214, 60, 60)
    if proporcao <= 0.2:
        return "Quente", (232, 128, 60)
    if proporcao <= 0.4:
        return "Morno", (196, 152, 50)
    return "Frio", (90, 140, 200)


# ---------------------------------------------------------------------------
# Interface
# ---------------------------------------------------------------------------
class Botao:
    def __init__(self, texto, rect, destaque=False):
        self.texto = texto
        self.rect = Rect(rect)
        self.destaque = destaque
        self.em_cima = False

    def desenhar(self):
        if self.destaque:
            fundo, cor_texto = ROSA, CREME
            if self.em_cima:
                fundo = ROSA_CLARO
        else:
            fundo, cor_texto = CREME_ESCURO, ROSA
            if self.em_cima:
                fundo = CREME
        screen.draw.filled_rect(self.rect, fundo)
        screen.draw.rect(self.rect, (200, 170, 150))
        screen.draw.text(self.texto, center=self.rect.center,
                         fontsize=36, color=cor_texto)

    def atualizar_hover(self, pos):
        self.em_cima = self.rect.collidepoint(pos)

    def foi_clicado(self, pos):
        return self.rect.collidepoint(pos)


class TextoFlutuante:
    """Numero de dano que sobe e some."""

    def __init__(self, texto, x, y, cor):
        self.texto = texto
        self.x = x
        self.y = y
        self.cor = cor
        self.tempo = 50

    def atualizar(self):
        self.y -= 0.8
        self.tempo -= 1

    def desenhar(self):
        screen.draw.text(self.texto, center=(self.x, self.y), fontsize=40,
                         color=self.cor, owidth=1.5, ocolor=CREME)


def desenhar_barra_vida(rotulo, vida, maximo, x, y, a_direita, tremor):
    """Barra de vida em blocos, como a de um RPG."""
    largura_bloco = 18
    espaco = 20
    if a_direita:
        inicio = x - maximo * espaco
        screen.draw.text(rotulo, topright=(inicio - 10, y - 2),
                         fontsize=30, color=MARROM)
    else:
        inicio = x + 90
        screen.draw.text(rotulo, topleft=(x, y - 2),
                         fontsize=30, color=MARROM)
    deslocamento = random.randint(-3, 3) if tremor else 0
    for i in range(maximo):
        bloco = Rect(inicio + i * espaco + deslocamento, y, largura_bloco, 22)
        cor = ROSA if i < vida else CREME_ESCURO
        screen.draw.filled_rect(bloco, cor)
        screen.draw.rect(bloco, MARROM)


# ---------------------------------------------------------------------------
# Professor (o "chefe")
# ---------------------------------------------------------------------------
class Professor:
    def __init__(self, dados):
        self.dados = dados
        self.vida = dados["vida"]
        self.ator = Actor(dados["imagem"] + "_normal",
                          anchor=("center", "bottom"))
        self.base = (165, 388)
        self.expressao = "normal"
        self.tempo_expressao = 0
        self.contador = 0
        self.numero_secreto = 0
        self.sortear_numero()

    def sortear_numero(self):
        self.numero_secreto = random.randint(1, self.dados["maximo"])

    def mostrar(self, expressao, duracao):
        self.expressao = expressao
        self.tempo_expressao = duracao

    def sentir_dor(self):
        self.mostrar("dor", 45)

    def atacar(self):
        self.mostrar("bravo", 40)

    def atualizar(self):
        self.contador += 1
        if self.tempo_expressao > 0:
            self.tempo_expressao -= 1
            if self.tempo_expressao == 0:
                self.expressao = "normal"

        imagem = self.expressao
        # piscar de vez em quando quando esta calmo
        if imagem == "normal" and self.contador % 170 < 8:
            imagem = "piscando"
        self.ator.image = self.dados["imagem"] + "_" + imagem

        x, y = self.base
        if self.expressao == "dor":
            x += random.randint(-4, 4)            # treme de dor
        elif self.expressao == "bravo":
            y -= 6                                # "pula" para atacar
        else:
            y += (self.contador // 20) % 2 * 2    # respirando
        self.ator.pos = (x, y)

    def desenhar(self, pensando):
        if pensando:
            sobe = (self.contador // 25) % 2 * 4
            screen.draw.text("?", center=(80, 250 - sobe), fontsize=64,
                             color=MARROM, owidth=1, ocolor=CREME)
        elif self.expressao == "bravo":
            screen.draw.text("!", center=(80, 250), fontsize=64,
                             color=ROSA, owidth=1, ocolor=CREME)
        self.ator.draw()
        desenhar_mesa(self.dados["placa"])


def desenhar_mesa(texto_placa):
    screen.draw.filled_rect(Rect(78, 392, 174, 90), ROSA)
    screen.draw.rect(Rect(78, 392, 174, 90), MARROM)
    tampo = Rect(66, 382, 198, 14)
    screen.draw.filled_rect(tampo, ROSA_CLARO)
    screen.draw.rect(tampo, MARROM)
    placa = Rect(112, 410, 106, 44)
    screen.draw.filled_rect(placa, CREME)
    screen.draw.rect(placa, MARROM)
    screen.draw.text(texto_placa, center=placa.center, fontsize=28,
                     color=ROSA)


# ---------------------------------------------------------------------------
# Jogo
# ---------------------------------------------------------------------------
class Jogo:
    PAINEL = Rect(40, 70, 720, 330)
    CAIXA = Rect(262, 150, 276, 120)

    def __init__(self):
        self.estado = "menu"   # menu, duelo, aprovado_prof, reprovado, fim
        self.som_ligado = True
        self.indice = 0
        self.professor = Professor(PROFESSORES[0])
        self.vida_jogador = VIDA_JOGADOR
        self.entrada = ""
        self.historico = []
        self.dica = None
        self.fala = ""
        self.flutuantes = []
        self.tremor = 0
        self.espera = 0
        self.proximo_estado = None

        coluna = [Rect(560, 128, 180, 54), Rect(560, 192, 180, 54),
                  Rect(560, 256, 180, 54)]
        self.botoes = {
            "menu": [Botao("Jogar", coluna[1], True),
                     Botao("", coluna[0]),
                     Botao("Sair", coluna[2])],
            "duelo": [Botao("Apagar", coluna[0]),
                      Botao("Chutar!", coluna[1], True),
                      Botao("Menu", coluna[2])],
            "aprovado_prof": [Botao("Próximo", coluna[1], True)],
            "reprovado": [Botao("De novo", coluna[1], True),
                          Botao("Menu", coluna[2])],
            "fim": [Botao("Menu", coluna[1], True)],
        }
        self.atualizar_texto_som()

    # ----- som -----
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
        self.botoes["menu"][1].texto = (
            "Som: on" if self.som_ligado else "Som: off")

    # ----- fluxo do duelo -----
    def comecar_professor(self, indice):
        self.indice = indice
        self.professor = Professor(PROFESSORES[indice])
        self.vida_jogador = VIDA_JOGADOR
        self.entrada = ""
        self.historico = []
        self.dica = None
        self.flutuantes = []
        self.fala = self.professor.dados["intro"]
        self.estado = "duelo"

    def erros_ate_reprovar(self):
        dano = self.professor.dados["dano"]
        return -(-self.vida_jogador // dano)    # divisao arredondada p/ cima

    def chutar(self):
        if not self.entrada or self.espera:
            return
        palpite = int(self.entrada)
        self.entrada = ""
        dados = self.professor.dados
        if palpite < 1 or palpite > dados["maximo"]:
            self.fala = "Só vale de 1 a %d, espertinho!" % dados["maximo"]
            return

        secreto = self.professor.numero_secreto
        if palpite == secreto:
            self.acertou()
            return

        # Errou: da a dica e o professor ataca
        direcao = "É MAIOR" if secreto > palpite else "É MENOR"
        temperatura, cor = classificar_distancia(abs(palpite - secreto),
                                                 dados["maximo"])
        self.dica = (direcao + "  ·  " + temperatura, cor)
        self.historico.append((palpite, secreto > palpite))

        self.vida_jogador = max(0, self.vida_jogador - dados["dano"])
        self.professor.atacar()
        self.tremor = 20
        self.flutuantes.append(
            TextoFlutuante("-%d" % dados["dano"], 210, 60, ROSA))
        self.tocar("erro")

        if self.vida_jogador == 0:
            self.fala = dados["venceu"]
            self.agendar("reprovado", "derrota")
        else:
            self.fala = random.choice(dados["provocacoes"])

    def acertou(self):
        dados = self.professor.dados
        self.professor.vida = max(0, self.professor.vida - dados["seu_dano"])
        self.professor.sentir_dor()
        self.flutuantes.append(
            TextoFlutuante("-%d" % dados["seu_dano"], 650, 60, ROSA))
        self.dica = ("ACERTOU! Era %d" % self.professor.numero_secreto,
                     VERDE)
        self.historico = []
        self.tocar("acerto")

        if self.professor.vida == 0:
            self.fala = dados["derrotado"]
            ultimo = self.indice == len(PROFESSORES) - 1
            self.agendar("fim" if ultimo else "aprovado_prof", "vitoria")
        else:
            self.fala = random.choice(dados["dor"])
            self.professor.sortear_numero()

    def agendar(self, estado, som):
        """Espera um pouco antes de mudar de tela, para ver a animacao."""
        self.espera = 70
        self.proximo_estado = (estado, som)

    # ----- loop -----
    def atualizar(self):
        self.professor.atualizar()
        for texto in list(self.flutuantes):
            texto.atualizar()
            if texto.tempo <= 0:
                self.flutuantes.remove(texto)
        if self.tremor > 0:
            self.tremor -= 1
        if self.espera > 0:
            self.espera -= 1
            if self.espera == 0:
                estado, som = self.proximo_estado
                self.estado = estado
                self.tocar(som)

    # ----- desenho -----
    def desenhar(self):
        screen.fill(LARANJA)
        if self.estado != "menu":
            self.desenhar_topo()
        self.desenhar_painel()
        for botao in self.botoes[self.estado]:
            botao.desenhar()
        mostrar_interrogacao = (self.estado in ("menu", "duelo")
                                and self.professor.expressao == "normal")
        self.professor.desenhar(mostrar_interrogacao)
        if self.estado == "menu":
            return
        rodape = "Professor %d de %d  ·  %s" % (
            self.indice + 1, len(PROFESSORES),
            self.professor.dados["materia"])
        screen.draw.text(rodape, bottomright=(760, 466), fontsize=28,
                         color=MARROM)
        for texto in self.flutuantes:
            texto.desenhar()
        if self.tremor and self.tremor % 6 < 3:
            for i in range(4):
                screen.draw.rect(Rect(i, i, WIDTH - 2 * i, HEIGHT - 2 * i),
                                 ROSA)

    def desenhar_topo(self):
        desenhar_barra_vida("VOCÊ", self.vida_jogador, VIDA_JOGADOR,
                            40, 22, False, self.tremor > 0)
        desenhar_barra_vida(self.professor.dados["nome"].upper(),
                            self.professor.vida,
                            self.professor.dados["vida"], 760, 22, True,
                            self.professor.expressao == "dor")

    def desenhar_painel(self):
        sombra = self.PAINEL.move(0, 6)
        screen.draw.filled_rect(sombra, MARROM)
        screen.draw.filled_rect(self.PAINEL, CREME)
        screen.draw.rect(self.PAINEL, ROSA)
        screen.draw.rect(self.PAINEL.inflate(-6, -6), ROSA_CLARO)

        if self.estado == "menu":
            self.desenhar_conteudo_menu()
        else:
            self.desenhar_conteudo_duelo()

    def desenhar_caixa(self):
        screen.draw.filled_rect(self.CAIXA.move(0, 6), ROSA_CLARO)
        screen.draw.filled_rect(self.CAIXA, CREME)
        screen.draw.rect(self.CAIXA, MARROM)

    def desenhar_conteudo_menu(self):
        screen.draw.text("PROVA SURPRESA", center=(400, 106), fontsize=50,
                         color=ROSA, owidth=1, ocolor=MARROM)
        self.desenhar_caixa()
        screen.draw.text(
            "Adivinhe o número\ndo professor antes\nque ele te reprove!",
            center=self.CAIXA.center, fontsize=30, color=MARROM,
            align="center")
        screen.draw.text("Digite o número + ENTER", center=(400, 310),
                         fontsize=26, color=ROSA)
        screen.draw.text("Perto = quente  ·  Longe = frio",
                         center=(400, 340), fontsize=26, color=ROSA)

    def desenhar_conteudo_duelo(self):
        screen.draw.text('"' + self.fala + '"', midtop=(400, 88),
                         fontsize=30, color=MARROM, width=680,
                         align="center")
        self.desenhar_caixa()
        maximo = self.professor.dados["maximo"]
        screen.draw.text("seu número (1 a %d)..." % maximo,
                         midtop=(self.CAIXA.centerx, self.CAIXA.top + 10),
                         fontsize=28, color=MARROM)

        if self.estado == "duelo":
            if self.entrada:
                numero, cor = self.entrada, ROSA
            else:
                numero, cor = "?" * len(str(maximo)), ROSA_CLARO
        elif self.estado == "reprovado":
            numero, cor = "F", ROSA
        else:
            numero, cor = "A+", VERDE
        screen.draw.text(numero, center=(self.CAIXA.centerx, 228),
                         fontsize=84, color=cor)

        if self.dica:
            texto, cor = self.dica
            etiqueta = Rect(0, 0, 276, 36)
            etiqueta.midtop = (self.CAIXA.centerx, 290)
            screen.draw.filled_rect(etiqueta, cor)
            screen.draw.text(texto, center=etiqueta.center, fontsize=28,
                             color=CREME)
        if self.historico:
            screen.draw.text(self.texto_historico(),
                             midtop=(self.CAIXA.centerx, 340),
                             fontsize=24, color=MARROM)
        if self.estado == "duelo":
            screen.draw.text(
                "Reprova em %d erros" % self.erros_ate_reprovar(),
                center=(650, 338), fontsize=24, color=MARROM)
            screen.draw.text(
                "Acerto = -%d vida" % self.professor.dados["seu_dano"],
                center=(650, 362), fontsize=24, color=MARROM)

    def texto_historico(self):
        """Ex.: 'Maior que: 3, 5  ·  Menor que: 9' (ultimos 3 de cada)."""
        maiores = [str(n) for n, e_maior in self.historico if e_maior]
        menores = [str(n) for n, e_maior in self.historico if not e_maior]
        partes = []
        if maiores:
            partes.append("Maior que: " + ", ".join(maiores[-3:]))
        if menores:
            partes.append("Menor que: " + ", ".join(menores[-3:]))
        return "  ·  ".join(partes)

    # ----- entrada -----
    def mouse_movido(self, pos):
        for botao in self.botoes[self.estado]:
            botao.atualizar_hover(pos)

    def mouse_clicado(self, pos):
        if self.espera:
            return
        for botao in self.botoes[self.estado]:
            if botao.foi_clicado(pos):
                self.tocar("clique")
                self.acao_do_botao(botao.texto)
                return

    def acao_do_botao(self, texto):
        if texto == "Jogar":
            self.comecar_professor(0)
        elif texto.startswith("Som"):
            self.alternar_som()
        elif texto == "Sair":
            exit()
        elif texto == "Apagar":
            self.entrada = self.entrada[:-1]
        elif texto == "Chutar!":
            self.chutar()
        elif texto == "Menu":
            self.voltar_ao_menu()
        elif texto == "Próximo":
            self.comecar_professor(self.indice + 1)
        elif texto == "De novo":
            self.comecar_professor(self.indice)

    def voltar_ao_menu(self):
        self.estado = "menu"
        self.professor = Professor(PROFESSORES[0])

    def tecla_pressionada(self, tecla, caractere):
        if self.estado != "duelo" or self.espera:
            return
        limite = len(str(self.professor.dados["maximo"]))
        if caractere and caractere.isdigit() and len(self.entrada) < limite:
            self.entrada += caractere
            self.tocar("tecla")
        elif tecla == keys.BACKSPACE:
            self.entrada = self.entrada[:-1]
        elif tecla in (keys.RETURN, keys.KP_ENTER):
            self.chutar()
        elif tecla == keys.ESCAPE:
            self.voltar_ao_menu()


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


def on_key_down(key, unicode):
    jogo.tecla_pressionada(key, unicode)


jogo.iniciar_musica()
pgzrun.go()
