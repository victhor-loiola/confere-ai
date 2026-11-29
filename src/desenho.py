# Tudo o que é desenhado na tela: menu, partida, pausa e tela final.
import pygame

from src.config import (
    LARGURA_TELA,
    ALTURA_TELA,
    TITULO_JOGO,
    BRANCO,
    PRETO,
    CINZA,
    CINZA_ESCURO,
    FUNDO,
    AZUL,
    VERDE,
    VERMELHO,
    AMARELO,
    MAX_VERIFICACOES,
    META_PONTOS,
    ALTURA_HUD,
    TAMANHO_RANKING,
)
from src.funcoes import (
    confianca_baixa,
    texto_rotulo_ia,
    calcular_taxa_acerto,
    quebrar_texto,
)

MAX_LINHAS_POST = 3
ALTURA_LINHA_POST = 19
ALTURA_FAIXA_ROTULO = 26


# ======================================================================
# Utilitários
# ======================================================================
def carregar_fontes():
    """Cria as fontes usadas no jogo (fonte padrão do Pygame)."""
    return {
        "titulo_grande": pygame.font.Font(None, 96),
        "titulo": pygame.font.Font(None, 64),
        "hud": pygame.font.Font(None, 28),
        "texto": pygame.font.Font(None, 28),
        "mensagem": pygame.font.Font(None, 26),
        "rotulo": pygame.font.Font(None, 22),
        "post": pygame.font.Font(None, 21),
        "ajuda": pygame.font.Font(None, 20),
    }


def desenhar_texto(tela, texto, fonte, cor, x, y, alinhamento="esquerda"):
    """Escreve um texto na tela.

    alinhamento: "esquerda" (x é o início), "centro" (x é o meio) ou "direita" (x é o fim).
    """
    imagem = fonte.render(texto, True, cor)
    if alinhamento == "centro":
        x = x - imagem.get_width() // 2
    elif alinhamento == "direita":
        x = x - imagem.get_width()
    tela.blit(imagem, (x, y))


def desenhar_camada_escura(tela, opacidade):
    """Escurece a tela inteira (usado na pausa e na tela final)."""
    camada = pygame.Surface((LARGURA_TELA, ALTURA_TELA), pygame.SRCALPHA)
    camada.fill((0, 0, 0, opacidade))
    tela.blit(camada, (0, 0))


