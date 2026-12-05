"""Gera as imagens (PNG) e sons (WAV) do jogo Prova Surpresa.

Usa apenas a biblioteca padrao do Python, entao todos os recursos
do jogo sao originais e criados por codigo.

Uso:  py gerar_assets.py
"""

import math
import os
import struct
import wave
import zlib

PASTA = os.path.dirname(os.path.abspath(__file__))
PASTA_IMAGENS = os.path.join(PASTA, "images")
PASTA_SONS = os.path.join(PASTA, "sounds")

ESCALA = 7          # cada "pixel" do desenho vira um bloco 7x7
TAXA = 22050        # taxa de amostragem dos sons

# Cores comuns a todos os professores ("." = transparente)
PALETA_BASE = {
    ".": (0, 0, 0, 0),
    "O": (90, 40, 60, 255),      # contorno
    "S": (250, 214, 170, 255),   # pele
    "s": (226, 170, 130, 255),   # pele sombra (nariz)
    "G": (90, 40, 60, 255),      # armacao do oculos
    "W": (255, 250, 235, 255),   # lente
    "E": (90, 40, 60, 255),      # olho
    "M": (200, 80, 90, 255),     # boca
    "C": (255, 250, 235, 255),   # gola
    "B": (130, 190, 240, 255),   # gota de suor
}

# Cores que mudam de um professor para outro: cabelo (H/h) e roupa (T/t)
PROFESSORES = {
    "prof1": {"H": (180, 80, 70), "h": (140, 60, 60),
              "T": (224, 96, 104), "t": (190, 70, 85), "barba": False},
    "prof2": {"H": (170, 165, 175), "h": (130, 125, 140),
              "T": (90, 160, 150), "t": (60, 120, 115), "barba": False},
    "prof3": {"H": (70, 50, 60), "h": (50, 35, 45),
              "T": (130, 90, 160), "t": (95, 65, 125), "barba": True},
}

# Desenho base 20x18. As linhas 5, 7, 11 e 12 mudam com a expressao.
BASE = [
    "......OOOOOOOO......",
    "....OOHHHHHHHHOO....",
    "...OHHHHHHHHHHHHO...",
    "..OHHHhHHHHHHhHHHO..",
    "..OHHSSSSSSSSSSHHO..",
    "..OHSSSSSSSSSSSSHO..",   # 5  sobrancelhas / suor
    "..OSGGGGSSSSGGGGSO..",
    "..OSGWEGSGGSGWEGSO..",   # 7  olhos
    "..OSGGGGSSSSGGGGSO..",
    "..OSSSSSSssSSSSSSO..",
    "...OSSSSSSSSSSSSO...",
    "...OSSSSMMMMSSSSO...",   # 11 boca
    "....OSSSSSSSSSSO....",   # 12 boca
    ".....OOSSSSSSOO.....",
    "...OOTTTCSSCTTTOO...",
    "..OTTTTTTCCTTTTTTO..",
    ".OTTTTTTTTTTTTTTTTO.",
    ".OTTTtTTTTTTTTtTTTO.",
]

EXPRESSOES = {
    "normal": {},
    "piscando": {7: "..OSGWWGSGGSGWWGSO.."},
    "dor": {5: "..OHSSSSSSSSSSSBHO..",
            7: "..OSGEWGSGGSGWEGSO..",
            11: "...OSSSSSMMSSSSSO...",
            12: "....OSSSSMMSSSSO...."},
    "bravo": {5: "..OHSOOSSSSSSOOSHO..",
              11: "...OSSSMSSSSMSSSO...",
              12: "....OSSSMMMMSSSO...."},
}


def montar_desenho(expressao, barba):
    linhas = list(BASE)
    for indice, linha in EXPRESSOES[expressao].items():
        linhas[indice] = linha
    if barba:
        linha = linhas[11]
        linhas[11] = linha[:4] + "h" + linha[5:15] + "h" + linha[16:]
        linhas[12] = linhas[12].replace("S", "h")
        linhas[13] = linhas[13].replace("S", "h")
    for linha in linhas:
        assert len(linha) == 20, linha
    return linhas


