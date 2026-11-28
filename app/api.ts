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

// ---------- Mock (roteiro da Ana) ----------

const espera = (ms = 600) => new Promise((res) => setTimeout(res, ms));

const QUESTOES: Record<string, Questao> = {
  q1: {
    questao_id: 'q1',
    habilidade_id: 'funcao_2grau',
    enunciado:
      'Num treino, a altura da bola depois do chute segue a equação x² − 5x + 6 = 0, ' +
      'em que x é o tempo em segundos. Em quais instantes a bola toca o chão?',
    expressao: 'x² − 5x + 6 = 0',
    alternativas: [
      { id: 'A', texto: 'x = 2 e x = 3' },
      { id: 'B', texto: 'x = −2 e x = −3' }, // usou −b = −5
      { id: 'C', texto: 'x = 1 e x = 6' }, // errou o sinal no Δ
      { id: 'D', texto: 'x = 2,5 ± 1' }, // dividiu só a raiz por 2a
    ],
  },
  qb1: {
    questao_id: 'qb1',
    habilidade_id: 'regra_sinais',
    enunciado:
      'O saldo de gols do time era −5. A federação anulou essa punição, ou seja, ' +
      'tirou o −5. Quanto é −(−5)?',
    expressao: '−(−5) = ?',
    alternativas: [
      { id: 'A', texto: '5' },
      { id: 'B', texto: '−5' },
      { id: 'C', texto: '0' },
      { id: 'D', texto: '−10' },
    ],
  },
};

const GABARITO: Record<string, string> = { q1: 'A', qb1: 'A' };

const ERROS_Q1: Record<string, { lacuna: Lacuna; habilidade_base: string; explicacao: Explicacao }> = {
  B: {
    lacuna: 'sinal_menos_b',
    habilidade_base: 'regra_sinais',
    explicacao: {
      diagnostico: 'Seu caminho está certo até Bhaskara; o problema é o sinal de −b.',
      teoria: 'Na fórmula, −b é o oposto de b. Se b = −5, então −b = −(−5). Menos com menos dá mais.',
      formula: 'b = −5  →  −b = −(−5) = 5',
      exemplo: 'Se o time tinha saldo −5 e anularam esse −5, o saldo sobe 5: −(−5) = 5.',
    },
  },
  C: {
    lacuna: 'delta_sinal',
    habilidade_base: 'regra_sinais',
    explicacao: {
      diagnostico: 'O erro está no cálculo do Δ: o sinal de −4ac.',
      teoria: 'Δ = b² − 4ac. Com a = 1 e c = 6, −4ac = −24. E b² é sempre positivo.',
      formula: 'Δ = (−5)² − 4·1·6 = 25 − 24 = 1',
      exemplo: '(−5)² é (−5)·(−5) = 25, não −25.',
    },
  },
  D: {
    lacuna: 'divide_so_raiz',
    habilidade_base: 'fracoes',
    explicacao: {
      diagnostico: 'Você dividiu só a raiz por 2a. O 2a divide o numerador inteiro.',
      teoria: 'x = (−b ± √Δ) / 2a: tudo o que está em cima é dividido por 2a.',
      formula: 'x = (5 ± 1) / 2  →  x = 3 ou x = 2',
      exemplo: 'Dividir 6 gols entre 2 jogos: (4 + 2)/2 = 3, não 4 + 2/2.',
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
    return req.habilidade_id === 'funcao_2grau' ? QUESTOES.q1 : QUESTOES.qb1;
  },

  async responder(req: ResponderReq): Promise<ResponderRes> {
    await espera(900);
    const correta = GABARITO[req.questao_id] === req.alternativa_id;

    if (correta) {
      const origem = voltarPara[req.questao_id];
      return origem
        ? { correta, proximo: { tipo: 'voltar', questao_id: origem } }
        : { correta, proximo: { tipo: 'avancar' } };
    }

    // errou a questão de base: mesma revisão de novo
    if (req.questao_id !== 'q1') {
      return {
        correta,
        lacuna: 'sinal_menos_b',
        habilidade_base: 'regra_sinais',
        explicacao: ERROS_Q1.B.explicacao,
        desenho: 'sinal_menos_b',
        proximo: { tipo: 'questao_base', habilidade_id: 'regra_sinais', voltar_para: voltarPara[req.questao_id] },
      };
    }

    const e = ERROS_Q1[req.alternativa_id] ?? ERROS_Q1.B;
    voltarPara.qb1 = 'q1'; // o mock só tem uma questão de base (qb1)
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
// No backend real isso pode virar GET /questao/{id}; no mock, vem do cache.
export async function buscarQuestao(questao_id: string): Promise<Questao | undefined> {
  return QUESTOES[questao_id];
}
