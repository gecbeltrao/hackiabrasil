import type { Aluno, Painel, Prerequisito, Questao, RespostaOut, Turma } from './types';

const BASE_URL = process.env.EXPO_PUBLIC_API_URL ?? 'http://localhost:8000';

async function req<T>(caminho: string, init?: RequestInit): Promise<T> {
  const r = await fetch(`${BASE_URL}${caminho}`, {
    ...init,
    headers: { 'Content-Type': 'application/json', ...init?.headers },
  });
  if (!r.ok) throw new Error(`${r.status} ${await r.text()}`);
  return r.json() as Promise<T>;
}

const post = <T,>(caminho: string, corpo?: unknown) =>
  req<T>(caminho, { method: 'POST', body: corpo === undefined ? undefined : JSON.stringify(corpo) });

export const api = {
  health: () => req<{ status: string }>('/health'),
  prerequisitos: (assuntoId: string) => req<Prerequisito[]>(`/assuntos/${assuntoId}/prerequisitos`),
  criarTurma: (nome: string) => post<Turma>('/turmas', { nome }),
  entrarTurma: (codigo: string, apelido: string, gostos: string[]) =>
    post<Aluno>('/turmas/entrar', { codigo, apelido, gostos }),
  painel: (turmaId: string) => req<Painel>(`/turmas/${turmaId}/painel`),
  proximaQuestao: (alunoId: string) => post<Questao>(`/questoes/proxima?aluno_id=${alunoId}`),
  responder: (questaoId: string, alunoId: string, alternativaId: string) =>
    post<RespostaOut>(`/questoes/${questaoId}/responder`, { aluno_id: alunoId, alternativa_id: alternativaId }),
};
