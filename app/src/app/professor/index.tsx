import { Link } from 'expo-router';

import { Tela } from '@/components/Tela';

export default function Professor() {
  return (
    <Tela titulo="Professor" todo="criar turma e mostrar o código; listar turmas">
      <Link href="/professor/turma/demo">Abrir painel da turma (exemplo)</Link>
    </Tela>
  );
}
