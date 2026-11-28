import type { Icone } from './ui';

// Mapa único de tema: usado na escolha de interesses, nos ícones das telas
// e (no mock) para personalizar enunciados e exemplos.
export interface Tema {
  id: string;
  nome: string; // "Videogames"
  rotulo: string; // texto do chip, ex.: "Música & Trap"
  icone: Icone;
}

export const TEMAS: Tema[] = [
  { id: 'futebol', nome: 'Futebol', rotulo: 'Futebol', icone: 'sports-soccer' },
  { id: 'musica', nome: 'Música', rotulo: 'Música & Trap', icone: 'headphones' },
  { id: 'games', nome: 'Videogames', rotulo: 'Videogames', icone: 'sports-esports' },
  { id: 'skate', nome: 'Skate', rotulo: 'Skate & Esportes', icone: 'skateboarding' },
  { id: 'cinema', nome: 'Cinema', rotulo: 'Cinema & Séries', icone: 'movie' },
  { id: 'tecnologia', nome: 'Tecnologia', rotulo: 'Tecnologia', icone: 'terminal' },
  { id: 'arte', nome: 'Arte', rotulo: 'Desenho & Arte', icone: 'palette' },
];

export function temaDe(id?: string): Tema {
  return TEMAS.find((t) => t.id === id) ?? TEMAS[0];
}
