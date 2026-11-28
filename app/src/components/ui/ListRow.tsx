import type { ReactNode } from 'react';
import { View } from 'react-native';

import { AppText } from './AppText';
import { Card } from './Card';
import { Icon, IconCircle, type IconName } from './Icon';
import { colors } from '@/theme/tokens';

type Props = {
  title: string;
  subtitle?: string;
  icon?: IconName;
  iconTone?: Parameters<typeof IconCircle>[0]['tone'];
  trailing?: ReactNode;
  onPress?: () => void;
};

/** Linha de lista em card: ícone · título/subtítulo · tag ou chevron. */
export function ListRow({ title, subtitle, icon, iconTone = 'muted', trailing, onPress }: Props) {
  return (
    <Card onPress={onPress} padding={12}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}>
        {icon && <IconCircle name={icon} tone={iconTone} size={36} />}
        <View style={{ flex: 1, gap: 2 }}>
          <AppText variant="titleSm" numberOfLines={1}>
            {title}
          </AppText>
          {subtitle ? (
            <AppText variant="bodySm" tone="muted" numberOfLines={2}>
              {subtitle}
            </AppText>
          ) : null}
        </View>
        {trailing ?? (onPress ? <Icon name="chevron-right" size={22} color={colors.inkSubtle} /> : null)}
      </View>
    </Card>
  );
}
