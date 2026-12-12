import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useLocalStorage } from '../hooks/useLocalStorage'
import { masonryColumns, useColumnCount } from '../masonry'
import PublishDialog, { publishedMessage, PublishTarget } from '../components/PublishDialog'
import {
  API_ORIGIN,
  deleteImages,
  downloadFile,
  fileUrl,
  formatDate,
  getJson,
  Publication,
  Rating,
  RATINGS,
  readErrorDetail,
  setAdult,
  setBookmark,
  setBookmarks,
  thumbUrl,
} from '../library'
import FullscreenViewer from '../components/FullscreenViewer'
import RegionRedrawTool from '../components/RegionRedrawTool'
import WholeEnhance from '../components/WholeEnhance'
import { apiFetch } from '../api'
import { prepareGenerateFromImage } from '../generateFromImage'
import { useAuth } from '../context/AuthContext'
import GalleryMangaDialog, { GALLERY_MANGA_MAX } from '../components/GalleryMangaDialog'
import type { GalleryMangaJob } from '../components/GalleryMangaDialog'
import { TaskStatusDialog, useTaskStatus } from '../components/TaskStatus'
import './Gallery.css'
import { openXPost } from '../xpost'
import VideoMaker from '../components/VideoMaker'
import VideoFade from '../components/VideoFade'
import { isShortcutKey, keyIs } from '../shortcuts'

type Source = 'generate' | 'panel' | 'illustration' | 'dataset' | 'video'

interface GalleryImage {
  key: string
  source: Source
  path: string
  created_at: string
  width: number | null
  height: number | null
  prompt: string
  seed: number | null
  model: string | null
  story_id: number | null
  story_title: string | null
  index: number | null
  label: string | null
  bookmarked: boolean
  /** 成人向けか(手動指定があればそれ、無ければ自動判定) */
  adult: boolean
  adult_auto: boolean
  adult_manual: boolean | null
  /** ギャラリーの別の画像から作った画像なら、その画像のキー(範囲を高解像度にした画像など) */
  source_key: string | null
  /** 動画: 継ぎ目なく回るループ動画か・音にかけたフェード(秒)・ファイルの版(作り直すと変わる) */
  loop?: boolean
  audio_fade?: number | null
  version?: number | null
}

interface SimilarImage {
  image: GalleryImage
  score: number
  reasons: string[]
}

interface GalleryResponse {
  items: GalleryImage[]
  total: number
  stories: { id: number; title: string | null }[]
  /** サーバーの一覧の作り直しが間に合わず、古い一覧から返した(少し待って取り直す) */
  stale?: boolean
}

/** 古い一覧が返ってきたときに取り直す間隔と回数(サーバーの作り直しは約0.5秒) */
const STALE_RETRY_MS = 800
const STALE_RETRY_MAX = 12
/** 取り直すときに一度に読む枚数の上限(サーバーの limit の上限と同じ) */
const REFRESH_LIMIT = 500

const SOURCES: { id: Source; label: string }[] = [
  { id: 'generate', label: '画像生成' },
  { id: 'panel', label: '漫画のコマ' },
  { id: 'illustration', label: '挿絵ページ' },
  { id: 'dataset', label: 'データセット' },
  { id: 'video', label: '動画' },
]
const SOURCE_LABELS: Record<Source, string> = {
  generate: '画像生成', panel: '漫画のコマ', illustration: '挿絵ページ', dataset: 'データセット', video: '動画',
}
const PAGE_SIZE = 60
// スワイプとみなす横方向の移動量(px)
const SWIPE_THRESHOLD = 50

function describe(item: GalleryImage): string {
  if (item.source === 'panel' && item.index !== null) {
    return `シーン${item.index + 1}${item.label ? `: ${item.label}` : ''}`
  }
  if (item.source === 'illustration' && item.index !== null) return `ページ${item.index + 1}`
  // キャラ別データセットは「キャラ名 / generated」のようにキャラと保存先を出す
  if (item.source === 'dataset' && item.label) return item.label
  if (item.source === 'video' && item.label) return item.label
  return ''
}

