# Loop principal do jogo "Confere Aí!": estado, eventos e regras de cada tela.
# O desenho fica em src/desenho.py e os sons em src/sons.py.
import random

import pygame

from src.config import (
    LARGURA_TELA,
    ALTURA_TELA,
    FPS,
    TITULO_JOGO,
    VERDE,
    VERMELHO,
    AMARELO,
    VIDAS_INICIAIS,
    VERIFICACOES_INICIAIS,
    META_PONTOS,
    PONTOS_PARA_BONUS,
    VELOCIDADE_JOGADOR,
    LARGURA_JOGADOR,
    ALTURA_JOGADOR,
    LARGURA_POST,
    ALTURA_POST,
    COLUNAS_POSTS,
    ALTURA_HUD,
    DURACAO_MENSAGEM,
    TAMANHO_RANKING,
    CAMINHO_RECORDE,
    CAMINHO_POSTS,
    CAMINHO_RANKING,
    PASTA_SONS,
)
from src.funcoes import (
    calcular_pontos,
    tomar_dano,
    jogador_perdeu,
    jogador_venceu,
    limitar_valor,
    verificar_colisao,
    classificar_post,
    ia_acertou,
    resultado_post_pego,
    resultado_post_perdido,
    usar_verificacao,
    aplicar_bonus_verificacao,
    colunas_disponiveis,
    calcular_nivel,
    parametros_do_nivel,
    adicionar_letra_ao_nome,
    limpar_nome,
    adicionar_ao_ranking,
    posicao_no_ranking,
)
from src.dados import (
    salvar_recorde,
    carregar_recorde,
    carregar_posts,
    carregar_ranking,
    salvar_ranking,
)
from src.desenho import carregar_fontes, desenhar, atualizar_titulo
from src.sons import carregar_sons, tocar_som


# ======================================================================
# Criação do estado do jogo
# ======================================================================
def criar_jogador():
    """Cria o 'feed' do jogador: a barra azul no rodapé que recebe os posts."""
    x = (LARGURA_TELA - LARGURA_JOGADOR) // 2
    y = ALTURA_TELA - ALTURA_JOGADOR - 36
    return {"rect": pygame.Rect(x, y, LARGURA_JOGADOR, ALTURA_JOGADOR)}


def criar_estado(banco_posts, recorde, ranking, nome, agora):
    """Monta o dicionário com tudo o que muda durante o jogo.

    O jogo começa na tela "menu"; as outras telas são "jogo", "pausa" e "fim".
    """
    return {
        "tela": "menu",
        "nome": nome,
        "ranking": ranking,
        "posicao_ranking": 0,
        "jogador": criar_jogador(),
        "posts": [],
        "banco_posts": banco_posts,
        "pontos": 0,
        "vidas": VIDAS_INICIAIS,
        "verificacoes": VERIFICACOES_INICIAIS,
        "proximo_bonus": PONTOS_PARA_BONUS,
        "nivel": 1,
        "recorde": recorde,
        # Começa "atrasado" para o primeiro post aparecer logo no início.
        "ultimo_post_ms": agora - parametros_do_nivel(1)["intervalo"],
        "ultima_coluna": None,
        "pausa_inicio_ms": 0,
        "mensagem": "",
        "cor_mensagem": VERDE,
        "mensagem_ate_ms": 0,
        "situacao": "jogando",  # "jogando", "vitoria" ou "derrota"
        "estatisticas": {
            "ia_acertos": 0,
            "ia_total": 0,
            "verificacoes_usadas": 0,
            "falsos_barrados": 0,
            "falsos_compartilhados": 0,
        },
    }


def nova_partida(estado, agora):
    """Começa uma partida nova, mantendo nome, recorde e ranking."""
    nome = limpar_nome(estado["nome"])
    novo = criar_estado(estado["banco_posts"], estado["recorde"], estado["ranking"], nome, agora)
    novo["tela"] = "jogo"
    mostrar_mensagem(novo, "Pegue os posts REAIS e deixe os FALSOS caírem!", VERDE, agora)
    return novo


