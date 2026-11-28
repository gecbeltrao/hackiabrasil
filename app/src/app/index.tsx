import { Link } from 'expo-router';

import { Tela } from '@/components/Tela';

export default function Inicio() {
  return (
    <Tela titulo="Início" todo="escolher entre aluno e professor">
      <Link href="/aluno/entrar">Sou aluno</Link>
      <Link href="/aluno/livre">Estudar sozinho (modo livre)</Link>
      <Link href="/professor">Sou professor</Link>
    </Tela>
  );
}
