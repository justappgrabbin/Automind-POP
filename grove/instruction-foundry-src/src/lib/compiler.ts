import { createAppCode } from './blueprints'

export type AppKind = 'tasks' | 'habits' | 'notes' | 'focus' | 'quiz' | 'expenses'
export type RequirementStatus = 'matched' | 'assumed' | 'review'

export interface Requirement {
  id: string
  label: string
  detail: string
  source: string
  status: RequirementStatus
}

export interface BuildCheck {
  id: string
  label: string
  passed: boolean
  detail: string
}

export interface BuildProject {
  id: string
  title: string
  kind: AppKind
  brief: string
  code: string
  requirements: Requirement[]
  checks: BuildCheck[]
  createdAt: number
  updatedAt: number
  revision: number
}

export const BLUEPRINTS: Record<AppKind, { name: string; short: string; description: string; example: string }> = {
  tasks: {
    name: 'Task manager',
    short: 'Tasks',
    description: 'Add, complete, filter, and delete tasks.',
    example: 'Build a mobile task manager called Dayline. I need to add tasks, mark them complete, filter open and done items, and keep everything after reload. Use a dark violet and cyan theme and include data export.',
  },
  habits: {
    name: 'Habit tracker',
    short: 'Habits',
    description: 'Create habits and check in across seven days.',
    example: 'Create a phone-first habit tracker called Seven. Let me add habits, tap daily check-ins for the last seven days, see streaks, save locally, and export my data. Dark violet with cyan accents.',
  },
  notes: {
    name: 'Notes journal',
    short: 'Notes',
    description: 'Write, search, and delete timestamped notes.',
    example: 'Make a notes journal called Field Notes with titles and longer entries. Add search, deletion, browser persistence, export, and a dark theme that works well on my phone.',
  },
  focus: {
    name: 'Focus timer',
    short: 'Focus',
    description: 'Run accurate focus sessions with session history.',
    example: 'Build a focus timer called Deep Field with 15, 25, and 45 minute sessions. Include start, pause, reset, completed session count, local persistence, and export.',
  },
  quiz: {
    name: 'Quiz',
    short: 'Quiz',
    description: 'Answer questions, track score, and restart.',
    example: 'Build a mobile quiz app called Signal Test with four science questions, instant answer feedback, a final score, restart, local best score, and export.',
  },
  expenses: {
    name: 'Expense tracker',
    short: 'Expenses',
    description: 'Log spending, inspect totals, and filter entries.',
    example: 'Create an expense tracker called Ledgerline. I need descriptions, amounts, categories, search, a running total, delete controls, local saving, and export. Use violet and cyan.',
  },
}

const KEYWORDS: Record<AppKind, string[]> = {
  tasks: ['task', 'todo', 'to-do', 'checklist', 'complete'],
  habits: ['habit', 'streak', 'check-in', 'checkin', 'daily tracker'],
  notes: ['note', 'journal', 'diary', 'entry', 'writing'],
  focus: ['focus', 'pomodoro', 'timer', 'countdown', 'session'],
  quiz: ['quiz', 'question', 'trivia', 'score', 'test'],
  expenses: ['expense', 'spending', 'budget', 'ledger', 'money', 'amount'],
}

function chooseKind(brief: string): AppKind {
  const lines = brief.toLowerCase().split(/\n+/).filter(Boolean)
  let winner: AppKind = 'tasks'
  let highScore = 0
  ;(Object.keys(KEYWORDS) as AppKind[]).forEach((kind) => {
    const score = lines.reduce((total, line, index) => {
      const recencyWeight = 1 + (index / Math.max(1, lines.length - 1)) * 2
      const lineScore = KEYWORDS[kind].reduce((sum, word) => sum + (line.includes(word) ? (word.length > 5 ? 2 : 1) : 0), 0)
      return total + lineScore * recencyWeight
    }, 0)
    if (score > highScore) {
      highScore = score
      winner = kind
    }
  })
  return winner
}

