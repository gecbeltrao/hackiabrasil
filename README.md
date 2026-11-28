# hackiabrasil — Plataforma de Ensino Adaptativo

HackIA Brasil · Track Educação. O contrato entre front e back está em `CONTRATO.md`.

## Stack

- **Front** (`app/`): React Native + TypeScript com Expo (celular + web para o telão), react-native-svg e rough.js.
- **Back** (`backend/`): FastAPI + Pydantic + SymPy + API do Devin.
- **Banco** (`supabase/`): Supabase (Postgres), sem autenticação na demo.

## Estrutura

```
app/App.tsx             navegação entre as telas do aluno
app/src/telas.tsx       telas do aluno (identificação, interesses, turma, questão, diagnóstico, explicação, superada, retorno)
app/src/api.ts          cliente do backend + tipos do contrato (USE_MOCK liga o mock)
app/src/desenhos.tsx    desenhos rough.js por lacuna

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
npx expo start
```

No Expo, aperte `w` para abrir a versão web (telão) ou leia o QR code com o Expo Go no celular. Para usar o backend real, ponha `USE_MOCK = false` em `app/src/api.ts`; no celular, `API_URL` precisa apontar para o IP da máquina, não para `localhost`.

Banco: aplique `supabase/migrations/*.sql` no projeto Supabase (SQL Editor ou `supabase db push`).
