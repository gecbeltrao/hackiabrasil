import { ActivityIndicator, Pressable, View, type StyleProp, type ViewStyle } from 'react-native';

import { colors, layout, radius } from '@/theme/tokens';
import { AppText } from './AppText';
import { Icon, type IconName } from './Icon';

export type ButtonVariant = 'primary' | 'secondary' | 'tertiary';

type Props = {
  label: string;
  onPress?: () => void;
  variant?: ButtonVariant;
  icon?: IconName;
  iconPosition?: 'left' | 'right';
  loading?: boolean;
  disabled?: boolean;
  fullWidth?: boolean;
  style?: StyleProp<ViewStyle>;
};

export function Button({
  label,
  onPress,
  variant = 'primary',
  icon,
  iconPosition = 'right',
  loading = false,
  disabled = false,
  fullWidth = true,
  style,
}: Props) {
  const inactive = disabled || loading;
  const fg = variant === 'primary' ? colors.white : variant === 'secondary' ? colors.ink : colors.primary;
  const iconEl = icon ? <Icon name={icon} size={20} color={fg} /> : null;

  return (
    <Pressable
      onPress={onPress}
      disabled={inactive}
      accessibilityRole="button"
      accessibilityState={{ disabled: inactive, busy: loading }}
      style={({ pressed }) => [
        {
          height: variant === 'tertiary' ? layout.touchMin : layout.buttonHeight,
          borderRadius: radius.control,
          paddingHorizontal: 20,
          alignSelf: fullWidth ? 'stretch' : 'flex-start',
          alignItems: 'center',
          justifyContent: 'center',
        },
        variant === 'primary' && { backgroundColor: pressed ? colors.primaryPressed : colors.primary },
        variant === 'secondary' && {
          backgroundColor: colors.surface,
          borderWidth: 1,
          borderColor: pressed ? colors.borderStrong : colors.border,
        },
        variant === 'tertiary' && { opacity: pressed ? 0.6 : 1 },
        inactive && { opacity: 0.5 },
        style,
      ]}
    >
      {loading ? (
        <ActivityIndicator color={fg} />
      ) : (
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
          {iconPosition === 'left' && iconEl}
          <AppText variant="titleSm" color={fg}>
            {label}
          </AppText>
          {iconPosition === 'right' && iconEl}
        </View>
      )}
    </Pressable>
  );
}
