import catalog from './course.json'

export type Group = {
  title: string
  file: string
  tests: Record<string, number>
  filter?: string
}
type Course = {
  version: string
  files: Record<string, string>
  groups: Record<string, Group>
}

export const courses: Record<string, Course> = catalog

export function courseFor(hw: unknown): Course | undefined {
  if (typeof hw === 'string' && Object.hasOwn(courses, hw)) return courses[hw]
}

export function totals(course: Course) {
  return Object.fromEntries(Object.entries(course.groups).map(([k, g]) => [k, Object.keys(g.tests).length]))
}

// Each public test function contributes one check. Every parameterized case
// must be accounted for. Only HW4 has optional GPU counterparts to CPU cases.
export function publicResult(hw: unknown, version: unknown, problem: unknown, values: unknown) {
  const course = courseFor(hw)
  if (!course || version !== course.version || typeof problem !== 'string'
      || !Object.hasOwn(course.groups, problem) || !Array.isArray(values)) return
  const expected = Object.values(course.groups[problem].tests)
  if (values.length !== expected.length) return
  const checks: boolean[] = []
  for (const [i, row] of values.entries()) {
    if (!Array.isArray(row) || row.length !== 3 ||
        !row.every(v => Number.isSafeInteger(v) && v >= 0)) return
    const [passed, failed, noGpu] = row
    if (passed + failed + noGpu !== expected[i]) return
    if (noGpu && (hw !== 'hw4' || noGpu * 2 !== expected[i])) return
    checks.push(passed > 0 && failed === 0)
  }
  return { checks, passed: checks.filter(Boolean).length, total: checks.length }
}