# ---------------------------------------------------------------------------
# PNG sem bibliotecas externas
# ---------------------------------------------------------------------------
def salvar_png(caminho, pixels):
    altura = len(pixels)
    largura = len(pixels[0])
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


def salvar_sprite(nome, desenho, paleta):
    pixels = []
    for linha in desenho:
        linha_px = []
        for char in linha:
            linha_px.extend([paleta[char]] * ESCALA)
        for _ in range(ESCALA):
            pixels.append(list(linha_px))
    salvar_png(os.path.join(PASTA_IMAGENS, nome + ".png"), pixels)


def gerar_imagens():
    os.makedirs(PASTA_IMAGENS, exist_ok=True)
    for nome, cores in PROFESSORES.items():
        paleta = dict(PALETA_BASE)
        for chave in "HhTt":
            paleta[chave] = cores[chave] + (255,)
        for expressao in EXPRESSOES:
            desenho = montar_desenho(expressao, cores["barba"])
            salvar_sprite(nome + "_" + expressao, desenho, paleta)


# ---------------------------------------------------------------------------
# Sons (WAV 16 bits mono)
# ---------------------------------------------------------------------------
def nota(n):
    """Frequencia de uma nota MIDI (69 = La 440 Hz)."""
    return 440.0 * 2 ** ((n - 69) / 12)


def tom(freq, duracao, volume=0.3, forma="quadrada"):
    amostras = []
    total = int(TAXA * duracao)
    for i in range(total):
        t = i / TAXA
        envelope = min(1.0, i / 200) * (1 - i / total)
        if freq <= 0:
            valor = 0.0
        elif forma == "quadrada":
            valor = 1.0 if math.sin(2 * math.pi * freq * t) >= 0 else -1.0
        else:
            valor = 2 / math.pi * math.asin(math.sin(2 * math.pi * freq * t))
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
    with wave.open(os.path.join(PASTA_SONS, nome + ".wav"), "wb") as arq:
        arq.setnchannels(1)
        arq.setsampwidth(2)
        arq.setframerate(TAXA)
        arq.writeframes(b"".join(
            struct.pack("<h", int(max(-1, min(1, a)) * 32767))
            for a in amostras))


def gerar_musica():
    """Musica calma de sala de aula, em loop."""
    melodia = [72, 0, 76, 79, 77, 0, 74, 0, 71, 0, 74, 77, 76, 0, 72, 0,
               69, 0, 72, 76, 74, 0, 71, 0, 67, 0, 71, 74, 72, 0, 0, 0]
    baixo = [48, 53, 50, 55, 45, 50, 43, 48]
    duracao = 0.25
    faixa_melodia = []
    for n in melodia:
        faixa_melodia += tom(nota(n) if n else 0, duracao, 0.10, "triangulo")
    faixa_baixo = []
    for n in baixo:
        faixa_baixo += tom(nota(n), duracao * 4, 0.18, "triangulo")
    tamanho = min(len(faixa_melodia), len(faixa_baixo))
    musica = [faixa_melodia[i] + faixa_baixo[i] for i in range(tamanho)]
    salvar_wav("musica", musica * 2)


def gerar_sons():
    salvar_wav("tecla", tom(nota(88), 0.03, 0.15))
    salvar_wav("clique", tom(nota(79), 0.05, 0.25))
    salvar_wav("acerto", tom(nota(72), 0.07) + tom(nota(76), 0.07)
               + tom(nota(79), 0.07) + tom(nota(84), 0.2))
    salvar_wav("erro", deslizar(300, 90, 0.35, 0.3))
    salvar_wav("vitoria", tom(nota(72), 0.12) + tom(nota(72), 0.12)
               + tom(nota(79), 0.12) + tom(nota(84), 0.45))
    salvar_wav("derrota", tom(nota(67), 0.22) + tom(nota(64), 0.22)
               + tom(nota(60), 0.6))
    gerar_musica()


if __name__ == "__main__":
    gerar_imagens()
    gerar_sons()
    print("Imagens e sons gerados com sucesso!")
