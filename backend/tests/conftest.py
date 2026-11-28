"""Banco falso em memória: os testes de rota nunca tocam o Postgres.
O SQL de verdade é testado em test_postgres.py (só com TEST_DATABASE_URL)."""

from copy import deepcopy
import uuid

import pytest

from app.db import get_repo
from main import app

# Mesma turma do seed (db/init/02_seed.sql e 05_seed_demo.sql).
TURMA_DEMO = {"id": "t-mat10a", "nome": "1º Ano A", "codigo": "MAT10A", "assunto": "funcao_2grau", "professor_id": "p-mariana"}
PROFESSORA = {
    "id": "p-mariana", "nome": "Profa. Mariana", "login": "mariana@adaptia.demo", "materia": "Matemática",
    "escola": "E.E. Padre Alfredo", "cidade": "João Pessoa", "uf": "PB",
}
HABILIDADES = {
    h: {"id": h, "titulo": t, "descricao": None, "prerequisitos": []}
    for h, t in [
        ("funcao_2grau", "Função do 2º grau"), ("potencias", "Potências"), ("regra_sinais", "Regra de sinais"),
        ("fracoes", "Frações"), ("bhaskara", "Fórmula de Bhaskara"), ("equacao_2grau", "Equação do 2º grau"),
    ]
}


