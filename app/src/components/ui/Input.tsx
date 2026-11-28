import { useState } from 'react';
import { TextInput, View, type TextInputProps } from 'react-native';

import { colors, fonts, layout, radius } from '@/theme/tokens';
import { AppText } from './AppText';

type Props = TextInputProps & { label?: string; hint?: string };

export function Input({ label, hint, style, onFocus, onBlur, ...rest }: Props) {
  const [focused, setFocused] = useState(false);
  return (
    <View style={{ gap: 6 }}>
      {label ? (
        <AppText variant="label" tone="muted">
          {label}
        </AppText>
      ) : null}
      <TextInput
        placeholderTextColor={colors.inkSubtle}
        {...rest}
        onFocus={e => {
          setFocused(true);
          onFocus?.(e);
        }}
        onBlur={e => {
          setFocused(false);
          onBlur?.(e);
        }}
        style={[
          {
            height: layout.buttonHeight,
            borderRadius: radius.control,
            borderWidth: focused ? 1.5 : 1,
            borderColor: focused ? colors.primary : colors.border,
            backgroundColor: colors.surface,
            paddingHorizontal: 14,
            fontFamily: fonts.body,
            fontSize: 15,
            color: colors.ink,
          },
          style,
        ]}
      />
      {hint ? (
        <AppText variant="bodySm" tone="muted">
          {hint}
        </AppText>
      ) : null}
    </View>
  );
}
