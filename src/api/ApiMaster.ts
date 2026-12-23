// ApiMaster.ts — Unified Environment Logic + Dispatcher Layer for Cross-Subject Compatibility
import type { SubjectId } from '../types';
import {
  API_BASE,
  ApiError,
  MODE,
  apiFetch,
  getApiUrl,
  setApiUrl,
  useApiUrl,
} from './client';
import {
  ArtsAPI,
  EngineeringAPI,
  LifestyleAPI,
  MathAPI,
  SUBJECT_APIS,
  ScienceAPI,
  TechnologyAPI,
  createSubjectApi,
  type ChatThreadPayload,
  type QuizSubmission,
  type SubjectApi,
} from './subjects';

export {
  MODE,
  API_BASE,
  ApiError,
  apiFetch,
  setApiUrl,
  getApiUrl,
  useApiUrl,
  createSubjectApi,
  SUBJECT_APIS,
  ScienceAPI,
  TechnologyAPI,
  EngineeringAPI,
  ArtsAPI,
  MathAPI,
  LifestyleAPI,
  type ChatThreadPayload,
  type QuizSubmission,
  type SubjectApi,
};

// === Static Subject Routes for Safe Imports ===
export const EDU_SCIENCE = `${API_BASE}/edu/science`;
export const EDU_TECHNOLOGY = `${API_BASE}/edu/technology`;
export const EDU_ENGINEERING = `${API_BASE}/edu/engineering`;
export const EDU_ARTS = `${API_BASE}/edu/arts`;
export const EDU_MATH = `${API_BASE}/edu/math`;
export const EDU_LIFESTYLE = `${API_BASE}/edu/lifestyle`;
export const OPENAI_ROUTE = `${API_BASE}/openai`;

// === Role and General APIs ===
export * from './User.js';
export * from './Student.js';
export * from './Teacher.js';
export * from './Admin.js';

// === Subject Dispatcher Layer: Mirrors backend subject routers ===
export async function fetchChatThread(subject: SubjectId, email: string, threadId: string) {
  return SUBJECT_APIS[subject]?.fetchChatThread(email, threadId);
}

export async function fetchChatThreads(subject: SubjectId, email: string) {
  return SUBJECT_APIS[subject]?.fetchChatThreads(email);
}

export async function saveChatThread(subject: SubjectId, payload: ChatThreadPayload) {
  return SUBJECT_APIS[subject]?.saveChatThread(payload);
}

export async function fetchStudentMarkdown(subject: SubjectId, email: string, filepath: string) {
  return SUBJECT_APIS[subject]?.fetchStudentMarkdown(email, filepath);
}

export async function saveStudentMarkdown(
  subject: SubjectId,
  email: string,
  filepath: string,
  content: string,
) {
  return SUBJECT_APIS[subject]?.saveStudentMarkdown(email, filepath, content);
}

export async function logStudyStreak(subject: SubjectId, userId: string, streakCount: number) {
  return SUBJECT_APIS[subject]?.logStudyStreak(userId, streakCount);
}

export async function submitQuizResult(subject: SubjectId, data: QuizSubmission) {
  return SUBJECT_APIS[subject]?.submitQuizResult(data);
}

export async function logQuizAnalytics(subject: SubjectId, payload: unknown) {
  return SUBJECT_APIS[subject]?.logQuizAnalytics(payload);
}

export async function fetchTopics(subject: SubjectId) {
  return SUBJECT_APIS[subject]?.fetchTopics();
}

export async function fetchUserProgress(subject: SubjectId, email: string) {
  return SUBJECT_APIS[subject]?.fetchUserProgress(email);
}

export async function queryModel(
  subject: SubjectId,
  prompt: string,
  modelKey = 'hermes',
  max_new_tokens = 750,
) {
  return SUBJECT_APIS[subject]?.queryModel(prompt, modelKey, max_new_tokens);
}
