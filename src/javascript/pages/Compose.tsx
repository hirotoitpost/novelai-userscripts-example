import { PointerEvent as ReactPointerEvent, useCallback, useEffect, useRef, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { API_ORIGIN, fileUrl, getJson, readErrorDetail, thumbUrl } from '../library'
import './Publications.css'
import './Ugoira.css'
import './Compose.css'

/**
 * 切り抜きと合成(/api/compose)。ギャラリーの絵から人物だけを切り抜いて、背景の絵の上にドラッグで並べ、1枚にする。
 * 「なじませる」を付けると、合成した絵を NovelAI の img2img で弱めに描き直して、光と輪郭をそろえる。
 * 合成した絵・なじませた絵はどちらもギャラリーに残る。ギャラリーの「合成に使う」から、/compose?add=<キー> で開く。
 */

interface Layer { key: string; x: number; bottom: number; height: number; flip: boolean; shadow: boolean }
interface Settings {
  background: string | null
  size: string
  layers: Layer[]
  harmonize: boolean
  strength: number
  prompt: string
  seed: string
}
interface GalleryItem { key: string; path: string; width: number | null; height: number | null; prompt: string; adult?: boolean }
interface Saved { key: string; path: string; history_id: number }
interface Result {
  composite: Saved
  harmonized: (Saved & { strength: number; prompt: string; characters: number; references: number }) | null
}

const SIZES: Record<string, [number, number]> = {
  landscape: [1216, 832],
  portrait: [832, 1216],
  square: [1024, 1024],
}
const SIZE_LABELS: Record<string, string> = { landscape: '横長 1216×832', portrait: '縦長 832×1216', square: '正方形 1024×1024' }
const DEFAULTS: Settings = { background: null, size: 'landscape', layers: [], harmonize: true, strength: 0.45, prompt: '', seed: '' }
const PICKER_LIMIT = 48
const STORAGE_KEY = 'nai_compose_settings'

function loadSettings(): Settings {
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) ?? 'null')
    return saved && typeof saved === 'object' ? { ...DEFAULTS, ...saved } : DEFAULTS
  } catch {
    return DEFAULTS
  }
}

function newLayer(key: string, index: number): Layer {
  // 2人目以降は少しずつ右へ
  return { key, x: Math.min(0.25 + index * 0.25, 0.85), bottom: 0.95, height: 0.75, flip: false, shadow: true }
}

