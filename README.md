# AdaptIA — HackIA Brasil

Plataforma de ensino adaptativo: descobre o pré-requisito que falta ao aluno,
revisa a base com os gostos dele e avisa o professor sobre a turma.

```
app/       Expo (React Native + TypeScript), Expo Router em app/src/app
backend/   FastAPI
docs/      Identidade visual (DESIGN.md)
CONTRATO.md  Rotas e formatos combinados entre app e backend
```

## Rodar o app

Requisitos: Node 20+.

```bash
cd app
npm install
cp .env.example .env   # EXPO_PUBLIC_API_URL: URL do backend
npx expo start
```

No terminal do Expo:
- `w` abre no navegador (http://localhost:8081)
- escaneie o QR code com o **Expo Go** no celular (mesma rede Wi-Fi)
- `a` abre no emulador Android, `i` no simulador iOS (macOS)

Se o celular não conectar pela rede (Wi-Fi com isolamento de clientes, hotspot
só IPv6), use o túnel: `npm run start:tunnel`. O Expo Go precisa estar logado
na mesma conta do `npx expo login`.

Telas (rotas):

| Rota | Tela |
|---|---|
| `/` · `/perfil` | Boas-vindas · escolha aluno/professora |
| `/aluno` | Fluxo da demo: identificação → interesses → modo → turma ou assunto → ponto de partida → questão → diagnóstico → explicação → reforço → superada → volta |
| `/aluno/inicio` · `trilha` · `atividades` · `progresso` | Abas do aluno |
| `/aluno/assunto` · `notificacoes` · `configuracoes` | Modo livre (pré-requisitos), avisos, preferências |
| `/professor` · `turma` · `alerta` · `diagnostico` | Turmas, painel da turma, alerta da IA, diagnóstico por pré-requisito |
| `/professor/alunos` · `aluno/[id]` | Lista e detalhe do aluno |
| `/professor/nova-turma` · `atividade` | Criar turma, anexar modelo de questão |

Verificações antes de subir código:

```bash
npm run typecheck
npm run lint
```

## Rodar o backend

Requisitos: Python 3.11+.

```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env   # preencha as chaves
.venv/bin/uvicorn main:app --reload --port 8000
```

Teste: http://localhost:8000/health · documentação: http://localhost:8000/docs

> No celular, `localhost` é o próprio celular: aponte o app para o IP da sua
> máquina na rede (ex.: `http://192.168.0.10:8000`) e rode o uvicorn com `--host 0.0.0.0`.

## Onde fica cada coisa no app

- `App.tsx` + `src/telas.tsx`: fluxo da questão da Ana (montado na rota `/aluno`)
- `src/api.ts`: cliente da API (sem mock; URL em `app/.env`)
- `src/sessao.ts`: conta logada (aluno ou professora), guardada no navegador
- `src/theme.ts`, `src/ui.tsx`, `src/desenhos.tsx`: identidade de caderno (ver `docs/DESIGN.md`)
- `src/ui-extra.tsx`: peças extras na mesma identidade (abas, linhas de lista, status)
- `src/telas-aluno.tsx`, `src/telas-professor.tsx`: demais telas
- `src/app/`: rotas (cada arquivo é uma tela)

## Onde fica cada coisa no backend

```
backend/main.py         app FastAPI
backend/app/routers/    rotas do CONTRATO.md (/entrar, /questao, /responder, /turma/{id}/painel)
backend/app/services/painel.py  contagens e alerta do painel, a partir da memória de cada aluno
backend/scripts/gerar_seed_demo.py  gera db/init/05_seed_demo.sql (professora, 6 turmas, 240 alunos)
backend/app/services/   matematica (SymPy), ia (funções da IA), devin (cliente API v3)
backend/app/schemas.py  modelos Pydantic (espelham os tipos de app/src/api.ts)
backend/app/db.py       conexão com o Postgres e as consultas (Repo)
db/init/                schema e seed do banco (rodam na 1ª subida do Docker)
docker-compose.yml      Postgres da demo
```

## Contas da demo (sem senha)

Não há autenticação no hackathon: o login é só o e-mail (`POST /login`).

| Perfil | E-mail | O que tem |
|---|---|---|
| Professora | `mariana@adaptia.demo` | Profa. Mariana, 6 turmas, 240 alunos, alerta na MAT10A (22 de 38) |
| Aluna | `ana@adaptia.demo` | Ana, 1º Ano A (MAT10A), lacuna em regra de sinais |

"Criar conta" do aluno grava de verdade (`POST /entrar`, com ou sem código). "Criar conta" da professora é só demonstração.
Os dados vêm de `db/init/05_seed_demo.sql`, gerado por `backend/scripts/gerar_seed_demo.py` (rode de novo se mudar a memória do aluno).
A IA (Devin) usa `DEVIN_API_KEY` e `DEVIN_ORG_ID` do `backend/.env`; vazias, o backend usa os textos revisados (fallback).

Banco: Postgres no Docker. Suba antes do backend com `docker compose up -d db` (na raiz do repo).
Na primeira vez ele cria as tabelas e a turma da demo (código `MAT10A`). Para recriar do zero:
`docker compose down -v` e `docker compose up -d db`. A URL fica em `DATABASE_URL` no `backend/.env`.

Testes: `.venv/bin/pip install -r requirements-dev.txt` e `.venv/bin/pytest` (no Windows, `.venv\Scripts\...`). Os testes usam um banco falso; para testar também no Postgres, defina `TEST_DATABASE_URL` com a mesma URL do `.env`.
