"""Questões de múltipla escolha: motor genérico + catálogo (matemática e português)."""

from .catalogo import (
    CATALOGO,
    CONTEUDOS,
    Conteudo,
    conteudos,
    gerar_para_habilidade,
    modelos_da_habilidade,
    prerequisitos,
)
from .motor import (
    Alternativa,
    Erro,
    Formato,
    ModeloInvalido,
    ModeloQuestao,
    QuestaoGerada,
    gerar_questao,
    modelo_de_dict,
    texto_numero,
    validar_modelo,
)

__all__ = [
    "CATALOGO",
    "CONTEUDOS",
    "Conteudo",
    "conteudos",
    "prerequisitos",
    "Alternativa",
    "Erro",
    "Formato",
    "ModeloInvalido",
    "ModeloQuestao",
    "QuestaoGerada",
    "gerar_para_habilidade",
    "gerar_questao",
    "modelo_de_dict",
    "modelos_da_habilidade",
    "texto_numero",
    "validar_modelo",
]
