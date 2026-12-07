import { useEffect, useState } from 'react'
import { API_ORIGIN } from '../library'

/** /api/framing-presets の1件(構図のプリセット)。 */
export interface FramingPreset {
  key: string
  label: string
  prompt: string
  negative: string
  notes: string
}

interface Props {
  prompt: string
  negative: string
  /** 当てはめたあとのプロンプトとネガティブを渡す */
  onApply: (prompt: string, negative: string) => void
}

/**
 * 構図のプリセット(お尻のアップ・顔と頭なし など)を選んでプロンプトに当てはめる。
 * 顔・髪のタグを外すのはサーバー(framing_presets.py)で行う(漫画のコマと同じ語の一覧を使う)。
 */
export default function FramingPicker({ prompt, negative, onApply }: Props) {
  const [presets, setPresets] = useState<FramingPreset[]>([])
  const [error, setError] = useState('')
  useEffect(() => {
    fetch(`${API_ORIGIN}/api/framing-presets`)
      .then(r => (r.ok ? (r.json() as Promise<FramingPreset[]>) : []))
      .then(setPresets)
      .catch(() => setPresets([]))
  }, [])
  if (presets.length === 0) return null
  const apply = async (key: string) => {
    setError('')
    try {
      const r = await fetch(`${API_ORIGIN}/api/framing-presets/apply`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ key, prompt, negative }),
      })
      if (!r.ok) throw new Error(`構図を当てはめられませんでした (${r.status})`)
      const data = (await r.json()) as { prompt: string; negative: string }
      onApply(data.prompt, data.negative)
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e))
    }
  }
  return (
    <>
      <select className="ig-title-style" value="" aria-label="構図を当てはめる"
        title="構図のタグと打ち消しを足します。お尻のアップは、プロンプトから顔・髪・頭まわりの小物のタグを外します(残っていると頭まで描かれます)"
        onChange={e => { if (e.target.value) void apply(e.target.value) }}>
        <option value="">+ 構図を当てはめる</option>
        {presets.map(p => <option key={p.key} value={p.key} title={p.notes}>{p.label}</option>)}
      </select>
      {error && <span className="ig-error" role="alert">{error}</span>}
    </>
  )
}
