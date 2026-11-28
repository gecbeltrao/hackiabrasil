# AdaptIA — HackIA Brasil

Plataforma de ensino adaptativo: descobre o pré-requisito que falta ao aluno,
revisa a base com os gostos dele e avisa o professor sobre a turma.

```
app/       Expo (React Native + TypeScript), Expo Router em app/src/app
backend/   FastAPI
docs/      Design system (DESIGN.md)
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

Rotas úteis: `/` entrada · `/aluno` · `/professor` · `/componentes` (catálogo de UI).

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

- `src/theme/tokens.ts`: cores, tipografia e espaçamentos (ver `docs/DESIGN.md`)
- `src/components/ui/`: componentes base (Card, Button, AnswerOption, Tag...)
- `src/data/demo.ts`: dados fictícios da demo, fonte única (contagens derivadas)
- `src/app/`: telas (cada arquivo é uma rota)
