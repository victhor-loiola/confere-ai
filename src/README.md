# Código-fonte (`src`)

Esta pasta contém os módulos principais do jogo.

## Arquivos

- `jogo.py`: estado do jogo, eventos de cada tela, regras da partida e loop principal.
- `desenho.py`: desenho do menu, da partida, da pausa e da tela final.
- `sons.py`: carregamento e reprodução dos efeitos sonoros.
- `config.py`: constantes globais (tela, cores, regras, níveis, caminhos, FPS).
- `funcoes.py`: funções de regra e lógica, sem Pygame (testadas em `tests/`).
- `dados.py`: leitura e gravação de dados (recorde, ranking e banco de posts).
- `sprites.py`: carregamento e recorte de spritesheet (mantido do template, não usado).

## Dica de evolução

Quando o projeto crescer, mantenha módulos pequenos e separados por responsabilidade.
