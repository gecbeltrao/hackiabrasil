import { router } from 'expo-router';
import { View } from 'react-native';

import { AppText, Button, Card, IconCircle, Screen } from '@/components/ui';

export default function Welcome() {
  return (
    <Screen
      gap={24}
      footer={
        <>
          <Button label="Entrar como aluna (Ana)" icon="arrow-forward" onPress={() => router.push('/aluno')} />
          <Button label="Entrar como professora" variant="secondary" onPress={() => router.push('/professor')} />
          <Button label="Ver componentes" variant="tertiary" onPress={() => router.push('/componentes')} />
        </>
      }
    >
      <View style={{ gap: 8, paddingTop: 24 }}>
        <AppText variant="caption" tone="primary">
          AdaptIA
        </AppText>
        <AppText variant="display">Aprenda no seu ritmo, a partir do que você gosta.</AppText>
        <AppText tone="muted">
          A plataforma descobre onde você trava, revisa a base que falta e conecta a matéria ao seu dia a dia.
        </AppText>
      </View>

      <View style={{ gap: 12 }}>
        <Card>
          <View style={{ flexDirection: 'row', gap: 12, alignItems: 'flex-start' }}>
            <IconCircle name="psychology" tone="primary" />
            <View style={{ flex: 1, gap: 2 }}>
              <AppText variant="titleSm">Diagnóstico do raciocínio</AppText>
              <AppText variant="bodySm" tone="muted">
                Encontramos o pré-requisito que está faltando.
              </AppText>
            </View>
          </View>
        </Card>
        <Card>
          <View style={{ flexDirection: 'row', gap: 12, alignItems: 'flex-start' }}>
            <IconCircle name="sports-soccer" tone="primary" />
            <View style={{ flex: 1, gap: 2 }}>
              <AppText variant="titleSm">Questões do seu mundo</AppText>
              <AppText variant="bodySm" tone="muted">
                Exercícios com futebol, música e o que mais você curtir.
              </AppText>
            </View>
          </View>
        </Card>
      </View>
    </Screen>
  );
}
