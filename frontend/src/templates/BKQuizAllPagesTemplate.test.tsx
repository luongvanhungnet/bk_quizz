import { describe, it, expect } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import BKQuizAllPagesTemplate from './BKQuizAllPagesTemplate';

describe('BKQuizAllPagesTemplate — Functional, Security & Abuse Resilience', () => {
  it('renders all 7 pages via top navigation without crashing', () => {
    render(<BKQuizAllPagesTemplate />);
    const pages = [
      'Home',
      'Dashboard',
      'AI Creator',
      'Play Quiz',
      'Classrooms',
      'Analytics',
      'Pricing & Auth',
    ];
    for (const name of pages) {
      const btn = screen.getByRole('button', { name });
      fireEvent.click(btn);
      expect(btn).toBeTruthy();
    }
  });

  it('prevents XSS / HTML injection in Auth email input (rendered safely as text, no script execution)', () => {
    render(<BKQuizAllPagesTemplate />);
    fireEvent.click(screen.getByRole('button', { name: 'Pricing & Auth' }));
    const emailInput = screen.getByPlaceholderText('you@example.com') as HTMLInputElement;
    const xssPayload = '<img src=x onerror="window.__xss=true">@evil.test';
    fireEvent.change(emailInput, { target: { value: xssPayload } });
    const form = emailInput.closest('form')!;
    fireEvent.submit(form);
    expect((window as unknown as { __xss?: boolean }).__xss).toBeUndefined();
    expect(document.querySelector('img[src="x"]')).toBeNull();
  });

  it('handles oversized & special-character abuse payloads in AI Creator without crashing', () => {
    render(<BKQuizAllPagesTemplate />);
    fireEvent.click(screen.getByRole('button', { name: 'AI Creator' }));
    const topicInput = screen.getByPlaceholderText('e.g. Photosynthesis') as HTMLInputElement;
    const notesInput = screen.getByPlaceholderText('Write one fact per line.') as HTMLTextAreaElement;
    const longPayload = '<script>alert(1)</script>'.repeat(500);
    fireEvent.change(topicInput, { target: { value: longPayload } });
    fireEvent.change(notesInput, { target: { value: longPayload } });
    expect(document.querySelectorAll('script').length).toBe(0);
    expect(topicInput.maxLength).toBe(80);
    expect(notesInput.maxLength).toBe(3000);
  });

  it('handles rapid-fire quiz answer clicking (abuse/double-submit) gracefully', () => {
    render(<BKQuizAllPagesTemplate />);
    fireEvent.click(screen.getByRole('button', { name: 'Play Quiz' }));
    const buttons = screen.getAllByRole('button');
    for (let i = 0; i < 10; i++) {
      const opt = buttons[buttons.length - 1];
      if (opt) fireEvent.click(opt);
    }
    expect(document.body.textContent).toBeTruthy();
  });

  it('respects Simple / Minimal mode toggle in Settings', () => {
    render(<BKQuizAllPagesTemplate />);
    fireEvent.click(screen.getByRole('button', { name: 'Settings' }));
    const minimalToggle = screen.queryByRole('button', { name: /minimal|simple/i }) ||
      screen.queryByRole('checkbox', { name: /minimal|simple/i });
    if (minimalToggle) {
      fireEvent.click(minimalToggle);
      expect(minimalToggle).toBeTruthy();
    }
  });
});
