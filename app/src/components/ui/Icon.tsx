import MaterialIcons from '@expo/vector-icons/MaterialIcons';
import type { ComponentProps } from 'react';
import { View } from 'react-native';

import { colors, status, type StatusKey } from '@/theme/tokens';

export type IconName = ComponentProps<typeof MaterialIcons>['name'];

export function Icon({ name, size = 22, color = colors.ink }: { name: IconName; size?: number; color?: string }) {
  return <MaterialIcons name={name} size={size} color={color} />;
}

type CircleTone = 'muted' | 'primary' | 'solid' | StatusKey;

/** Ícone dentro de círculo, usado no topo de cards e em listas. */
export function IconCircle({ name, tone = 'muted', size = 40 }: { name: IconName; tone?: CircleTone; size?: number }) {
  const palette =
    tone === 'muted'
      ? { bg: colors.surfaceMuted, fg: colors.ink, border: colors.border }
      : tone === 'primary'
        ? { bg: colors.primarySoft, fg: colors.primary, border: colors.primaryBorder }
        : tone === 'solid'
          ? { bg: colors.primary, fg: colors.white, border: colors.primary }
          : { bg: status[tone].bg, fg: status[tone].fg, border: status[tone].border };

  return (
    <View
      style={{
        width: size,
        height: size,
        borderRadius: size / 2,
        backgroundColor: palette.bg,
        borderWidth: 1,
        borderColor: palette.border,
        alignItems: 'center',
        justifyContent: 'center',
      }}
    >
      <Icon name={name} size={Math.round(size * 0.5)} color={palette.fg} />
    </View>
  );
}
