import { Stack } from 'expo-router';
import type { ReactNode } from 'react';
import { ScrollView, StyleSheet, Text } from 'react-native';

type Props = { titulo: string; todo?: string; children?: ReactNode };

/** Casca comum das telas. Remova o `todo` quando a tela estiver pronta. */
export function Tela({ titulo, todo, children }: Props) {
  return (
    <ScrollView contentContainerStyle={styles.container}>
      <Stack.Screen options={{ title: titulo }} />
      {todo ? <Text style={styles.todo}>TODO: {todo}</Text> : null}
      {children}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { padding: 24, gap: 16 },
  todo: { color: '#888', fontStyle: 'italic' },
});
