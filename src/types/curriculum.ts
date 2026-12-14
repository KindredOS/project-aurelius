import type { ComponentType } from 'react';

export type LearningMode =
  | 'read'
  | 'quiz'
  | 'chat'
  | 'game'
  | 'visuals'
  | 'projects'
  | null;

export interface TopicConcept {
  title: string;
  markdown: string;
  description?: string;
}

export interface TopicModule {
  id: string;
  name: string;
  icon?: string | ComponentType<{ size?: number; className?: string }>;
  description?: string;
  difficulty?: number;
  concepts: TopicConcept[];
}

export type QuizOption = string;

export interface QuizQuestion {
  id?: string | number;
  question: string;
  options: QuizOption[];
  correct?: number;
  answer?: number | string;
  explanation?: string;
}

export interface QuizFile {
  id: string;
  title: string;
  metadata?: Record<string, unknown>;
  questions: QuizQuestion[];
}
