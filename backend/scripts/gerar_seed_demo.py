"""Gera db/init/05_seed_demo.sql: professora, 6 turmas, 240 alunos e a memória de cada um.

A memória pedagógica de cada aluno é montada com o mesmo services/memoria.remember
que o /responder usa, então o painel lê dados no formato real. Rode de novo se mudar
as regras da memória:

    cd backend
    .venv/Scripts/python -m scripts.gerar_seed_demo     (Windows)
    .venv/bin/python -m scripts.gerar_seed_demo         (macOS/Linux)

Números combinados (CONTEXTO do front): 1º Ano A, MAT10A, 38 alunos; 22 com lacuna em
regra de sinais (58%), 16 dominam; ajudantes Gabriel, Beatriz, Camila, Heitor, Valentina;
6 turmas e 240 alunos no total.
"""

import json
from pathlib import Path

from app.services import memoria as mem
from app.services.questoes import CONTEUDOS

SAIDA = Path(__file__).resolve().parents[2] / "db" / "init" / "05_seed_demo.sql"

PROFESSORA = {
    "nome": "Profa. Mariana",
    "login": "mariana@adaptia.demo",
    "materia": "Matemática",
    "escola": "E.E. Padre Alfredo",
    "cidade": "João Pessoa",
    "uf": "PB",
}
LOGIN_ANA = "ana@adaptia.demo"

# (nome, código, assunto, alunos). MAT10A já existe (02_seed.sql); aqui só ganha professora.
TURMAS = [
    ("1º Ano A", "MAT10A", "funcao_2grau", 38),
    ("1º Ano B", "MAT10B", "funcao_2grau", 40),
    ("1º Ano C", "MAT10C", "equacao_1grau", 41),
    ("2º Ano A", "MAT20A", "porcentagem", 40),
    ("2º Ano B", "MAT20B", "proporcionalidade", 41),
    ("3º Ano A", "MAT30A", "perimetro_area", 40),
]

# Títulos curtos para os assuntos extras (os 6 da demo já têm título em 04_contas.sql).
TITULOS = {
    "equacao_1grau": "Equação do 1º grau",
    "porcentagem": "Porcentagem",
    "proporcionalidade": "Proporcionalidade",
    "perimetro_area": "Perímetro e área",
}

# Mesma ordem de app/src/data/demo.ts: os 22 primeiros têm a lacuna de sinal.
APELIDOS_MAT10A = [
    "Ana", "Lucas", "Júlia", "Pedro", "Maria", "João", "Larissa", "Davi", "Isabela", "Rafael", "Letícia",
    "Mateus", "Sofia", "Enzo", "Yasmin", "Thiago", "Clara", "Vinícius", "Alice", "Bruno", "Manuela", "Caio",
    "Gabriel", "Beatriz", "Camila", "Heitor", "Valentina", "Arthur", "Lívia", "Samuel", "Helena", "Miguel",
    "Lara", "Gustavo", "Giovanna", "Nicolas", "Luana", "Felipe",
]
TRAVADOS_EM_SINAIS = 22
APRENDENDO_POTENCIAS = {3, 8, 13, 19}
APRENDENDO_FRACOES = {5, 9, 14, 17, 24, 29, 33, 36}

NOMES = [
    "Ágatha", "Benício", "Cecília", "Danilo", "Eduarda", "Fábio", "Gabriela", "Hugo", "Isadora", "Joaquim",
    "Kauã", "Lorena", "Murilo", "Nathália", "Otávio", "Paula", "Raquel", "Sérgio", "Tainá", "Ulisses",
    "Vitória", "Wesley", "Yuri", "Zoe", "Antônio", "Bianca", "Cauã", "Débora", "Emanuel", "Fernanda",
    "Guilherme", "Heloísa", "Igor", "Jéssica", "Kevin", "Luíza", "Marcelo", "Natália", "Pietro", "Rebeca",
    "Rodrigo", "Sara", "Tiago", "Valéria",
]
GOSTOS = ["musica", "games", "skate", "cinema", "tecnologia", "arte", "futebol"]


def _q(valor: object) -> str:
    if valor is None:
        return "null"
    return "'" + str(valor).replace("'", "''") + "'"


def _arr(itens: list[str]) -> str:
    return "array[" + ", ".join(_q(i) for i in itens) + "]::text[]" if itens else "'{}'::text[]"


class _Historico:
    def __init__(self, apelido: str, gostos: list[str]):
        self.m = mem.iniciar_sessao(mem.new_memory(apelido, gostos))
        self.n = 0

    def responder(self, habilidade: str, correta: bool, lacuna: str | None = None) -> None:
        self.n += 1
        self.m = mem.remember(
            self.m, f"seed-{self.n}", habilidade, correta,
            lacuna=lacuna, habilidade_base=mem.BASES[lacuna] if lacuna else None,
        )

    def praticar(self, habilidade: str, aprendendo: bool) -> None:
        # Domina: 2 acertos (>= 80%). Aprendendo: erra e depois acerta (50%).
        if aprendendo:
            self.responder(habilidade, False)
        self.responder(habilidade, True)
        if not aprendendo:
            self.responder(habilidade, True)


