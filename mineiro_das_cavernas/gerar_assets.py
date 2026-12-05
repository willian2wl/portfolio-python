"""Gera todas as imagens (PNG) e sons (WAV) do jogo Mineiro das Cavernas.

Usa apenas a biblioteca padrao do Python (struct, zlib, wave, math, random),
entao todos os recursos do jogo sao originais e criados por codigo.

Uso:  py gerar_assets.py
"""

import math
import os
import random
import struct
import wave
import zlib

PASTA = os.path.dirname(os.path.abspath(__file__))
PASTA_IMAGENS = os.path.join(PASTA, "images")
PASTA_SONS = os.path.join(PASTA, "sounds")

ESCALA = 5          # cada "pixel" vira um bloco 5x5 -> sprites 40x40
TAXA = 22050        # taxa de amostragem dos sons

# ---------------------------------------------------------------------------
# Paleta de cores (RGBA). "." = transparente
# ---------------------------------------------------------------------------
PALETA = {
    ".": (0, 0, 0, 0),
    "Y": (247, 196, 48, 255),    # capacete
    "L": (255, 255, 210, 255),   # lanterna
    "S": (232, 180, 140, 255),   # pele
    "s": (196, 140, 104, 255),   # pele sombra (piscar)
    "E": (40, 30, 40, 255),      # olhos
    "B": (52, 110, 200, 255),    # camisa
    "D": (92, 64, 44, 255),      # calca
    "K": (30, 30, 36, 255),      # botas
    "G": (90, 200, 90, 255),     # slime
    "g": (160, 240, 150, 255),   # brilho do slime
    "h": (50, 140, 60, 255),     # sombra do slime
    "P": (120, 70, 160, 255),    # morcego
    "p": (80, 40, 110, 255),     # morcego sombra
    "R": (255, 70, 70, 255),     # olhos vermelhos
    "C": (80, 220, 240, 255),    # cristal
    "c": (40, 150, 190, 255),    # cristal sombra
    "W": (255, 255, 255, 255),   # brilho
    "H": (230, 50, 70, 255),     # coracao
}

# ---------------------------------------------------------------------------
# Desenhos 8x8 de cada quadro de animacao
# ---------------------------------------------------------------------------
HEROI_CABECA = [".YYYYYY.", "YYYYYYLY", ".SSSSSS."]
HEROI_OLHOS = ".SSESSE."
HEROI_PISCA = ".SSsSSs."

HEROI = {
    "heroi_parado_0": HEROI_CABECA + [HEROI_OLHOS, ".BBBBBB.", "SBBBBBBS",
                                      ".DDDDDD.", ".KK..KK."],
    "heroi_parado_1": HEROI_CABECA + [HEROI_PISCA, ".BBBBBB.", "SBBBBBBS",
                                      ".DDDDDD.", ".KK..KK."],
    "heroi_andando_0": HEROI_CABECA + [HEROI_OLHOS, ".BBBBBB.", "SBBBBBBS",
                                       ".DDDDDD.", ".KK..KK."],
    "heroi_andando_1": HEROI_CABECA + [HEROI_OLHOS, ".BBBBBB.", "SBBBBBB.",
                                       ".DD..DD.", "KK....KK"],
    "heroi_andando_2": HEROI_CABECA + [HEROI_OLHOS, ".BBBBBB.", "SBBBBBBS",
                                       ".DDDDDD.", ".KK..KK."],
    "heroi_andando_3": HEROI_CABECA + [HEROI_OLHOS, ".BBBBBB.", ".BBBBBBS",
                                       "..DDDD..", "..KKKK.."],
}

SLIME = {
    "slime_parado_0": ["........", "..gGGG..", ".gGGGGG.", "GGEGGEGG",
                       "GGEGGEGG", "GGGGGGGG", "hGGGGGGh", ".hhhhhh."],
    "slime_parado_1": ["........", "........", "..gGGG..", ".gGEGEGG",
                       "GGGEGEGG", "GGGGGGGG", "hGGGGGGh", "hhhhhhhh"],
    "slime_andando_0": ["..gGGG..", ".gGGGGG.", ".GEGGEG.", ".GEGGEG.",
                        ".GGGGGG.", ".hGGGGh.", "..hhhh..", "........"],
    "slime_andando_1": ["........", "........", ".gGGGGG.", "GGEGGEGG",
                        "GGGGGGGG", "GGGGGGGG", "hGGGGGGh", "hhhhhhhh"],
}

