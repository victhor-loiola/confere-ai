# Efeitos sonoros do jogo.
import os

import pygame

NOMES_DOS_SONS = ("acerto", "erro", "verificacao", "nivel")


def carregar_sons(pasta):
    """Carrega os efeitos sonoros da pasta em um dicionário {nome: som}.

    Se o computador não tiver saída de som ou algum arquivo faltar,
    retorna um dicionário vazio e o jogo continua funcionando sem som.
    """
    sons = {}
    try:
        pygame.mixer.init()
        for nome in NOMES_DOS_SONS:
            som = pygame.mixer.Sound(os.path.join(pasta, nome + ".wav"))
            som.set_volume(0.5)
            sons[nome] = som
    except (pygame.error, FileNotFoundError):
        return {}
    return sons


def tocar_som(sons, nome):
    """Toca o som pelo nome, se ele tiver sido carregado."""
    if nome in sons:
        sons[nome].play()
