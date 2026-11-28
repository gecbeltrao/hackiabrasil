// Dados fictícios das telas fora do fluxo da questão — FONTE ÚNICA.
// O fluxo questão → diagnóstico → reforço usa src/api.ts (mock do CONTRATO.md).
// Contagens, porcentagens e o texto do alerta são DERIVADOS da lista de alunos;
// nenhuma tela deve digitar esses números à mão.
// Privacidade (escopo): do aluno guardamos só apelido, gostos e histórico.

export type Status = 'dominado' | 'aprendendo' | 'travado';
export type Gosto = 'futebol' | 'musica' | 'games' | 'skate' | 'cinema' | 'tecnologia' | 'arte';
/** IDs iguais aos do CONTRATO.md / src/api.ts. */
export type HabilidadeId = 'potencias' | 'regra_sinais' | 'fracoes' | 'bhaskara';

// ---------------------------------------------------------------- Escola / turmas

export const escola = { nome: 'E.E. Padre Alfredo', cidade: 'João Pessoa', uf: 'PB' } as const;
export const professora = { nome: 'Profa. Mariana', materia: 'Matemática' } as const;

/** As 6 turmas da professora (240 alunos, como no pitch). */
export const turmas = [
  { id: 't1', nome: '1º Ano A', codigo: 'MAT10A', alunos: 38, assunto: 'Função do 2º grau' },
  { id: 't2', nome: '1º Ano B', codigo: 'MAT10B', alunos: 40, assunto: 'Função do 2º grau' },
  { id: 't3', nome: '1º Ano C', codigo: 'MAT10C', alunos: 41, assunto: 'Função do 1º grau' },
  { id: 't4', nome: '2º Ano A', codigo: 'MAT20A', alunos: 40, assunto: 'Progressões' },
  { id: 't5', nome: '2º Ano B', codigo: 'MAT20B', alunos: 41, assunto: 'Progressões' },
  { id: 't6', nome: '3º Ano A', codigo: 'MAT30A', alunos: 40, assunto: 'Estatística' },
] as const;

export const totalAlunosProfessora = turmas.reduce((s, t) => s + t.alunos, 0); // 240
export const turmaDemo = turmas[0];

// ---------------------------------------------------------------- Assunto e mapa

export const assunto = { id: 'funcao_2grau', nome: 'Função do 2º grau', area: 'Álgebra', formula: 'f(x) = ax² + bx + c' } as const;

/** Mapa de pré-requisitos de função do 2º grau, feito à mão (escopo). */
export const prerequisitos: { id: HabilidadeId; nome: string; descricao: string }[] = [
  { id: 'potencias', nome: 'Potências', descricao: 'Quadrados e regras de expoente' },
  { id: 'regra_sinais', nome: 'Regra de sinais', descricao: 'O oposto de um negativo: −(−5) = +5' },
  { id: 'fracoes', nome: 'Frações', descricao: 'O denominador divide o numerador inteiro' },
  { id: 'bhaskara', nome: 'Fórmula de Bhaskara', descricao: 'Δ = b² − 4ac e x = (−b ± √Δ) / 2a' },
];

/** Modo livre: outros assuntos têm o mapa gerado pela IA na hora (sem questões na demo). */
export const assuntosLivres = [
  { id: 'funcao_2grau', nome: 'Função do 2º grau', revisado: true, prerequisitos: prerequisitos.map(p => p.nome) },
  { id: 'estatistica', nome: 'Média, moda e mediana', revisado: false, prerequisitos: ['Operações com decimais', 'Frações', 'Ordenação de números'] },
  { id: 'funcao_1grau', nome: 'Função do 1º grau', revisado: false, prerequisitos: ['Equação do 1º grau', 'Plano cartesiano', 'Regra de sinais'] },
  { id: 'porcentagem', nome: 'Porcentagem', revisado: false, prerequisitos: ['Frações', 'Proporção', 'Números decimais'] },
] as const;

// ---------------------------------------------------------------- Alunos

