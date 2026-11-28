// Dados fictícios da demo — FONTE ÚNICA.
// Contagens, porcentagens e textos do alerta são DERIVADOS da lista de alunos
// abaixo; nenhuma tela deve digitar esses números à mão.
// Privacidade (escopo): do aluno guardamos só apelido, ano, gostos e histórico.

export type MasteryStatus = 'dominado' | 'aprendendo' | 'travado';
export type InterestId = 'futebol' | 'musica' | 'games' | 'skate' | 'cinema' | 'tecnologia' | 'arte';
export type PrereqId = 'potencias' | 'regra_sinais' | 'equacao_2grau' | 'bhaskara';
export type ErrorCode = 'SINAL_MENOS_B' | 'SINAL_DELTA' | 'DENOMINADOR_2A';

// ---------------------------------------------------------------- Escola / turma

export const school = { nome: 'E.E. Padre Alfredo', cidade: 'João Pessoa', uf: 'PB' } as const;

export const teacher = { id: 't-mariana', nome: 'Profa. Mariana', materia: 'Matemática' } as const;

/** As 6 turmas da professora (≈240 alunos, como no pitch). */
export const teacherClasses = [
  { id: 'c-1a', nome: '1º Ano A', codigo: 'MAT10A', alunos: 38, assunto: 'Função do 2º grau' },
  { id: 'c-1b', nome: '1º Ano B', codigo: 'MAT10B', alunos: 40, assunto: 'Função do 2º grau' },
  { id: 'c-1c', nome: '1º Ano C', codigo: 'MAT10C', alunos: 41, assunto: 'Função do 1º grau' },
  { id: 'c-2a', nome: '2º Ano A', codigo: 'MAT20A', alunos: 40, assunto: 'Progressões' },
  { id: 'c-2b', nome: '2º Ano B', codigo: 'MAT20B', alunos: 41, assunto: 'Progressões' },
  { id: 'c-3a', nome: '3º Ano A', codigo: 'MAT30A', alunos: 40, assunto: 'Estatística' },
] as const;

export const totalTeacherStudents = teacherClasses.reduce((s, c) => s + c.alunos, 0); // 240

/** Turma da demo. */
export const demoClass = teacherClasses[0];

// ---------------------------------------------------------------- Assunto e mapa

export const topic = {
  id: 'funcao_2grau',
  nome: 'Função do 2º grau',
  area: 'Álgebra',
  formula: 'f(x) = ax² + bx + c',
} as const;

/** Mapa de pré-requisitos revisado à mão (escopo: potências, sinais, equação, Bhaskara). */
export const prerequisites: { id: PrereqId; nome: string; descricao: string }[] = [
  { id: 'potencias', nome: 'Potências', descricao: 'Quadrados e regras de expoente' },
  { id: 'regra_sinais', nome: 'Regra de sinais', descricao: 'Oposto de um número negativo: −(−5) = +5' },
  { id: 'equacao_2grau', nome: 'Equação do 2º grau', descricao: 'Montar a equação e identificar a, b e c' },
  { id: 'bhaskara', nome: 'Fórmula de Bhaskara', descricao: 'Discriminante (Δ) e substituição na fórmula' },
];

// ---------------------------------------------------------------- Alunos

const NOMES = [
  'Ana S.', 'Lucas R.', 'Júlia M.', 'Pedro H.', 'Maria C.', 'João V.', 'Larissa F.', 'Davi A.',
  'Isabela N.', 'Rafael T.', 'Letícia B.', 'Mateus O.', 'Sofia L.', 'Enzo P.', 'Yasmin D.', 'Thiago G.',
  'Clara E.', 'Vinícius K.', 'Alice Q.', 'Bruno I.', 'Manuela J.', 'Caio U.',
  // a partir daqui: dominam a regra de sinais
  'Gabriel M.', 'Beatriz L.', 'Camila S.', 'Heitor N.', 'Valentina R.',
  'Arthur F.', 'Lívia T.', 'Samuel B.', 'Helena C.', 'Miguel D.', 'Lara P.', 'Gustavo A.',
  'Giovanna V.', 'Nicolas H.', 'Luana G.', 'Felipe O.',
];

const APRENDENDO_POTENCIAS = new Set([3, 8, 13, 19]);
const APRENDENDO_EQUACAO = new Set([5, 9, 14, 17, 24, 29, 33, 36]);
const TRAVADOS_EM_SINAIS = 22; // índices 0..21

