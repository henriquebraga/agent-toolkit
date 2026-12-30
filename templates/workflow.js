export const meta = {
  name: 'my-workflow',
  description: 'Review several paths for one kind of problem, then double-check every finding',
  whenToUse: 'When the same check has to run across many files or folders',
  phases: [
    { title: 'Review', detail: 'one agent per path' },
    { title: 'Verify', detail: 'one agent per path that has findings' },
  ],
}

// Takes one path or a JSON array of paths, for example:
//   /toolkit:my-workflow ["src/auth", "src/billing"]
const paths = [].concat(args ?? [])
if (paths.length === 0) {
  return 'No paths given. Pass one path or a JSON array, such as ["src/auth", "src/billing"].'
}

// Replace this with the problem you want to find.
const PROBLEM = 'errors that are caught and then ignored'

const FINDINGS = {
  type: 'object',
  required: ['findings'],
  properties: {
    findings: {
      type: 'array',
      items: {
        type: 'object',
        required: ['file', 'line', 'problem'],
        properties: {
          file: { type: 'string' },
          line: { type: 'integer' },
          problem: { type: 'string' },
        },
      },
    },
  },
}

const VERDICTS = {
  type: 'object',
  required: ['verdicts'],
  properties: {
    verdicts: {
      type: 'array',
      items: {
        type: 'object',
        required: ['index', 'real', 'reason'],
        properties: {
          index: { type: 'integer' },
          real: { type: 'boolean' },
          reason: { type: 'string' },
        },
      },
    },
  },
}

// Each path moves through both stages on its own, so a slow one doesn't hold up the rest.
const results = await pipeline(
  paths,

  path =>
    agent(
      `Look in ${path} for ${PROBLEM}. Report only problems you can point to in the code. ` +
        'Return an empty list if there are none.',
      { label: `review ${path}`, phase: 'Review', schema: FINDINGS },
    ),

  async (review, path) => {
    // agent() gives null when an agent is stopped or fails. That isn't the same as "no problems".
    if (!review) return null

    const { findings } = review
    if (findings.length === 0) return { confirmed: [], unverified: [] }

    const numbered = findings.map((finding, index) => ({ index, ...finding }))
    const check = await agent(
      `Another reviewer reported these problems in ${path}. Read the code and try to prove each one wrong. ` +
        `Return one verdict per index: ${JSON.stringify(numbered)}`,
      { label: `verify ${path}`, phase: 'Verify', schema: VERDICTS },
    ).catch(() => null)

    // A finding without a verdict is reported as unverified, not thrown away.
    const verdicts = new Map((check?.verdicts ?? []).map(verdict => [verdict.index, verdict]))
    return {
      confirmed: findings.filter((_, index) => verdicts.get(index)?.real),
      unverified: findings.filter((_, index) => !verdicts.has(index)),
    }
  },
)

const notReviewed = paths.filter((_, index) => !results[index])
if (notReviewed.length > 0) log(`Not reviewed: ${notReviewed.join(', ')}`)

const reviewed = results.filter(Boolean)
return {
  confirmed: reviewed.flatMap(result => result.confirmed),
  unverified: reviewed.flatMap(result => result.unverified),
  notReviewed,
}
