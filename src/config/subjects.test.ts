import { describe, expect, it } from 'vitest';
import { SUBJECT_CONFIG, SUBJECT_IDS } from './subjects';
import { SUBJECT_APIS, createSubjectApi } from '../api/subjects';

describe('SUBJECT_CONFIG & createSubjectApi', () => {
  it('defines complete themed metadata and icons for all 6 subjects', () => {
    expect(SUBJECT_IDS).toEqual([
      'science',
      'technology',
      'engineering',
      'arts',
      'math',
      'lifestyle',
    ]);

    for (const id of SUBJECT_IDS) {
      const cfg = SUBJECT_CONFIG[id];
      expect(cfg.id).toBe(id);
      expect(cfg.hubTitle.length).toBeGreaterThan(0);
      expect(cfg.tutorName.length).toBeGreaterThan(0);
      expect(cfg.iconMap.overview).toBeDefined();
      expect(cfg.iconMap.default).toBeDefined();
      for (let i = 1; i <= 8; i += 1) {
        expect(cfg.iconMap[`module${i}`]).toBeDefined();
      }
      expect(SUBJECT_APIS[id]).toBeDefined();
    }
  });

  it('creates subject API instances with all 11 operations', () => {
    const mathApi = createSubjectApi('math');
    const expectedMethods = [
      'submitQuizResult',
      'logQuizAnalytics',
      'fetchTopics',
      'logStudyStreak',
      'fetchStudentMarkdown',
      'saveStudentMarkdown',
      'queryModel',
      'saveChatThread',
      'fetchChatThreads',
      'fetchChatThread',
      'fetchUserProgress',
    ] as const;

    for (const method of expectedMethods) {
      expect(typeof mathApi[method]).toBe('function');
    }
  });
});
