// Cliente da API (backend FastAPI + Postgres), nos formatos do CONTRATO.md.
// A URL vem de app/.env (EXPO_PUBLIC_API_URL). No celular, use o IP da máquina, não localhost.

export const API_URL = (process.env.EXPO_PUBLIC_API_URL ?? 'http://localhost:8000').replace(/\/$/, '');

// ---------- Tipos ----------

export type Lacuna = 'sinal_menos_b' | 'delta_sinal' | 'divide_so_raiz';

export interface EntrarReq {
  codigo_turma: string; // vazio = modo livre
  apelido: string;
  gostos: string[];
  login?: string; // e-mail opcional: com ele o aluno entra de novo pelo /login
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

/** A API manda a expressão em notação do SymPy (x**2 - 5*x + 6); aqui vira x² − 5x + 6 = 0. */
export function exibirExpressao(q: Pick<Questao, 'expressao' | 'habilidade_id'>) {
  const e = q.expressao
    .replace(/\*\*2/g, '²')
    .replace(/\*\*3/g, '³')
    .replace(/\*\*(\d+)/g, '^$1')
    .replace(/(\d)\*([a-zA-Z(])/g, '$1$2')
    .replace(/\*/g, '·')
    .replace(/-/g, '−');
  return q.habilidade_id === 'funcao_2grau' && !e.includes('=') ? `${e} = 0` : e;
}

// ---------- Painel, contas e telas fora do fluxo ----------

/** Como o backend chama o status (memória do aluno). */
export type Status = 'domina' | 'aprendendo' | 'travado';

export interface LoginRes {
  perfil: 'aluno' | 'professor';
  id: string;
  nome: string;
  gostos: string[];
  turma_id: string | null;
  assunto: string | null;
}

export interface Alerta {
  lacuna: Lacuna;
  afetados: number;
  texto: string;
  ajudantes: string[];
  habilidade_base?: string;
  total?: number;
  evidencia?: string;
  raciocinio?: string;
  acao?: string;
  passos: string[];
}

export interface TurmaDaProfessora {
  id: string;
  nome: string;
  codigo: string;
  assunto: string;
  assunto_titulo: string;
  total_alunos: number;
  alertas: Alerta[];
}

export interface Professor {
  id: string;
  nome: string;
  materia: string;
  escola: string | null;
  cidade: string | null;
  uf: string | null;
  total_alunos: number;
  turmas: TurmaDaProfessora[];
}

export interface HabilidadeStatus {
  id: string;
  titulo: string;
  dominam: number;
  aprendendo: number;
  travados: number;
}

export interface AlunoResumo {
  id: string;
  apelido: string;
  taxa_acerto: number; // 0..1
  status: Status;
  questoes_feitas: number;
  habilidades: Record<string, Status>;
}

export interface Painel {
  turma: { id: string; nome: string; total_alunos: number; codigo: string; assunto: string; assunto_titulo: string };
  habilidades: HabilidadeStatus[];
  alertas: Alerta[];
  alunos: AlunoResumo[];
}

export interface AlunoDetalhe {
  id: string;
  apelido: string;
  gostos: string[];
  turma: {
    id: string;
    nome: string;
    codigo: string;
    assunto: string;
    assunto_titulo: string;
    professor: string | null;
    escola: string | null;
  } | null;
  assunto: string;
  assunto_titulo: string;
  questoes_feitas: number;
  acertos: number;
  taxa_acerto: number;
  status: Status;
  habilidades: { id: string; titulo: string; descricao: string | null; status: Status }[];
  lacunas_abertas: Lacuna[];
  atividades: { id: string; titulo: string; habilidade_id: string }[];
}

export interface Habilidade {
  id: string;
  titulo: string;
  descricao: string | null;
  prerequisitos: string[];
}

export interface Assunto {
  id: string;
  titulo: string;
  descricao: string | null;
  prerequisitos: Habilidade[];
}

export interface ModeloReq {
  habilidade_id: string;
  a: number;
  b: number;
  c: number;
  contexto_base?: string;
  turma_id?: string;
}

export interface PreviaModelo {
  expressao: string;
  alternativas: { id: string; texto: string; correta: boolean; lacuna: Lacuna | null }[];
}

// ---------- Cliente ----------

/** Erro com a mensagem que o backend mandou em `detail` (já em português). */
export class ErroApi extends Error {
  constructor(
    public status: number,
    mensagem: string,
  ) {
    super(mensagem);
  }
}

async function pedir<T>(path: string, init?: RequestInit): Promise<T> {
  let r: Response;
  try {
    r = await fetch(API_URL + path, init);
  } catch {
    throw new ErroApi(0, `Não conseguimos falar com o servidor (${API_URL}).`);
  }
  if (!r.ok) {
    const corpo = await r.json().catch(() => null);
    const detalhe = typeof corpo?.detail === 'string' ? corpo.detail : `${path} falhou (${r.status})`;
    throw new ErroApi(r.status, detalhe);
  }
  return r.json() as Promise<T>;
}

const get = <T>(path: string) => pedir<T>(path);
const post = <T>(path: string, body: unknown) =>
  pedir<T>(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });

export const api = {
  entrar: (req: EntrarReq) => post<EntrarRes>('/entrar', req),
  questao: (req: QuestaoReq) => post<Questao>('/questao', req),
  responder: (req: ResponderReq) => post<ResponderRes>('/responder', req),

  login: (login: string) => post<LoginRes>('/login', { login }),
  criarProfessora: (req: { nome: string; login: string; escola?: string }) => post<LoginRes>('/professores', req),
  professor: (id: string) => get<Professor>(`/professor/${encodeURIComponent(id)}`),
  criarTurma: (req: { professor_id: string; nome: string; ano: number; assunto?: string }) =>
    post<{ id: string; nome: string; codigo: string; assunto: string }>('/turmas', req),
  painel: (turmaId: string) => get<Painel>(`/turma/${encodeURIComponent(turmaId)}/painel`),
  aluno: (id: string) => get<AlunoDetalhe>(`/aluno/${encodeURIComponent(id)}`),
  assuntos: () => get<Assunto[]>('/assuntos'),
  prerequisitos: (assunto: string) => get<Habilidade[]>(`/prerequisitos?assunto=${encodeURIComponent(assunto)}`),
  previaModelo: (req: ModeloReq) => post<PreviaModelo>('/modelos/previa', req),
  criarModelo: (req: ModeloReq) => post<ModeloReq & { id: string }>('/modelos', req),
};