MORCEGO = {
    "morcego_parado_0": ["...pp...", "..pPPp..", "..PRRP..", "..PPPP..",
                         "..pPPp..", "...pp...", "........", "........"],
    "morcego_parado_1": ["...pp...", "..pPPp..", "..PppP..", "..PPPP..",
                         "..pPPp..", "...pp...", "........", "........"],
    "morcego_voando_0": ["P......P", "PP....PP", "pPP..PPp", ".PPPPPP.",
                         "..PRRP..", "...PP...", "........", "........"],
    "morcego_voando_1": ["........", "........", "...PP...", ".pPRRPp.",
                         "PPPPPPPP", "PP.PP.PP", "p......p", "........"],
}

CRISTAL = {
    "cristal_0": ["...CC...", "..CCWC..", ".CCCCWC.", "CCCCCCCC",
                  ".cCCCCc.", "..cCCc..", "...cc...", "........"],
    "cristal_1": ["...CC...", "..CCCC..", ".CWCCCC.", "CCCCCCCC",
                  ".cCCWCc.", "..cCCc..", "...cc...", "........"],
}

CORACAO = {
    "coracao": [".HH.HH..", "HHHHHHH.", "HHHHHHH.", ".HHHHH..",
                "..HHH...", "...H....", "........", "........"],
}


# ---------------------------------------------------------------------------
# Escrita de PNG sem bibliotecas externas
# ---------------------------------------------------------------------------
def salvar_png(caminho, largura, altura, pixels):
    """pixels: lista de linhas, cada linha uma lista de tuplas RGBA."""
    bruto = b""
    for linha in pixels:
        bruto += b"\x00" + b"".join(struct.pack("4B", *p) for p in linha)

    def bloco(tipo, dados):
        corpo = tipo + dados
        crc = zlib.crc32(corpo) & 0xFFFFFFFF
        return struct.pack(">I", len(dados)) + corpo + struct.pack(">I", crc)

    cabecalho = struct.pack(">IIBBBBB", largura, altura, 8, 6, 0, 0, 0)
    with open(caminho, "wb") as arquivo:
        arquivo.write(b"\x89PNG\r\n\x1a\n")
        arquivo.write(bloco(b"IHDR", cabecalho))
        arquivo.write(bloco(b"IDAT", zlib.compress(bruto, 9)))
        arquivo.write(bloco(b"IEND", b""))


def desenho_para_pixels(desenho, espelhar=False):
    pixels = []
    for linha in desenho:
        if espelhar:
            linha = linha[::-1]
        linha_px = []
        for char in linha:
            linha_px.extend([PALETA[char]] * ESCALA)
        for _ in range(ESCALA):
            pixels.append(list(linha_px))
    return pixels


def salvar_sprite(nome, desenho, espelhar=False):
    pixels = desenho_para_pixels(desenho, espelhar)
    caminho = os.path.join(PASTA_IMAGENS, nome + ".png")
    salvar_png(caminho, len(pixels[0]), len(pixels), pixels)


def gerar_bloco(nome, base, variacao, borda, semente):
    """Gera um bloco 40x40 com textura de pedra (estilo pixel art)."""
    gerador = random.Random(semente)
    tam = 8
    grade = []
    for y in range(tam):
        linha = []
        for x in range(tam):
            v = gerador.randint(-variacao, variacao)
            cor = tuple(max(0, min(255, c + v)) for c in base) + (255,)
            if x == tam - 1 or y == tam - 1:
                cor = borda + (255,)
            linha.append(cor)
        grade.append(linha)
    pixels = []
    for linha in grade:
        linha_px = []
        for cor in linha:
            linha_px.extend([cor] * ESCALA)
        for _ in range(ESCALA):
            pixels.append(list(linha_px))
    salvar_png(os.path.join(PASTA_IMAGENS, nome + ".png"), 40, 40, pixels)


