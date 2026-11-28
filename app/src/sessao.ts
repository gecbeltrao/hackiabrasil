// Sessão da demo (sem senha): quem entrou e em qual turma a professora está.
// O login (POST /login) ou o cadastro do aluno (POST /entrar) gravam aqui; as telas leem.
// Na web fica no localStorage para sobreviver ao recarregar a página.
import { useEffect, useState } from 'react';

export type Sessao = {
  perfil: 'aluno' | 'professor' | null;
  alunoId: string | null;
  professorId: string | null;
  nome: string;
  gostos: string[];
  turmaId: string | null;
  assunto: string | null;
  /** Turma aberta no painel da professora. */
  turmaAtual: string | null;
};

const VAZIA: Sessao = {
  perfil: null,
  alunoId: null,
  professorId: null,
  nome: '',
  gostos: [],
  turmaId: null,
  assunto: null,
  turmaAtual: null,
};
const CHAVE = 'adaptia.sessao';

function armazenamento(): Storage | null {
  try {
    return typeof localStorage === 'undefined' ? null : localStorage;
  } catch {
    return null;
  }
}

function carregar(): Sessao {
  try {
    const salvo = armazenamento()?.getItem(CHAVE);
    return salvo ? { ...VAZIA, ...JSON.parse(salvo) } : { ...VAZIA };
  } catch {
    return { ...VAZIA };
  }
}

let sessao: Sessao = carregar();
const ouvintes = new Set<() => void>();

export function salvarSessao(parcial: Partial<Sessao>) {
  sessao = { ...sessao, ...parcial };
  armazenamento()?.setItem(CHAVE, JSON.stringify(sessao));
  ouvintes.forEach((f) => f());
}

export function sair() {
  sessao = { ...VAZIA };
  armazenamento()?.removeItem(CHAVE);
  ouvintes.forEach((f) => f());
}

export function lerSessao(): Sessao {
  return sessao;
}

export function useSessao(): Sessao {
  const [s, setS] = useState(sessao);
  useEffect(() => {
    const f = () => setS(sessao);
    ouvintes.add(f);
    return () => {
      ouvintes.delete(f);
    };
  }, []);
  return s;
}