class FakeRepo:
    def __init__(self):
        self.turmas: list[dict] = [dict(TURMA_DEMO)]
        self.alunos: list[dict] = []
        self.modelos = {"funcao_2grau": {"a": 1, "b": -5, "c": 6, "contexto_base": None}}
        self.questoes: dict[str, dict] = {}
        self.respostas: list[dict] = []
        self.memorias: dict[str, dict] = {}
        self.professores: list[dict] = [dict(PROFESSORA)]
        self.criados: list[dict] = []  # modelos publicados pela professora

    def turma_por_codigo(self, codigo: str) -> dict | None:
        achada = next((t for t in self.turmas if t["codigo"] == codigo), None)
        return {"id": achada["id"], "assunto": achada["assunto"]} if achada else None

    def criar_aluno(self, apelido: str, gostos: list[str], turma_id: str | None, login: str | None = None) -> str:
        aluno = {"id": str(uuid.uuid4()), "apelido": apelido, "gostos": gostos, "turma_id": turma_id,
                 "login": login.lower() if login else None}
        self.alunos.append(aluno)
        return aluno["id"]

    def login_em_uso(self, login: str) -> bool:
        login = login.lower()
        return any(p["login"].lower() == login for p in self.professores) or any(
            (a.get("login") or "").lower() == login for a in self.alunos)

    def criar_professor(self, nome: str, login: str, escola: str | None) -> str:
        prof = {"id": str(uuid.uuid4()), "nome": nome, "login": login.lower(), "escola": escola,
                "materia": "Matemática", "cidade": None, "uf": None}
        self.professores.append(prof)
        return prof["id"]

    # --- contas, turmas e painel ---

    def conta_por_login(self, login: str) -> dict | None:
        prof = next((p for p in self.professores if p["login"].lower() == login.lower()), None)
        if prof:
            return {"perfil": "professor", "id": prof["id"], "nome": prof["nome"]}
        aluno = next((a for a in self.alunos if (a.get("login") or "").lower() == login.lower()), None)
        if aluno is None:
            return None
        turma = next((t for t in self.turmas if t["id"] == aluno["turma_id"]), None)
        return {"perfil": "aluno", "id": aluno["id"], "nome": aluno["apelido"], "gostos": aluno["gostos"],
                "turma_id": aluno["turma_id"], "assunto": turma["assunto"] if turma else None}

    def professor(self, professor_id: str) -> dict | None:
        p = next((p for p in self.professores if p["id"] == professor_id), None)
        return {k: v for k, v in p.items() if k != "login"} if p else None

    def turmas_da_professora(self, professor_id: str) -> list[dict]:
        return [{k: t[k] for k in ("id", "nome", "codigo", "assunto")} for t in self.turmas if t.get("professor_id") == professor_id]

    def turma(self, turma_id: str) -> dict | None:
        t = next((t for t in self.turmas if t["id"] == turma_id), None)
        if t is None:
            return None
        prof = self.professor(t.get("professor_id") or "")
        return {**{k: t[k] for k in ("id", "nome", "codigo", "assunto")},
                "professor": prof["nome"] if prof else None, "escola": prof["escola"] if prof else None}

    def codigo_em_uso(self, codigo: str) -> bool:
        return any(t["codigo"] == codigo for t in self.turmas)

    def criar_turma(self, professor_id: str, nome: str, codigo: str, assunto: str) -> str:
        turma = {"id": str(uuid.uuid4()), "nome": nome, "codigo": codigo, "assunto": assunto, "professor_id": professor_id}
        self.turmas.append(turma)
        return turma["id"]

    def alunos_da_turma(self, turma_id: str) -> list[dict]:
        return [{"id": a["id"], "apelido": a["apelido"], "gostos": a["gostos"], "memoria": self.memorias.get(a["id"])}
                for a in self.alunos if a["turma_id"] == turma_id]

    def aluno(self, aluno_id: str) -> dict | None:
        a = next((a for a in self.alunos if a["id"] == aluno_id), None)
        return deepcopy({**a, "memoria": self.memorias.get(aluno_id)}) if a else None

    def habilidades(self) -> dict[str, dict]:
        return deepcopy(HABILIDADES)

    def criar_modelo(self, dados: dict) -> str:
        modelo = {**dados, "id": str(uuid.uuid4())}
        self.criados.append(modelo)
        return modelo["id"]

    def modelos_da_turma(self, turma_id: str) -> list[dict]:
        return [{k: m[k] for k in ("id", "habilidade_id", "contexto_base")} for m in reversed(self.criados) if m["turma_id"] == turma_id]


    def aluno_para_atualizar(self, aluno_id: str) -> dict | None:
        aluno = next((a for a in self.alunos if a["id"] == aluno_id), None)
        return deepcopy({**aluno, "memoria": self.memorias.get(aluno_id)}) if aluno else None

    def modelo_da_habilidade(self, habilidade_id: str, turma_id: str | None = None) -> dict | None:
        publicado = next((m for m in reversed(self.criados)
                          if m["habilidade_id"] == habilidade_id and turma_id and m["turma_id"] == turma_id), None)
        if publicado:
            return {k: publicado[k] for k in ("a", "b", "c", "contexto_base")}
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
def sem_devin_de_verdade(monkeypatch):
    """O backend/.env local pode ter a chave real: os testes nunca chamam o Devin de verdade
    (test_devin.py e test_resolucao.py colocam credenciais falsas por conta própria)."""
    from app import config
    from app.routers import questoes as rotas_questoes

    monkeypatch.setattr(config, "DEVIN_API_KEY", "")
    monkeypatch.setattr(config, "DEVIN_ORG_ID", "")

    async def nao_aquece(*a, **k):
        return None

    monkeypatch.setattr(rotas_questoes, "pre_aquecer", nao_aquece)


@pytest.fixture(autouse=True)
def db():
    fake = FakeRepo()
    app.dependency_overrides[get_repo] = lambda: fake
    yield fake
    app.dependency_overrides.pop(get_repo, None)


@pytest.fixture
def turma_mat10a(db):
    """Os 38 alunos da MAT10A com a mesma memória do seed (scripts/gerar_seed_demo.py)."""
    from scripts.gerar_seed_demo import APELIDOS_MAT10A, LOGIN_ANA, _memoria_mat10a

    for i, apelido in enumerate(APELIDOS_MAT10A):
        gostos = ["futebol", "musica"] if i == 0 else ["games"]
        aluno_id = db.criar_aluno(apelido, gostos, TURMA_DEMO["id"])
        db.memorias[aluno_id] = _memoria_mat10a(i, apelido, gostos)
        if i == 0:
            db.alunos[-1]["login"] = LOGIN_ANA
    return TURMA_DEMO["id"]
