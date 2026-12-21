export const version = 'hw0-6486205-v1'
export const problems = {
  add: 4,
  parse_mnist: 6,
  softmax_loss: 2,
  softmax_regression_epoch: 3,
  nn_epoch: 5,
  softmax_regression_epoch_cpp: 3,
} as const
export type Problem = keyof typeof problems

export function isProblem(name: unknown): name is Problem {
  return typeof name === 'string' && Object.hasOwn(problems, name)
}

export function equal(actual: unknown, expected: unknown, exact = false): boolean {
  if (typeof expected === 'number') {
    if (typeof actual !== 'number' || !Number.isFinite(actual)) return false
    return exact ? actual === expected :
      Math.abs(actual - expected) <= 1e-5 + 1e-4 * Math.abs(expected)
  }
  if (Array.isArray(expected)) {
    return Array.isArray(actual) && actual.length === expected.length &&
      expected.every((v, i) => equal(actual[i], v, exact))
  }
  if (expected && typeof expected === 'object' && actual && typeof actual === 'object'
    && !Array.isArray(actual) && Object.keys(actual).length === 1) {
    if ('type' in expected) return 'type' in actual && actual.type === expected.type
    if ('array' in expected) return 'array' in actual && equal(actual.array, expected.array, exact)
  }
  return false
}

export function readReference(secret?: string): Record<Problem, unknown[]> | null {
  try {
    const data = typeof secret === 'string' ? JSON.parse(secret) : secret
    if (data.version !== version) return null
    for (const [name, count] of Object.entries(problems)) {
      const values = data.answers[name]
      if (!Array.isArray(values) || values.length !== count ||
        !values.every(v => equal(v, v))) return null
    }
    return data.answers
  } catch {
    return null
  }
}

export function grade(name: Problem, values: unknown[], expected: unknown[]) {
  const checks = expected.map((value, i) =>
    equal(values[i], value, name === 'parse_mnist' && i !== 4))
  return { checks, passed: checks.filter(Boolean).length, total: checks.length }
}
