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

## Rodar o backend (Docker)

Requisitos: Docker Desktop (no Windows, com WSL 2). Passo a passo em `docs/CONTEXTO-BACKEND.md`.

```bash
cp backend/.env.example backend/.env   # preencha DEVIN_API_KEY e DEVIN_ORG_ID
docker compose up --build              # API + Postgres com os dados da demo
```

Teste: http://localhost:8000/health · documentação: http://localhost:8000/docs
Banco: `localhost:5432` (usuário, senha e banco `adaptia`). Zerar o banco: `docker compose down -v`.

App usando o backend real: `EXPO_PUBLIC_USE_MOCK=false EXPO_PUBLIC_API_URL=http://<ip-do-pc>:8000 npx expo start`.

## Onde fica cada coisa no app

- `App.tsx` + `src/telas.tsx`: fluxo da questão da Ana (montado na rota `/aluno`)
- `src/api.ts`: cliente da API com mock do roteiro (`USE_MOCK`)
- `src/theme.ts`, `src/ui.tsx`, `src/desenhos.tsx`: identidade de caderno (ver `docs/DESIGN.md`)
- `src/ui-extra.tsx`: peças extras na mesma identidade (abas, linhas de lista, status)
- `src/telas-aluno.tsx`, `src/telas-professor.tsx`: demais telas
- `src/data/demo.ts`: dados fictícios das telas fora do fluxo (contagens derivadas)
- `src/app/`: rotas (cada arquivo é uma tela)

## Onde fica cada coisa no backend

```
backend/main.py         app FastAPI
backend/app/routers/    rotas do CONTRATO.md (/entrar, /questao, /responder, /turma/{id}/painel)
backend/app/mocks.py    respostas falsas do caso da Ana, até a lógica real ficar pronta
backend/app/routers/resolucao.py   foto da resolução (OCR pelo Devin, em segundo plano)
backend/app/services/   matematica (SymPy), ia (funções da IA), devin (cliente API v3), ocr (prompt + schema)
backend/app/db.py       conexão com o Postgres (psycopg); `db = Depends(get_db)`
backend/app/schemas.py  modelos Pydantic (espelham os tipos de app/src/api.ts)
backend/db/init/        schema e seed do Postgres (rodam ao criar o volume)
backend/scripts/        testar_devin.py: OCR com uma foto real, fora do app
docker-compose.yml      API + Postgres
```

Testes: `.venv/bin/pip install -r requirements-dev.txt` e `.venv/bin/pytest` (no Windows, `.venv\Scripts\...`).
