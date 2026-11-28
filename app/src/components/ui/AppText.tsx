import { Text, type TextProps } from 'react-native';

import { colors, type } from '@/theme/tokens';

export type TextVariant = keyof typeof type;
export type TextTone = 'ink' | 'muted' | 'subtle' | 'primary' | 'inverse';

const toneColor: Record<TextTone, string> = {
  ink: colors.ink,
  muted: colors.inkMuted,
  subtle: colors.inkSubtle,
  primary: colors.primary,
  inverse: colors.white,
};

type Props = TextProps & {
  variant?: TextVariant;
  tone?: TextTone;
  color?: string;
  align?: 'left' | 'center' | 'right';
};

export function AppText({ variant = 'body', tone = 'ink', color, align, style, ...rest }: Props) {
  return (
    <Text
      {...rest}
      style={[
        type[variant],
        { color: color ?? toneColor[tone] },
        variant === 'caption' && { textTransform: 'uppercase' },
        align && { textAlign: align },
        style,
      ]}
    />
  );
}