def _memoria_mat10a(i: int, apelido: str, gostos: list[str]) -> dict:
    h = _Historico(apelido, gostos)
    h.praticar("potencias", i in APRENDENDO_POTENCIAS)
    h.praticar("fracoes", i in APRENDENDO_FRACOES)
    if i < TRAVADOS_EM_SINAIS:
        # Erra a questão do assunto com −b trocado duas vezes: lacuna aberta, base travada.
        h.responder("funcao_2grau", False, "sinal_menos_b")
        h.responder("funcao_2grau", False, "sinal_menos_b")
        h.responder("bhaskara", False)
    else:
        h.praticar("regra_sinais", False)
        h.praticar("bhaskara", False)
        h.responder("funcao_2grau", True)
    return h.m.model_dump(mode="json")


def _memoria_outra(i: int, apelido: str, gostos: list[str], assunto: str) -> dict:
    h = _Historico(apelido, gostos)
    for k, pre in enumerate(CONTEUDOS[assunto].prerequisitos):
        h.praticar(pre, (i + k) % 7 == 0)
    return h.m.model_dump(mode="json")


def gerar() -> str:
    linhas = [
        "-- GERADO por backend/scripts/gerar_seed_demo.py. Não edite à mão: rode o script.",
        "-- Contas da demo (sem senha): professora mariana@adaptia.demo, aluna ana@adaptia.demo.",
        "begin;",
        "",
        "-- Conteúdos de matemática do catálogo (títulos e mapa), para os assuntos das turmas.",
    ]
    for c in CONTEUDOS.values():
        if c.materia != "matematica":
            continue
        linhas.append(
            f"insert into habilidades (id, titulo, prerequisitos) values "
            f"({_q(c.id)}, {_q(TITULOS.get(c.id, c.titulo))}, {_arr(list(c.prerequisitos))}) on conflict (id) do nothing;"
        )
    p = PROFESSORA
    linhas += [
        "",
        "insert into professores (nome, login, materia, escola, cidade, uf) values "
        f"({_q(p['nome'])}, {_q(p['login'])}, {_q(p['materia'])}, {_q(p['escola'])}, {_q(p['cidade'])}, {_q(p['uf'])}) "
        "on conflict (login) do nothing;",
        "",
    ]
    prof = f"(select id from professores where login = {_q(p['login'])})"
    nomes = iter(NOMES * 6)
    for t, (nome, codigo, assunto, total) in enumerate(TURMAS):
        linhas.append(
            f"insert into turmas (nome, codigo, assunto, professor_id) values ({_q(nome)}, {_q(codigo)}, {_q(assunto)}, {prof}) "
            f"on conflict (codigo) do update set professor_id = excluded.professor_id, nome = excluded.nome;"
        )
        turma = f"(select id from turmas where codigo = {_q(codigo)})"
        linhas.append(f"-- {codigo}: {total} alunos (só se a turma ainda não tem nenhum)")
        valores = []
        for i in range(total):
            if codigo == "MAT10A":
                apelido = APELIDOS_MAT10A[i]
                gostos = ["futebol", "musica"] if i == 0 else [GOSTOS[i % len(GOSTOS)]]
                memoria = _memoria_mat10a(i, apelido, gostos)
                login = LOGIN_ANA if i == 0 else None
            else:
                apelido = next(nomes)
                gostos = [GOSTOS[(i + t) % len(GOSTOS)]]
                memoria = _memoria_outra(i, apelido, gostos, assunto)
                login = None
            # criado_em em ordem: o painel lista e escolhe ajudantes nessa ordem.
            criado = f"timestamptz '2026-11-01 08:00:00-03' + interval '{t * 100 + i} minutes'"
            valores.append(
                f"  ({_q(apelido)}, {_arr(gostos)}, {_q(login)}, {_q(json.dumps(memoria, ensure_ascii=False))}::jsonb, {criado})"
            )
        linhas.append(
            "insert into alunos (apelido, gostos, login, memoria, criado_em, turma_id)\n"
            f"select v.apelido, v.gostos, v.login, v.memoria, v.criado_em, {turma} from (values\n"
            + ",\n".join(valores)
            + "\n) as v (apelido, gostos, login, memoria, criado_em)\n"
            f"where not exists (select 1 from alunos where turma_id = {turma});"
        )
        linhas.append("")
    linhas.append("commit;")
    return "\n".join(linhas) + "\n"


if __name__ == "__main__":
    SAIDA.write_text(gerar(), encoding="utf-8")
    print(f"escrito {SAIDA}")
