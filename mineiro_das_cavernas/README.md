# Mineiro das Cavernas ⛏️💎

Jogo 2D top-down feito em **Python + Pygame Zero**.
Ajude o mineiro a coletar todos os cristais de 3 cavernas sem ser pego pelos
slimes e morcegos que vigiam o lugar.

## Como jogar

| Tecla          | Ação              |
|----------------|-------------------|
| Setas / WASD   | Andar             |
| ESC            | Voltar ao menu    |

- Colete todos os cristais da fase para avançar.
- Você tem 3 vidas. Ao ser atingido, fica invencível por alguns instantes.
- Complete as 3 cavernas para vencer!

## Como rodar

```bash
pip install pgzero
python main.py
```

> No Python 3.13+ o `pygame` pode não ter versão pronta para instalar.
> Nesse caso use: `pip install pygame-ce` e depois `pip install --no-deps pgzero`.

## O que tem no projeto

- **Menu principal** com botões clicáveis: Começar, Som Ligado/Desligado e Sair.
- **Música de fundo** em loop e efeitos sonoros (cristal, dano, clique, fase, derrota).
- **Animação de sprites**: herói e inimigos têm animação parado (respirando/piscando)
  e em movimento; o herói vira para a esquerda/direita.
- **Inimigos com território**: cada inimigo sorteia destinos dentro da sua área,
  anda até lá, para um pouco e escolhe outro. Slimes respeitam as paredes,
  morcegos voam por cima delas.
- **Orientação a objetos**: classes `Animacao`, `Botao`, `Heroi`, `Inimigo`
  (com subclasses `Slime` e `Morcego`), `Cristal` e `Jogo`.
- **Fases em texto**: os mapas são desenhados com caracteres em `FASES`,
  fáceis de editar e criar novos níveis.
- Usa apenas `pgzero`, `math` e `random`.

## Recursos (imagens e sons)

Todas as imagens e sons foram **criados por código** em `gerar_assets.py`
(pixel art desenhada com texto e sons gerados com ondas quadradas), usando só
a biblioteca padrão do Python. Para gerar de novo:

```bash
python gerar_assets.py
```

## Estrutura

```
mineiro_das_cavernas/
├── main.py            # o jogo
├── gerar_assets.py    # gera images/ e sounds/
├── images/            # sprites 40x40
└── sounds/            # efeitos e música (.wav)
```