export default function Gallery() {
  const navigate = useNavigate()

  // 絞り込み・並び順は端末ごとに覚えておく
  const [sources, setSources] = useLocalStorage<Source[]>('nai_gallery_sources', [])
  const [storyId, setStoryId] = useLocalStorage<number | null>('nai_gallery_story', null)
  const [onlyBookmarked, setOnlyBookmarked] = useLocalStorage('nai_gallery_bookmarked', false)
  const [sort, setSort] = useLocalStorage<'new' | 'old'>('nai_gallery_sort', 'new')
  const [rating, setRating] = useLocalStorage<Rating>('nai_gallery_rating', 'all')
  // 成人向けの画像をぼかすか(端末ごと)。人前で開くこともあるので既定はぼかす
  const [blurAdult, setBlurAdult] = useLocalStorage('nai_library_blur_adult', true)
  const [query, setQuery] = useState('')
  const [debouncedQuery, setDebouncedQuery] = useState('')

  const [items, setItems] = useState<GalleryImage[]>([])
  const [total, setTotal] = useState(0)
  const [stories, setStories] = useState<GalleryResponse['stories']>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const { token } = useAuth()
  // 画像生成ページへ送っている最中か
  const [sending, setSending] = useState(false)
  // 拡大表示で「動画にする」を開いている画像のキー
  const [videoMakingKey, setVideoMakingKey] = useState<string | null>(null)

  const [viewing, setViewing] = useState<number | null>(null)
  // 見ている画像を全画面で出しているか
  const [fullscreen, setFullscreen] = useState(false)
  const [selecting, setSelecting] = useState(false)
  const [selected, setSelected] = useState<Set<string>>(new Set())
  const [bookmarking, setBookmarking] = useState(false)
  const [downloading, setDownloading] = useState(false)
  // 出版(選んだ画像から生成情報を取り除いて、出版物として別に保存する)
  // 出版のダイアログに渡すもの(fromSelection: 選択バーから開いた = 出版できたら選択を終える)
  const [publishTarget, setPublishTarget] = useState<(PublishTarget & { fromSelection: boolean }) | null>(null)
  const [published, setPublished] = useState<{ publication: Publication; downloaded: boolean } | null>(null)
  const [copied, setCopied] = useState(false)
  // 選んだ画像から漫画を作る(ダイアログに渡すキー、できた物語)
  const [mangaKeys, setMangaKeys] = useState<string[] | null>(null)
  const [madeManga, setMadeManga] = useState<{ storyId: number; message: string } | null>(null)
  const task = useTaskStatus()
  // ぼかしを外して見た画像(このページを開いている間だけ)
  const [revealed, setRevealed] = useState<Set<string>>(new Set())
  const [deleting, setDeleting] = useState(false)
  const [similar, setSimilar] = useState<SimilarImage[] | null>(null)

  const sentinel = useRef<HTMLDivElement | null>(null)
  const touchStart = useRef<number | null>(null)
  // 古い条件の応答が後から届いて一覧を上書きしないよう、条件ごとに番号を振る
  const requestId = useRef(0)
  // 古い一覧が返ってきたときの取り直し(タイマーと回数)。取り直したときに、読み込んだ枚数と見ている画像を引き継ぐ
  const staleTimer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const staleTries = useRef(0)
  const itemsRef = useRef<GalleryImage[]>([])
  const viewingKeyRef = useRef<string | null>(null)

  useEffect(() => {
    const timer = setTimeout(() => setDebouncedQuery(query.trim()), 300)
    return () => clearTimeout(timer)
  }, [query])

  const filterQuery = useMemo(() => {
    const params = new URLSearchParams({ sort, limit: String(PAGE_SIZE) })
    if (sources.length > 0) params.set('source', sources.join(','))
    if (storyId !== null) params.set('story_id', String(storyId))
    if (onlyBookmarked) params.set('bookmarked', 'true')
    if (rating !== 'all') params.set('rating', rating)
    if (debouncedQuery) params.set('q', debouncedQuery)
    return params.toString()
  }, [sources, storyId, onlyBookmarked, rating, sort, debouncedQuery])

  /**
   * サーバーが古い一覧を返したとき(画像を生成した直後など)、少し待って読み込んだ分を取り直し、新しい一覧に
   * 差し替える(開き直さなくても、できたばかりの画像が出るように)。見ている画像はキーで追いかける。
   */
  const scheduleRefresh = useCallback(
    (id: number) => {
      if (staleTimer.current) clearTimeout(staleTimer.current)
      if (staleTries.current >= STALE_RETRY_MAX) return
      staleTries.current += 1
      staleTimer.current = setTimeout(async () => {
        staleTimer.current = null
        if (id !== requestId.current) return
        const count = Math.min(Math.max(itemsRef.current.length, PAGE_SIZE), REFRESH_LIMIT)
        const params = new URLSearchParams(filterQuery)
        params.set('limit', String(count))
        try {
          const data = await getJson<GalleryResponse>(`/api/library/images?${params.toString()}&offset=0`)
          if (id !== requestId.current) return
          if (data.stale) {
            scheduleRefresh(id)
            return
          }
          const fresh = new Set(data.items.map(i => i.key))
          const next = [...data.items, ...itemsRef.current.slice(count).filter(i => !fresh.has(i.key))]
          setItems(next)
          setTotal(data.total)
          setStories(data.stories)
          const key = viewingKeyRef.current
          if (key !== null) {
            const index = next.findIndex(i => i.key === key)
            setViewing(index >= 0 ? index : null)
          }
        } catch {
          // 取り直しに失敗しても、今の一覧はそのまま使える
        }
      }, STALE_RETRY_MS)
    },
    [filterQuery],
  )

  const load = useCallback(
    async (offset: number) => {
      const id = ++requestId.current
      setLoading(true)
      setError(null)
      try {
        const data = await getJson<GalleryResponse>(`/api/library/images?${filterQuery}&offset=${offset}`)
        if (id !== requestId.current) return
        setItems(prev => {
          if (offset === 0) return data.items
          const loaded = new Set(prev.map(i => i.key))
          return [...prev, ...data.items.filter(i => !loaded.has(i.key))]
        })
        setTotal(data.total)
        setStories(data.stories)
        if (data.stale) scheduleRefresh(id)
      } catch (e) {
        if (id === requestId.current) setError(e instanceof Error ? e.message : String(e))
      } finally {
        if (id === requestId.current) setLoading(false)
      }
    },
    [filterQuery, scheduleRefresh],
  )

  useEffect(() => {
    setItems([])
    staleTries.current = 0
    void load(0)
  }, [load])

  useEffect(() => () => {
    if (staleTimer.current) clearTimeout(staleTimer.current)
  }, [])

  // 一覧の末尾に近づいたら続きを読む(画面の約2枚分手前から。次のページの縮小画像はサーバーが先に作っておく)
  const hasMore = items.length < total
  useEffect(() => {
    const target = sentinel.current
    if (!target || !hasMore) return
    const observer = new IntersectionObserver(entries => {
      if (entries.some(e => e.isIntersecting) && !loading) void load(items.length)
    }, { rootMargin: '1600px' })
    observer.observe(target)
    return () => observer.disconnect()
  }, [hasMore, loading, items.length, load])

  // 左上から右へ、行ごとに並べる(列の高さをそろえながら。続きを読んでも、並んだ画像は動かない)
  const columnCount = useColumnCount()
  const columns = useMemo(
    () => masonryColumns(items.map(i => (i.width && i.height ? i.height / i.width : 1.5)), columnCount),
    [items, columnCount],
  )

  const current = viewing !== null ? items[viewing] ?? null : null
  const currentKey = current?.key ?? null
  // 古い一覧の取り直し(scheduleRefresh)で使う、今の一覧と見ている画像
  useEffect(() => { itemsRef.current = items }, [items])
  useEffect(() => { viewingKeyRef.current = currentKey }, [currentKey])

  // 見ている画像に似ている画像(共通のタグ・登場人物、同じ物語、生成日時から計算)
  useEffect(() => {
    if (currentKey === null) return
    setSimilar(null)
    let cancelled = false
    getJson<SimilarImage[]>(`/api/library/images/similar?key=${encodeURIComponent(currentKey)}&rating=${rating}`)
      .then(data => { if (!cancelled) setSimilar(data) })
      .catch(() => { if (!cancelled) setSimilar([]) })
    return () => { cancelled = true }
  }, [currentKey, rating])

  /** 似ている画像を開く。一覧に読み込んでいなければ、今の画像の次に差し込む(前後の移動が続けられる)。 */
  function openSimilar(image: GalleryImage) {
    const index = items.findIndex(i => i.key === image.key)
    if (index >= 0) {
      setViewing(index)
    } else if (viewing !== null) {
      setItems(prev => [...prev.slice(0, viewing + 1), image, ...prev.slice(viewing + 1)])
      setViewing(viewing + 1)
    }
    setCopied(false)
  }
  /** キーで画像を開く(範囲を高解像度にした画像や、その元の画像)。一覧に無ければ、今の画像の次に差し込む。 */
  async function openKey(key: string) {
    if (!token) return
    try {
      openSimilar(await apiFetch<GalleryImage>(token, `/api/library/images/item?key=${encodeURIComponent(key)}`))
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e))
    }
  }
  // 成人向けだけを表示しているときは、自分で選んで見ているのでぼかさない
  const blurs = (item: GalleryImage) => item.adult && blurAdult && rating !== 'adult'

  const step = useCallback(
    (delta: number) => {
      setViewing(v => {
        if (v === null) return v
        const next = v + delta
        if (next < 0 || next >= items.length) return v
        // 最後の数枚まで来たら続きを先読みする
        if (next >= items.length - 3 && hasMore && !loading) void load(items.length)
        return next
      })
      setCopied(false)
    },
    [items.length, hasMore, loading, load],
  )

  useEffect(() => {
    // 全画面のときは、全画面の表示がキーを受ける
    if (viewing === null || fullscreen) return
    function onKey(e: KeyboardEvent) {
      if (!isShortcutKey(e)) return
      if (e.key === 'ArrowRight' || keyIs(e, 'l')) step(1)
      else if (e.key === 'ArrowLeft' || keyIs(e, 'j')) step(-1)
      else if (e.key === 'Escape') setViewing(null)
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [viewing, step, fullscreen])

  function toggleSource(id: Source) {
    setSources(sources.includes(id) ? sources.filter(s => s !== id) : [...sources, id])
  }

  async function toggleBookmark(item: GalleryImage) {
    const next = !item.bookmarked
    // 先に表示を変え、失敗したら戻す
    setItems(prev => prev.map(i => (i.key === item.key ? { ...i, bookmarked: next } : i)))
    try {
      await setBookmark('image', item.key, next)
      if (onlyBookmarked && !next) {
        setItems(prev => prev.filter(i => i.key !== item.key))
        setTotal(t => t - 1)
        setViewing(null)
      }
    } catch (e) {
      setItems(prev => prev.map(i => (i.key === item.key ? { ...i, bookmarked: !next } : i)))
      setError(e instanceof Error ? e.message : String(e))
    }
  }

  /** 選んだ画像をまとめてブックマークする・外す。 */
  async function bookmarkSelected(bookmarked: boolean) {
    const keys = [...selected]
    if (keys.length === 0) return
    setBookmarking(true)
    try {
      await setBookmarks('image', keys, bookmarked)
      const chosen = new Set(keys)
      if (onlyBookmarked && !bookmarked) {
        // ブックマークだけ表示中なら、外した画像は一覧から下ろす
        const removed = items.filter(i => chosen.has(i.key)).length
        setItems(prev => prev.filter(i => !chosen.has(i.key)))
        setTotal(t => t - removed)
        setSelected(new Set())
      } else {
        setItems(prev => prev.map(i => (chosen.has(i.key) ? { ...i, bookmarked } : i)))
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e))
    } finally {
      setBookmarking(false)
    }
  }

  /**
   * この画像を「絵柄だけ」の参照にした絵柄セットを作る(画像は絵柄セットの置き場所へ写すので、元の画像を整理しても残る)。
   * キャラに選ばせると、外見の違うキャラでも同じタッチ・線・色使いで描ける。
   */
  async function makeStyleSet(item: GalleryImage) {
    const name = window.prompt('絵柄セットの名前(キャラシートで選ぶときに表示します)', '')?.trim()
    if (!name) return
    setError(null)
    try {
      const res = await fetch(`${API_ORIGIN}/api/style-sets`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name, gallery_key: item.key }),
      })
      if (!res.ok) throw new Error(await readErrorDetail(res))
      if (window.confirm(`絵柄セット「${name}」を作りました。絵柄セットのページで、強さやタグを調整し、キャラを入れますか?`)) {
        navigate('/style-sets')
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e))
    }
  }

  /** 似た画像を作るために、この画像の設定を画像生成ページへ送る(generateFromImage.ts。生成は、そこで「生成」を押してから)。 */
  async function sendToGenerate(item: GalleryImage) {
    if (!token) return
    setSending(true)
    setError(null)
    try {
      await prepareGenerateFromImage(token, item, describe(item) || SOURCE_LABELS[item.source])
      navigate('/generate')
    } catch (e) {
      setError(`画像生成ページへ送れませんでした: ${e instanceof Error ? e.message : String(e)}`)
    } finally {
      setSending(false)
    }
  }

  /** 一覧から画像を外す(削除したときや、絞り込みの条件から外れたとき)。 */
  function removeItems(keys: string[]) {
    const gone = new Set(keys)
    const viewingKey = viewing !== null ? items[viewing]?.key : undefined
    const rest = items.filter(i => !gone.has(i.key))
    setItems(rest)
    setTotal(t => Math.max(0, t - (items.length - rest.length)))
    setSelected(prev => new Set([...prev].filter(k => !gone.has(k))))
    if (viewing !== null) {
      // 見ていた画像が消えたら、同じ位置(次の画像)を表示する。無ければ閉じる
      if (viewingKey && gone.has(viewingKey)) setViewing(rest.length > 0 ? Math.min(viewing, rest.length - 1) : null)
      else setViewing(rest.findIndex(i => i.key === viewingKey))
    }
  }

  async function toggleAdult(item: GalleryImage) {
    const next = !item.adult
    // 自動判定と同じになるなら手動指定は外す(後でタグが変わったときに自動判定に従えるように)
    const manual = next === item.adult_auto ? null : next
    try {
      await setAdult('image', item.key, manual)
      setItems(prev => prev.map(i => (i.key === item.key ? { ...i, adult: next, adult_manual: manual } : i)))
      if ((rating === 'adult' && !next) || (rating === 'general' && next)) removeItems([item.key])
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e))
    }
  }

  async function deleteKeys(keys: string[]) {
    const message = keys.length === 1
      ? 'この画像を削除します(ごみ箱に入り、30日のあいだは元に戻せます)。よろしいですか？'
      : `${keys.length} 枚の画像を削除します(ごみ箱に入り、30日のあいだは元に戻せます)。よろしいですか？`
    const datasetCount = items.filter(i => keys.includes(i.key) && i.source === 'dataset').length
    const notes = ['(漫画のコマを消しても、合成済みのページはそのまま残ります)']
    if (datasetCount > 0) {
      notes.push(`※ データセットの画像 ${datasetCount} 枚は、学習用フォルダからも画像とキャプションが削除されます。`)
    }
    if (!window.confirm(`${message}\n${notes.join('\n')}`)) return
    setDeleting(true)
    setError(null)
    try {
      await deleteImages(keys)
      removeItems(keys)
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e))
    } finally {
      setDeleting(false)
    }
  }

  function onTileClick(index: number) {
    const item = items[index]
    if (!selecting) {
      setViewing(index)
      setCopied(false)
      return
    }
    setSelected(prev => {
      const next = new Set(prev)
      if (next.has(item.key)) next.delete(item.key)
      else next.add(item.key)
      return next
    })
  }

  async function downloadSelected() {
    setDownloading(true)
    setError(null)
    try {
      await downloadFile('/api/library/images/download', 'gallery.zip', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ keys: [...selected] }),
      })
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e))
    } finally {
      setDownloading(false)
    }
  }

  /** 選んだ画像を出版する(ダイアログを開く)。表示している並びの順で出版物に入れる。 */
  function publishSelected() {
    const keys = items.filter(i => selected.has(i.key)).map(i => i.key)
    if (keys.length === 0) return
    setPublishTarget({
      imageKeys: keys, bookIds: [], suggestion: `画像 ${keys.length}枚`, summary: `画像 ${keys.length}枚`, fromSelection: true,
    })
  }

  /**
   * 漫画を作る処理の進み具合を、処理状況のダイアログに出す。ページを離れても読み続ける(画面の後片付けで止めない)。
   */
  async function followManga(job: GalleryMangaJob) {
    if (!token) return
    task.start('選んだ画像から漫画を作る')
    setMadeManga(null)
    while (true) {
      await new Promise(r => setTimeout(r, 3000))
      const current = await apiFetch<GalleryMangaJob>(token, `/api/gallery-manga/jobs/${job.id}`).catch(() => undefined)
      if (current === undefined) continue
      task.update(current.message, current.progress, current.total)
      if (current.status === 'running') continue
      if (current.status === 'done' && current.story_id) {
        task.finish('done', current.message)
        setMadeManga({ storyId: current.story_id, message: current.message })
      } else {
        task.finish('error', current.detail ?? current.message)
      }
      return
    }
  }

  /** 見ている画像を、そのまま出版する(ダイアログを開く)。 */
  function publishOne(item: GalleryImage) {
    const name = describe(item) || SOURCE_LABELS[item.source]
    setPublishTarget({
      imageKeys: [item.key], bookIds: [], suggestion: name.slice(0, 40), summary: `この画像 1枚(${SOURCE_LABELS[item.source]})`,
      fromSelection: false,
    })
  }

  /** 見ている画像を、出版する選択に入れる・外す(選択モードに入る。閉じると選択バーから出版できる)。 */
  function toggleSelectedFromViewer(item: GalleryImage) {
    setSelecting(true)
    setSelected(prev => {
      const next = new Set(prev)
      if (next.has(item.key)) next.delete(item.key)
      else next.add(item.key)
      return next
    })
  }

  async function downloadOne(item: GalleryImage) {
    try {
      await downloadFile(
        `/api/library/file?path=${encodeURIComponent(item.path)}&download=true`,
        `${item.key.replace(/:/g, '_')}${item.source === 'video' ? '' : '.png'}`,
      )
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e))
    }
  }

  async function copyPrompt(prompt: string) {
    try {
      await navigator.clipboard.writeText(prompt)
      setCopied(true)
    } catch {
      setError('コピーできませんでした(http では使えないブラウザがあります)。')
    }
  }

  function exitSelecting() {
    setSelecting(false)
    setSelected(new Set())
  }

  const filtered =
    sources.length > 0 || storyId !== null || onlyBookmarked || rating !== 'all' || debouncedQuery !== ''

  return (
    <div className="gallery-root">
      <header className="gallery-header">
        <button type="button" className="gallery-back" onClick={() => navigate('/')}>← ホーム</button>
        <h1>ギャラリー</h1>
        <span className="gallery-count">{total.toLocaleString()} 枚</span>
        <button
          type="button"
          className={`gallery-select-toggle${selecting ? ' is-active' : ''}`}
          onClick={() => (selecting ? exitSelecting() : setSelecting(true))}
        >
          {selecting ? '完了' : '選択'}
        </button>
        <button type="button" className="gallery-back" onClick={() => navigate('/trash')}>ごみ箱</button>
      </header>

      <div className="gallery-toolbar">
        <input
          type="search"
          className="gallery-search"
          placeholder="プロンプト・物語名で検索"
          value={query}
          onChange={e => setQuery(e.target.value)}
        />
        <div className="gallery-chips" role="group" aria-label="種類">
          {SOURCES.map(s => (
            <button
              key={s.id}
              type="button"
              className={`gallery-chip${sources.includes(s.id) ? ' is-on' : ''}`}
              aria-pressed={sources.includes(s.id)}
              onClick={() => toggleSource(s.id)}
            >
              {s.label}
            </button>
          ))}
          <button
            type="button"
            className={`gallery-chip gallery-chip--star${onlyBookmarked ? ' is-on' : ''}`}
            aria-pressed={onlyBookmarked}
            onClick={() => setOnlyBookmarked(!onlyBookmarked)}
          >
            ★ ブックマーク
          </button>
        </div>
        <div className="gallery-selects">
          <select
            value={storyId ?? ''}
            onChange={e => setStoryId(e.target.value ? Number(e.target.value) : null)}
            aria-label="物語で絞り込む"
          >
            <option value="">すべての物語</option>
            {stories.map(s => (
              <option key={s.id} value={s.id}>{s.title ?? `物語${s.id}`}</option>
            ))}
          </select>
          {storyId !== null && (
            <Link className="gallery-link-button" to={`/bookshelf?book=${storyId}`}>本棚の作品を開く</Link>
          )}
          <select value={rating} onChange={e => setRating(e.target.value as Rating)} aria-label="成人向けで絞り込む">
            {RATINGS.map(r => <option key={r.id} value={r.id}>{r.label}</option>)}
          </select>
          <select value={sort} onChange={e => setSort(e.target.value as 'new' | 'old')} aria-label="並び順">
            <option value="new">新しい順</option>
            <option value="old">古い順</option>
          </select>
          <label className="gallery-blur-toggle">
            <input type="checkbox" checked={blurAdult} onChange={e => setBlurAdult(e.target.checked)} />
            成人向けをぼかす
          </label>
          {filtered && (
            <button
              type="button"
              className="gallery-clear"
              onClick={() => {
                setSources([])
                setStoryId(null)
                setOnlyBookmarked(false)
                setRating('all')
                setQuery('')
              }}
            >
              条件をクリア
            </button>
          )}
        </div>
      </div>

      {error && <div className="gallery-error">{error}</div>}
      {madeManga && (
        <div className="gallery-published" role="status">
          <span>{madeManga.message}</span>
          <Link className="gallery-link-button" to={`/bookshelf?book=${madeManga.storyId}`}>本棚で読む</Link>
          <Link className="gallery-link-button" to={`/story?story=${madeManga.storyId}`}>物語のページで手直しする</Link>
          <button type="button" onClick={() => setMadeManga(null)} aria-label="知らせを閉じる">✕</button>
        </div>
      )}
      {published && (
        <div className="gallery-published" role="status">
          <span>{publishedMessage(published.publication, published.downloaded)}</span>
          {!published.downloaded && (
            <button type="button" onClick={() => void downloadFile(`/api/publications/${published.publication.id}/download`, `${published.publication.title}.zip`)
              .catch(e => setError(e instanceof Error ? e.message : String(e)))}>ZIP をダウンロード</button>
          )}
          <button type="button" onClick={() => navigate('/publications')}>出版物の一覧へ</button>
          <button type="button" onClick={() => setPublished(null)} aria-label="閉じる">×</button>
        </div>
      )}

      {!loading && items.length === 0 && !error && (
        <p className="gallery-empty">{filtered ? '条件に合う画像がありません。' : '画像がまだありません。'}</p>
      )}

      <div className="gallery-grid">
        {columns.map((column, c) => (
          <ul key={c} className="gallery-column">
            {column.map(index => {
          const item = items[index]
          const isSelected = selected.has(item.key)
          const blurred = blurs(item)
          return (
            <li
              key={item.key}
              className={`gallery-tile${isSelected ? ' is-selected' : ''}${blurred ? ' is-blurred' : ''}`}
            >
              <button type="button" className="gallery-tile-button" onClick={() => onTileClick(index)}>
                <img
                  src={thumbUrl(item.path)}
                  loading="lazy"
                  decoding="async"
                  alt={describe(item) || SOURCE_LABELS[item.source]}
                  style={item.width && item.height ? { aspectRatio: `${item.width} / ${item.height}` } : undefined}
                />
                {selecting && <span className="gallery-check" aria-hidden>{isSelected ? '✓' : ''}</span>}
                {item.bookmarked && !selecting && <span className="gallery-star" aria-label="ブックマーク済み">★</span>}
                {item.adult && <span className="gallery-r18">R18</span>}
                {item.source === 'video' && <span className="gallery-video-badge" aria-label="動画">▶</span>}
              </button>
            </li>
          )
            })}
          </ul>
        ))}
      </div>
      <div ref={sentinel} className="gallery-sentinel">
        {loading && <span>読み込み中…</span>}
      </div>

      {selecting && (
        <div className="gallery-selectbar">
          <span>{selected.size} 枚選択</span>
          <button type="button" onClick={() => setSelected(new Set(items.map(i => i.key)))}>
            表示中をすべて選択
          </button>
          <button type="button" onClick={() => setSelected(new Set())} disabled={selected.size === 0}>
            解除
          </button>
          <button type="button" onClick={() => void bookmarkSelected(true)} disabled={selected.size === 0 || bookmarking}>
            ★ ブックマーク
          </button>
          <button type="button" onClick={() => void bookmarkSelected(false)} disabled={selected.size === 0 || bookmarking}>
            ☆ ブックマークを外す
          </button>
          <button
            type="button"
            className="gallery-danger"
            onClick={() => void deleteKeys([...selected])}
            disabled={selected.size === 0 || deleting}
          >
            {deleting ? '削除中…' : '削除'}
          </button>
          <button
            type="button"
            className="gallery-primary"
            onClick={() => void downloadSelected()}
            disabled={selected.size === 0 || downloading}
          >
            {downloading ? '作成中…' : 'zipでダウンロード'}
          </button>
          <button
            type="button"
            className="gallery-primary"
            onClick={publishSelected}
            disabled={selected.size === 0}
            title="NovelAI の生成情報(メタデータ)を取り除いたものを、出版物として別に保存して ZIP にまとめます"
          >
            出版する
          </button>
          <button
            type="button"
            className="gallery-primary"
            // 選んだ順に並べる(投稿のページで並べ替えられる)
            onClick={() => openXPost([...selected], navigate)}
            disabled={selected.size === 0}
            title="選んだ画像を X に投稿します(4枚までは1件、それより多いとスレッド。予約もできます)"
          >
            X に投稿
          </button>
          <button
            type="button"
            className="gallery-primary"
            // 選んだ順にコマにする(Set は入れた順を保つ)
            onClick={() => setMangaKeys([...selected])}
            disabled={selected.size === 0 || task.busy}
            title={`選んだ画像のプロンプトから似た絵を生成し直し、ジャンルに合うセリフ・描き文字を付けて漫画にします(選んだ順に1枚=1コマ。${GALLERY_MANGA_MAX}枚まで)`}
          >
            漫画を作る
          </button>
        </div>
      )}

      {current && viewing !== null && fullscreen && current.source !== 'video' && (
        <FullscreenViewer
          src={fileUrl(current.path)}
          alt={describe(current) || SOURCE_LABELS[current.source]}
          counter={`${viewing + 1} / ${total}`}
          onPrev={viewing > 0 ? () => step(-1) : undefined}
          onNext={viewing < items.length - 1 || hasMore ? () => step(1) : undefined}
          onClose={() => setFullscreen(false)}
          placeholder={thumbUrl(current.path)}
          preload={[items[viewing - 1], items[viewing + 1], items[viewing + 2]]
            .filter((i): i is GalleryImage => !!i && !blurs(i)).map(i => fileUrl(i.path))}
          tool={token ? (region, zoomed, controls, geometry) => (
            <RegionRedrawTool key={current.key} token={token} imageKey={current.key} region={region} zoomed={zoomed} visible={controls}
              geometry={geometry} onOpen={key => void openKey(key)} />
          ) : undefined}
        />
      )}

      {current && viewing !== null && (
        <div className="gallery-viewer" role="dialog" aria-modal="true" aria-label="画像を見る">
          <div className="gallery-viewer-top">
            <span>{viewing + 1} / {total}</span>
            <button
              type="button"
              className="gallery-viewer-full"
              data-shortcut="fullscreen"
              onClick={() => setFullscreen(true)}
              hidden={current.source === 'video'}
              disabled={blurs(current) && !revealed.has(current.key)}
              title={blurs(current) && !revealed.has(current.key) ? '成人向けの画像は、表示してから全画面にできます' : undefined}
            >
              ⛶ 全画面
            </button>
            <button type="button" className="gallery-viewer-close" onClick={() => setViewing(null)} aria-label="閉じる">
              ✕
            </button>
          </div>
          <div
            className="gallery-viewer-stage"
            onTouchStart={e => { touchStart.current = e.touches[0].clientX }}
            onTouchEnd={e => {
              if (touchStart.current === null) return
              const dx = e.changedTouches[0].clientX - touchStart.current
              touchStart.current = null
              if (Math.abs(dx) > SWIPE_THRESHOLD) step(dx < 0 ? 1 : -1)
            }}
          >
            <button type="button" className="gallery-nav gallery-nav--prev" onClick={() => step(-1)}
              disabled={viewing === 0} aria-label="前の画像">‹</button>
            {current.source === 'video' ? (
              <video
                key={`${current.key}@${current.version ?? ''}`}
                src={`${fileUrl(current.path)}${current.version ? `&v=${current.version}` : ''}`}
                poster={thumbUrl(current.path, 720)}
                controls
                playsInline
                loop
                className={blurs(current) && !revealed.has(current.key) ? 'is-blurred' : undefined}
              />
            ) : (
              <img
                key={current.key}
                src={fileUrl(current.path)}
                alt={describe(current) || SOURCE_LABELS[current.source]}
                className={blurs(current) && !revealed.has(current.key) ? 'is-blurred' : undefined}
              />
            )}
            {blurs(current) && !revealed.has(current.key) && (
              <button
                type="button"
                className="gallery-reveal"
                onClick={() => setRevealed(prev => new Set(prev).add(current.key))}
              >
                成人向けの画像です<br />タップして表示
              </button>
            )}
            <button type="button" className="gallery-nav gallery-nav--next" onClick={() => step(1)}
              disabled={viewing >= items.length - 1 && !hasMore} aria-label="次の画像">›</button>
          </div>
          <div className="gallery-info">
            {published && (
              <p className="gallery-published-inline" role="status">{publishedMessage(published.publication, published.downloaded)}</p>
            )}
            {error && <p className="gallery-error" role="alert">{error}</p>}
            <div className="gallery-info-actions">
              <button
                type="button"
                className={`gallery-star-button${current.bookmarked ? ' is-on' : ''}`}
                onClick={() => void toggleBookmark(current)}
                aria-pressed={current.bookmarked}
              >
                {current.bookmarked ? '★ ブックマーク済み' : '☆ ブックマーク'}
              </button>
              <button type="button" onClick={() => void downloadOne(current)}>ダウンロード</button>
              <button type="button" onClick={() => publishOne(current)} hidden={current.source === 'video'}
                title="この画像から NovelAI の生成情報(メタデータ)を取り除いたものを、出版物として保存します">
                出版する
              </button>
              <button type="button" onClick={() => openXPost([current.key], navigate)}
                title="この画像・動画を X に投稿します(本文を入れて、今すぐ・予約で投稿できます)">
                X に投稿
              </button>
              <button type="button" onClick={() => toggleSelectedFromViewer(current)} aria-pressed={selected.has(current.key)}
                hidden={current.source === 'video'}
                title="ほかの画像とまとめて出版するために選びます(閉じると、下の選択バーから出版できます)">
                {selected.has(current.key) ? `出版の選択から外す(${selected.size}枚選択中)` : `出版に選ぶ${selected.size > 0 ? `(${selected.size}枚選択中)` : ''}`}
              </button>
              <button type="button" onClick={() => navigate(`/ugoira?key=${encodeURIComponent(current.key)}`)}
                hidden={current.source === 'video'}
                title="この絵の目・口・髪だけを描き直して、まばたき・口パクなどのうごイラを作ります">
                うごイラを作る
              </button>
              <button type="button" onClick={() => navigate(`/compose?add=${encodeURIComponent(current.key)}`)}
                hidden={current.source === 'video'}
                title="この絵の人物を切り抜いて、ほかの絵の人物・背景と並べて1枚にします(合成のページに人物として足します)">
                合成に使う
              </button>
              <button type="button" onClick={() => void sendToGenerate(current)} disabled={sending}
                hidden={current.source === 'video'}
                title="この画像のプロンプトや設定を画像生成ページに入れて、似た画像を作れるようにします(シード値と、生成に使った参照画像も入れます)">
                {sending ? '読み取り中…' : '似た画像を生成(画像生成ページへ)'}
              </button>
              <button type="button" hidden={current.source === 'video' || current.adult}
                onClick={() => setVideoMakingKey(videoMakingKey === current.key ? null : current.key)}
                aria-pressed={videoMakingKey === current.key}
                title="この絵から Grok で短い動画を作ります(数分・有料。できた動画はギャラリーの「動画」に並びます)">
                動画にする
              </button>
              <button type="button" onClick={() => void makeStyleSet(current)} hidden={current.source === 'video'}
                title="この画像を「絵柄だけ」の参照にした絵柄セットを作ります。キャラに選ばせると、その絵柄で描けます">
                絵柄セットにする
              </button>
              {current.source_key && (
                <button type="button" onClick={() => void openKey(current.source_key!)}
                  title="この画像は、ギャラリーの別の画像の一部を高解像度にしたものです。その元の画像を開きます">
                  元の画像を開く
                </button>
              )}
              {current.story_id !== null && (
                <Link className="gallery-link-button" to={`/bookshelf?book=${current.story_id}`}
                  title="この画像の作品を、本棚で開きます">
                  本棚の作品を開く
                </Link>
              )}
              <button type="button" onClick={() => void toggleAdult(current)}>
                {current.adult ? '成人向けから外す' : '成人向けにする'}
              </button>
              <button
                type="button"
                className="gallery-danger"
                hidden={current.source === 'video'}
                onClick={() => void deleteKeys([current.key])}
                disabled={deleting}
              >
                削除
              </button>
            </div>
            {current.source === 'video' && (current.loop || current.audio_fade != null) && (
              <VideoFade
                key={current.key}
                videoKey={current.key}
                current={current.audio_fade ?? null}
                onDone={fade => setItems(prev => prev.map(i => (
                  i.key === current.key ? { ...i, audio_fade: fade, version: Date.now() } : i
                )))}
              />
            )}
            {videoMakingKey === current.key && current.source !== 'video' && (
              <VideoMaker imageKey={current.key} onOpen={key => void openKey(key)} />
            )}
            {token && current.source !== 'video' && <WholeEnhance key={current.key} token={token} imageKey={current.key} onOpen={key => void openKey(key)} />}
            <dl className="gallery-meta">
              <dt>種類</dt>
              <dd>{SOURCE_LABELS[current.source]}{describe(current) && ` ・ ${describe(current)}`}</dd>
              {current.story_id !== null && (
                <>
                  <dt>物語</dt>
                  <dd><Link to={`/bookshelf?book=${current.story_id}`}>{current.story_title ?? `物語${current.story_id}`}</Link></dd>
                </>
              )}
              <dt>日時</dt>
              <dd>{formatDate(current.created_at)}</dd>
              {current.width && current.height && (<><dt>サイズ</dt><dd>{current.width}×{current.height}</dd></>)}
              {current.seed !== null && (<><dt>シード</dt><dd>{current.seed}</dd></>)}
              {current.model && (<><dt>モデル</dt><dd>{current.model}</dd></>)}
              <dt>成人向け</dt>
              <dd>
                {current.adult ? 'はい' : 'いいえ'}
                {current.adult_manual !== null ? '(手動で指定)' : '(タグから自動判定)'}
              </dd>
            </dl>
            {current.prompt && (
              <div className="gallery-prompt">
                <div className="gallery-prompt-head">
                  <span>プロンプト</span>
                  <button type="button" onClick={() => void copyPrompt(current.prompt)}>
                    {copied ? 'コピーしました' : 'コピー'}
                  </button>
                </div>
                <p>{current.prompt}</p>
              </div>
            )}
            <div className="gallery-similar">
              <h3>似ている画像</h3>
              {similar === null && <p className="gallery-similar-muted">計算中…</p>}
              {similar?.length === 0 && <p className="gallery-similar-muted">見つかりませんでした。</p>}
              <ul>
                {similar?.map(({ image, reasons }) => {
                  // ぼかしている成人向けの画像は、露骨な語が出ることがあるタグの理由を出さない
                  const shown = blurs(image) ? reasons.filter(r => !r.startsWith('共通のタグ')) : reasons
                  return (
                  <li key={image.key}>
                    <button
                      type="button"
                      onClick={() => openSimilar(image)}
                      title={shown.join(' ・ ')}
                    >
                      <img
                        src={thumbUrl(image.path, 240)}
                        alt={describe(image) || SOURCE_LABELS[image.source]}
                        className={blurs(image) ? 'is-blurred' : undefined}
                        loading="lazy"
                      />
                      <span>{shown[0] ?? ''}</span>
                    </button>
                  </li>
                  )
                })}
              </ul>
            </div>
          </div>
        </div>
      )}
      {mangaKeys && token && (
        <GalleryMangaDialog
          token={token}
          imageKeys={mangaKeys}
          onClose={() => setMangaKeys(null)}
          onStarted={job => {
            setMangaKeys(null)
            exitSelecting()
            void followManga(job)
          }}
        />
      )}
      <TaskStatusDialog status={task.status} minimized={task.minimized} onMinimize={task.setMinimized} onClose={task.dismiss} />
      {publishTarget && (
        <PublishDialog
          target={publishTarget}
          onClose={() => setPublishTarget(null)}
          onDone={(publication, downloaded) => {
            setPublished({ publication, downloaded })
            if (publishTarget.fromSelection) exitSelecting()
            setPublishTarget(null)
          }}
        />
      )}
    </div>
  )
}