export type Student = {
  id: string;
  apelido: string;
  interesses: InterestId[];
  mastery: Record<PrereqId, MasteryStatus>;
};

const INTERESSES_ROTATIVOS: InterestId[][] = [
  ['futebol'], ['musica'], ['games'], ['skate'], ['cinema'], ['tecnologia'], ['arte'],
];

export const students: Student[] = NOMES.map((apelido, i) => {
  const travadoSinais = i < TRAVADOS_EM_SINAIS;
  return {
    id: `s-${String(i + 1).padStart(2, '0')}`,
    apelido,
    interesses: i === 0 ? ['futebol', 'musica'] : INTERESSES_ROTATIVOS[i % INTERESSES_ROTATIVOS.length],
    mastery: {
      potencias: APRENDENDO_POTENCIAS.has(i) ? 'aprendendo' : 'dominado',
      regra_sinais: travadoSinais ? 'travado' : 'dominado',
      equacao_2grau: APRENDENDO_EQUACAO.has(i) ? 'aprendendo' : 'dominado',
      // quem erra o sinal de −b ainda não domina Bhaskara
      bhaskara: travadoSinais ? 'aprendendo' : 'dominado',
    },
  };
});

/** Persona principal. Estado ANTES do fluxo da demo. */
export const ana = students[0];
export const anaGrade = '1º ano do Ensino Médio';

if (students.length !== demoClass.alunos) {
  throw new Error(`demo.ts: ${students.length} alunos na lista, turma diz ${demoClass.alunos}`);
}

// ---------------------------------------------------------------- Derivados

export function countByStatus(prereq: PrereqId, list: Student[] = students) {
  const out: Record<MasteryStatus, number> = { dominado: 0, aprendendo: 0, travado: 0 };
  for (const s of list) out[s.mastery[prereq]]++;
  return out;
}

export const pct = (part: number, total: number) => Math.round((part / total) * 100);

/** Progresso do aluno no assunto = pré-requisitos dominados / total. */
export function topicProgress(s: Student) {
  const done = prerequisites.filter(p => s.mastery[p.id] === 'dominado').length;
  return { done, total: prerequisites.length, pct: pct(done, prerequisites.length) };
}

// ---------------------------------------------------------------- Alerta

/** Regra do alerta: mesma lacuna em ≥ 30% da turma. */
export const ALERT_THRESHOLD = 0.3;
export const MONITORES_SUGERIDOS = 5;

export function buildAlert(prereq: PrereqId, list: Student[] = students) {
  const total = list.length;
  const afetados = countByStatus(prereq, list).travado;
  if (afetados / total < ALERT_THRESHOLD) return null;
  const monitores = list.filter(s => s.mastery[prereq] === 'dominado').slice(0, MONITORES_SUGERIDOS);
  return {
    prereq,
    afetados,
    total,
    pct: pct(afetados, total),
    dominam: total - afetados,
    causa: `${afetados} de ${total} alunos erram a regra de sinais ao aplicar Bhaskara.`,
    evidencia: 'Com b = −5, calculam −b = −5 em vez de +5.',
    acao: 'Revise isso antes de continuar em funções. Sugestão: 10 minutos de revisão.',
    pares: `Estes ${monitores.length} alunos já dominam e podem ajudar em duplas.`,
    monitores,
  };
}

/** Alerta da demo: 22 de 38 (58%). */
export const demoAlert = buildAlert('regra_sinais')!;

// ---------------------------------------------------------------- Atividade

export const demoActivity = {
  id: 'a-funcao-raizes',
  classId: demoClass.id,
  titulo: 'Função do 2º grau: raízes',
  totalQuestoes: 5,
  prazo: '2026-11-30', // 2 dias a partir de 28/11
  recado: 'Atenção ao sinal de −b ao aplicar Bhaskara.',
} as const;

// ---------------------------------------------------------------- Questão da demo

/**
 * Equação-base do escopo: t² − 5t + 6 = 0  (a = 1, b = −5, c = 6, Δ = 1).
 * Contexto: h(t) = −t² + 5t é a altura da bola (m); h(0) = 0 (sai do chão),
 * altura máxima 6,25 m em t = 2,5 s. Pergunta: quando h(t) = 6 → t² − 5t + 6 = 0.
 * Gabarito calculado pelo back-end; cada alternativa errada mapeia um erro conhecido.
 */
