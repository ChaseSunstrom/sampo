// T-5270: the Board and details pane share one lease. Keep large bodies in memory, out of the view atom.
import type { FmKit, FmView } from '../types'
import { gridRows, isLightLook } from './kit'

export const columns = (width: number) => width >= 200 ? 3 : width >= 84 ? 2 : 1
export function paneWidth(width: number, details: boolean) {
  if (details) return Math.max(20, Math.min(width, 32)) // room for the task and queue beside the instruments
  const n = columns(width)
  return Math.min(120, Math.max(20, Math.floor((width - 2 * (n - 1)) / n)))
}

export class BoardKit {
  cols = 0
  desktop = false
  private light = false
  private project: string | null = null
  private root?: string
  private held?: FmKit

  request(cols: number, desktop: boolean) {
    const light = isLightLook()
    if (this.cols === cols && this.desktop === desktop && this.light === light) return false
    this.light = light
    this.cols = cols
    this.desktop = desktop
    this.held = undefined
    return true
  }

  args() {
    if (!this.cols) return []
    const args = ['--kit', String(this.cols)]
    if (this.desktop) args.push('--kit-svg')
    if (this.light) args.push('--kit-light') // T-13718: the pictures come painted, on the ground they were asked for
    if (this.held && (!this.desktop || this.held.svg)) args.push('--kit-have', this.held.digest)
    return args
  }

  receive(next: FmView) {
    const kit = next.kit
    if (!this.matches(next)) this.held = undefined
    if (!kit || next.mode?.sensitive || !next.project || kit.cols !== this.cols || !kit.digest || !Array.isArray(kit.panels)) {
      delete next.kit
      return
    }
    this.project = next.project
    this.root = next.root
    if (kit.frames) this.held = kit
    else if (this.held) this.held = { ...this.held, panels: kit.panels }
    next.kit = { digest: kit.digest, cols: kit.cols, panels: kit.panels }
  }

  private matches(v: FmView) {
    return !!this.held && !v.mode?.sensitive && v.project === this.project && v.root === this.root &&
      v.kit?.cols === this.cols && v.kit.digest === this.held.digest
  }

  read(v: FmView) {
    return this.matches(v) ? this.held : undefined
  }
}

export function panelGrid(kit: FmKit | undefined, layout: FmView['board_layout'], width: number) {
  const items = new Map((kit?.panels ?? []).filter(p => p && typeof p.key === 'string').map(p => [p.key,p]))
  const hidden = new Set(Array.isArray(layout?.hidden) ? layout.hidden : [])
  const order = Array.isArray(layout?.order) ? layout.order : []
  const keys = [...new Set([...order,...items.keys()])].filter(k => items.has(k) && !hidden.has(k))
  const groups = gridRows(keys.length, columns(width), width, 2, keys.map(k => layout?.span?.[k] ?? 1))
  let i = 0
  return groups.map(row => row.map(w => ({ panel: items.get(keys[i++]!)!, width:w, n:i })))
}

export const LOOP_MS = 12000 // panelkit.LOOP_S
export function cellsFor(kit: FmKit | undefined, key: string, width: number, animated: boolean) {
  const frames = kit?.frames?.[key]
  if (!kit || !Array.isArray(frames) || !frames.length || kit.cols < 20 || kit.cols > width) return
  // A cell has 12 bytes, exactly 16 base64 characters. Reject partial rows and bad frame dimensions.
  const length = frames[0]?.length ?? 0
  const rows = length / (16 * kit.cols)
  if (!Number.isInteger(rows) || rows < 1 || rows > 96 ||
      frames.some(x => typeof x !== 'string' || x.length !== length || /[^A-Za-z0-9+/]/.test(x))) return
  return { columns: kit.cols, rows, draw: (ms: number) =>
    frames[animated ? Math.floor((Math.max(0, ms) % LOOP_MS) * frames.length / LOOP_MS) : 0]! }
}

export function detailHeight(kit: FmKit | undefined, name: string, width: number) {
  return cellsFor(kit, name, width, false)?.rows ?? 1
}

export function svgFor(kit: FmKit | undefined, key: string, animated: boolean) {
  const svg = kit?.svg?.[key]
  if (typeof svg !== 'string' || svg.length > 131072 || !svg.startsWith('<svg ') ||
      /<\s*(?:[^\s/>]+:)?(?:script|style|foreignObject|image|use|a)\b|<!|(?:\s|:)(?:href|src|on\w+|style)\s*=|url\s*\(/i.test(svg)) return
  return animated ? svg : svg.replace(/<animate(?:Transform|Motion)?\b[^>]*\/>/g, '')
}