function chooseTitle(brief: string, kind: AppKind): string {
  const named = [...brief.matchAll(/(?:called|named)\s+["“']?([a-z0-9][a-z0-9 _-]{1,35}?)["”']?(?=[,.!;\n]|$|\s+(?:with|that|which|using|for|and)\b)/gi)].at(-1)
  if (named?.[1]) return named[1].trim().replace(/\s+/g, ' ')
  return BLUEPRINTS[kind].name
}

function findSource(brief: string, pattern: RegExp, fallback: string): string {
  const lines = brief.split(/\n|(?<=[.!?])\s+/).filter((part) => pattern.test(part))
  return lines.at(-1)?.trim() || fallback
}

export function interpretBrief(brief: string) {
  const kind = chooseKind(brief)
  const title = chooseTitle(brief, kind)
  const lower = brief.toLowerCase()
  const requirements: Requirement[] = [
    {
      id: 'core',
      label: BLUEPRINTS[kind].name,
      detail: BLUEPRINTS[kind].description,
      source: findSource(brief, new RegExp(KEYWORDS[kind].join('|'), 'i'), 'Closest supported blueprint'),
      status: KEYWORDS[kind].some((word) => lower.includes(word)) ? 'matched' : 'assumed',
    },
    {
      id: 'responsive',
      label: 'Responsive touch interface',
      detail: 'Fluid phone layout, readable type, and touch-sized controls; desktop layout included.',
      source: findSource(brief, /mobile|phone|touch|responsive/i, 'Foundry baseline'),
      status: /mobile|phone|touch|responsive/i.test(brief) ? 'matched' : 'assumed',
    },
    {
      id: 'storage',
      label: 'Browser-local persistence',
      detail: 'App data survives reloads on this browser; it does not sync between devices.',
      source: findSource(brief, /save|persist|remember|reload|local|storage/i, 'Foundry baseline'),
      status: /save|persist|remember|reload|local|storage/i.test(brief) ? 'matched' : 'assumed',
    },
    {
      id: 'theme',
      label: 'Violet / cyan visual system',
      detail: 'Dark-first interface with a working light-theme toggle.',
      source: findSource(brief, /violet|purple|cyan|dark|theme/i, 'Foundry visual baseline'),
      status: /violet|purple|cyan|dark|theme/i.test(brief) ? 'matched' : 'assumed',
    },
    {
      id: 'export',
      label: 'Portable data export',
      detail: 'The generated app downloads its current data as JSON.',
      source: findSource(brief, /export|download|backup/i, 'Foundry baseline'),
      status: /export|download|backup/i.test(brief) ? 'matched' : 'assumed',
    },
  ]

  if (/account|sign[ -]?in|log[ -]?in|cloud sync|server|database|payment|stripe|openai|api\b/i.test(brief)) {
    requirements.push({
      id: 'external',
      label: 'External service requested',
      detail: 'Accounts, cloud services, payments, and AI APIs are not generated by this local blueprint compiler. This part needs a backend implementation.',
      source: findSource(brief, /account|sign[ -]?in|log[ -]?in|cloud sync|server|database|payment|stripe|openai|api\b/i, ''),
      status: 'review',
    })
  }
  if (kind === 'quiz') {
    requirements.push({
      id: 'quiz-content',
      label: 'Starter quiz content',
      detail: 'The blueprint includes four editable science questions; it does not invent subject-matter questions from a topic alone.',
      source: 'Quiz blueprint boundary',
      status: 'review',
    })
  }
  return { kind, title, requirements }
}

export function runChecks(code: string, kind: AppKind): BuildCheck[] {
  const scripts = [...code.matchAll(/<script>([\s\S]*?)<\/script>/g)].map((match) => match[1]).join('\n')
  let syntaxPassed = true
  let syntaxDetail = 'Generated JavaScript parses successfully.'
  try {
    new Function(scripts)
  } catch (error) {
    syntaxPassed = false
    syntaxDetail = error instanceof Error ? error.message : 'JavaScript syntax error.'
  }
  const externalAssets = /<(?:script|img|link)[^>]+(?:src|href)=["']https?:\/\//i.test(code)
  const appMount = new RegExp(`id=["']${kind}-app["']`).test(code)
  return [
    { id: 'document', label: 'Standalone document', passed: /<!doctype html>/i.test(code) && /<title>.+<\/title>/i.test(code), detail: 'HTML doctype and document title are present.' },
    { id: 'viewport', label: 'Mobile viewport', passed: /name=["']viewport["'][^>]*width=device-width/i.test(code), detail: 'The generated app declares a responsive viewport.' },
    { id: 'syntax', label: 'JavaScript syntax', passed: syntaxPassed, detail: syntaxDetail },
    { id: 'mount', label: 'App entry point', passed: appMount, detail: `The ${BLUEPRINTS[kind].name.toLowerCase()} mount is present.` },
    { id: 'offline', label: 'No remote assets', passed: !externalAssets, detail: externalAssets ? 'A remote asset was detected.' : 'The generated HTML has no remote asset dependencies.' },
    { id: 'persistence', label: 'Persistence wiring', passed: code.includes('localStorage') && code.includes('JSON.stringify'), detail: 'State serialization and local storage calls are present.' },
    { id: 'controls', label: 'Control wiring', passed: code.includes('addEventListener') && /<button|<form/i.test(code), detail: 'Interactive controls and event bindings are present.' },
  ]
}

export function compileProject(brief: string, previous?: BuildProject): BuildProject {
  const interpreted = interpretBrief(brief)
  const code = createAppCode(interpreted.kind, interpreted.title)
  const now = Date.now()
  return {
    id: previous?.id || `build-${now.toString(36)}`,
    title: interpreted.title,
    kind: interpreted.kind,
    brief,
    code,
    requirements: interpreted.requirements,
    checks: runChecks(code, interpreted.kind),
    createdAt: previous?.createdAt || now,
    updatedAt: now,
    revision: (previous?.revision || 0) + 1,
  }
}

export function buildSpec(project: BuildProject): string {
  return JSON.stringify({
    format: 'instruction-foundry/v1',
    title: project.title,
    blueprint: project.kind,
    revision: project.revision,
    sourceBrief: project.brief,
    requirements: project.requirements,
    checks: project.checks,
    output: 'index.html',
    persistence: 'browser-localStorage',
  }, null, 2)
}
