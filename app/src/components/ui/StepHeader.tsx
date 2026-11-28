import { router } from 'expo-router';
import { Pressable, View } from 'react-native';

import { colors, layout } from '@/theme/tokens';
import { AppText } from './AppText';
import { Icon } from './Icon';
import { ProgressBar } from './ProgressBar';

type Props = {
  title?: string;
  /** Etapa atual (1-based) e total — sempre derivados de uma lista, nunca digitados. */
  step?: { current: number; total: number };
  action?: 'back' | 'close';
  onAction?: () => void;
};

export function StepHeader({ title, step, action = 'back', onAction }: Props) {
  const handle = onAction ?? (() => (router.canGoBack() ? router.back() : router.replace('/')));
  return (
    <View
      style={{
        backgroundColor: colors.bg,
        borderBottomWidth: 1,
        borderBottomColor: colors.border,
        paddingHorizontal: layout.screenPadding,
        paddingBottom: step ? 12 : 8,
        paddingTop: 4,
        gap: 10,
      }}
    >
      <View style={{ flexDirection: 'row', alignItems: 'center', minHeight: layout.touchMin }}>
        <Pressable
          onPress={handle}
          accessibilityRole="button"
          accessibilityLabel={action === 'back' ? 'Voltar' : 'Fechar'}
          hitSlop={8}
          style={({ pressed }) => ({
            width: 40,
            height: 40,
            borderRadius: 12,
            borderWidth: 1,
            borderColor: pressed ? colors.borderStrong : colors.border,
            backgroundColor: colors.surface,
            alignItems: 'center',
            justifyContent: 'center',
          })}
        >
          <Icon name={action === 'back' ? 'arrow-back' : 'close'} size={20} />
        </Pressable>
        <AppText variant="titleSm" align="center" numberOfLines={1} style={{ flex: 1, marginHorizontal: 8 }}>
          {title ?? ''}
        </AppText>
        <View style={{ width: 40, alignItems: 'flex-end' }}>
          {step && (
            <AppText variant="label" tone="muted">
              {step.current}/{step.total}
            </AppText>
          )}
        </View>
      </View>
      {step && <ProgressBar value={step.current / step.total} height={4} />}
    </View>
  );
}
