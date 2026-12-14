export type SubjectId =
  | 'science'
  | 'technology'
  | 'engineering'
  | 'arts'
  | 'math'
  | 'lifestyle';

export type SubjectKey = SubjectId | 'all';

export interface SubjectThemeConfig {
  primary: string;
  secondary: string;
  gradient: string;
  progressGradient: string;
  name: string;
}
