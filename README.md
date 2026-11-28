# lacuna.AI — HackIA Brasil

![lacuna.AI](logo-lacuna.svg)

**A IA que acha o que falta no seu raciocínio.** Plataforma de ensino adaptativo: descobre o pré-requisito
que falta ao aluno, revisa a base com os gostos dele e avisa o professor sobre a turma.

## A demo em 1 minuto

1. **Aluno cria a conta** e escolhe os gostos (futebol, música, games…).
2. **Entra na turma** (`MAT10A`) e recebe uma questão do assunto da turma (equação do 2º grau),
   **escrita pelo Devin** com o tema que ele curte.
3. **Fotografa a resolução no caderno.** O Devin lê a foto e aponta o passo onde o raciocínio quebrou
   (ex.: regra de sinais no −b).
4. **Explicação na lousa:** a regra e um **quadro animado** que risca o que ele escreveu e mostra a conta certa.
5. **Reforço:** uma questão do pré-requisito (regra de sinais). Acertou, **volta para o 2º grau**.
6. **Professora** vê no painel quantos alunos da turma travaram na mesma lacuna (ex.: 22 de 38).

### Rodar a demo com um comando

Com o Docker Desktop aberto, na raiz do repositório:

```bash
docker compose up -d --build   # banco + API + site
```

Abra **http://localhost:8080**. A chave do Devin vai em `backend/.env` (veja *Chave do Devin* abaixo);
para acompanhar a IA ao vivo: `docker compose logs -f api`. Para zerar o banco: `docker compose down -v`.

```
app/       Expo (React Native + TypeScript), Expo Router em app/src/app
backend/   FastAPI + Postgres (Docker) + Devin (IA)
db/init/   schema e dados da demo (rodam na 1ª subida do banco)
docs/      identidade visual (DESIGN.md), Docker (DOCKER.md), contexto do backend
CONTRATO.md  rotas e formatos combinados entre app e backend
```

## Como rodar (desenvolvimento)

Requisitos: **Docker** (Docker Desktop no Windows, com WSL 2), **Python 3.12**, **Node 20+**.
Use 3 terminais, todos a partir da raiz do repositório.

### 1. Banco (Postgres no Docker)

```bash
docker compose up -d db
```

Na 1ª vez ele cria as tabelas e os dados da demo (6 turmas, 240 alunos, turma `MAT10A`).
Os dados ficam num volume do Docker, **não** no git. Para apagar tudo e recriar: `docker compose down -v && docker compose up -d db`.

### 2. API (FastAPI)

```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt     # Windows: .venv\Scripts\pip ...
cp .env.example .env                               # preencha DEVIN_API_KEY e DEVIN_ORG_ID
.venv/bin/uvicorn main:app --reload --host :: --port 8000
```

- Teste: http://localhost:8000/health · documentação: http://localhost:8000/docs
- `--host ::` aceita IPv4 e IPv6 (o celular no hotspot precisa disso).
- **Chave do Devin:** Devin → Configurações → Devin API → *Usuários de serviço* → *Provisionar usuário de serviço*
  (ou a aba *PATs*). O token começa com `cog_` e aparece uma vez só. A aba "Chaves de API (legado)" (`apk_`) não funciona.
  Sem chave, a API funciona com os textos prontos e o OCR em modo de teste.
- Para testar o OCR do Devin com uma foto, fora do app: `.venv/bin/python -m scripts.testar_devin caminho/foto.jpg`.

### 3. App no navegador do PC

```bash
cd app
npm install
cp .env.example .env          # EXPO_PUBLIC_API_URL=http://localhost:8000
npx expo start --web --port 8081
```

Abra http://localhost:8081.

### 3b. App no celular (Expo Go)

No celular, `localhost` é o próprio celular: o app precisa do **endereço do PC** e do **túnel** do Expo.
Pare o Expo do passo 3 (`Ctrl+C`) e suba assim:

```bash
cd app
# Wi-Fi comum: use o IP do PC (ex.: 192.168.0.10)
EXPO_PUBLIC_API_URL="http://192.168.0.10:8000" npx expo start --tunnel

# Hotspot do iPhone (rede só IPv6): use o IPv6 do PC entre colchetes
EXPO_PUBLIC_API_URL="http://[$(ip -6 -o addr show scope global | awk 'NR==1{print $4}' | cut -d/ -f1)]:8000" npx expo start --tunnel
```

Escaneie o QR **novo** com a câmera (não o "recente" do Expo Go).
No iPhone, o Expo Go precisa estar logado na mesma conta do `npx expo login` de quem rodou o comando.
A variável no comando tem prioridade sobre o `app/.env`, que pode continuar com `localhost` para o navegador do PC.

### Tudo no Docker (banco + API + site)

```bash
docker compose up --build      # site em http://localhost:8080
```

Detalhes em `docs/DOCKER.md`. Em rede só IPv6 (hotspot do iPhone) o build falha porque os containers
não conseguem baixar pacotes; use o modo de desenvolvimento acima ou uma rede Wi-Fi comum.

## Contas

Não há senha no hackathon: entra-se só com o e-mail (`POST /login`).

| Perfil | E-mail | O que tem |
|---|---|---|
| Professora | `mariana@adaptia.demo` | 6 turmas, 240 alunos, alerta na MAT10A (22 de 38) |
| Aluna | `ana@adaptia.demo` | Ana, 1º Ano A (MAT10A), lacuna em regra de sinais |

**Criar conta** grava no banco:
- **aluno:** apelido, gostos e código da turma; o **e-mail é opcional** e serve para entrar de novo depois (`POST /entrar`);
- **professora:** nome e e-mail obrigatórios (`POST /professores`); depois ela cria turmas e entra pelo e-mail.