const APELIDOS = [
  'Ana', 'Lucas', 'Júlia', 'Pedro', 'Maria', 'João', 'Larissa', 'Davi', 'Isabela', 'Rafael', 'Letícia',
  'Mateus', 'Sofia', 'Enzo', 'Yasmin', 'Thiago', 'Clara', 'Vinícius', 'Alice', 'Bruno', 'Manuela', 'Caio',
  // daqui em diante: dominam a regra de sinais
  'Gabriel', 'Beatriz', 'Camila', 'Heitor', 'Valentina', 'Arthur', 'Lívia', 'Samuel', 'Helena', 'Miguel',
  'Lara', 'Gustavo', 'Giovanna', 'Nicolas', 'Luana', 'Felipe',
];

const TRAVADOS_EM_SINAIS = 22; // índices 0..21
const APRENDENDO_POTENCIAS = new Set([3, 8, 13, 19]);
const APRENDENDO_FRACOES = new Set([5, 9, 14, 17, 24, 29, 33, 36]);
const GOSTOS_ROTATIVOS: Gosto[] = ['musica', 'games', 'skate', 'cinema', 'tecnologia', 'arte', 'futebol'];

export type Aluno = {
  id: string;
  apelido: string;
  gostos: Gosto[];
  status: Record<HabilidadeId, Status>;
  questoesFeitas: number;
  acertos: number;
};

export const alunos: Aluno[] = APELIDOS.map((apelido, i) => {
  const travado = i < TRAVADOS_EM_SINAIS;
  const questoesFeitas = 6 + (i % 5);
  return {
    id: `a${i + 1}`,
    apelido,
    gostos: i === 0 ? ['futebol', 'musica'] : [GOSTOS_ROTATIVOS[i % GOSTOS_ROTATIVOS.length]],
    status: {
      potencias: APRENDENDO_POTENCIAS.has(i) ? 'aprendendo' : 'dominado',
      regra_sinais: travado ? 'travado' : 'dominado',
      fracoes: APRENDENDO_FRACOES.has(i) ? 'aprendendo' : 'dominado',
      // quem erra o sinal de −b ainda não domina Bhaskara
      bhaskara: travado ? 'aprendendo' : 'dominado',
    },
    questoesFeitas,
    // quem trava acerta menos (determinístico, sem aleatoriedade)
    acertos: travado ? Math.floor(questoesFeitas * 0.4) : questoesFeitas - (i % 2),
  };
});

/** Persona principal, ANTES do fluxo da demo. */
export const ana = alunos[0];
/** Ana DEPOIS de revisar a regra de sinais e acertar a questão. */
export const anaDepois: Aluno = { ...ana, status: { ...ana.status, regra_sinais: 'dominado', bhaskara: 'dominado' } };

if (alunos.length !== turmaDemo.alunos) {
  throw new Error(`demo.ts: ${alunos.length} alunos na lista, mas a turma diz ${turmaDemo.alunos}`);
}

// ---------------------------------------------------------------- Derivados

export const pct = (parte: number, total: number) => Math.round((parte / total) * 100);

export function contar(h: HabilidadeId, lista: Aluno[] = alunos) {
  const c: Record<Status, number> = { dominado: 0, aprendendo: 0, travado: 0 };
  for (const a of lista) c[a.status[h]]++;
  return c;
}

/** Progresso no assunto = pré-requisitos dominados / total. */
export function progresso(a: Aluno) {
  const feitos = prerequisitos.filter(p => a.status[p.id] === 'dominado').length;
  return { feitos, total: prerequisitos.length, pct: pct(feitos, prerequisitos.length) };
}

export const taxaAcerto = (a: Aluno) => pct(a.acertos, a.questoesFeitas);

/** Situação geral do aluno no painel. */
export const situacao = (a: Aluno): Status =>
  Object.values(a.status).includes('travado') ? 'travado' : Object.values(a.status).includes('aprendendo') ? 'aprendendo' : 'dominado';

// ---------------------------------------------------------------- Alerta (regra: ≥ 30% da turma)

export const LIMITE_ALERTA = 0.3;
export const AJUDANTES = 5;

