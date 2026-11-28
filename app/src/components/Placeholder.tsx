import { View } from 'react-native';

import { AppText, Card, IconCircle, Screen, type IconName } from '@/components/ui';

/** Tela provisória enquanto a versão final não é construída. */
export function Placeholder({ title, description, icon }: { title: string; description: string; icon: IconName }) {
  return (
    <Screen edges={['top']} gap={16}>
      <AppText variant="display" style={{ paddingTop: 8 }}>
        {title}
      </AppText>
      <Card>
        <View style={{ flexDirection: 'row', gap: 12, alignItems: 'center' }}>
          <IconCircle name={icon} />
          <AppText tone="muted" style={{ flex: 1 }}>
            {description}
          </AppText>
        </View>
      </Card>
    </Screen>
  );
}
