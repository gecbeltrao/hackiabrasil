// Sessão do aluno na demo (sem login): o fluxo do App.tsx grava aqui
// o que o aluno informou, e as outras telas leem.
import { ana } from './data/demo';

type Sessao = { apelido: string; gostos: string[]; turma: string | null };

const sessao: Sessao = { apelido: '', gostos: [], turma: null };

export function salvarSessao(parcial: Partial<Sessao>) {
  Object.assign(sessao, parcial);
}

export function lerSessao(): Sessao {
  return { ...sessao, apelido: sessao.apelido || ana.apelido, gostos: sessao.gostos.length ? sessao.gostos : ana.gostos };
}
