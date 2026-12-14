import type { SubjectId } from './subject';

export type ApiMode = 'LOCAL' | 'CLOUD' | 'EDGE';

export interface ApiError {
  status: number;
  message: string;
  detail?: string;
}

export interface QuizSubmissionPayload {
  subject?: SubjectId;
  topicId: string;
  score: number;
  total: number;
  percentage: number;
  email?: string;
}

export interface ChatMessage {
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp?: string;
}

export interface ChatThread {
  email: string;
  threadId: string;
  subject: SubjectId;
  history: ChatMessage[];
  timestamp?: string;
}