def criar_post(banco_posts, coluna, textos_na_tela, parametros):
    """Sorteia um post do banco e pede ao 'assistente de IA' um rótulo para ele."""
    # Evita mostrar dois posts iguais ao mesmo tempo.
    candidatos = []
    for modelo in banco_posts:
        if modelo["texto"] not in textos_na_tela:
            candidatos.append(modelo)
    if len(candidatos) == 0:
        candidatos = banco_posts

    modelo = random.choice(candidatos)
    dica = modelo.get("dica", "")
    if dica == "":
        dica = "confira a fonte antes de compartilhar"
    confianca = random.uniform(parametros["confianca_minima"], parametros["confianca_maxima"])
    rotulo_ia = classificar_post(modelo["real"], confianca, random.random())

    return {
        "texto": modelo["texto"],
        "dica": dica,                    # sinal que explica se o post é confiável
        "real": modelo["real"],          # verdade (o jogador não vê)
        "rotulo_ia": rotulo_ia,          # o que a IA diz (pode estar errado)
        "confianca": confianca,
        "verificado": False,
        # Nasce escondido atrás do placar e vai descendo.
        "y": float(ALTURA_HUD - ALTURA_POST),  # guarda casas decimais da queda
        "rect": pygame.Rect(coluna, ALTURA_HUD - ALTURA_POST, LARGURA_POST, ALTURA_POST),
    }


def mostrar_mensagem(estado, texto, cor, agora):
    """Mostra uma mensagem temporária no placar."""
    estado["mensagem"] = texto
    estado["cor_mensagem"] = cor
    estado["mensagem_ate_ms"] = agora + DURACAO_MENSAGEM


# ======================================================================
# Eventos (teclado e mouse) de cada tela
# ======================================================================
def processar_eventos(estado, agora, sons):
    """Trata os eventos da janela. Retorna "sair", "iniciar", "menu" ou None."""
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            return "sair"

        if estado["tela"] == "menu":
            acao = eventos_menu(estado, evento)
        elif estado["tela"] == "jogo":
            acao = eventos_jogo(estado, evento, agora, sons)
        elif estado["tela"] == "pausa":
            acao = eventos_pausa(estado, evento, agora)
        else:
            acao = eventos_fim(evento)

        if acao is not None:
            return acao

    return None


def eventos_menu(estado, evento):
    """Menu: digitar o nome, ENTER para começar e ESC para sair."""
    if evento.type != pygame.KEYDOWN:
        return None

    if evento.key == pygame.K_ESCAPE:
        return "sair"
    if evento.key == pygame.K_RETURN or evento.key == pygame.K_KP_ENTER:
        return "iniciar"
    if evento.key == pygame.K_BACKSPACE:
        estado["nome"] = estado["nome"][:-1]
    else:
        estado["nome"] = adicionar_letra_ao_nome(estado["nome"], evento.unicode)
    return None


def eventos_jogo(estado, evento, agora, sons):
    """Partida: verificar posts, pausar e voltar ao menu."""
    if evento.type == pygame.KEYDOWN:
        if evento.key == pygame.K_ESCAPE:
            return "menu"
        if evento.key == pygame.K_p:
            estado["tela"] = "pausa"
            estado["pausa_inicio_ms"] = agora
        if evento.key == pygame.K_SPACE:
            post = post_mais_proximo_do_feed(estado["posts"])
            if post is not None:
                verificar_post(estado, post, agora, sons)

    if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
        # Cliques no placar são ignorados (ali os posts ainda estão escondidos).
        if evento.pos[1] > ALTURA_HUD:
            post = post_na_posicao(estado["posts"], evento.pos)
            if post is not None:
                verificar_post(estado, post, agora, sons)

    return None


def eventos_pausa(estado, evento, agora):
    """Pausa: P continua, ESC volta ao menu."""
    if evento.type == pygame.KEYDOWN:
        if evento.key == pygame.K_p:
            # Empurra o relógio dos posts para frente o tempo que ficou pausado.
            estado["ultimo_post_ms"] += agora - estado["pausa_inicio_ms"]
            estado["tela"] = "jogo"
        elif evento.key == pygame.K_ESCAPE:
            return "menu"
    return None


