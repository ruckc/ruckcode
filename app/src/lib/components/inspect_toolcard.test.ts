// @vitest-environment jsdom
import { render, screen } from '@testing-library/svelte';
import { describe, expect, it } from 'vitest';
import ToolCard from './ToolCard.svelte';

const tool = (over: any = {}) => ({
  kind: 'tool',
  id: 't',
  title: 'Run tests',
  toolKind: 'execute',
  status: 'completed',
  rawInput: { command: 'cargo test' },
  locations: [{ path: 'src/a.rs', line: 4 }],
  output: 'line 1\nline 2',
  diffs: [],
  ...over
});

describe('Inspect ToolCard', () => {
  it('renders ToolCard', async () => {
    render(ToolCard, { tool: tool({ status: 'in_progress' }) });
    console.log(document.body.innerHTML);
  });
});