export const demoQuestion = {
  id: 'q-chute-6m',
  activityId: demoActivity.id,
  indice: 1,
  contexto: 'futebol' as InterestId,
  titulo: 'A altura do chute',
  enunciado:
    'Num chute, a altura da bola é h(t) = −t² + 5t, em metros, t segundos depois do chute. ' +
    'Em quais instantes a bola está a 6 m de altura?',
  modelo: 'h(t) = −t² + 5t',
  equacaoBase: 't² − 5t + 6 = 0',
  coeficientes: { a: 1, b: -5, c: 6, delta: 1 },
  passos: [
    '−t² + 5t = 6',
    't² − 5t + 6 = 0   (a = 1, b = −5, c = 6)',
    'Δ = (−5)² − 4·1·6 = 1',
    't = (−(−5) ± 1) / 2 = (5 ± 1) / 2',
    't = 2 s  e  t = 3 s',
  ],
  opcoes: [
    { letra: 'A', texto: 't = 4 s e t = 6 s', correta: false, erro: 'DENOMINADOR_2A' as ErrorCode },
    { letra: 'B', texto: 't = 2 s e t = 3 s', correta: true, erro: null },
    { letra: 'C', texto: 't = −2 s e t = −3 s', correta: false, erro: 'SINAL_MENOS_B' as ErrorCode },
    { letra: 'D', texto: 't = −1 s e t = 6 s', correta: false, erro: 'SINAL_DELTA' as ErrorCode },
  ],
  interpretacao: 'A bola passa pelos 6 m na subida (2 s) e na descida (3 s).',
} as const;

export const errorCatalog: Record<ErrorCode, { prereq: PrereqId; resumo: string; rascunho: string }> = {
  SINAL_MENOS_B: {
    prereq: 'regra_sinais',
    resumo: 'Usou −b = −5 em vez de +5.',
    rascunho: 't = (−5 ± 1) / 2  →  t = −2 e t = −3',
  },
  SINAL_DELTA: {
    prereq: 'regra_sinais',
    resumo: 'Somou 4ac no discriminante: Δ = 25 + 24 = 49.',
    rascunho: 't = (5 ± 7) / 2  →  t = 6 e t = −1',
  },
  DENOMINADOR_2A: {
    prereq: 'bhaskara',
    resumo: 'Esqueceu de dividir por 2a.',
    rascunho: 't = 5 ± 1  →  t = 6 e t = 4',
  },
};

/** Resposta da Ana no roteiro: marca C. */
export const anaAnswer = 'C' as const;

// ---------------------------------------------------------------- Revisão da base

export const remediation = {
  erro: 'SINAL_MENOS_B' as ErrorCode,
  diagnostico: 'Seu caminho está certo até Bhaskara; o problema é o sinal de −b.',
  duracaoMin: 3,
  explicacao: [
    { titulo: 'A regra da fórmula', texto: 'Em x = (−b ± √Δ) / 2a, o sinal de menos significa “o oposto de b”.' },
    { titulo: 'Substituindo o valor', texto: 'Se b = −5, então −b = −(−5) = +5.' },
    { titulo: 'No saldo de gols', texto: 'Anular 5 gols sofridos é o mesmo que ganhar 5 de saldo: tirar um negativo soma.' },
  ],
  questaoBase: {
    enunciado: 'Se b = −8, quanto vale −b?',
    expressao: '−(−8) = ?',
    opcoes: [
      { letra: 'A', texto: '−8', correta: false },
      { letra: 'B', texto: '+8', correta: true },
      { letra: 'C', texto: '0', correta: false },
      { letra: 'D', texto: '−16', correta: false },
    ],
    feedback: 'Correto! O oposto de −8 é +8.',
  },
} as const;

/** Estado da Ana DEPOIS do fluxo (para telas de progresso / perfil). */
export const anaAfterDemo: Student = {
  ...ana,
  mastery: { ...ana.mastery, regra_sinais: 'dominado', bhaskara: 'dominado' },
};

// ---------------------------------------------------------------- Fluxos e navegação

/** Etapas do onboarding — o "Passo X de N" sai daqui. */
export const onboardingSteps = [
  { id: 'perfil', titulo: 'Como você vai usar?' },
  { id: 'identificacao', titulo: 'Como quer ser chamado?' }, // apelido + ano
  { id: 'interesses', titulo: 'O que você curte?' },
  { id: 'turma', titulo: 'Código da turma' }, // ou "estudar no modo livre"
] as const;

export const studentTabs = ['Início', 'Atividades', 'Progresso', 'Perfil'] as const;
export const teacherTabs = ['Turmas', 'Diagnóstico', 'Atividades', 'Alunos'] as const;
