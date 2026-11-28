import { View } from 'react-native';

import type { MasteryStatus } from '@/data/demo';
import { colors, radius, status, type StatusKey } from '@/theme/tokens';
import { AppText } from './AppText';

export type TagTone = 'primary' | 'neutral' | StatusKey;

const palette = (tone: TagTone) =>
  tone === 'primary'
    ? { fg: colors.primary, bg: colors.primarySoft, border: colors.primaryBorder }
    : tone === 'neutral'
      ? { fg: colors.inkMuted, bg: colors.surfaceMuted, border: colors.border }
      : status[tone];

/** No máximo 1 tag por card. */
export function Tag({ label, tone = 'primary' }: { label: string; tone?: TagTone }) {
  const p = palette(tone);
  return (
    <View
      style={{
        alignSelf: 'flex-start',
        minHeight: 24,
        paddingHorizontal: 10,
        justifyContent: 'center',
        borderRadius: radius.pill,
        borderWidth: 1,
        backgroundColor: p.bg,
        borderColor: p.border,
      }}
    >
      <AppText variant="label" color={p.fg} style={{ fontSize: 12, lineHeight: 16 }}>
        {label}
      </AppText>
    </View>
  );
}

export const masteryTag: Record<MasteryStatus, { label: string; tone: StatusKey }> = {
  dominado: { label: 'Dominado', tone: 'mastered' },
  aprendendo: { label: 'Em aprendizagem', tone: 'learning' },
  travado: { label: 'Lacuna', tone: 'stuck' },
};

export function MasteryTag({ value }: { value: MasteryStatus }) {
  return <Tag {...masteryTag[value]} />;
}
