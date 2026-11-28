import type { ReactNode } from 'react';
import { ScrollView, View } from 'react-native';
import { SafeAreaView, type Edge } from 'react-native-safe-area-context';

import { colors, layout } from '@/theme/tokens';

type Props = {
  children: ReactNode;
  /** Conteúdo fixo acima da área rolável (ex.: StepHeader). */
  header?: ReactNode;
  /** Conteúdo fixo no rodapé (ex.: botão principal). */
  footer?: ReactNode;
  scroll?: boolean;
  gap?: number;
  edges?: Edge[];
};

const MAX_WIDTH = 560; // mantém a leitura confortável na web/tablet

export function Screen({ children, header, footer, scroll = true, gap = layout.cardGap, edges = ['top', 'bottom'] }: Props) {
  const body = (
    <View style={{ width: '100%', maxWidth: MAX_WIDTH, alignSelf: 'center', padding: layout.screenPadding, gap }}>
      {children}
    </View>
  );

  return (
    <SafeAreaView edges={edges} style={{ flex: 1, backgroundColor: colors.bg }}>
      {header}
      {scroll ? (
        <ScrollView contentContainerStyle={{ flexGrow: 1 }} keyboardShouldPersistTaps="handled">
          {body}
        </ScrollView>
      ) : (
        <View style={{ flex: 1 }}>{body}</View>
      )}
      {footer && (
        <View
          style={{
            width: '100%',
            maxWidth: MAX_WIDTH,
            alignSelf: 'center',
            paddingHorizontal: layout.screenPadding,
            paddingTop: 12,
            paddingBottom: 12,
            gap: 8,
          }}
        >
          {footer}
        </View>
      )}
    </SafeAreaView>
  );
}
