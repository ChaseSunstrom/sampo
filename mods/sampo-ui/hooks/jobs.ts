// T-5273: match only one shell per running command. A distinct command stays visible.
import type { FmJob, FmView, LiveShell } from '../types'
import { C, clean, elapsed } from './kit'

const value = (n: unknown) => typeof n === 'number' && Number.isFinite(n) && n >= 0 ? n : null
const text = (s: unknown) => typeof s === 'string' ? clean(s).slice(0, 120) : ''

export function jobLines(view: FmView, shells: readonly LiveShell[], now: number, cap = 5) {
  const jobs = view.jobs
  const rows = (Array.isArray(jobs?.rows) ? jobs.rows : []).filter(j => j && ['running','queued','ended'].includes(j.state))
  const unmatched = [...shells]
  const lines = rows.map(j => {
    if (j.state === 'running' && j.match) {
      const i = unmatched.findIndex(s => {
        const command = /^(?:fm|sampo)\s+(.+)$/.exec(s.command.trim())?.[1]?.replace(/\s+/g, ' ')
        return command === j.match || (view.project && ['-p ', '--project '].some(flag =>
          command === flag + view.project + ' ' + j.match || command === j.match + ' ' + flag + view.project))
      })
      if (i >= 0) unmatched.splice(i, 1)
    }
    return describe(j)
  })
  for (const s of unmatched) {
    lines.push(describe({ state: 'running', kind: 'shell', name: s.command, elapsed: (now - s.startedAt) / 1000 }))
  }
  const shown = lines.slice(0, Math.max(0, Math.min(cap, 5)))
  return { rows: shown, more: Math.floor(value(jobs?.more) ?? 0) + lines.length - shown.length }
}

function describe(j: FmJob) {
  const done = value(j.progress?.done), total = value(j.progress?.total), age = value(j.elapsed), typical = value(j.typical)
  const share = done !== null && total ? done / total : age !== null && typical ? age / typical : value(j.ratio)
  const amount = done !== null && total ? [done + ' of ' + total, text(j.progress?.unit)].filter(Boolean).join(' ') :
    age === null ? '' : elapsed(age * 1000) + (typical ? ' / ' + elapsed(typical * 1000) : '')
  const place = value(j.place)
  const status = j.state === 'queued' ? 'queued' + (place ? ' #' + place : '') :
    j.state === 'ended' ? text(j.result) || 'ended' : 'running'
  const color = j.state === 'queued' ? C.warn : j.state === 'running' ? C.accent2 :
    /^(?:passed|ok|success)$/i.test(status) ? C.ok : /fail|error/i.test(status) ? C.err : C.muted
  const name = (j.state === 'queued' ? text(j.kind) + ' ' : '') + (text(j.name) || text(j.kind))
  return { name, status, color, detail: [amount, text(j.last) || text(j.why)].filter(Boolean).join(' · '),
    fraction: share !== null ? Math.min(1, share) : j.state === 'ended' ? 1 : null }
}
