// Cliente da API, nos formatos do CONTRATO.md.
// USE_MOCK = true: respostas falsas que reproduzem o roteiro da Ana.
// USE_MOCK = false: chama o backend real em API_URL.

export const USE_MOCK = true;
export const API_URL = 'http://localhost:8000';

// ---------- Tipos ----------

export type Lacuna = 'sinal_menos_b' | 'delta_sinal' | 'divide_so_raiz';

export interface EntrarReq {
  codigo_turma: string; // vazio = modo livre
  apelido: string;
  gostos: string[];
}
export interface EntrarRes {
  aluno_id: string;
  turma_id: string | null;
  assunto: string | null;
}

export interface Alternativa {
  id: string;
  texto: string;
}
export interface QuestaoReq {
  aluno_id: string;
  habilidade_id: string;
}
export interface Questao {
  questao_id: string;
  habilidade_id: string;
  titulo?: string; // ex.: "Trajetória da bola" [extra, não está no contrato]
  enunciado: string;
  expressao: string;
  alternativas: Alternativa[];
}

export interface ResponderReq {
  aluno_id: string;
  questao_id: string;
  alternativa_id: string;
  resolucao?: string;
}
export interface Explicacao {
  diagnostico: string;
  teoria: string;
  formula: string;
  exemplo: string;
  calculo?: string; // "o que você calculou" [extra, não está no contrato]
}
export type Proximo =
  | { tipo: 'questao_base'; habilidade_id: string; voltar_para: string }
  | { tipo: 'voltar'; questao_id: string }
  | { tipo: 'avancar' };

export interface ResponderRes {
  correta: boolean;
  lacuna?: Lacuna;
  habilidade_base?: string;
  explicacao?: Explicacao;
  desenho?: Lacuna;
  resolucao?: string[]; // passos da resolução certa [extra, não está no contrato]
  proximo: Proximo;
}

// ---------- Cliente real ----------

