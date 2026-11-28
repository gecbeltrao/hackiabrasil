import type {
  EntrarIn,
  EntrarOut,
  Habilidade,
  Modelo,
  ModeloIn,
  Painel,
  QuestaoIn,
  QuestaoOut,
  ResponderIn,
  ResponderOut,
} from './types';

const BASE_URL = process.env.EXPO_PUBLIC_API_URL ?? 'http://localhost:8000';

async function req<T>(caminho: string, init?: RequestInit): Promise<T> {
  const r = await fetch(`${BASE_URL}${caminho}`, {
    ...init,
    headers: { 'Content-Type': 'application/json', ...init?.headers },
  });
  if (!r.ok) throw new Error(`${r.status} ${await r.text()}`);
  return r.json() as Promise<T>;
}

const post = <T,>(caminho: string, corpo: unknown) =>
  req<T>(caminho, { method: 'POST', body: JSON.stringify(corpo) });

// Rotas do CONTRATO.md
export const api = {
  health: () => req<{ status: string }>('/health'),
  entrar: (dados: EntrarIn) => post<EntrarOut>('/entrar', dados),
  questao: (dados: QuestaoIn) => post<QuestaoOut>('/questao', dados),
  responder: (dados: ResponderIn) => post<ResponderOut>('/responder', dados),
  painel: (turmaId: string) => req<Painel>(`/turma/${encodeURIComponent(turmaId)}/painel`),
  // Rotas menores (ainda 501 no backend)
  prerequisitos: (assunto: string) =>
    req<Habilidade[]>(`/prerequisitos?assunto=${encodeURIComponent(assunto)}`),
  criarModelo: (dados: ModeloIn) => post<Modelo>('/modelos', dados),
};
