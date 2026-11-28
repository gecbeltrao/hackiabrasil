import { Tabs } from 'expo-router';

import { tabIcon, tabScreenOptions } from '@/components/navigation/tabOptions';

export default function AlunoTabs() {
  return (
    <Tabs screenOptions={tabScreenOptions}>
      <Tabs.Screen name="index" options={{ title: 'Início', tabBarIcon: tabIcon('home') }} />
      <Tabs.Screen name="atividades" options={{ title: 'Atividades', tabBarIcon: tabIcon('assignment') }} />
      <Tabs.Screen name="progresso" options={{ title: 'Progresso', tabBarIcon: tabIcon('insights') }} />
      <Tabs.Screen name="perfil" options={{ title: 'Perfil', tabBarIcon: tabIcon('person-outline') }} />
    </Tabs>
  );
}
