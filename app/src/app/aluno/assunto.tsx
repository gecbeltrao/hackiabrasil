import { router } from 'expo-router';

import { TelaAssunto } from '@/telas-aluno';

export default function Assunto() {
  return (
    <TelaAssunto
      onVoltar={() => (router.canGoBack() ? router.back() : router.replace('/aluno/inicio'))}
      onComecar={(id) => router.push({ pathname: '/aluno', params: { assunto: id } })}
    />
  );
}
