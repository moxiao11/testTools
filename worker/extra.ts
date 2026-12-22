import catalog from './extra.json'
import { equal } from './grade'

type Suite = {
  version: string
  groups: Record<string, {title:string, cases:{name:string, expected:unknown}[]}>
}
const suites: Record<string, Suite> = catalog
function suiteFor(hw: unknown) {
  if (typeof hw === 'string' && Object.hasOwn(suites, hw)) return suites[hw]
}

// Only send descriptions and totals to the dashboard. All scores are scoped
// by version in D1, even when a group shares its name with a course problem.
export function extraInfo(hw: string) {
  const suite = suiteFor(hw)
  if (!suite) return
  const entries = Object.entries(suite.groups)
  return {
    version:suite.version,
    problems:Object.fromEntries(entries.map(([id,g])=>[id,g.cases.length])),
    groups:Object.fromEntries(entries.map(([id,g])=>[id,{
      title:g.title, cases:g.cases.map(item=>item.name)
    }]))
  }
}

export function extraResult(hw: unknown, version: string, problem: string, values: unknown) {
  const suite = suiteFor(hw)
  if (!suite || suite.version !== version || !Object.hasOwn(suite.groups,problem)) return
  const {cases} = suite.groups[problem]
  if (!Array.isArray(values) || values.length !== cases.length) return
  const checks = cases.map(({expected},i)=>equal(values[i],expected))
  return {checks, passed:checks.filter(Boolean).length, total:checks.length}
}
