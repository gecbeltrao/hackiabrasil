import { Link, useLocalSearchParams } from 'expo-router';

import { Tela } from '@/components/Tela';

export default function PainelTurma() {
  const { turmaId } = useLocalSearchParams<{ turmaId: string }>();
  return (
    <Tela
      titulo="Painel da turma"
      todo="domina / aprendendo / travou por pré-requisito, alertas e lista de alunos (pensado também para o telão)"
    >
      <Link href={{ pathname: '/professor/modelo', params: { turmaId } }}>Anexar modelo de questão</Link>
      <Link href="/professor/aluno/demo">Ver aluno (exemplo)</Link>
    </Tela>
  );
}
