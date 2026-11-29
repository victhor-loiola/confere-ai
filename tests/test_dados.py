from src.config import CAMINHO_POSTS
from src.dados import (
    POSTS_PADRAO,
    salvar_recorde,
    carregar_recorde,
    interpretar_linha_post,
    carregar_posts,
    interpretar_linha_ranking,
    carregar_ranking,
    salvar_ranking,
)


def test_interpretar_linha_post_real():
    """Uma linha 'real;texto' deve virar um dicionario com real=True."""
    assert interpretar_linha_post("real;Site oficial divulga horario\n") == {
        "texto": "Site oficial divulga horario",
        "real": True,
        "dica": "",
    }


def test_interpretar_linha_post_falso_com_maiusculas():
    """O tipo deve ser aceito mesmo escrito em maiusculas."""
    assert interpretar_linha_post("FALSO; Compartilhe urgente!") == {
        "texto": "Compartilhe urgente!",
        "real": False,
        "dica": "",
    }


def test_interpretar_linha_post_com_dica():
    """O terceiro campo da linha deve virar a dica do post."""
    assert interpretar_linha_post("falso;Banco pede senha;banco nunca pede senha") == {
        "texto": "Banco pede senha",
        "real": False,
        "dica": "banco nunca pede senha",
    }


def test_interpretar_linha_ignora_comentario_e_vazia():
    """Comentarios e linhas vazias devem ser ignorados."""
    assert interpretar_linha_post("# comentario") is None
    assert interpretar_linha_post("   ") is None


def test_interpretar_linha_invalida():
    """Linhas sem ';', sem texto ou com tipo desconhecido sao invalidas."""
    assert interpretar_linha_post("real sem separador") is None
    assert interpretar_linha_post("real;") is None
    assert interpretar_linha_post("talvez;Texto") is None


def test_carregar_posts_do_arquivo(tmp_path):
    """Deve ler somente as linhas validas do arquivo."""
    arquivo = tmp_path / "posts.txt"
    arquivo.write_text("# teste\nreal;A\nlinha errada\nfalso;B\n", encoding="utf-8")
    assert carregar_posts(str(arquivo)) == [
        {"texto": "A", "real": True, "dica": ""},
        {"texto": "B", "real": False, "dica": ""},
    ]


def test_carregar_posts_arquivo_inexistente(tmp_path):
    """Sem arquivo, deve usar a lista padrao para o jogo nao travar."""
    assert carregar_posts(str(tmp_path / "nao_existe.txt")) == POSTS_PADRAO


def test_salvar_e_carregar_recorde(tmp_path):
    """O recorde salvo deve ser lido de volta igual."""
    arquivo = tmp_path / "recorde.txt"
    salvar_recorde(str(arquivo), 120)
    assert carregar_recorde(str(arquivo)) == 120


def test_carregar_recorde_invalido(tmp_path):
    """Conteudo que nao e numero deve virar recorde 0."""
    arquivo = tmp_path / "recorde.txt"
    arquivo.write_text("abc", encoding="utf-8")
    assert carregar_recorde(str(arquivo)) == 0


def test_carregar_recorde_arquivo_inexistente(tmp_path):
    """Sem arquivo, o recorde deve ser 0."""
    assert carregar_recorde(str(tmp_path / "nao_existe.txt")) == 0


def test_arquivo_de_posts_do_jogo_e_valido():
    """O banco de posts do jogo deve ter posts reais e falsos."""
    posts = carregar_posts(CAMINHO_POSTS)
    reais = [post for post in posts if post["real"]]
    falsos = [post for post in posts if not post["real"]]
    assert len(reais) >= 5
    assert len(falsos) >= 5


def test_todos_os_posts_do_jogo_tem_dica():
    """Cada post do banco do jogo deve ter uma dica para ensinar o jogador."""
    for post in carregar_posts(CAMINHO_POSTS):
        assert post["dica"] != ""


# ---------------------------------------------------------------- Ranking
def test_interpretar_linha_ranking_valida():
    """Uma linha 'nome;pontos' deve virar a tupla (nome, pontos)."""
    assert interpretar_linha_ranking("Ana;120\n") == ("Ana", 120)


def test_interpretar_linha_ranking_invalida():
    """Linhas sem pontos numericos, sem nome ou vazias devem ser ignoradas."""
    assert interpretar_linha_ranking("Ana;muitos") is None
    assert interpretar_linha_ranking(";50") is None
    assert interpretar_linha_ranking("") is None


def test_salvar_e_carregar_ranking(tmp_path):
    """O ranking salvo deve ser lido de volta na mesma ordem."""
    arquivo = tmp_path / "ranking.txt"
    salvar_ranking(str(arquivo), [("Ana", 150), ("Bia", 90)])
    assert carregar_ranking(str(arquivo)) == [("Ana", 150), ("Bia", 90)]


def test_carregar_ranking_ordena_e_limita(tmp_path):
    """Mesmo com o arquivo fora de ordem, o ranking volta ordenado e com no maximo 5 linhas."""
    arquivo = tmp_path / "ranking.txt"
    arquivo.write_text("A;10\nB;60\nC;30\nlinha errada\nD;90\nE;20\nF;50\n", encoding="utf-8")
    assert carregar_ranking(str(arquivo)) == [("D", 90), ("B", 60), ("F", 50), ("C", 30), ("E", 20)]


def test_carregar_ranking_arquivo_inexistente(tmp_path):
    """Sem arquivo, o ranking deve comecar vazio."""
    assert carregar_ranking(str(tmp_path / "nao_existe.txt")) == []
