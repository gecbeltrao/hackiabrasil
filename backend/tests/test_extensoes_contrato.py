"""Extensões opcionais do contrato (#31): matéria, expressão opcional, lacunas do catálogo e passos."""

import pytest
from pydantic import ValidationError

from app.schemas import EntrarIn, QuestaoOut
from app.services.questoes.catalogo import CATALOGO
from app.services.questoes.motor import gerar_questao


def test_gostos_do_catalogo_ate_tres():
    assert EntrarIn(apelido="Ana", gostos=["musica", "games", "arte"]).gostos == ["musica", "games", "arte"]


@pytest.mark.parametrize("gostos", [["natacao"], ["futebol", "musica", "games", "skate"]])
def test_gostos_invalidos(gostos):
    with pytest.raises(ValidationError):
        EntrarIn(apelido="Ana", gostos=gostos)


def test_questao_de_portugues_do_motor_passa_no_contrato():
    q = gerar_questao(CATALOGO["concordancia_verbal_2"])
    saida = QuestaoOut(
        questao_id="qp1", habilidade_id=q.habilidade_id, materia=q.materia, titulo="Concordância verbal",
        enunciado=q.enunciado, expressao=q.expressao,
        alternativas=[{"id": a.id, "texto": a.texto} for a in q.alternativas],
    )
    corpo = saida.model_dump()
    assert corpo["materia"] == "portugues"
    assert "expressao" not in corpo  # omitida quando o motor não produz expressão