def eventos_fim(evento):
    """Tela final: R joga de novo, ENTER ou ESC voltam ao menu."""
    if evento.type == pygame.KEYDOWN:
        if evento.key == pygame.K_r:
            return "iniciar"
        if evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_ESCAPE):
            return "menu"
    return None


# ======================================================================
# Regras da partida
# ======================================================================
def mover_jogador(jogador, teclas):
    """Move o feed para os lados com as setas ou A/D, sem sair da tela."""
    if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
        jogador["rect"].x -= VELOCIDADE_JOGADOR
    if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
        jogador["rect"].x += VELOCIDADE_JOGADOR

    jogador["rect"].x = limitar_valor(jogador["rect"].x, 0, LARGURA_TELA - jogador["rect"].width)


def post_na_posicao(posts, posicao):
    """Retorna o post que está embaixo do clique do mouse (ou None)."""
    # Percorre de trás para frente para pegar o post desenhado por cima.
    for post in reversed(posts):
        if post["rect"].collidepoint(posicao):
            return post
    return None


def post_mais_proximo_do_feed(posts):
    """Retorna o post ainda não verificado que está mais perto do feed (ou None)."""
    escolhido = None
    for post in posts:
        if not post["verificado"]:
            if escolhido is None or post["rect"].bottom > escolhido["rect"].bottom:
                escolhido = post
    return escolhido


def verificar_post(estado, post, agora, sons):
    """Gasta uma verificação para revelar se o post é real ou falso, com a dica do porquê."""
    if post["verificado"]:
        return

    verificacoes, conseguiu = usar_verificacao(estado["verificacoes"])
    estado["verificacoes"] = verificacoes

    if not conseguiu:
        mostrar_mensagem(estado, f"Sem verificações! Ganhe +1 a cada {PONTOS_PARA_BONUS} pontos.", AMARELO, agora)
        return

    post["verificado"] = True
    estado["estatisticas"]["verificacoes_usadas"] += 1
    tocar_som(sons, "verificacao")

    if post["real"]:
        texto, cor = "Conferido: REAL", VERDE
    else:
        texto, cor = "Conferido: FALSO", VERMELHO

    if post["dica"] != "":
        texto = texto + " (" + post["dica"] + ")"
    if not ia_acertou(post["real"], post["rotulo_ia"]):
        texto = texto + ". A IA errou!"

    mostrar_mensagem(estado, texto, cor, agora)


def atualizar_posts(estado, agora, sons):
    """Cria novos posts, faz os posts caírem e resolve os que chegaram ao fim."""
    parametros = parametros_do_nivel(estado["nivel"])

    if agora - estado["ultimo_post_ms"] >= parametros["intervalo"]:
        colunas = colunas_disponiveis(COLUNAS_POSTS, estado["ultima_coluna"])
        coluna = random.choice(colunas)

        textos_na_tela = []
        for post in estado["posts"]:
            textos_na_tela.append(post["texto"])

        estado["posts"].append(criar_post(estado["banco_posts"], coluna, textos_na_tela, parametros))
        estado["ultima_coluna"] = coluna
        estado["ultimo_post_ms"] = agora

    posts_restantes = []
    for post in estado["posts"]:
        post["y"] += parametros["velocidade"]
        post["rect"].y = int(post["y"])

        if verificar_colisao(estado["jogador"]["rect"], post["rect"]):
            resolver_post(estado, post, True, agora, sons)
        elif post["rect"].top > ALTURA_TELA:
            resolver_post(estado, post, False, agora, sons)
        else:
            posts_restantes.append(post)

    estado["posts"] = posts_restantes