def gerar_imagens():
    os.makedirs(PASTA_IMAGENS, exist_ok=True)
    for nome, desenho in HEROI.items():
        salvar_sprite(nome + "_dir", desenho)
        salvar_sprite(nome + "_esq", desenho, espelhar=True)
    for grupo in (SLIME, MORCEGO, CRISTAL, CORACAO):
        for nome, desenho in grupo.items():
            salvar_sprite(nome, desenho)
    gerar_bloco("parede", (110, 110, 120), 18, (70, 70, 80), 1)
    gerar_bloco("chao", (52, 44, 40), 6, (44, 37, 34), 2)


# ---------------------------------------------------------------------------
# Sons (WAV 16 bits mono)
# ---------------------------------------------------------------------------
def onda_quadrada(freq, t):
    return 1.0 if math.sin(2 * math.pi * freq * t) >= 0 else -1.0


def tom(freq, duracao, volume=0.3, forma="quadrada"):
    amostras = []
    total = int(TAXA * duracao)
    for i in range(total):
        t = i / TAXA
        envelope = min(1.0, i / 200) * (1 - i / total)
        if freq <= 0:
            valor = 0.0
        elif forma == "quadrada":
            valor = onda_quadrada(freq, t)
        elif forma == "triangulo":
            valor = 2 / math.pi * math.asin(math.sin(2 * math.pi * freq * t))
        else:
            valor = random.uniform(-1, 1)
        amostras.append(valor * volume * envelope)
    return amostras


def deslizar(freq_ini, freq_fim, duracao, volume=0.3):
    amostras = []
    total = int(TAXA * duracao)
    fase = 0.0
    for i in range(total):
        freq = freq_ini + (freq_fim - freq_ini) * i / total
        fase += 2 * math.pi * freq / TAXA
        valor = 1.0 if math.sin(fase) >= 0 else -1.0
        amostras.append(valor * volume * (1 - i / total))
    return amostras


def salvar_wav(nome, amostras):
    os.makedirs(PASTA_SONS, exist_ok=True)
    caminho = os.path.join(PASTA_SONS, nome + ".wav")
    with wave.open(caminho, "wb") as arquivo:
        arquivo.setnchannels(1)
        arquivo.setsampwidth(2)
        arquivo.setframerate(TAXA)
        dados = b"".join(
            struct.pack("<h", int(max(-1, min(1, a)) * 32767))
            for a in amostras
        )
        arquivo.writeframes(dados)


def nota(n):
    """Frequencia de uma nota MIDI (69 = La 440 Hz)."""
    return 440.0 * 2 ** ((n - 69) / 12)


def gerar_musica():
    """Musica de fundo em loop: melodia + baixo, estilo chiptune."""
    melodia = [64, 67, 71, 67, 64, 67, 72, 71, 69, 72, 76, 72, 71, 67, 64, 0,
               62, 66, 69, 66, 62, 66, 71, 69, 67, 71, 74, 71, 69, 66, 62, 0]
    baixo = [40, 40, 45, 45, 38, 38, 43, 43]
    duracao_nota = 0.22
    faixa_melodia = []
    for n in melodia:
        freq = nota(n) if n else 0
        faixa_melodia += tom(freq, duracao_nota, 0.12, "quadrada")
    faixa_baixo = []
    for n in baixo:
        faixa_baixo += tom(nota(n), duracao_nota * 4, 0.22, "triangulo")
    tamanho = min(len(faixa_melodia), len(faixa_baixo))
    musica = [faixa_melodia[i] + faixa_baixo[i] for i in range(tamanho)]
    salvar_wav("musica", musica * 2)


def gerar_sons():
    random.seed(7)
    salvar_wav("cristal", tom(nota(84), 0.06) + tom(nota(91), 0.12))
    salvar_wav("dano", deslizar(400, 80, 0.3, 0.35))
    salvar_wav("clique", tom(nota(79), 0.05, 0.25))
    salvar_wav("fase", tom(nota(72), 0.1) + tom(nota(76), 0.1)
               + tom(nota(79), 0.1) + tom(nota(84), 0.3))
    salvar_wav("derrota", tom(nota(67), 0.2) + tom(nota(63), 0.2)
               + tom(nota(60), 0.5))
    gerar_musica()


if __name__ == "__main__":
    gerar_imagens()
    gerar_sons()
    print("Imagens e sons gerados com sucesso!")
