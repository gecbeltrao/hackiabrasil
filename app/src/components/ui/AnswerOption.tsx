import { Pressable, View } from 'react-native';

import { colors, layout, radius, status } from '@/theme/tokens';
import { AppText } from './AppText';
import { Icon } from './Icon';

export type AnswerState = 'idle' | 'selected' | 'correct' | 'wrong';

type Props = {
  letter: string;
  label: string;
  state?: AnswerState;
  onPress?: () => void;
  disabled?: boolean;
};

/** Alternativa de múltipla escolha. Ver docs/DESIGN.md → Alternativa de resposta. */
export function AnswerOption({ letter, label, state = 'idle', onPress, disabled }: Props) {
  const scheme = {
    idle: { bg: colors.surface, border: colors.border, bw: 1, badgeBg: colors.surfaceMuted, badgeFg: colors.inkMuted },
    selected: { bg: colors.primarySoft, border: colors.primary, bw: 1.5, badgeBg: colors.primary, badgeFg: colors.white },
    correct: { bg: status.mastered.bg, border: status.mastered.fg, bw: 1.5, badgeBg: status.mastered.fg, badgeFg: colors.white },
    wrong: { bg: status.error.bg, border: status.error.fg, bw: 1.5, badgeBg: status.error.fg, badgeFg: colors.white },
  }[state];

  const trailing = state === 'correct' ? 'check-circle' : state === 'wrong' ? 'cancel' : null;

  return (
    <Pressable
      onPress={onPress}
      disabled={disabled}
      accessibilityRole="radio"
      accessibilityState={{ checked: state !== 'idle', disabled }}
      accessibilityLabel={`Alternativa ${letter}: ${label}`}
      style={({ pressed }) => ({
        minHeight: layout.optionHeight,
        borderRadius: radius.control,
        borderWidth: scheme.bw,
        borderColor: pressed && state === 'idle' ? colors.borderStrong : scheme.border,
        backgroundColor: scheme.bg,
        paddingHorizontal: 12,
        paddingVertical: 10,
        flexDirection: 'row',
        alignItems: 'center',
        gap: 12,
      })}
    >
      <View
        style={{
          width: 32,
          height: 32,
          borderRadius: 16,
          backgroundColor: scheme.badgeBg,
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        <AppText variant="label" color={scheme.badgeFg} style={{ fontFamily: 'Inter_600SemiBold' }}>
          {letter}
        </AppText>
      </View>
      <AppText variant="titleSm" style={{ flex: 1 }}>
        {label}
      </AppText>
      {trailing && <Icon name={trailing} size={22} color={scheme.border} />}
    </Pressable>
  );
}
