import type { ColorValue } from 'react-native';

import { Icon, type IconName } from '@/components/ui';
import { colors, fonts } from '@/theme/tokens';

/** Estilo único da barra de abas (aluno e professor). Ver docs/DESIGN.md → Navegação inferior. */
export const tabScreenOptions = {
  headerShown: false,
  tabBarActiveTintColor: colors.primary,
  tabBarInactiveTintColor: colors.inkMuted,
  tabBarStyle: {
    backgroundColor: colors.surface,
    borderTopColor: colors.border,
    borderTopWidth: 1,
    height: 64,
    paddingTop: 6,
  },
  tabBarLabelStyle: { fontFamily: fonts.bodyMedium, fontSize: 11 },
  sceneStyle: { backgroundColor: colors.bg },
} as const;

export function tabIcon(name: IconName) {
  return function TabIcon({ color }: { color: ColorValue }) {
    return <Icon name={name} size={22} color={typeof color === 'string' ? color : undefined} />;
  };
}
