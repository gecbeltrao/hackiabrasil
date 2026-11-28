// Tokens do design system. Documentação: docs/DESIGN.md

export const colors = {
  bg: '#F8FBFF',
  surface: '#FFFFFF',
  surfaceMuted: '#F3F7FA',
  border: '#D7E2EA',
  borderStrong: '#B9CAD8',

  ink: '#0F1E2E',
  inkMuted: '#52657A',
  inkSubtle: '#8A9BA8',

  primary: '#2F7FC1',
  primaryPressed: '#256BA3',
  primarySoft: '#EAF5FF',
  primaryBorder: '#7CC8FF',

  white: '#FFFFFF',
} as const;

export type StatusKey = 'mastered' | 'learning' | 'stuck' | 'error';

export const status: Record<StatusKey, { fg: string; bg: string; border: string }> = {
  mastered: { fg: '#1F7A4D', bg: '#EEF8F2', border: '#BFE3CF' },
  learning: { fg: '#2F7FC1', bg: '#EAF5FF', border: '#B7E3FF' },
  stuck: { fg: '#9A5B00', bg: '#FFF6E5', border: '#F2D7A6' },
  error: { fg: '#BA1A1A', bg: '#FFF1F0', border: '#F5C2BE' },
};

export const fonts = {
  display: 'Manrope_700Bold',
  title: 'Manrope_600SemiBold',
  body: 'Inter_400Regular',
  bodyMedium: 'Inter_500Medium',
  bodySemibold: 'Inter_600SemiBold',
} as const;

export const type = {
  display: { fontFamily: fonts.display, fontSize: 28, lineHeight: 36, letterSpacing: -0.56 },
  headline: { fontFamily: fonts.display, fontSize: 22, lineHeight: 30, letterSpacing: -0.22 },
  title: { fontFamily: fonts.title, fontSize: 18, lineHeight: 26 },
  titleSm: { fontFamily: fonts.title, fontSize: 16, lineHeight: 24 },
  body: { fontFamily: fonts.body, fontSize: 15, lineHeight: 24 },
  bodySm: { fontFamily: fonts.body, fontSize: 13, lineHeight: 20 },
  label: { fontFamily: fonts.bodyMedium, fontSize: 13, lineHeight: 18 },
  caption: { fontFamily: fonts.bodySemibold, fontSize: 11, lineHeight: 16, letterSpacing: 0.33 },
  math: { fontFamily: fonts.title, fontSize: 20, lineHeight: 28 },
} as const;

export const space = { xs: 4, sm: 8, md: 12, lg: 16, xl: 24, xxl: 32, xxxl: 40 } as const;

export const radius = { card: 16, inner: 12, control: 12, pill: 999 } as const;

export const layout = {
  screenPadding: 16,
  cardPadding: 16,
  cardPaddingFeatured: 20,
  cardGap: 12,
  sectionGap: 24,
  touchMin: 44,
  buttonHeight: 48,
  optionHeight: 56,
} as const;

/** Sombra apenas para camadas flutuantes (modal, sheet, toast). */
export const floatingShadow = {
  shadowColor: '#0F1E2E',
  shadowOpacity: 0.06,
  shadowRadius: 16,
  shadowOffset: { width: 0, height: 4 },
  elevation: 4,
} as const;
