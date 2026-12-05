# Prova Surpresa 📝

Jogo de adivinhação em formato de **duelo contra chefes**, feito em **Python + Pygame Zero**.

Cada professor pensa em um número. Acerte para tirar vida dele. Se errar,
você recebe uma dica (maior/menor + quente/frio) e o professor te ataca com
um dano fixo. Vença antes que ele te reprove!

## Os professores

| Professor | Intervalo | Dano dele por erro | Seu dano por acerto |
|---|---|---|---|
| Profª Marta (Matemática) | 1 a 10 | 1 | 4 |
| Prof. Valdo (Física) | 1 a 20 | 1 | 5 |
| Diretor Bóris (Prova Final) | 1 a 40 | 2 | 10 |

Você e cada professor começam com 10 de vida.

## Dicas

- **É MAIOR / É MENOR**: para que lado o número está.
- **Pelando / Quente / Morno / Frio**: o quão perto você chegou
  (proporcional ao tamanho do intervalo).

## Controles

- Digite o número no teclado e aperte **ENTER** (ou clique em **Chutar!**)
- **BACKSPACE** ou o botão **Apagar** para corrigir
- **ESC** volta ao menu

## Como rodar

```bash
pip install pgzero
python main.py
```

## O que tem no projeto

- Menu com botões clicáveis (Jogar, Som on/off, Sair)
- Música de fundo e efeitos sonoros
- Professores animados: respiram, piscam, tremem quando levam dano
  e ficam bravos quando atacam
- Barras de vida, números de dano flutuantes e tela piscando ao levar dano
- Professores definidos como dados (dicionários), fácil de criar novos chefes
- Imagens e sons gerados por código em `gerar_assets.py` (pixel art com
  troca de paleta: o mesmo desenho vira 3 professores diferentes)
