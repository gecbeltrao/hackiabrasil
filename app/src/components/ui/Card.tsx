import { Pressable, View, type StyleProp, type ViewProps, type ViewStyle } from 'react-native';

import { colors, layout, radius } from '@/theme/tokens';

export type CardVariant = 'default' | 'featured' | 'selected' | 'muted';

type Props = ViewProps & {
  variant?: CardVariant;
  onPress?: () => void;
  padding?: number;
  gap?: number;
};

const variantStyle: Record<CardVariant, ViewStyle> = {
  default: { backgroundColor: colors.surface, borderColor: colors.border, borderWidth: 1 },
  featured: { backgroundColor: colors.surface, borderColor: colors.primary, borderWidth: 1.5 },
  selected: { backgroundColor: colors.primarySoft, borderColor: colors.primaryBorder, borderWidth: 1.5 },
  muted: { backgroundColor: colors.surfaceMuted, borderColor: colors.border, borderWidth: 1 },
};

/** Card branco com borda de 1px. Ver docs/DESIGN.md → Card. */
export function Card({ variant = 'default', onPress, padding, gap = 12, style, children, ...rest }: Props) {
  const base: StyleProp<ViewStyle> = [
    {
      borderRadius: radius.card,
      padding: padding ?? (variant === 'featured' ? layout.cardPaddingFeatured : layout.cardPadding),
      gap,
    },
    variantStyle[variant],
    style,
  ];

  if (!onPress) {
    return (
      <View {...rest} style={base}>
        {children}
      </View>
    );
  }

  return (
    <Pressable
      {...rest}
      onPress={onPress}
      accessibilityRole="button"
      style={({ pressed }) => [base, pressed && { borderColor: colors.borderStrong, opacity: 0.96 }]}
    >
      {children}
    </Pressable>
  );
}
