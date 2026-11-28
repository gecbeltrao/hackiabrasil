import { useLocalSearchParams } from 'expo-router';

import { TelaAlunoDetalhe } from '@/telas-professor';

export default function AlunoDetalhe() {
  const { id } = useLocalSearchParams<{ id: string }>();
  return <TelaAlunoDetalhe id={String(id)} />;
}
