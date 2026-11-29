# Confere Aí!

Projeto final da disciplina de Introdução a Algoritmos (PUC Minas, 2026/2), desenvolvido com Python e Pygame a partir do template oficial da disciplina.

**Tema:** IA no Cotidiano e Uso Responsável, com foco em **confiabilidade de sistemas inteligentes** e **conteúdos reais e artificiais**.

## Integrantes do grupo

- Victhor Guilherme Santos Loiola
- Pietro Lage Gomes Fernandes
- Júlia

## Descrição do jogo

Posts de uma rede social caem do topo da tela. Um **assistente de IA** coloca em cada post um rótulo ("IA: REAL 92%" ou "IA: FALSO? 58%"), mas ele **pode errar**, principalmente quando a confiança é baixa. O jogador controla o **SEU FEED**, uma barra no rodapé: encostar em um post significa compartilhá-lo, e deixá-lo cair significa barrá-lo. Nos casos duvidosos, o jogador pode gastar uma **verificação** para conferir a fonte; o jogo então revela se o post é real ou falso e mostra o sinal que denuncia isso (por exemplo, "banco nunca pede senha" ou "defeito típico de imagem gerada por IA").

A ideia é mostrar, na própria jogabilidade, que a IA ajuda, mas o resultado precisa ser analisado com senso crítico antes de compartilhar. No fim da partida, o jogo mostra quantas vezes o assistente de IA acertou.

## Objetivo do jogador

Chegar a **150 pontos** montando um feed confiável, sem perder as 3 vidas.

## Regras do jogo

- O jogador começa com 3 vidas e 3 verificações (máximo de 5).
- Post **real** no feed: +10 pontos. Post **falso** barrado (caiu): +5 pontos.
- Post **falso** no feed: −1 vida. Post **real** que caiu: −5 pontos.
- Clicar em um post (ou ESPAÇO) gasta 1 verificação e revela a verdade, com a dica do porquê.
- O rótulo da IA acerta com a probabilidade da confiança mostrada. Rótulos abaixo de 70% aparecem em amarelo, com "?".
- A cada 50 pontos o jogador ganha +1 verificação e **sobe de nível** (são 3 níveis): os posts caem mais rápido, aparecem com mais frequência e a IA fica menos confiável.
- Vitória: 150 pontos. Derrota: 0 vidas.
- No fim aparece um resumo da partida, o desempenho da IA e o ranking com as 5 melhores partidas.

## Telas

- **Menu inicial:** explica o tema e as regras, recebe o nome do jogador e mostra o ranking.
- **Partida:** placar (pontos, vidas, verificações, nível e recorde), mensagens de resultado e dicas.
- **Pausa:** congela a partida.
- **Tela final:** vitória ou derrota, resumo da partida, acerto da IA e ranking (com a posição do jogador destacada).

## Controles

| Tela | Tecla | Ação |
|---|---|---|
| Menu | Letras / Backspace | Digitar / apagar o nome |
| Menu | ENTER | Começar a partida |
| Menu | ESC | Sair do jogo |
| Partida | Setas ← → ou A / D | Mover o feed |
| Partida | Clique do mouse em um post | Verificar aquele post |
| Partida | ESPAÇO | Verificar o post mais próximo do feed |
| Partida | P | Pausar / continuar |
| Partida e pausa | ESC | Voltar ao menu |
| Tela final | R | Jogar de novo |
| Tela final | ENTER ou ESC | Voltar ao menu |

## Estrutura do projeto

