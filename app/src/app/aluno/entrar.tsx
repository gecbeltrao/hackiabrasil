import { Link } from 'expo-router';

import { Tela } from '@/components/Tela';

export default function Entrar() {
  return (
    <Tela titulo="Entrar na turma" todo="código da turma, apelido e formulário de gostos (1 a 3 perguntas)">
      <Link href="/aluno/questao">Começar</Link>
    </Tela>
  );
}