export default function Compose() {
  const navigate = useNavigate()
  const [params, setParams] = useSearchParams()
  // 作りかけの並びは、ページを離れても残す(ギャラリーで次の人物を選んで戻ってこられるように)
  const [settings, setSettings] = useState<Settings>(loadSettings)
  useEffect(() => { localStorage.setItem(STORAGE_KEY, JSON.stringify(settings)) }, [settings])
  const s = settings
  const requested = useRef<Set<string>>(new Set())
  const [cutouts, setCutouts] = useState<Record<string, string>>({})
  const [cutoutErrors, setCutoutErrors] = useState<Record<string, string>>({})
  const [items, setItems] = useState<Record<string, GalleryItem>>({})
  const [selected, setSelected] = useState(0)
  const [picker, setPicker] = useState<GalleryItem[]>([])
  const [query, setQuery] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<Result | null>(null)
  const stage = useRef<HTMLDivElement>(null)
  const drag = useRef<{ index: number; startX: number; startY: number; x: number; bottom: number } | null>(null)

  const update = useCallback((patch: Partial<Settings>) => setSettings(prev => ({ ...DEFAULTS, ...prev, ...patch })), [setSettings])
  const updateLayer = useCallback((index: number, patch: Partial<Layer>) => {
    setSettings(prev => {
      const current = { ...DEFAULTS, ...prev }
      return { ...current, layers: current.layers.map((l, i) => (i === index ? { ...l, ...patch } : l)) }
    })
  }, [setSettings])

  // ギャラリーの「合成に使う」から来たら、その絵を人物に足す
  useEffect(() => {
    const add = params.get('add')
    if (!add) return
    setSettings(prev => {
      const current = { ...DEFAULTS, ...prev }
      if (current.layers.some(l => l.key === add)) return current
      return { ...current, layers: [...current.layers, newLayer(add, current.layers.length)] }
    })
    params.delete('add')
    setParams(params, { replace: true })
  }, [params, setParams, setSettings])

  // 画像の情報(パス)と、人物の切り抜き
  useEffect(() => {
    const keys = [...s.layers.map(l => l.key), ...(s.background ? [s.background] : [])]
    for (const key of keys) {
      if (requested.current.has(`item:${key}`)) continue
      requested.current.add(`item:${key}`)
      getJson<GalleryItem>(`/api/compose/item?key=${encodeURIComponent(key)}`)
        .then(item => setItems(prev => ({ ...prev, [key]: item })))
        .catch(() => {})
    }
    for (const layer of s.layers) {
      if (requested.current.has(`cutout:${layer.key}`)) continue
      requested.current.add(`cutout:${layer.key}`)
      fetch(`${API_ORIGIN}/api/compose/cutout`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ key: layer.key }),
      })
        .then(async res => {
          if (!res.ok) throw new Error(await readErrorDetail(res))
          return res.json() as Promise<{ image: string }>
        })
        .then(body => setCutouts(prev => ({ ...prev, [layer.key]: `data:image/png;base64,${body.image}` })))
        .catch(err => setCutoutErrors(prev => ({ ...prev, [layer.key]: err instanceof Error ? err.message : String(err) })))
    }
  }, [s.layers, s.background])

  // ギャラリーから選ぶ(新しい順)
  const loadPicker = useCallback(async (q: string) => {
    const search = new URLSearchParams({ source: 'generate', limit: String(PICKER_LIMIT), offset: '0' })
    if (q.trim()) search.set('q', q.trim())
    try {
      const data = await getJson<{ items: GalleryItem[] }>(`/api/library/images?${search.toString()}`)
      setPicker(data.items)
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err))
    }
  }, [])
  useEffect(() => { void loadPicker('') }, [loadPicker])

  const addPerson = (key: string) => {
    if (s.layers.some(l => l.key === key)) return
    update({ layers: [...s.layers, newLayer(key, s.layers.length)] })
    setSelected(s.layers.length)
  }
  const removeLayer = (index: number) => {
    update({ layers: s.layers.filter((_, i) => i !== index) })
    setSelected(0)
  }
  const moveLayer = (index: number, delta: number) => {
    const to = index + delta
    if (to < 0 || to >= s.layers.length) return
    const layers = [...s.layers]
    ;[layers[index], layers[to]] = [layers[to], layers[index]]
    update({ layers })
    setSelected(to)
  }

  const onPointerDown = (index: number, e: ReactPointerEvent<HTMLImageElement>) => {
    e.preventDefault()
    ;(e.target as HTMLElement).setPointerCapture(e.pointerId)
    setSelected(index)
    const layer = s.layers[index]
    drag.current = { index, startX: e.clientX, startY: e.clientY, x: layer.x, bottom: layer.bottom }
  }
  const onPointerMove = (e: ReactPointerEvent<HTMLImageElement>) => {
    const d = drag.current
    const box = stage.current?.getBoundingClientRect()
    if (!d || !box) return
    const x = d.x + (e.clientX - d.startX) / box.width
    const bottom = d.bottom + (e.clientY - d.startY) / box.height
    updateLayer(d.index, {
      x: Math.round(Math.min(Math.max(x, -0.5), 1.5) * 1000) / 1000,
      bottom: Math.round(Math.min(Math.max(bottom, 0), 1.5) * 1000) / 1000,
    })
  }
  const onPointerUp = () => { drag.current = null }
  const onWheel = (index: number, e: React.WheelEvent) => {
    const layer = s.layers[index]
    const height = Math.min(Math.max(layer.height * (e.deltaY < 0 ? 1.05 : 1 / 1.05), 0.1), 2)
    updateLayer(index, { height: Math.round(height * 1000) / 1000 })
  }

  const render = async () => {
    setBusy(true)
    setError(null)
    setResult(null)
    const [width, height] = SIZES[s.size] ?? SIZES.landscape
    const body: Record<string, unknown> = { background_key: s.background, width, height, layers: s.layers }
    if (s.harmonize) {
      body.harmonize = {
        strength: s.strength,
        prompt: s.prompt.trim() || null,
        seed: s.seed.trim() ? Number(s.seed) : null,
      }
    }
    try {
      const res = await fetch(`${API_ORIGIN}/api/compose/render`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
      })
      if (!res.ok) throw new Error(await readErrorDetail(res))
      setResult(await res.json())
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err))
    } finally {
      setBusy(false)
    }
  }

  const [width, height] = SIZES[s.size] ?? SIZES.landscape
  const background = s.background ? items[s.background] : undefined
  const current = s.layers[selected]

  return (
    <div className="pub-root">
      <header className="pub-header">
        <button type="button" className="pub-link" onClick={() => navigate('/')}>← ホーム</button>
        <h1>切り抜きと合成</h1>
        <span className="pub-count">人物 {s.layers.length} 人</span>
        <button type="button" className="pub-link" onClick={() => navigate('/gallery')}>ギャラリーへ</button>
      </header>
      <main className="pub-main ugo-main cmp-main">
        <p className="pub-meta">
          ギャラリーの絵から人物だけを切り抜いて(この PC で処理、無料)、背景の上にドラッグで並べます。人物はドラッグで動かし、
          ホイールで大きさを変えます。「なじませる」を付けると、NovelAI で弱めに描き直して光と輪郭をそろえます(強さ 0.45 が目安。
          上げると顔・小物が描き変わります)。2人以上が並ぶ絵が1回の生成でうまく描けないときに、1人ずつ描いた絵を並べるのに向いています。
        </p>
        {error && <p className="cmp-error">{error}</p>}

        <div className="cmp-layout">
          <section className="ugo-section cmp-canvas-section">
            <div className="ugo-row">
              <label>
                大きさ
                <select value={s.size} onChange={e => update({ size: e.target.value })}>
                  {Object.keys(SIZES).map(k => <option key={k} value={k}>{SIZE_LABELS[k]}</option>)}
                </select>
              </label>
              <span className="pub-meta">背景: {s.background ? '選択済み' : 'なし(単色)'}</span>
              {s.background && <button type="button" onClick={() => update({ background: null })}>背景を外す</button>}
            </div>
            <div ref={stage} className="cmp-stage" style={{ aspectRatio: `${width} / ${height}` }}>
              {background && <img className="cmp-bg" src={fileUrl(background.path)} alt="背景" draggable={false} />}
              {s.layers.map((layer, i) => {
                const src = cutouts[layer.key]
                const style = {
                  left: `${layer.x * 100}%`, top: `${(layer.bottom - layer.height) * 100}%`, height: `${layer.height * 100}%`,
                  zIndex: i + 2,
                }
                return (
                  <div key={layer.key} className="cmp-layer" style={style}>
                    {layer.shadow && <div className="cmp-shadow" />}
                    {src ? (
                      <img src={src} alt={`人物 ${i + 1}`} draggable={false}
                        className={`${i === selected ? 'cmp-selected' : ''} ${layer.flip ? 'cmp-flip' : ''}`}
                        onPointerDown={e => onPointerDown(i, e)} onPointerMove={onPointerMove} onPointerUp={onPointerUp}
                        onWheel={e => onWheel(i, e)} />
                    ) : (
                      <span className="cmp-loading">{cutoutErrors[layer.key] || '切り抜いています…'}</span>
                    )}
                  </div>
                )
              })}
            </div>

            <h3>人物(下にあるほど手前)</h3>
            {s.layers.length === 0 && <p className="pub-meta">右の一覧から「人物にする」で足してください。</p>}
            <ol className="cmp-layers">
              {s.layers.map((layer, i) => (
                <li key={layer.key} className={i === selected ? 'cmp-layer-row cmp-layer-row--on' : 'cmp-layer-row'}>
                  <button type="button" className="cmp-thumb" onClick={() => setSelected(i)}>
                    {items[layer.key] && <img src={thumbUrl(items[layer.key].path, 240)} alt="" />}
                  </button>
                  <div className="ugo-row">
                    <label>大きさ
                      <input type="range" min={0.1} max={1.5} step={0.01} value={layer.height}
                        onChange={e => updateLayer(i, { height: Number(e.target.value) })} />
                    </label>
                    <label><input type="checkbox" checked={layer.flip} onChange={e => updateLayer(i, { flip: e.target.checked })} />左右反転</label>
                    <label><input type="checkbox" checked={layer.shadow} onChange={e => updateLayer(i, { shadow: e.target.checked })} />足元の影</label>
                    <button type="button" onClick={() => moveLayer(i, -1)} disabled={i === 0}>奥へ</button>
                    <button type="button" onClick={() => moveLayer(i, 1)} disabled={i === s.layers.length - 1}>手前へ</button>
                    <button type="button" onClick={() => removeLayer(i)}>外す</button>
                  </div>
                </li>
              ))}
            </ol>
            {current && <p className="pub-meta">選択中: 人物 {selected + 1}(位置 {current.x.toFixed(2)} / 足元 {current.bottom.toFixed(2)} / 高さ {current.height.toFixed(2)})</p>}

            <h3>なじませる(NovelAI)</h3>
            <div className="ugo-row">
              <label><input type="checkbox" checked={s.harmonize} onChange={e => update({ harmonize: e.target.checked })} />なじませる</label>
              <label>強さ {s.strength.toFixed(2)}
                <input type="range" min={0.2} max={0.7} step={0.05} value={s.strength} disabled={!s.harmonize}
                  onChange={e => update({ strength: Number(e.target.value) })} />
              </label>
              <label>シード
                <input type="text" inputMode="numeric" value={s.seed} placeholder="おまかせ" disabled={!s.harmonize}
                  onChange={e => update({ seed: e.target.value.replace(/[^0-9]/g, '') })} />
              </label>
            </div>
            <textarea className="cmp-prompt" rows={2} value={s.prompt} disabled={!s.harmonize}
              placeholder="全体のプロンプト(空なら、人数 + 背景の絵のプロンプトを使います。キャラごとの見た目と参照は元の絵から引き継ぎます)"
              onChange={e => update({ prompt: e.target.value })} />
            <div className="ugo-row">
              <button type="button" className="pub-primary" onClick={() => void render()} disabled={busy || s.layers.length === 0}>
                {busy ? (s.harmonize ? '合成してなじませています…' : '合成しています…') : (s.harmonize ? '合成してなじませる' : '合成する')}
              </button>
            </div>

            {result && (
              <div className="cmp-results">
                <figure>
                  <img src={fileUrl(result.composite.path)} alt="合成した絵" />
                  <figcaption>合成した絵(履歴 {result.composite.history_id})</figcaption>
                </figure>
                {result.harmonized && (
                  <figure>
                    <img src={fileUrl(result.harmonized.path)} alt="なじませた絵" />
                    <figcaption>
                      なじませた絵(履歴 {result.harmonized.history_id}・強さ {result.harmonized.strength}・
                      キャラ {result.harmonized.characters} 人・参照 {result.harmonized.references} 枚)
                    </figcaption>
                  </figure>
                )}
                <p className="pub-meta">どちらもギャラリーに入っています。</p>
              </div>
            )}
          </section>

          <section className="ugo-section cmp-picker">
            <h2>ギャラリーから選ぶ</h2>
            <form className="ugo-row" onSubmit={e => { e.preventDefault(); void loadPicker(query) }}>
              <input type="search" value={query} placeholder="プロンプトで探す(例: no humans)" onChange={e => setQuery(e.target.value)} />
              <button type="submit">探す</button>
            </form>
            <p className="pub-meta">背景は「no humans, scenery」で人のいない絵を描いておくと使いやすいです。</p>
            <div className="cmp-grid">
              {picker.map(item => (
                <div key={item.key} className="cmp-tile">
                  <img src={thumbUrl(item.path, 240)} alt="" loading="lazy" className={item.adult ? 'cmp-adult' : ''} />
                  <div className="cmp-tile-actions">
                    <button type="button" onClick={() => addPerson(item.key)} disabled={s.layers.some(l => l.key === item.key)}>人物にする</button>
                    <button type="button" onClick={() => update({ background: item.key })} disabled={s.background === item.key}>背景にする</button>
                  </div>
                </div>
              ))}
            </div>
          </section>
        </div>
      </main>
    </div>
  )
}