- `main.py`: ponto de entrada da aplicação.
- `src/config.py`: constantes de tela, cores, regras, níveis e caminhos de arquivos.
- `src/funcoes.py`: regras do jogo sem Pygame (pontos, vidas, IA simulada, verificações, níveis, nome e ranking). São as funções testadas.
- `src/dados.py`: leitura e gravação de arquivos (recorde, ranking e banco de posts).
- `src/jogo.py`: estado do jogo, eventos de cada tela, regras da partida e loop principal.
- `src/desenho.py`: desenho do menu, da partida, da pausa e da tela final.
- `src/sons.py`: carregamento e reprodução dos efeitos sonoros (o jogo funciona sem som se o computador não tiver saída de áudio).
- `src/sprites.py`: recorte de spritesheet (mantido do template; não usado, pois os elementos são desenhados com formas e texto).
- `assets/sons/`: efeitos sonoros (`acerto`, `erro`, `verificacao`, `nivel`).
- `data/posts.txt`: banco de posts lido pelo jogo, no formato `tipo;texto;dica`.
- `data/ranking.txt`: as 5 melhores partidas (`nome;pontos`).
- `data/recorde.txt`: melhor pontuação.
- `tests/`: testes unitários com `pytest`.
- `docs/proposta.MD`: proposta do jogo e histórico de atualizações.

## Conceitos da disciplina aplicados

- **Variáveis, condicionais e laços:** regras de pontos, vidas e níveis; loop principal; percorrer posts e ranking.
- **Funções e modularização:** cada arquivo de `src/` tem uma responsabilidade; as regras ficam em funções pequenas e sem Pygame para poderem ser testadas.
- **Listas, dicionários e tuplas:** posts na tela (lista de dicionários), estado do jogo (dicionário), ranking (lista de tuplas `(nome, pontos)`), níveis (tupla de dicionários), cores e colunas (tuplas).
- **Arquivos:** leitura do banco de posts; leitura e gravação do recorde e do ranking, com tratamento de arquivo inexistente ou linha inválida.
- **Documentação e testes:** docstrings em todas as funções e 62 testes com `pytest`.

## Como usamos o template

Mantivemos a estrutura de pastas e arquivos do template (`main.py`, `src/`, `assets/`, `data/`, `tests/`, `docs/`) e as funções originais de `funcoes.py` e `dados.py`, que foram ampliadas. O loop de `jogo.py` foi reescrito para o nosso jogo, e o desenho e os sons foram separados em `desenho.py` e `sons.py`.

## Como executar o projeto

```bash
git clone https://github.com/victhor-loiola/confere-ai.git
cd confere-ai
pip install -r requirements.txt
python main.py
```

## Como executar os testes

```bash
python -m pytest
```

## Divisão do trabalho na entrega final

- **Victhor:** regras do jogo, níveis de dificuldade e lógica do ranking (`src/config.py`, `src/funcoes.py`) e testes das regras (`tests/test_logica.py`).
- **Júlia:** arquivos do jogo (`src/dados.py`, banco de posts com dicas em `data/posts.txt`, ranking em arquivo), testes de arquivos (`tests/test_dados.py`) e documentação (`README.md`, `docs/proposta.MD`).
- **Pietro:** telas, loop do jogo e sons (`src/jogo.py`, `src/desenho.py`, `src/sons.py`, `assets/sons/`).

## Histórico de entregas

- **Entrega 1:** proposta do jogo em `docs/proposta.MD`.
- **Entrega 2 (22/11/2026):** versão parcial executável: feed, posts com rótulo da IA, verificação, pontos, vidas, vitória/derrota, recorde e testes.
- **Entrega 3 (final):** tela inicial com nome, ranking em arquivo, dificuldade progressiva em 3 níveis, pausa, dicas que explicam cada post, efeitos sonoros, tela final com ranking e novos testes.

## Recursos externos

- [Pygame](https://www.pygame.org/) (licença LGPL) e [pytest](https://pytest.org/) (licença MIT).
- Template oficial da disciplina: [IntroAlgs_pygame_template](https://github.com/ICEI-PUC-Minas-PPL-CDIA/IntroAlgs_pygame_template).
- Fonte padrão do Pygame (FreeSansBold, distribuída com o Pygame).
- Efeitos sonoros: tons simples gerados por código para este projeto (ondas senoidais em WAV); nenhum áudio de terceiros.
- Os posts do jogo são fictícios.
