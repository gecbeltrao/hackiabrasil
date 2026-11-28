import { useLocalSearchParams } from 'expo-router';

import { TelaLogin } from '@/telas-aluno';

export default function Login() {
  const { perfil } = useLocalSearchParams<{ perfil?: string }>();
  return <TelaLogin perfil={perfil === 'professor' ? 'professor' : 'aluno'} />;
}
