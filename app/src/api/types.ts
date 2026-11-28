// Espelho de backend/app/schemas.py (CONTRATO.md) — mantenha os dois em sincronia.

export type Lacuna = 'sinal_menos_b' | 'delta_sinal' | 'divide_so_raiz';
export type StatusAluno = 'domina' | 'aprendendo' | 'travado';

// 1. POST /entrar — codigo_turma vazio = modo livre
export type EntrarIn = { codigo_turma: string; apelido: string; gostos: string[] };
export type EntrarOut = { aluno_id: string; turma_id: string | null; assunto: string | null };

// 2. POST /questao — o gabarito não vem para o app
export type QuestaoIn = { aluno_id: string; habilidade_id: string };
export type Alternativa = { id: string; texto: string };
export type QuestaoOut = {
  questao_id: string;
  habilidade_id: string;
  enunciado: string;
  expressao: string;
  alternativas: Alternativa[];
};

// 3. POST /responder — campos ausentes quando não se aplicam (ex.: acertou)
export type ResponderIn = {
  aluno_id: string;
  questao_id: string;
  alternativa_id: string;
  resolucao?: string;
};
export type Explicacao = { diagnostico: string; teoria: string; formula: string; exemplo: string };
export type Proximo =
  | { tipo: 'questao_base'; habilidade_id: string; voltar_para: string }
  | { tipo: 'voltar'; questao_id: string }
  | { tipo: 'avancar' };
export type ResponderOut = {
  correta: boolean;
  lacuna?: Lacuna;
  habilidade_base?: string;
  explicacao?: Explicacao;
  desenho?: string; // chave do desenho rough.js
  proximo: Proximo;
};

// 4. GET /turma/{turma_id}/painel
export type TurmaResumo = { id: string; nome: string; total_alunos: number };
export type HabilidadeStatus = {
  id: string;
  titulo: string;
  dominam: number;
  aprendendo: number;
  travados: number;
};
export type Alerta = { lacuna: Lacuna; afetados: number; texto: string; ajudantes: string[] };
export type AlunoResumo = { id: string; apelido: string; taxa_acerto: number; status: StatusAluno };
export type Painel = {
  turma: TurmaResumo;
  habilidades: HabilidadeStatus[];
  alertas: Alerta[];
  alunos: AlunoResumo[];
};

// Rotas menores (só se sobrar tempo)
export type Habilidade = { id: string; titulo: string; prerequisitos: string[] };
export type ModeloIn = { habilidade_id: string; a: number; b: number; c: number; contexto_base: string };
export type Modelo = ModeloIn & { id: string };
