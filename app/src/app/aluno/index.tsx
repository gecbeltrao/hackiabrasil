import { router, useLocalSearchParams } from 'expo-router';

import App from '../../../App';

/** Fluxo do aluno: identificação → interesses → modo → turma → questão → diagnóstico → reforço → volta.
 * Quem já entrou (sessão) vai direto para a questão; `?assunto=` escolhe o assunto do estudo livre. */
export default function FluxoAluno() {
  const { assunto } = useLocalSearchParams<{ assunto?: string }>();
  return <App key={assunto ?? 'turma'} assunto={assunto} onConcluir={() => router.replace('/aluno/inicio')} />;
}
