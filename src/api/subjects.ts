import type { SubjectId } from '../types';
import { apiFetch, getApiUrl } from './client';

export interface QuizSubmission {
  topicId: string;
  score: number;
  total: number;
  percentage: number;
}

export interface ChatThreadPayload {
  email: string;
  threadId: string;
  subject: string;
  history: unknown[];
}

export interface SubjectApi {
  submitQuizResult: (payload: QuizSubmission) => Promise<unknown | null>;
  logQuizAnalytics: (payload: unknown) => Promise<unknown | null>;
  fetchTopics: () => Promise<unknown>;
  logStudyStreak: (userId: string, streakCount: number) => Promise<unknown | null>;
  fetchStudentMarkdown: (email: string, filepath: string) => Promise<string>;
  saveStudentMarkdown: (
    email: string,
    filepath: string,
    content: string,
  ) => Promise<unknown | null>;
  queryModel: (
    prompt: string,
    modelKey?: string,
    max_new_tokens?: number,
  ) => Promise<string>;
  saveChatThread: (payload: ChatThreadPayload) => Promise<unknown | null>;
  fetchChatThreads: (email: string) => Promise<unknown>;
  fetchChatThread: (email: string, threadId: string) => Promise<unknown | null>;
  fetchUserProgress: (email: string) => Promise<Record<string, unknown>>;
}

function capitalize(str: string): string {
  return str.charAt(0).toUpperCase() + str.slice(1);
}

export function createSubjectApi(subject: SubjectId): SubjectApi {
  const tag = `[${capitalize(subject)}API]`;
  const getBase = () => `${getApiUrl()}/edu/${subject}`;

  return {
    async submitQuizResult({ topicId, score, total, percentage }) {
      try {
        return await apiFetch(`${getBase()}/quiz/submit`, {
          method: 'POST',
          body: { topicId, score, total, percentage },
        });
      } catch (err) {
        console.error(`${tag} submitQuizResult error:`, err);
        return null;
      }
    },

    async logQuizAnalytics(payload) {
      try {
        return await apiFetch(`${getBase()}/quiz/analytics`, {
          method: 'POST',
          body: payload,
        });
      } catch (err) {
        console.error(`${tag} logQuizAnalytics error:`, err);
        return null;
      }
    },

    async fetchTopics() {
      try {
        return await apiFetch(`${getBase()}/topics`);
      } catch (err) {
        console.error(`${tag} fetchTopics error:`, err);
        return [];
      }
    },

    async logStudyStreak(userId, streakCount) {
      try {
        return await apiFetch(`${getBase()}/streak`, {
          method: 'POST',
          body: { userId, streakCount },
        });
      } catch (err) {
        console.error(`${tag} logStudyStreak error:`, err);
        return null;
      }
    },

    async fetchStudentMarkdown(email, filepath) {
      try {
        const url = `${getBase()}/markdown?email=${encodeURIComponent(email)}&filepath=${encodeURIComponent(filepath)}`;
        return await apiFetch<string>(url, { responseType: 'text' });
      } catch (err) {
        console.error(`${tag} fetchStudentMarkdown error:`, err);
        return 'Error loading content.';
      }
    },

    async saveStudentMarkdown(email, filepath, content) {
      try {
        return await apiFetch(`${getBase()}/markdown/save`, {
          method: 'POST',
          body: { email, filepath, content },
        });
      } catch (err) {
        console.error(`${tag} saveStudentMarkdown error:`, err);
        return null;
      }
    },

    async queryModel(prompt, modelKey = 'hermes', max_new_tokens = 750) {
      try {
        const result = await apiFetch<{ response?: string }>(`${getApiUrl()}/model/query`, {
          method: 'POST',
          body: { query: prompt, model_key: modelKey, max_new_tokens },
        });
        return result.response || 'No response received.';
      } catch (err) {
        console.error(`${tag} queryModel error:`, err);
        return 'Error during model query.';
      }
    },

    async saveChatThread({ email, threadId, subject: threadSubject, history }) {
      try {
        return await apiFetch(`${getBase()}/chats/save`, {
          method: 'POST',
          body: {
            email,
            threadId,
            subject: threadSubject,
            history,
            timestamp: new Date().toISOString(),
          },
        });
      } catch (err) {
        console.error(`${tag} saveChatThread error:`, err);
        return null;
      }
    },

    async fetchChatThreads(email) {
      try {
        return await apiFetch(
          `${getBase()}/chats/list?email=${encodeURIComponent(email)}`,
        );
      } catch (err) {
        console.error(`${tag} fetchChatThreads error:`, err);
        return [];
      }
    },

    async fetchChatThread(email, threadId) {
      try {
        return await apiFetch(
          `${getBase()}/chats/${threadId}.json?email=${encodeURIComponent(email)}`,
        );
      } catch (err) {
        console.error(`${tag} fetchChatThread error:`, err);
        return null;
      }
    },

    async fetchUserProgress(email) {
      try {
        return await apiFetch<Record<string, unknown>>(
          `${getBase()}/user-index?email=${encodeURIComponent(email)}`,
        );
      } catch (err) {
        console.error(`${tag} fetchUserProgress error:`, err);
        return {};
      }
    },
  };
}

function withLegacyAliases<S extends SubjectId>(subject: S, api: SubjectApi) {
  const cap = capitalize(subject);
  return {
    ...api,
    [`submit${cap}QuizResult`]: api.submitQuizResult,
    [`log${cap}QuizAnalytics`]: api.logQuizAnalytics,
    [`fetch${cap}Topics`]: api.fetchTopics,
    [`log${cap}StudyStreak`]: api.logStudyStreak,
    [`fetch${cap}StudentMarkdown`]: api.fetchStudentMarkdown,
    [`save${cap}StudentMarkdown`]: api.saveStudentMarkdown,
    [`query${cap}Model`]: api.queryModel,
    [`save${cap}ChatThread`]: api.saveChatThread,
    [`fetch${cap}ChatThreads`]: api.fetchChatThreads,
    [`fetch${cap}ChatThread`]: api.fetchChatThread,
    [`fetchUser${cap}Progress`]: api.fetchUserProgress,
  } as SubjectApi & Record<string, (...args: never[]) => Promise<unknown>>;
}

export const SUBJECT_APIS: Record<SubjectId, SubjectApi> = {
  science: createSubjectApi('science'),
  technology: createSubjectApi('technology'),
  engineering: createSubjectApi('engineering'),
  arts: createSubjectApi('arts'),
  math: createSubjectApi('math'),
  lifestyle: createSubjectApi('lifestyle'),
};

export const ScienceAPI = withLegacyAliases('science', SUBJECT_APIS.science);
export const TechnologyAPI = withLegacyAliases('technology', SUBJECT_APIS.technology);
export const EngineeringAPI = withLegacyAliases('engineering', SUBJECT_APIS.engineering);
export const ArtsAPI = withLegacyAliases('arts', SUBJECT_APIS.arts);
export const MathAPI = withLegacyAliases('math', SUBJECT_APIS.math);
export const LifestyleAPI = withLegacyAliases('lifestyle', SUBJECT_APIS.lifestyle);