def desenhar_ajuda(tela, fontes, texto):
    """Mostra os controles no rodapé."""
    desenhar_texto(tela, texto, fontes["ajuda"], CINZA, LARGURA_TELA // 2, ALTURA_TELA - 22, "centro")


def desenhar_ranking(tela, fontes, ranking, x, y, largura, posicao_destacada):
    """Desenha a lista de melhores partidas. A posição destacada aparece em amarelo."""
    if len(ranking) == 0:
        desenhar_texto(tela, "Ainda não há partidas no ranking.", fontes["rotulo"], CINZA, x + largura // 2, y, "centro")
        return

    for indice, (nome, pontos) in enumerate(ranking[:TAMANHO_RANKING]):
        posicao = indice + 1
        if posicao == posicao_destacada:
            cor = AMARELO
        else:
            cor = BRANCO
        linha_y = y + indice * 24
        desenhar_texto(tela, f"{posicao}. {nome}", fontes["rotulo"], cor, x, linha_y)
        desenhar_texto(tela, str(pontos), fontes["rotulo"], cor, x + largura, linha_y, "direita")


# ======================================================================
# Menu inicial
# ======================================================================
def desenhar_menu(tela, estado, fontes, agora):
    """Tela inicial: explicação do tema, campo para o nome e ranking."""
    tela.fill(FUNDO)
    centro = LARGURA_TELA // 2

    desenhar_texto(tela, TITULO_JOGO, fontes["titulo_grande"], AZUL, centro, 45, "centro")
    desenhar_texto(tela, "Um jogo sobre usar a IA com senso crítico", fontes["texto"], CINZA, centro, 120, "centro")

    explicacao = [
        "Posts caem na tela e um assistente de IA diz se cada um é REAL ou FALSO.",
        "Mas a IA erra, principalmente quando a confiança é baixa (rótulo com '?').",
        "Pegue os posts reais com o SEU FEED e deixe os falsos caírem.",
        "Na dúvida, clique no post para conferir a fonte. As verificações são limitadas!",
    ]
    for indice, linha in enumerate(explicacao):
        desenhar_texto(tela, linha, fontes["mensagem"], BRANCO, centro, 172 + indice * 28, "centro")

    desenhar_texto(tela, "Digite seu nome e aperte ENTER para começar", fontes["texto"], AMARELO, centro, 305, "centro")

    caixa = pygame.Rect(0, 0, 300, 40)
    caixa.centerx = centro
    caixa.y = 335
    pygame.draw.rect(tela, CINZA_ESCURO, caixa, border_radius=6)
    pygame.draw.rect(tela, AZUL, caixa, 2, border_radius=6)

    texto_nome = estado["nome"]
    if (agora // 500) % 2 == 0:  # cursor piscando a cada meio segundo
        texto_nome = texto_nome + "_"
    desenhar_texto(tela, texto_nome, fontes["texto"], BRANCO, caixa.x + 12, caixa.y + 11)

    desenhar_texto(tela, "MELHORES PARTIDAS", fontes["rotulo"], CINZA, centro, 410, "centro")
    desenhar_ranking(tela, fontes, estado["ranking"], centro - 140, 438, 280, 0)

    desenhar_ajuda(tela, fontes, "ENTER: começar   |   ESC: sair")


# ======================================================================
# Partida
# ======================================================================
def desenhar_post(tela, post, fontes):
    """Desenha o cartão do post com o texto e o rótulo da IA (ou o resultado da verificação)."""
    rect = post["rect"]
    pygame.draw.rect(tela, BRANCO, rect, border_radius=8)

    def largura_do_trecho(trecho):
        return fontes["post"].size(trecho)[0]

    linhas = quebrar_texto(post["texto"], rect.width - 20, largura_do_trecho)
    for indice, linha in enumerate(linhas[:MAX_LINHAS_POST]):
        desenhar_texto(tela, linha, fontes["post"], PRETO, rect.x + 10, rect.y + 8 + indice * ALTURA_LINHA_POST)

    faixa = pygame.Rect(rect.x, rect.bottom - ALTURA_FAIXA_ROTULO, rect.width, ALTURA_FAIXA_ROTULO)

    if post["verificado"]:
        if post["real"]:
            cor, texto = VERDE, "CONFERIDO: REAL"
        else:
            cor, texto = VERMELHO, "CONFERIDO: FALSO"
        pygame.draw.rect(tela, cor, faixa, border_bottom_left_radius=8, border_bottom_right_radius=8)
        pygame.draw.rect(tela, cor, rect, 4, border_radius=8)
        desenhar_texto(tela, texto, fontes["rotulo"], BRANCO, faixa.centerx, faixa.y + 6, "centro")
    else:
        if confianca_baixa(post["confianca"]):
            cor_texto = AMARELO
        elif post["rotulo_ia"]:
            cor_texto = VERDE
        else:
            cor_texto = VERMELHO
        pygame.draw.rect(tela, CINZA_ESCURO, faixa, border_bottom_left_radius=8, border_bottom_right_radius=8)
        pygame.draw.rect(tela, CINZA, rect, 2, border_radius=8)
        texto = texto_rotulo_ia(post["rotulo_ia"], post["confianca"])
        desenhar_texto(tela, texto, fontes["rotulo"], cor_texto, faixa.centerx, faixa.y + 6, "centro")


def desenhar_jogador(tela, jogador, fontes):
    """Desenha o feed do jogador."""
    rect = jogador["rect"]
    pygame.draw.rect(tela, AZUL, rect, border_radius=6)
    desenhar_texto(tela, "SEU FEED", fontes["rotulo"], BRANCO, rect.centerx, rect.y + 5, "centro")


def desenhar_hud(tela, estado, fontes):
    """Desenha o placar no topo da tela."""
    pygame.draw.rect(tela, CINZA_ESCURO, (0, 0, LARGURA_TELA, ALTURA_HUD))
    pygame.draw.line(tela, FUNDO, (0, 38), (LARGURA_TELA, 38), 2)
    recorde = max(estado["recorde"], estado["pontos"])
    desenhar_texto(tela, f"Pontos: {estado['pontos']}/{META_PONTOS}", fontes["hud"], BRANCO, 12, 10)
    desenhar_texto(tela, f"Vidas: {estado['vidas']}", fontes["hud"], BRANCO, 195, 10)
    desenhar_texto(tela, f"Verificações: {estado['verificacoes']}/{MAX_VERIFICACOES}", fontes["hud"], BRANCO, 305, 10)
    desenhar_texto(tela, f"Nível: {estado['nivel']}", fontes["hud"], AMARELO, 510, 10)
    desenhar_texto(tela, f"Recorde: {recorde}", fontes["hud"], BRANCO, LARGURA_TELA - 12, 10, "direita")


def desenhar_mensagem(tela, estado, fontes, agora):
    """Desenha, na 2ª linha do placar, o resultado da última ação (ou uma dica)."""
    if agora < estado["mensagem_ate_ms"] and estado["mensagem"] != "":
        texto, cor = estado["mensagem"], estado["cor_mensagem"]
    else:
        texto, cor = "Dica: rótulo com '?' = IA com pouca confiança. Vale verificar!", CINZA
    desenhar_texto(tela, texto, fontes["mensagem"], cor, LARGURA_TELA // 2, 48, "centro")


def desenhar_partida(tela, estado, fontes, agora):
    """Desenha a cena da partida: posts, feed, placar e mensagens."""
    tela.fill(FUNDO)
    desenhar_ajuda(tela, fontes, "Setas/A-D: mover  |  Clique ou ESPAÇO: verificar  |  P: pausar  |  ESC: menu")

    for post in estado["posts"]:
        desenhar_post(tela, post, fontes)

    desenhar_jogador(tela, estado["jogador"], fontes)
    desenhar_hud(tela, estado, fontes)
    desenhar_mensagem(tela, estado, fontes, agora)


# ======================================================================
# Pausa e tela final
# ======================================================================
def desenhar_pausa(tela, fontes):
    """Escurece a partida e mostra os controles da pausa."""
    desenhar_camada_escura(tela, 170)
    centro = LARGURA_TELA // 2
    desenhar_texto(tela, "PAUSADO", fontes["titulo"], BRANCO, centro, 230, "centro")
    desenhar_texto(tela, "P: continuar    |    ESC: voltar ao menu", fontes["texto"], AMARELO, centro, 300, "centro")


def desenhar_tela_final(tela, estado, fontes):
    """Desenha o resumo da partida e o ranking por cima do jogo."""
    desenhar_camada_escura(tela, 240)
    centro = LARGURA_TELA // 2

    if estado["situacao"] == "vitoria":
        titulo, cor = "VOCÊ VENCEU!", VERDE
        subtitulo = "Seu feed ficou confiável."
    else:
        titulo, cor = "FIM DE JOGO", VERMELHO
        subtitulo = "Posts falsos demais chegaram ao seu feed."

    desenhar_texto(tela, titulo, fontes["titulo"], cor, centro, 40, "centro")
    desenhar_texto(tela, subtitulo, fontes["texto"], BRANCO, centro, 100, "centro")

    # Coluna da esquerda: resumo da partida
    estatisticas = estado["estatisticas"]
    desenhar_texto(tela, "SUA PARTIDA", fontes["rotulo"], CINZA, 80, 150)
    resumo = [
        f"Jogador: {estado['nome']}",
        f"Pontos: {estado['pontos']}   (recorde: {estado['recorde']})",
        f"Nível alcançado: {estado['nivel']}",
        f"Verificações usadas: {estatisticas['verificacoes_usadas']}",
        f"Falsos barrados: {estatisticas['falsos_barrados']}",
        f"Falsos compartilhados: {estatisticas['falsos_compartilhados']}",
    ]
    for indice, linha in enumerate(resumo):
        desenhar_texto(tela, linha, fontes["mensagem"], BRANCO, 80, 178 + indice * 27)

    # Coluna da direita: ranking
    desenhar_texto(tela, "RANKING", fontes["rotulo"], CINZA, 470, 150)
    desenhar_ranking(tela, fontes, estado["ranking"], 470, 180, 250, estado["posicao_ranking"])
    if estado["posicao_ranking"] > 0:
        linha_y = 180 + min(len(estado["ranking"]), TAMANHO_RANKING) * 24 + 12
        desenhar_texto(tela, f"Você ficou em {estado['posicao_ranking']}º lugar!", fontes["rotulo"], AMARELO, 470, linha_y)

    # Conclusão: desempenho da IA e mensagem do tema
    taxa = calcular_taxa_acerto(estatisticas["ia_acertos"], estatisticas["ia_total"])
    desenhar_texto(
        tela,
        f"O assistente de IA acertou {estatisticas['ia_acertos']} de {estatisticas['ia_total']} rótulos ({taxa}%).",
        fontes["texto"], BRANCO, centro, 375, "centro",
    )
    desenhar_texto(tela, "A IA ajuda, mas quem confere a fonte é você.", fontes["texto"], AZUL, centro, 410, "centro")

    desenhar_texto(tela, "R: jogar de novo    |    ENTER ou ESC: menu", fontes["texto"], AMARELO, centro, 470, "centro")


# ======================================================================
# Função principal de desenho
# ======================================================================
def desenhar(tela, estado, fontes, agora):
    """Desenha um quadro completo de acordo com a tela atual."""
    if estado["tela"] == "menu":
        desenhar_menu(tela, estado, fontes, agora)
    else:
        desenhar_partida(tela, estado, fontes, agora)
        if estado["tela"] == "pausa":
            desenhar_pausa(tela, fontes)
        elif estado["tela"] == "fim":
            desenhar_tela_final(tela, estado, fontes)

    pygame.display.flip()


def atualizar_titulo(estado):
    """Mostra as informações principais também no título da janela."""
    if estado["tela"] == "menu":
        pygame.display.set_caption(TITULO_JOGO)
    else:
        pygame.display.set_caption(
            f"{TITULO_JOGO} | {estado['nome']} | Pontos: {estado['pontos']} | "
            f"Vidas: {estado['vidas']} | Nível: {estado['nivel']}"
        )
