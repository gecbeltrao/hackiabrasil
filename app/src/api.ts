// Cliente da API, nos formatos do CONTRATO.md.
// USE_MOCK = true: respostas falsas que reproduzem o roteiro da Ana.
// USE_MOCK = false: chama o backend real em API_URL.
// Sem mexer no código: EXPO_PUBLIC_USE_MOCK=false EXPO_PUBLIC_API_URL=http://<ip>:8000 npx expo start

export const USE_MOCK = (process.env.EXPO_PUBLIC_USE_MOCK ?? 'true') !== 'false';
export const API_URL = process.env.EXPO_PUBLIC_API_URL ?? 'http://localhost:8000';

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
  fechamento?: string; // frase que conecta a resposta ao tema [extra]
  enunciado: string;
  expressao: string;
  alternativas: Alternativa[];
}

export interface ResponderReq {
  aluno_id: string;
  questao_id: string;
  alternativa_id: string;
  resolucao?: string;
  analise_id?: string; // foto da resolução enviada antes (POST /resolucao/foto)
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

// Erro HTTP do backend; `detalhe` é o `detail` da resposta, quando vier texto.
export class ErroApi extends Error {
  constructor(
    readonly status: number,
    readonly detalhe?: string,
  ) {
    super(detalhe ?? `HTTP ${status}`);
  }
}

async function post<T>(path: string, body: unknown): Promise<T> {
  const r = await fetch(API_URL + path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  if (!r.ok) {
    const corpo = await r.json().catch(() => null);
    throw new ErroApi(r.status, typeof corpo?.detail === 'string' ? corpo.detail : undefined);
  }
  return r.json() as Promise<T>;
}

// ---------- Mock (roteiro da Ana, igual ao design) ----------

const espera = (ms = 600) => new Promise((res) => setTimeout(res, ms));

// Contexto por tema: a matemática é sempre t² − 5t + 6 = 0 (mesmas alternativas
// e mesmos erros mapeados); só muda a história em volta.
interface Contexto {
  titulo: string;
  enunciado: string;
  fechamento: string;
  exemplo: Record<Lacuna, string>;
  media: string; // enunciado da questão de frações
}
const CONTEXTOS: Record<string, Contexto> = {
  futebol: {
    titulo: 'Trajetória da Bola',
    enunciado: 'Num chute, a altura da bola é h(t) = −t² + 5t − 6. Ela toca o chão quando h = 0',
    fechamento: 'A bola sai do chão em t = 2 s e volta a tocá-lo em t = 3 s.',
    exemplo: {
      sinal_menos_b: 'No saldo de gols: anular 5 gols contra é o mesmo que ganhar 5 a favor.',
      delta_sinal: 'Se o time tem 25 pontos e perde 24 numa punição, fica com 1, não com 49.',
      divide_so_raiz: 'Dividir 6 gols em 2 jogos: (5 + 1) / 2 = 3 por jogo, não 5 + 1/2.',
    },
    media: 'O time fez 5 gols num jogo e 1 no outro. Qual a média de gols por jogo?',
  },
  games: {
    titulo: 'O Pulo do Personagem',
    enunciado: 'Num jogo de plataforma, a altura do personagem é h(t) = −t² + 5t − 6. Ele pisa na plataforma quando h = 0',
    fechamento: 'O personagem sai da plataforma em t = 2 s e pousa de novo em t = 3 s.',
    exemplo: {
      sinal_menos_b: 'Anular uma penalidade de −5 de vida é o mesmo que ganhar +5 de vida.',
      delta_sinal: 'Com 25 de XP e perdendo 24 num dano, sobra 1 de XP, não 49.',
      divide_so_raiz: 'Dividir 6 moedas entre 2 jogadores: (5 + 1) / 2 = 3 para cada, não 5 + 1/2.',
    },
    media: 'Você fez 5 pontos numa fase e 1 na outra. Qual a média de pontos por fase?',
  },
  musica: {
    titulo: 'O Confete do Show',
    enunciado: 'Num show, a altura de um confete lançado do palco é h(t) = −t² + 5t − 6. Ele toca o palco quando h = 0',
    fechamento: 'O confete sai do palco em t = 2 s e cai de volta em t = 3 s.',
    exemplo: {
      sinal_menos_b: 'Desfazer uma baixada de 5 no volume é o mesmo que aumentar o volume em 5.',
      delta_sinal: 'Com 25 pessoas na pista e saindo 24, fica 1, não 49.',
      divide_so_raiz: 'Dividir 6 batidas em 2 compassos: (5 + 1) / 2 = 3 por compasso, não 5 + 1/2.',
    },
    media: 'Uma música tocou 5 vezes num dia e 1 no outro. Qual a média por dia?',
  },
  skate: {
    titulo: 'O Ollie no Skate',
    enunciado: 'Num ollie, a altura do skate é h(t) = −t² + 5t − 6. Ele toca o chão quando h = 0',
    fechamento: 'O skate sai do chão em t = 2 s e volta a tocá-lo em t = 3 s.',
    exemplo: {
      sinal_menos_b: 'Desfazer uma queda que tirou 5 pontos é o mesmo que ganhar 5 pontos.',
      delta_sinal: 'Com 25 pontos e uma penalidade de 24, sobra 1 ponto, não 49.',
      divide_so_raiz: 'Dividir 6 manobras em 2 voltas: (5 + 1) / 2 = 3 por volta, não 5 + 1/2.',
    },
    media: 'Você acertou 5 manobras numa volta e 1 na outra. Qual a média por volta?',
  },
  cinema: {
    titulo: 'A Cena do Salto',
    enunciado: 'Numa cena de ação, a altura do dublê saltando é h(t) = −t² + 5t − 6. Ele toca o chão quando h = 0',
    fechamento: 'O dublê sai do chão em t = 2 s e pousa de novo em t = 3 s.',
    exemplo: {
      sinal_menos_b: 'Cortar uma cena que tirava 5 minutos do filme é o mesmo que ganhar 5 minutos.',
      delta_sinal: 'Uma série com 25 episódios que perde 24 fica com 1, não com 49.',
      divide_so_raiz: 'Dividir 6 episódios em 2 dias: (5 + 1) / 2 = 3 por dia, não 5 + 1/2.',
    },
    media: 'Você viu 5 episódios num dia e 1 no outro. Qual a média por dia?',
  },
  tecnologia: {
    titulo: 'O Voo do Drone',
    enunciado: 'A altura de um drone num teste é h(t) = −t² + 5t − 6. Ele toca o chão quando h = 0',
    fechamento: 'O drone sai do chão em t = 2 s e pousa de novo em t = 3 s.',
    exemplo: {
      sinal_menos_b: 'Desfazer um comando que apagava 5 arquivos é o mesmo que recuperar 5 arquivos.',
      delta_sinal: 'Com 25% de bateria e gastando 24%, sobra 1%, não 49%.',
      divide_so_raiz: 'Dividir 6 GB em 2 pastas: (5 + 1) / 2 = 3 GB cada, não 5 + 1/2.',
    },
    media: 'Um app foi baixado 5 vezes num dia e 1 no outro. Qual a média por dia?',
  },
  arte: {
    titulo: 'O Pincel no Ar',
    enunciado: 'Num lance de pintura, a altura do pincel arremessado é h(t) = −t² + 5t − 6. Ele toca a tela quando h = 0',
    fechamento: 'O pincel sai da tela em t = 2 s e toca de novo em t = 3 s.',
    exemplo: {
      sinal_menos_b: 'Apagar um borrão que tirava 5 cores é o mesmo que ganhar 5 cores de volta.',
      delta_sinal: 'Com 25 lápis e emprestando 24, sobra 1, não 49.',
      divide_so_raiz: 'Dividir 6 desenhos em 2 dias: (5 + 1) / 2 = 3 por dia, não 5 + 1/2.',
    },
    media: 'Você fez 5 desenhos num dia e 1 no outro. Qual a média por dia?',
  },
};
let contexto: Contexto = CONTEXTOS.futebol;

const QUESTOES: Record<string, Questao> = {
  q1: {
    questao_id: 'q1',
    habilidade_id: 'funcao_2grau',
    enunciado: '', // preenchido por personalizar()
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
    enunciado: '', // preenchido por personalizar()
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
    't₁ = 2 s  e  t₂ = 3 s',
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
      exemplo: '', // vem do tema
    },
  },
  A: {
    lacuna: 'delta_sinal',
    habilidade_base: 'regra_sinais',
    explicacao: {
      diagnostico: 'Você montou Bhaskara certinho. O ponto de atenção está no sinal dentro do Δ.',
      calculo: 'Δ = 25 + 24 = 49',
      teoria: 'Δ = b² − 4ac. Com a = 1 e c = 6, o termo −4ac vale −24.',
      formula: 'Δ = (−5)² − 4·1·6 = 1',
      exemplo: '', // vem do tema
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
      exemplo: '', // vem do tema
    },
  },
};

// questão base → questão original para onde voltar
const voltarPara: Record<string, string> = {};

// aplica o tema escolhido na questão e na explicação
function personalizar(q: Questao): Questao {
  if (q.questao_id === 'q1')
    return {
      ...q,
      titulo: contexto.titulo,
      enunciado: contexto.enunciado + ', ou seja, quando t² − 5t + 6 = 0. Em quais instantes isso acontece?',
      fechamento: contexto.fechamento,
    };
  if (q.questao_id === 'qb2') return { ...q, enunciado: contexto.media };
  return q;
}
const comExemplo = (lacuna: Lacuna, e: Explicacao): Explicacao => ({ ...e, exemplo: contexto.exemplo[lacuna] });

const mock = {
  async entrar(req: EntrarReq): Promise<EntrarRes> {
    await espera();
    contexto = CONTEXTOS[req.gostos[0]] ?? CONTEXTOS.futebol;
    const livre = req.codigo_turma.trim() === '';
    return {
      aluno_id: 'a1',
      turma_id: livre ? null : 't1',
      assunto: livre ? null : 'funcao_2grau',
    };
  },

  async questao(req: QuestaoReq): Promise<Questao> {
    await espera(900); // a IA demora
    if (req.habilidade_id === 'funcao_2grau') return personalizar(QUESTOES.q1);
    return personalizar(QUESTOES[QUESTAO_BASE[req.habilidade_id] ?? 'qb1']);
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
        explicacao: comExemplo(e.lacuna, e.explicacao),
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
      explicacao: comExemplo(e.lacuna, e.explicacao),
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
// No mock vem do cache. O backend real ainda não tem GET /questao/{id}: devolve
// undefined e quem chama reusa a questão que já tem (a do mock tem outra ordem de alternativas).
export async function buscarQuestao(questao_id: string): Promise<Questao | undefined> {
  if (!USE_MOCK) return undefined;
  const q = QUESTOES[questao_id];
  return q && personalizar(q);
}
