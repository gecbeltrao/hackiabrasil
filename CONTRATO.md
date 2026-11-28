# Contrato (rascunho para o time ajustar)

Combinado entre **telas do aluno**, **painel da professora**, **backend + IA** e **conteúdo + pitch**.
Baseado no escopo da demo: **Matemática, função do 2º grau**, fluxo da Ana.
Tudo em JSON, IDs são strings, backend em `http://localhost:8000`.


---

## Regras que valem para tudo
- **Múltipla escolha.** Cada alternativa errada corresponde a um erro conhecido. É o atalho de diagnóstico do escopo: a IA não precisa adivinhar o erro.
- **A IA só escreve texto** (contexto, explicação, alerta). Números, alternativas e gabarito vêm do código (SymPy).
- **Sem login.** O aluno entra com código da turma + apelido. Guardamos só apelido, gostos e histórico.

---

## Rotas

### 1. `POST /entrar` — tela **Gostos**
```json
// recebe
{ "codigo_turma": "1A-2026", "apelido": "Ana", "gostos": ["futebol"] }
// devolve
{ "aluno_id": "a1", "turma_id": "t1", "assunto": "funcao_2grau" }
```
`codigo_turma` vazio = **modo livre** (`turma_id: null`, `assunto: null`).

### 2. `POST /questao` — tela **Questão** (também usada na **Revisão**)
```json
// recebe
{ "aluno_id": "a1", "habilidade_id": "funcao_2grau" }
// devolve
{
  "questao_id": "q1",
  "habilidade_id": "funcao_2grau",
  "enunciado": "A altura da bola num chute segue x² − 5x + 6 = 0... em que instantes ela está no chão?",
  "expressao": "x² − 5x + 6 = 0",
  "alternativas": [
    { "id": "A", "texto": "x = 2 e x = 3" },
    { "id": "B", "texto": "x = −2 e x = −3" },
    { "id": "C", "texto": "x = −1 e x = 6" },
    { "id": "D", "texto": "x = 4,5 e x = 5,5" }
  ]
}
```

No exemplo, cada alternativa errada sai de um dos 3 erros (tabela da Rota 3):
- B `sinal_menos_b`: (−5 ± 1) / 2 → −2 e −3
- C `delta_sinal`: Δ = 25 + 24 = 49 → (5 ± 7) / 2 → −1 e 6
- D `divide_so_raiz`: 5 ± 1/2 → 4,5 e 5,5

Como o backend monta a questão:
1. Pega um **modelo de questão** (conteúdo / professora), por exemplo `a=1, b=-5, c=6`.
2. O SymPy calcula a resposta certa e cada alternativa errada, aplicando o erro dela (por exemplo, usar −b = −5).
3. O Devin só reescreve o enunciado com os gostos do aluno.

O gabarito **não** vai para o app.

### 3. `POST /responder` — tela **Diagnóstico**
```json
// recebe
{ "aluno_id": "a1", "questao_id": "q1", "alternativa_id": "B", "resolucao": "texto opcional" }
// devolve (errou)
{
  "correta": false,
  "lacuna": "sinal_menos_b",
  "habilidade_base": "regra_sinais",
  "explicacao": {
    "diagnostico": "Seu caminho está certo até Bhaskara; o problema é o sinal de −b.",
    "teoria": "Menos com menos dá mais...",
    "formula": "-(-5) = 5",
    "exemplo": "Saldo de gols: o time tinha −2 e tiraram −3 de punição..."
  },
  "desenho": "sinal_menos_b",
  "proximo": { "tipo": "questao_base", "habilidade_id": "regra_sinais", "voltar_para": "q1" }
}
// devolve (acertou)
{ "correta": true, "proximo": { "tipo": "voltar", "questao_id": "q1" } }
```
`proximo.tipo`:
- `questao_base`: o app chama `/questao` com a habilidade da base.
- `voltar`: depois de acertar a base, o app reabre a questão original.
- `avancar`: acertou a questão original; segue para a próxima.

`desenho` é a chave opcional de um desenho rough.js no app e tem uso independente de `lacuna`.

**Os 3 erros da demo**
| chave | erro | habilidade_base |
|---|---|---|
| `sinal_menos_b` | usa −b com o sinal trocado | `regra_sinais` |
| `delta_sinal` | erra o sinal de −4ac ou de b² no Δ | `potencias` / `regra_sinais` |
| `divide_so_raiz` | divide só a raiz por 2a, e não −b ± √Δ inteiro | `fracoes` |

