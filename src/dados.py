# Leitura e gravação de arquivos do jogo (recorde, ranking e banco de posts).
from src.config import TAMANHO_RANKING
from src.funcoes import adicionar_ao_ranking

# Usados apenas se o arquivo data/posts.txt não existir ou estiver vazio.
POSTS_PADRAO = [
    {"texto": "Prefeitura divulga horários de vacinação no site oficial", "real": True,
     "dica": "fonte oficial identificada"},
    {"texto": "URGENTE: compartilhe antes que apaguem este vídeo!", "real": False,
     "dica": "pressão para compartilhar com pressa"},
]


def salvar_recorde(caminho_arquivo, pontuacao):
    """Salva a pontuação recorde em arquivo texto."""
    with open(caminho_arquivo, "w", encoding="utf-8") as arquivo:
        arquivo.write(str(pontuacao))


def carregar_recorde(caminho_arquivo):
    """Carrega o recorde salvo; retorna 0 se o arquivo não existir ou não tiver um número válido."""
    try:
        with open(caminho_arquivo, "r", encoding="utf-8") as arquivo:
            conteudo = arquivo.read().strip()

            if conteudo == "":
                return 0

            return int(conteudo)

    except (FileNotFoundError, ValueError):
        return 0


def interpretar_linha_post(linha):
    """Converte uma linha do arquivo de posts em dicionário.

    Formato esperado: tipo;texto;dica  (tipo é 'real' ou 'falso'; a dica é opcional
    e explica o sinal que mostra se o post é confiável ou não).
    Exemplo: falso;Banco pede sua senha por mensagem;banco nunca pede senha

    Retorna {"texto": ..., "real": True/False, "dica": ...} ou None se a linha
    estiver vazia, for comentário (#) ou tiver formato inválido.
    """
    linha = linha.strip()

    if linha == "" or linha.startswith("#"):
        return None

    partes = linha.split(";", 2)
    if len(partes) < 2:
        return None

    tipo = partes[0].strip().lower()
    texto = partes[1].strip()
    dica = ""
    if len(partes) == 3:
        dica = partes[2].strip()

    if texto == "" or tipo not in ("real", "falso"):
        return None

    return {"texto": texto, "real": tipo == "real", "dica": dica}


def carregar_posts(caminho_arquivo):
    """Lê o banco de posts do arquivo e retorna uma lista de dicionários.

    Linhas inválidas são ignoradas. Se o arquivo não existir ou não tiver
    nenhum post válido, retorna a lista POSTS_PADRAO.
    """
    posts = []

    try:
        with open(caminho_arquivo, "r", encoding="utf-8") as arquivo:
            for linha in arquivo:
                post = interpretar_linha_post(linha)
                if post is not None:
                    posts.append(post)
    except FileNotFoundError:
        return list(POSTS_PADRAO)

    if len(posts) == 0:
        return list(POSTS_PADRAO)

    return posts


def interpretar_linha_ranking(linha):
    """Converte uma linha 'nome;pontos' do ranking em tupla (nome, pontos).

    Retorna None se a linha estiver vazia ou com formato inválido.
    """
    partes = linha.strip().split(";")
    if len(partes) != 2:
        return None

    nome = partes[0].strip()
    try:
        pontos = int(partes[1])
    except ValueError:
        return None

    if nome == "":
        return None
    return (nome, pontos)


def carregar_ranking(caminho_arquivo):
    """Lê o ranking do arquivo e retorna uma lista de tuplas (nome, pontos), da maior para a menor.

    Retorna lista vazia se o arquivo não existir.
    """
    ranking = []
    try:
        with open(caminho_arquivo, "r", encoding="utf-8") as arquivo:
            for linha in arquivo:
                registro = interpretar_linha_ranking(linha)
                if registro is not None:
                    ranking = adicionar_ao_ranking(ranking, registro[0], registro[1], TAMANHO_RANKING)
    except FileNotFoundError:
        return []
    return ranking


def salvar_ranking(caminho_arquivo, ranking):
    """Grava o ranking no arquivo, uma linha 'nome;pontos' por jogador."""
    with open(caminho_arquivo, "w", encoding="utf-8") as arquivo:
        for nome, pontos in ranking:
            arquivo.write(f"{nome};{pontos}\n")
