# Testes

Esta pasta contem testes automatizados do projeto.

## Arquivos

- `test_logica.py`: valida funcoes puras de logica em `src/funcoes.py` (pontos, vidas, IA simulada, verificacoes, niveis, nome e ranking).
- `test_dados.py`: valida a leitura do banco de posts, do recorde e do ranking em `src/dados.py`.

## Como executar

```bash
python -m pytest
```

## Boas praticas

- Crie testes para toda regra de pontuacao, vidas e condicoes de fim de jogo.
- Prefira funcoes pequenas e testaveis no modulo `src/funcoes.py`.