E-mail repetido (de aluno ou professora) dá "Esse e-mail já tem conta. Use Entrar.".

## Como a IA entra

- **Questão:** o Devin escreve o enunciado com o gosto do aluno (e o contexto que a professora definiu para a turma).
  Ele começa a escrever assim que o aluno entra; a 1ª questão espera até 25 s (`PREPARO_ESPERA`) e, se o Devin
  demorar mais, usa o texto pronto.
- **Foto da resolução (OCR):** na questão, "Fotografar minha resolução". O Devin lê o caderno (~10 s) e aponta o
  primeiro passo errado. O gabarito é sempre do SymPy, nunca da IA.
- **Quadro da explicação:** não é desenhado pela IA. O app lê a, b e c da equação do SymPy e monta, para cada
  lacuna (sinal do −b, sinal no Δ, divisão por 2a), um quadro em 4 etapas: o que o aluno escreveu → risco vermelho
  → seta para o certo → conta grifada (`montarRoteiro` em `app/src/desenhos.tsx`). Fora do 2º grau, ou quando o erro
  não se aplica (b = 0, Δ < 0), aparece a fórmula em texto.

## Problemas comuns

| Erro | Causa e solução |
|---|---|
| `Address already in use` | Já tem algo na porta. `ss -ltnp \| grep -E ':8000 \|:8081 '` mostra o processo; pare com `Ctrl+C` no terminal dele ou `kill <pid>`. |
| "Não conseguimos falar com o servidor (…)" | A API não está rodando (ou está reiniciando), ou o endereço não é alcançável de onde o app roda. Confira com `curl <endereço>/health`. |
| `package.json does not exist` | O Expo foi rodado fora de `app/`. Entre em `app/` antes. |
| Expo Go: "The request timed out" / "offline" | O celular não alcança o PC. Use `--tunnel` e o endereço do PC no `EXPO_PUBLIC_API_URL` (passo 3b). |
| Expo Go: "signed in to Expo Go as … but not to Expo CLI" | Rode `npx expo login` com a mesma conta do Expo Go e suba o Expo de novo. |
| Site da Vercel não loga | O site está na internet e o backend no seu PC: precisa de um backend público com HTTPS (túnel ou hospedagem). |

Verificações antes de subir código:

```bash
cd app && npm run typecheck && npm run lint
cd backend && .venv/bin/pytest -q
```

Os testes usam um banco falso e **nunca chamam o Devin de verdade**. Para testar também no Postgres:
`TEST_DATABASE_URL=postgresql://hackia:hackia@localhost:5432/hackiabrasil .venv/bin/pytest -q`.

## Telas (rotas)

| Rota | Tela |
|---|---|
| `/` · `/perfil` · `/login` | Boas-vindas · escolha aluno/professora · entrar pelo e-mail |
| `/aluno` | Fluxo: identificação → interesses → modo → turma ou assunto → ponto de partida → questão → diagnóstico → explicação → reforço → superada → volta |
| `/aluno/inicio` · `trilha` · `atividades` · `progresso` | Abas do aluno |
| `/aluno/assunto` · `notificacoes` · `configuracoes` | Modo livre (pré-requisitos), avisos, preferências |
| `/professor/cadastro` | Criar conta da professora |
| `/professor` · `turma` · `alerta` · `diagnostico` | Turmas, painel da turma, alerta da IA, diagnóstico por pré-requisito |
| `/professor/alunos` · `aluno/[id]` | Lista e detalhe do aluno |
| `/professor/nova-turma` · `atividade` | Criar turma, anexar modelo de questão |

## Onde fica cada coisa no app

- `App.tsx` + `src/telas.tsx`: fluxo da questão (montado na rota `/aluno`)
- `src/api.ts`, `src/api-foto.ts`: cliente da API (URL em `app/.env`) e envio da foto
- `src/foto.tsx`: câmera abaixo das alternativas e resultado do OCR
- `src/sessao.ts`: conta logada (aluno ou professora), guardada no navegador
- `src/theme.ts`, `src/ui.tsx`, `src/desenhos.tsx`: identidade de caderno (ver `docs/DESIGN.md`); em `desenhos.tsx`
  também ficam a logo (`LogoLacuna`) e o quadro animado da explicação (`QuadroErro`, `montarRoteiro`)
- `src/ui-extra.tsx`: peças extras na mesma identidade (abas, linhas de lista, status)
- `src/telas-aluno.tsx`, `src/telas-professor.tsx`: demais telas
- `src/app/`: rotas (cada arquivo é uma tela)

## Onde fica cada coisa no backend

```
backend/main.py                         app FastAPI
backend/app/routers/                    rotas do CONTRATO.md (+ contas, resolucao/foto)
backend/app/services/devin.py           cliente da API v3 do Devin
backend/app/services/ia.py, preparo.py  textos da IA (enunciado, explicações) e pré-geração
backend/app/services/ocr.py             OCR da foto da resolução com o Devin
backend/app/services/painel.py          contagens e alerta do painel, a partir da memória de cada aluno
backend/app/services/questoes/          motor de questões (SymPy): gabarito e alternativas erradas
backend/app/schemas.py                  modelos Pydantic (espelham os tipos de app/src/api.ts)
backend/app/db.py                       conexão com o Postgres e as consultas (Repo)
backend/scripts/gerar_seed_demo.py      gera db/init/05_seed_demo.sql (professora, 6 turmas, 240 alunos)
backend/scripts/testar_devin.py         testa o OCR do Devin com uma foto real
db/init/                                schema e seed do banco
docker-compose.yml                      banco + API + site
```
