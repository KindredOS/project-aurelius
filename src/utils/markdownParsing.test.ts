import { describe, expect, it } from 'vitest';
import {
  convertMarkdownBold,
  parseBoldSegments,
  stripMarkdownBold,
} from './markdownParsing';

describe('markdownParsing', () => {
  it('splits plain and bold segments safely without HTML tags', () => {
    expect(parseBoldSegments('Hello **world**!')).toEqual([
      { text: 'Hello ', bold: false },
      { text: 'world', bold: true },
      { text: '!', bold: false },
    ]);
  });

  it('strips bold markers for plain-text streaming', () => {
    expect(stripMarkdownBold('**Key Idea:** Energy is conserved.')).toBe(
      'Key Idea: Energy is conserved.'
    );
  });

  it('escapes HTML/XSS payloads inside convertMarkdownBold', () => {
    const out = convertMarkdownBold('<script>alert(1)</script> **safe** <img onerror=alert(1)>');
    expect(out).not.toContain('<script>');
    expect(out).not.toContain('<img');
    expect(out).toContain('&lt;script&gt;alert(1)&lt;/script&gt;');
    expect(out).toContain('<strong>safe</strong>');
  });
});