export function montarAlerta(h: HabilidadeId, lista: Aluno[] = alunos) {
  const total = lista.length;
  const afetados = contar(h, lista).travado;
  if (afetados / total < LIMITE_ALERTA) return null;
  const ajudantes = lista.filter(a => a.status[h] === 'dominado').slice(0, AJUDANTES);
  return {
    lacuna: 'sinal_menos_b' as const,
    habilidade: h,
    afetados,
    total,
    pct: pct(afetados, total),
    dominam: total - afetados,
    texto: `${afetados} de ${total} alunos erram a regra de sinais ao aplicar Bhaskara.`,
    evidencia: 'Com b = −5, calculam −b = −5 em vez de +5.',
    acao: 'Revise isso antes de continuar em funções: 10 minutos de revisão.',
    passos: [
      'Retomar o oposto de um número negativo na reta numérica.',
      'Usar o saldo de gols: anular gols contra soma pontos.',
      `Formar duplas: ${ajudantes.length} alunos já dominam e podem ajudar.`,
    ],
    ajudantes,
  };
}

/** Alerta da demo: 22 de 38 (58%). */
export const alertaDemo = montarAlerta('regra_sinais')!;

// ---------------------------------------------------------------- Atividades e avisos

export const atividades = [
  { id: 'at1', titulo: 'Função do 2º grau: raízes', questoes: 5, feitas: 0, prazo: '30/11', status: 'pendente', origem: 'turma' },
  { id: 'at2', titulo: 'Reforço: regra de sinais', questoes: 2, feitas: 0, prazo: null, status: 'pendente', origem: 'ia' },
  { id: 'at3', titulo: 'Diagnóstico de potências', questoes: 4, feitas: 4, prazo: null, status: 'concluida', origem: 'turma' },
  { id: 'at4', titulo: 'Frações no dia a dia', questoes: 3, feitas: 3, prazo: null, status: 'concluida', origem: 'ia' },
] as const;

export const recadoProfessora = 'Turma, atenção ao sinal de −b ao aplicar Bhaskara.';

export const notificacoes = [
  { id: 'n1', origem: 'professora', icone: 'menu-book', titulo: 'Nova atividade: Função do 2º grau', texto: '5 questões com enunciados sobre futebol. Prazo: 30/11.', quando: 'Há 30 min', lida: false },
  { id: 'n2', origem: 'ia', icone: 'lightbulb-outline', titulo: 'Você superou a regra de sinais', texto: 'Acertou a questão de reforço e voltou para Bhaskara.', quando: 'Hoje, 11:20', lida: false },
  { id: 'n3', origem: 'ia', icone: 'schedule', titulo: '5 minutos de prática?', texto: 'Um exercício curto sobre vértice da parábola.', quando: 'Ontem, 18:30', lida: true },
] as const;

export const CITACAO_FREIRE = {
  texto: 'Ensinar não é transferir conhecimento, mas criar as possibilidades para a sua produção.',
  autor: 'Paulo Freire, Pedagogia da Autonomia',
};

// ---------------------------------------------------------------- Modelo de questão (professora)

const fmt = (n: number) => (Number.isInteger(n) ? String(n) : n.toFixed(2).replace(/\.?0+$/, '').replace('.', ','));
const par = (x1: number, x2: number) => `x = ${fmt(Math.min(x1, x2))} e x = ${fmt(Math.max(x1, x2))}`;

/**
 * Prévia do modelo ax² + bx + c: gabarito e uma alternativa errada por lacuna
 * conhecida (mesmas do CONTRATO.md). No backend isso é feito com SymPy.
 */
export function previaModelo(a: number, b: number, c: number) {
  if (!a) return { ok: false as const, motivo: 'O coeficiente a não pode ser zero.' };
  const delta = b * b - 4 * a * c;
  if (delta < 0) return { ok: false as const, motivo: `Δ = ${fmt(delta)}: sem raízes reais.` };
  const r = Math.sqrt(delta);
  const d2 = b * b + 4 * a * c; // erro: soma 4ac
  const r2 = Math.sqrt(Math.max(d2, 0));
  return {
    ok: true as const,
    delta,
    alternativas: [
      { texto: par((-b + r) / (2 * a), (-b - r) / (2 * a)), correta: true, lacuna: null },
      { texto: par((b + r) / (2 * a), (b - r) / (2 * a)), correta: false, lacuna: 'sinal_menos_b' },
      { texto: par((-b + r2) / (2 * a), (-b - r2) / (2 * a)), correta: false, lacuna: 'delta_sinal' },
      { texto: par(-b + r / (2 * a), -b - r / (2 * a)), correta: false, lacuna: 'divide_so_raiz' },
    ],
  };
}