async function post<T>(path: string, body: unknown): Promise<T> {
  const r = await fetch(API_URL + path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(`${path} falhou: ${r.status}`);
  return r.json() as Promise<T>;
}

// ---------- Mock (roteiro da Ana, igual ao design) ----------

const espera = (ms = 600) => new Promise((res) => setTimeout(res, ms));

const QUESTOES: Record<string, Questao> = {
  q1: {
    questao_id: 'q1',
    habilidade_id: 'funcao_2grau',
    titulo: 'Trajetória da Bola',
    enunciado:
      'Num chute, a altura da bola é h(t) = −t² + 5t − 6. Ela toca o chão quando h = 0, ' +
      'ou seja, quando t² − 5t + 6 = 0. Em quais instantes isso acontece?',
    expressao: 't² − 5t + 6 = 0',
    alternativas: [
      { id: 'A', texto: 't = −1 s  e  t = 6 s' }, // errou o sinal no Δ (Δ = 49)
      { id: 'B', texto: 't = 2 s  e  t = 3 s' }, // certa
      { id: 'C', texto: 't = −2 s  e  t = −3 s' }, // usou −b = −5 (erro da Ana)
      { id: 'D', texto: 't = 4,5 s  e  t = 5,5 s' }, // dividiu só a raiz por 2a
    ],
  },
  qb1: {
    questao_id: 'qb1',
    habilidade_id: 'regra_sinais',
    titulo: 'Praticando a regra de sinais',
    enunciado: 'Se b = −8, quanto vale −b?',
    expressao: '−(−8) = ?',
    alternativas: [
      { id: 'A', texto: '−8' },
      { id: 'B', texto: '+8' },
      { id: 'C', texto: '0' },
      { id: 'D', texto: '−16' },
    ],
  },
  qb2: {
    questao_id: 'qb2',
    habilidade_id: 'fracoes',
    titulo: 'Praticando frações',
    enunciado: 'O time fez 5 gols num jogo e 1 no outro. Qual a média de gols por jogo?',
    expressao: '(5 + 1) / 2 = ?',
    alternativas: [
      { id: 'A', texto: '5,5' },
      { id: 'B', texto: '3' },
      { id: 'C', texto: '6' },
      { id: 'D', texto: '0,5' },
    ],
  },
};

// habilidade de base → questão de reforço
const QUESTAO_BASE: Record<string, string> = { regra_sinais: 'qb1', fracoes: 'qb2' };

const GABARITO: Record<string, string> = { q1: 'B', qb1: 'B', qb2: 'B' };

const RESOLUCAO: Record<string, string[]> = {
  q1: [
    't² − 5t + 6 = 0',
    'a = 1, b = −5, c = 6, Δ = 25 − 24 = 1',
    't = (−(−5) ± 1) / 2 = (5 ± 1) / 2',
    't₁ = 3 s  e  t₂ = 2 s',
  ],
  qb1: ['−(−8) = +8', 'O oposto de −8 é +8.'],
  qb2: ['(5 + 1) / 2 = 6 / 2 = 3', 'O 2 divide o numerador inteiro: 5 + 1 = 6, e 6 / 2 = 3.'],
};

const ERROS_Q1: Record<string, { lacuna: Lacuna; habilidade_base: string; explicacao: Explicacao }> = {
  C: {
    lacuna: 'sinal_menos_b',
    habilidade_base: 'regra_sinais',
    explicacao: {
      diagnostico: 'Seu raciocínio em Bhaskara está no caminho certo. A dúvida está apenas na aplicação do sinal de −b.',
      calculo: 't = (−5 ± 1) / 2',
      teoria: 'O sinal de menos na fórmula significa o oposto de b.',
      formula: '−(−5) = +5',
      exemplo: 'No saldo de gols: anular 5 gols contra é o mesmo que ganhar 5 a favor.',
    },
  },
  A: {
    lacuna: 'delta_sinal',
    habilidade_base: 'regra_sinais',
    explicacao: {
      diagnostico: 'Você montou Bhaskara certinho. O ponto de atenção está no sinal dentro do Δ.',
      calculo: 'Δ = 25 + 24 = 49',
      teoria: 'Δ = b² − 4ac. Com a = 1 e c = 6, o termo −4ac vale −24.',
      formula: 'Δ = (−5)² − 4·1·6 = 25 − 24 = 1',
      exemplo: 'Se o time tem 25 pontos e perde 24 numa punição, fica com 1, não com 49.',
    },
  },
  D: {
    lacuna: 'divide_so_raiz',
    habilidade_base: 'fracoes',
    explicacao: {
      diagnostico: 'Os valores de Δ e −b estão certos. O 2a precisa dividir o numerador inteiro.',
      calculo: 't = 5 ± 1/2',
      teoria: 'Em x = (−b ± √Δ) / 2a, tudo o que está em cima é dividido por 2a.',
      formula: 't = (5 ± 1) / 2  →  3 ou 2',
      exemplo: 'Dividir 6 gols em 2 jogos: (5 + 1) / 2 = 3 por jogo, não 5 + 1/2.',
    },
  },
};

// questão base → questão original para onde voltar
const voltarPara: Record<string, string> = {};

const mock = {
  async entrar(req: EntrarReq): Promise<EntrarRes> {
    await espera();
    const livre = req.codigo_turma.trim() === '';
    return {
      aluno_id: 'a1',
      turma_id: livre ? null : 't1',
      assunto: livre ? null : 'funcao_2grau',
    };
  },

  async questao(req: QuestaoReq): Promise<Questao> {
    await espera(900); // a IA demora
    if (req.habilidade_id === 'funcao_2grau') return QUESTOES.q1;
    return QUESTOES[QUESTAO_BASE[req.habilidade_id] ?? 'qb1'];
  },

  async responder(req: ResponderReq): Promise<ResponderRes> {
    await espera(900);
    const correta = GABARITO[req.questao_id] === req.alternativa_id;
    const resolucao = RESOLUCAO[req.questao_id];

    if (correta) {
      const origem = voltarPara[req.questao_id];
      return origem
        ? { correta, resolucao, proximo: { tipo: 'voltar', questao_id: origem } }
        : { correta, resolucao, proximo: { tipo: 'avancar' } };
    }

    // errou a questão de base: continua na revisão
    if (req.questao_id !== 'q1') {
      const hab = QUESTOES[req.questao_id].habilidade_id;
      const e = hab === 'fracoes' ? ERROS_Q1.D : ERROS_Q1.C;
      return {
        correta,
        lacuna: e.lacuna,
        habilidade_base: hab,
        explicacao: e.explicacao,
        desenho: e.lacuna,
        proximo: { tipo: 'questao_base', habilidade_id: hab, voltar_para: voltarPara[req.questao_id] },
      };
    }

    const e = ERROS_Q1[req.alternativa_id] ?? ERROS_Q1.C;
    voltarPara[QUESTAO_BASE[e.habilidade_base]] = 'q1';
    return {
      correta,
      lacuna: e.lacuna,
      habilidade_base: e.habilidade_base,
      explicacao: e.explicacao,
      desenho: e.lacuna,
      proximo: { tipo: 'questao_base', habilidade_id: e.habilidade_base, voltar_para: 'q1' },
    };
  },
};

// ---------- API usada pelas telas ----------

export const api = USE_MOCK
  ? mock
  : {
      entrar: (req: EntrarReq) => post<EntrarRes>('/entrar', req),
      questao: (req: QuestaoReq) => post<Questao>('/questao', req),
      responder: (req: ResponderReq) => post<ResponderRes>('/responder', req),
    };

// Para reabrir uma questão já gerada (proximo.tipo === 'voltar').
// No backend real isso pode virar GET /questao/{id}; no mock vem do cache.
export async function buscarQuestao(questao_id: string): Promise<Questao | undefined> {
  if (!USE_MOCK) return undefined; // o backend não tem essa rota: quem chama usa a questão original guardada
  return QUESTOES[questao_id];
}

// `expressao` vem no formato do SymPy ("x**2 - 5*x + 6"); na tela vira "x² − 5x + 6".
const SOBRESCRITO: Record<string, string> = { '0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴', '5': '⁵', '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹' };

export function exibirExpressao(expressao: string): string {
  return expressao
    .replace(/\*\*(\d+)/g, (_, n: string) => [...n].map((d) => SOBRESCRITO[d]).join(''))
    .replace(/(\d)\s*\*\s*(?=[a-zA-Z(])/g, '$1')
    .replace(/\s*\*\s*/g, '·')
    .replace(/-/g, '−');
}
