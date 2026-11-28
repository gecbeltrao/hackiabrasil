// Espelho de backend/app/schemas.py — mantenha os dois em sincronia.

export type Prerequisito = { id: string; nome: string; descricao: string };

export type Turma = { id: string; nome: string; codigo: string; assunto_id: string };

export type Aluno = { id: string; apelido: string; gostos: string[]; turma_id: string | null };

export type Alternativa = { id: string; texto: string };

export type Questao = {
  id: string;
  enunciado: string;
  alternativas: Alternativa[];
  prerequisito_id: string | null;
};

export type RespostaOut = { correta: boolean; lacuna: string | null; mensagem: string };

export type Alerta = { lacuna: string; afetados: number; total: number; texto: string };

export type Painel = { turma: Turma; alertas: Alerta[] };
