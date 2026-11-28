# hackiabrasil — Plataforma de Ensino Adaptativo

Esqueleto do projeto (HackIA Brasil · Track Educação). Rotas e telas existem, mas a lógica está marcada com `TODO` / `501`.

## Stack

- **Front** (`app/`): React Native + TypeScript com Expo e Expo Router (celular + web para o telão), react-native-svg e rough.js.
- **Back** (`backend/`): FastAPI + Pydantic + SymPy + API do Devin.
- **Banco** (`supabase/`): Supabase (Postgres), sem autenticação na demo.

## Estrutura

```
app/src/app/            telas (Expo Router: cada arquivo é uma rota)
  index.tsx             escolha aluno / professor
  aluno/                entrar, questao, livre
  professor/            index, turma/[turmaId] (painel), modelo, aluno/[alunoId]
app/src/api/            cliente HTTP do backend + tipos
app/src/components/     Tela, RoughRect (exemplo rough.js + svg)
app/src/lib/supabase.ts cliente Supabase (Realtime)

backend/main.py         app FastAPI
backend/app/routers/    rotas do CONTRATO.md (/entrar, /questao, /responder, /turma/{id}/painel)
backend/app/mocks.py    respostas falsas do caso da Ana, até a lógica real ficar pronta
backend/app/services/   matematica (SymPy), ia (funções da IA), devin (cliente API v3)
backend/app/schemas.py  modelos Pydantic
backend/app/db.py       cliente Supabase

supabase/migrations/    schema do banco
```

## Rodando

Backend:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
copy .env.example .env
.venv\Scripts\uvicorn main:app --reload
```

Documentação da API: http://localhost:8000/docs

Testes: `.venv\Scripts\pip install -r requirements-dev.txt` e `.venv\Scripts\pytest`

App:

```powershell
cd app
npm install
copy .env.example .env
npx expo start
```

No Expo, aperte `w` para abrir a versão web (telão) ou leia o QR code com o Expo Go no celular. No celular, `EXPO_PUBLIC_API_URL` precisa apontar para o IP da máquina, não para `localhost`.

Banco: aplique `supabase/migrations/*.sql` no projeto Supabase (SQL Editor ou `supabase db push`).