### 4. `GET /turma/{turma_id}/painel` — **Painel da professora** (web)
```json
{
  "turma": { "id": "t1", "nome": "1º A", "total_alunos": 38 },
  "habilidades": [
    { "id": "regra_sinais", "titulo": "Regra de sinais", "dominam": 16, "aprendendo": 0, "travados": 22 }
  ],
  "alertas": [
    {
      "lacuna": "sinal_menos_b",
      "afetados": 22,
      "texto": "22 de 38 alunos erram a regra de sinais ao aplicar Bhaskara. Revise isso antes de continuar...",
      "ajudantes": ["Bia", "Caio", "Davi", "Edu", "Fê"]
    }
  ],
  "alunos": [ { "id": "a1", "apelido": "Ana", "taxa_acerto": 0.4, "status": "travado" } ]
}
```
O alerta aparece quando a mesma lacuna atinge **≥ 30% da turma**. A contagem é feita pelo código, e o Devin só escreve o `texto`.

---

## Rotas menores (só se sobrar tempo)
- `GET /prerequisitos?assunto=...`: **modo livre**. Para `funcao_2grau`, devolve o mapa feito à mão; para outros assuntos, a IA gera na hora.
- `POST /modelos`: tela simples da professora para anexar um modelo de questão (`habilidade_id`, `a`, `b`, `c`, `contexto_base`).
- `GET /aluno/{id}`: detalhe do aluno no painel. Dá para começar só com os dados de `/painel`.

---

## Extensões

Todos os campos abaixo são **opcionais**. As respostas podem omiti-los quando
não houver valor.

| Onde | Campo | Formato e uso |
|---|---|---|
| Objeto `turma` do painel, modelo de questão e resposta de `/questao` | `materia` | `matematica` ou `portugues`. A professora define a matéria da turma. |
| Resposta de `/questao` | `titulo` | Texto curto para a tela da questão. |
| Resposta de `/questao` | `expressao` | Texto de exibição, como `x² − 5x + 6 = 0`. Omitida quando o motor não produz uma expressão. |
| Entrada de `/entrar` | `gostos` | Até três IDs de `futebol`, `musica`, `games`, `skate`, `cinema`, `tecnologia` e `arte`. O padrão é `[]`. Refinamentos de perfil têm campo próprio (#25). |
| Resposta de `/responder` | `lacuna`, `habilidade_base` | Strings validadas pelo catálogo do motor. A lacuna identifica o erro de uma alternativa e a habilidade base identifica o conteúdo a revisar. A lacuna também pode aparecer em alertas do painel. |
| Resposta de `/responder` | `explicacao.calculo` | Texto que mostra o cálculo feito pelo aluno. |
| Resposta de `/responder` | `resolucao` | Lista de linhas de texto com a resolução correta. Na entrada da mesma rota, `resolucao` é o texto opcional do aluno. |
| Resposta de `/responder` | `explicacao.passos` | Lista de passos interativos da explicação. |

Cada passo tem `fala` e `cena` como strings, `parametros` como objeto JSON e
`pergunta` opcional. A pergunta tem `texto`, `alternativas` no formato
`[{ id, texto }]` e `correta` com o ID da alternativa certa. Esse gabarito
pertence à pergunta interativa da explicação. A IA escolhe a cena e escreve a
fala. Os números vêm do motor ou do modelo cadastrado pela professora.

---

## Dados (formato; o armazenamento ainda não está definido)
| tabela | colunas |
|---|---|
| `turmas` | id, codigo, nome, assunto |
| `alunos` | id, turma_id, apelido, gostos (text[]) |
| `habilidades` | id, titulo, prerequisitos (text[]) — mapa de função do 2º grau |
| `modelos` | id, habilidade_id, a, b, c, contexto_base |
| `questoes` | id, aluno_id, modelo_id, enunciado, alternativas (jsonb), gabarito |
| `respostas` | id, aluno_id, questao_id, alternativa_id, correta, lacuna, criada_em |

Os dados fictícios da turma (≈38 alunos, ~22 com `sinal_menos_b`) entram em `alunos` e `respostas`.

---

## Quem entrega o quê
- **Telas do aluno:** Gostos → Questão → Diagnóstico → Revisão (questão da base) → volta. Usam respostas falsas neste formato até o backend ficar pronto. ⚠️ "Trilha" está **fora** do escopo da demo; no máximo uma lista de pré-requisitos no modo livre.
- **Painel da professora:** consome `/painel`, mostra o alerta e a lista de alunos, e tem a tela de anexar modelo.
- **Backend + IA:** as 4 rotas, o SymPy (raízes e alternativas erradas) e os prompts do Devin (contextualizar, explicar, escrever o alerta).
- **Conteúdo + pitch:** mapa de pré-requisitos, modelos de questão (a, b, c), os 3 erros com explicação e desenho, dados fictícios e o roteiro da demo.