def resolver_post(estado, post, foi_pego, agora, sons):
    """Aplica pontos, vidas, nível e estatísticas quando um post sai do jogo."""
    if foi_pego:
        pontos, dano = resultado_post_pego(post["real"])
    else:
        pontos, dano = resultado_post_perdido(post["real"])

    estado["pontos"] = calcular_pontos(estado["pontos"], pontos)
    estado["vidas"] = tomar_dano(estado["vidas"], dano)

    estatisticas = estado["estatisticas"]
    estatisticas["ia_total"] += 1
    ia_certa = ia_acertou(post["real"], post["rotulo_ia"])
    if ia_certa:
        estatisticas["ia_acertos"] += 1

    # Decisão certa: pegou um real ou deixou um falso cair.
    decisao_certa = foi_pego == post["real"]

    if foi_pego and post["real"]:
        texto, cor = f"+{pontos} Post real no seu feed!", VERDE
    elif not foi_pego and not post["real"]:
        texto, cor = f"+{pontos} Post falso barrado!", VERDE
        estatisticas["falsos_barrados"] += 1
    elif foi_pego:
        texto, cor = f"-1 vida! Era falso: {post['dica']}", VERMELHO
        estatisticas["falsos_compartilhados"] += 1
    else:
        texto, cor = f"{pontos} pontos. Era real: {post['dica']}", AMARELO

    if decisao_certa and not ia_certa and not post["verificado"]:
        texto = texto + " A IA tinha errado!"

    if decisao_certa:
        tocar_som(sons, "acerto")
    else:
        tocar_som(sons, "erro")

    verificacoes_antes = estado["verificacoes"]
    estado["verificacoes"], estado["proximo_bonus"] = aplicar_bonus_verificacao(
        estado["pontos"], estado["proximo_bonus"], estado["verificacoes"]
    )
    if estado["verificacoes"] > verificacoes_antes:
        texto = texto + " +1 verificação!"

    # O nível só sobe (perder pontos não faz o jogo ficar mais fácil).
    novo_nivel = calcular_nivel(estado["pontos"])
    if novo_nivel > estado["nivel"]:
        estado["nivel"] = novo_nivel
        texto = f"NÍVEL {novo_nivel}! Posts mais rápidos e IA menos confiável."
        cor = AMARELO
        if estado["verificacoes"] > verificacoes_antes:
            texto = texto + " +1 verificação!"
        tocar_som(sons, "nivel")

    mostrar_mensagem(estado, texto, cor, agora)


def verificar_fim(estado, sons):
    """Confere vitória/derrota; no fim da partida salva recorde e ranking."""
    if jogador_perdeu(estado["vidas"]):
        estado["situacao"] = "derrota"
        tocar_som(sons, "erro")
    elif jogador_venceu(estado["pontos"], META_PONTOS):
        estado["situacao"] = "vitoria"
        tocar_som(sons, "nivel")
    else:
        return

    estado["tela"] = "fim"

    if estado["pontos"] > estado["recorde"]:
        estado["recorde"] = estado["pontos"]
        salvar_recorde(CAMINHO_RECORDE, estado["recorde"])

    estado["ranking"] = adicionar_ao_ranking(estado["ranking"], estado["nome"], estado["pontos"], TAMANHO_RANKING)
    estado["posicao_ranking"] = posicao_no_ranking(estado["ranking"], estado["nome"], estado["pontos"])
    salvar_ranking(CAMINHO_RANKING, estado["ranking"])


# ======================================================================
# Função principal
# ======================================================================
def executar_jogo():
    """Executa o loop principal: trata eventos, atualiza a tela atual e desenha."""
    pygame.init()

    tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
    pygame.display.set_caption(TITULO_JOGO)
    relogio = pygame.time.Clock()
    fontes = carregar_fontes()
    sons = carregar_sons(PASTA_SONS)

    estado = criar_estado(
        carregar_posts(CAMINHO_POSTS),
        carregar_recorde(CAMINHO_RECORDE),
        carregar_ranking(CAMINHO_RANKING),
        "",
        pygame.time.get_ticks(),
    )

    # Loop principal: processa entrada, atualiza estado e renderiza a cena.
    rodando = True
    while rodando:
        relogio.tick(FPS)
        agora = pygame.time.get_ticks()

        acao = processar_eventos(estado, agora, sons)
        if acao == "sair":
            rodando = False
        elif acao == "iniciar":
            estado = nova_partida(estado, agora)
        elif acao == "menu":
            estado["tela"] = "menu"

        if estado["tela"] == "jogo":
            mover_jogador(estado["jogador"], pygame.key.get_pressed())
            atualizar_posts(estado, agora, sons)
            verificar_fim(estado, sons)

        atualizar_titulo(estado)
        desenhar(tela, estado, fontes, agora)

    pygame.quit()
