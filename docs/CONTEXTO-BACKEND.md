# Backend: contexto para o Ricardo e o Rodrigo

> ## ⚠️ É hackathon: não temos tempo.
> A demo precisa rodar com **dados reais**: banco no Docker, nada de mock, e com o **Devin fazendo o OCR** da foto do caderno.
> **Comecem já a trocar os mocks** pelas consultas no banco, na ordem da lista abaixo.
> Cada rota que ainda devolve `mocks.py` é uma rota que não conta na demo.

## 1. O que já está pronto

| Branch | O que tem | Estado |
|---|---|---|
| `main` | App com Expo Router e todas as telas na identidade de caderno | aceito (#21, #24) |
| `feat/foto-resolucao` | App: botão de câmera abaixo das alternativas, envio da foto e consulta do resultado | PR para a `main` |
| **`feat/ocr-devin-docker`** | Backend: **Docker + Postgres** no lugar do Supabase, **OCR com o Devin**, rotas da foto, schema e seed | PR para a `feat/7-backend-contrato` |

A `feat/ocr-devin-docker` saiu da `feat/7-backend-contrato` (Rodrigo). Os 28 testes que já existiam continuam passando, e mais 10 novos (38 no total).

### O que entrou no backend

- **`docker-compose.yml`** (na raiz): Postgres 16 + API, com recarga automática do código.
- **`backend/db/init/001_schema.sql`**: o **estado final** das migrações do Supabase (`feat/11-entrar`), sem RLS, mais a tabela `resolucoes`.
- **`backend/db/init/002_seed.sql`**: turma **MAT10A**, 38 alunos, a questão da bola respondida por todos (**22 com `sinal_menos_b`**, 16 certos), habilidades e o modelo `a=1, b=−5, c=6`. São os mesmos números das telas do app.
- **`app/db.py`**: pool do psycopg 3. Numa rota: `db = Depends(get_db)` e depois `db.execute("select …", (x,)).fetchone()`, que devolve um dict.
- **`app/services/devin.py`**: cliente completo da API **v3**. Faz upload do anexo, cria a sessão com `structured_output_schema`, consulta até sair o resultado e encerra a sessão para não gastar ACU.
- **`app/services/ocr.py`**: o prompt, o JSON Schema da resposta e o modo mock (entra quando não há chave).
- **`app/routers/resolucao.py`**: `POST /resolucao/foto` e `GET /resolucao/{id}`. O formato está no `CONTRATO.md`, seção 3b.
- **`scripts/testar_devin.py`**: testa o Devin com uma foto real, fora do app.

## 2. Instalar no Windows (uma vez)

1. **Windows 10 22H2 ou 11, 64 bits, com 8 GB de RAM ou mais.**
2. **Virtualização ligada na BIOS** (VT-x / AMD-V). Para conferir: Gerenciador de Tarefas → Desempenho → CPU → "Virtualização: Habilitado".
3. **WSL 2.** No PowerShell **como administrador**:
   ```powershell
   wsl --install
   ```
   Reinicie o PC. Depois rode `wsl --update`.
4. **Docker Desktop** (https://www.docker.com/products/docker-desktop/). Na instalação, deixe marcado **"Use WSL 2 instead of Hyper-V"**. **Abra o Docker Desktop** antes de usar o `docker compose`; a baleia na bandeja precisa ficar verde.
5. **Git for Windows** (https://git-scm.com/download/win).
6. *(Só para rodar o app)* **Node.js 20 LTS ou mais novo** (https://nodejs.org).

Para conferir:
```powershell
docker --version
docker compose version
wsl --status
```

Se o Firewall do Windows perguntar na primeira vez que a API subir, **permita**. Sem isso, o celular não acessa a porta 8000.

## 3. Rodar

```bash
git fetch && git switch feat/ocr-devin-docker
cp backend/.env.example backend/.env          # no PowerShell: copy backend\.env.example backend\.env
# preencha DEVIN_API_KEY e DEVIN_ORG_ID no backend/.env
docker compose up --build
```

- API: http://localhost:8000/docs
- Banco: `localhost:5432`, usuário, senha e banco `adaptia`. Dá para abrir no DBeaver ou no pgAdmin.
- Mudou o schema ou o seed? `docker compose down -v` e suba de novo. **Isso apaga o banco.**
- Porta ocupada? `API_PORT=8010 DB_PORT=5433 docker compose up`.
- Testes: `docker compose exec api sh -c "pip install -r requirements-dev.txt && pytest -q"` (a imagem só traz as dependências de produção).

App apontando para o backend real (no PC):
```bash
cd app
EXPO_PUBLIC_USE_MOCK=false EXPO_PUBLIC_API_URL=http://localhost:8000 npx expo start
```
No PowerShell: `$env:EXPO_PUBLIC_USE_MOCK="false"; $env:EXPO_PUBLIC_API_URL="http://<IP-do-PC>:8000"; npx expo start`.
No celular, `localhost` é o próprio celular: use o IP do PC.

## 4. Devin: o que vocês precisam saber

**Como funciona:** o Devin não tem chamada síncrona. Cada pedido é uma **sessão** (uma VM) que leva de segundos a **minutos**. O fluxo do OCR é:
1. sobe a foto (`POST /attachments`);
2. cria a sessão com `attachment_urls` e um JSON Schema obrigatório;
3. consulta a cada 5 s até aparecer `structured_output`;
4. encerra a sessão.

Por isso o app envia a foto e consulta depois, sem travar o aluno.

**Configuração (`backend/.env`):**
- `DEVIN_API_KEY`: chave `cog_...` de um *service user* (Devin → Settings → Devin API → Service users), com a permissão `UseDevinSessions`.
- `DEVIN_ORG_ID`: o id da organização.
- `DEVIN_MODE=fast` (2,5x mais rápido, 2x mais caro), `DEVIN_MAX_ACU=2`, `DEVIN_TIMEOUT=300`.

**🔴 Primeira coisa a fazer com a chave:**
```bash
docker compose exec api python -m scripts.testar_devin /app/scripts/minha_foto.jpg
```
(coloque uma foto real de caderno em `backend/scripts/`)

**A documentação do Devin não diz se ele lê imagens anexadas.** Esse é o maior risco do plano. O script mostra:
- o link da sessão (abram e vejam o Devin trabalhando);
- quanto tempo levou;
- o JSON que voltou.

Decidam com esse resultado:
- **Leu bem e em menos de ~1 min:** segue o plano.
- **Leu, mas demora:** mantém o fluxo assíncrono, que o app já suporta, e mostra o resultado na tela de diagnóstico quando chegar.
- **Não lê imagem:** avisem o Mikael na hora para decidirmos o plano B.

**Não chamem o Devin dentro de `/questao` ou `/responder` esperando a resposta.** Uma sessão leva minutos e a demo trava. Para contextualizar enunciados e escrever explicações e o alerta:
- gerem antes, num script, e guardem no banco (por modelo × gosto, por lacuna);
- ou disparem em segundo plano (`BackgroundTasks`, como em `routers/resolucao.py`) e usem um texto padrão até o resultado chegar.

O alerta do painel já tem cache: a tabela `alertas`.

## 5. Tirar os mocks: ordem e o que fazer

| # | Rota | O que fazer | Hoje |
|---|---|---|---|
| **#11** | `POST /entrar` | Portar o código da `feat/11-entrar` de Supabase para SQL (`get_db`). A lógica de normalizar o código da turma já está lá. | mock |
| **#12** | `POST /questao` | Montar a partir de `modelos` + SymPy (`matematica.alternativas_bhaskara`, ainda `TODO`), **gravar em `questoes`** (alternativas com `lacuna`, gabarito) e devolver sem o gabarito. Enunciado contextualizado: pré-gerado (ver item 4). | mock |
| **#13** | `POST /responder` | Ler a questão no banco, comparar com o `gabarito`, achar a `lacuna` da alternativa, **gravar em `respostas`** (com `analise_id` se veio foto) e montar o `proximo`. | mock |
| **#14** | `GET /turma/{id}/painel` | Contagens com SQL a partir de `respostas` (exemplo abaixo). Alerta se a lacuna afetar `≥ ALERTA_LIMIAR`. Texto do alerta pelo cache em `alertas`. | mock |
| #15 | `/aluno/{id}`, `/prerequisitos`, `/modelos` | Rotas menores, só depois das quatro acima. | 501 |
| app | `src/api.ts` | `EXPO_PUBLIC_USE_MOCK=false` assim que as 4 rotas estiverem reais. | mock |

Exemplo para o painel (#14):
```sql
select r.lacuna, count(distinct r.aluno_id) as afetados
from respostas r join alunos a on a.id = r.aluno_id
where a.turma_id = %s and r.lacuna is not null
group by r.lacuna;
```

**⚠️ Gabarito diferente entre os mocks.** No `backend/app/mocks.py` a alternativa **A** é a correta; no app (`src/api.ts`) e no seed do banco é a **B** (C = `sinal_menos_b`, A = `delta_sinal`, D = `divide_so_raiz`). Usem **o seed como verdade**. Quando o #12 gerar as alternativas pelo SymPy, embaralhar não tem problema, desde que a `lacuna` de cada uma fique salva em `questoes.alternativas`.

## 6. Pronto para a demo quando

- [ ] `docker compose up` sobe no PC de quem vai apresentar
- [ ] `/entrar`, `/questao`, `/responder` e `/painel` leem e gravam no Postgres (zero `mocks.py`)
- [ ] `scripts/testar_devin` funciona com uma foto real
- [ ] App com `EXPO_PUBLIC_USE_MOCK=false` faz o roteiro da Ana inteiro
- [ ] Painel da professora mostra o alerta 22/38 calculado do banco
- [ ] A foto da Ana mostra o passo errado vindo do Devin

## 7. Rodar no celular (o que já aprendemos)

- **Wi-Fi do evento:** isola os aparelhos, então o celular não enxerga o PC. Usem o hotspot do celular ou `npm run start:tunnel` no app.
- **Hotspot do iPhone 5G:** pode ser **só IPv6**. O compose já sobe a API em `::` (IPv4 + IPv6). Na URL use colchetes: `http://[2804:…]:8000`.
- **iPhone com Expo Go:** precisa estar logado na **mesma conta Expo** de quem rodou `npx expo start`.
