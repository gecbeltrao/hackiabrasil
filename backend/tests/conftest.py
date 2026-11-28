"""Banco falso em memória: os testes de rota nunca tocam o Postgres.
O SQL de verdade é testado em test_postgres.py (só com TEST_DATABASE_URL)."""

from copy import deepcopy
import uuid

import pytest

from app.db import get_repo
from main import app

# Mesma turma do seed (db/init/02_seed.sql).
TURMA_DEMO = {"id": "t-mat10a", "codigo": "MAT10A", "assunto": "funcao_2grau"}


class FakeRepo:
    def __init__(self):
        self.turmas: list[dict] = [dict(TURMA_DEMO)]
        self.alunos: list[dict] = []
        self.modelos = {"funcao_2grau": {"a": 1, "b": -5, "c": 6, "contexto_base": None}}
        self.questoes: dict[str, dict] = {}
        self.respostas: list[dict] = []
        self.memorias: dict[str, dict] = {}

    def turma_por_codigo(self, codigo: str) -> dict | None:
        achada = next((t for t in self.turmas if t["codigo"] == codigo), None)
        return {"id": achada["id"], "assunto": achada["assunto"]} if achada else None

    def criar_aluno(self, apelido: str, gostos: list[str], turma_id: str | None) -> str:
        aluno = {"id": str(uuid.uuid4()), "apelido": apelido, "gostos": gostos, "turma_id": turma_id}
        self.alunos.append(aluno)
        return aluno["id"]


    def aluno_para_atualizar(self, aluno_id: str) -> dict | None:
        aluno = next((a for a in self.alunos if a["id"] == aluno_id), None)
        return deepcopy({**aluno, "memoria": self.memorias.get(aluno_id)}) if aluno else None

    def modelo_da_habilidade(self, habilidade_id: str) -> dict | None:
        return deepcopy(self.modelos.get(habilidade_id))

    def ultima_revisao(self, aluno_id: str) -> dict | None:
        ultima = next((r for r in reversed(self.respostas) if r["aluno_id"] == aluno_id), None)
        if ultima is None:
            return None
        origem = self.questoes[ultima["questao_id"]]
        return {
            "habilidade_id": ultima["proxima_habilidade"],
            "origem_id": origem["origem_id"] or ultima["questao_id"],
            "lacuna_revisada": origem["lacuna_revisada"] if origem["origem_id"] else ultima["lacuna"],
        }

    def criar_questao(self, aluno_id: str, questao: dict) -> str:
        questao_id = str(uuid.uuid4())
        self.questoes[questao_id] = deepcopy({**questao, "aluno_id": aluno_id})
        return questao_id

    def questao_do_aluno(self, aluno_id: str, questao_id: str) -> dict | None:
        questao = self.questoes.get(questao_id)
        return deepcopy(questao) if questao and questao["aluno_id"] == aluno_id else None

    def registrar_resposta(self, aluno_id: str, questao_id: str, resposta: dict, memoria: dict) -> None:
        self.respostas.append(deepcopy({**resposta, "aluno_id": aluno_id, "questao_id": questao_id}))
        self.memorias[aluno_id] = deepcopy(memoria)


@pytest.fixture(autouse=True)
def db():
    fake = FakeRepo()
    app.dependency_overrides[get_repo] = lambda: fake
    yield fake
    app.dependency_overrides.pop(get_repo, None)
