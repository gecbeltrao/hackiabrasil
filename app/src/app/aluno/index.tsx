import { router } from 'expo-router';

import App from '../../../App';

/** Fluxo do aluno (main): identificação → interesses → modo → turma → questão → diagnóstico → reforço → volta. */
export default function FluxoAluno() {
  return <App onConcluir={() => router.replace('/aluno/inicio')} />;
}
