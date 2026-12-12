import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { apiFetch, SubscriptionResponse } from '../api'
import ApiTokenSettings from '../components/ApiTokenSettings'
import './Home.css'

const TIER_NAMES: Record<number, string> = { 0: 'Free', 1: 'Tablet', 2: 'Scroll', 3: 'Opus' }
const TIER_CLASSES: Record<number, string> = {
  0: 'home-tier--free',
  1: 'home-tier--tablet',
  2: 'home-tier--scroll',
  3: 'home-tier--opus',
}

export default function Home() {
  const { token, logout, isAdmin } = useAuth()
  const navigate = useNavigate()

  const [sub, setSub] = useState<SubscriptionResponse | null>(null)

  useEffect(() => {
    if (!token) return
    apiFetch<SubscriptionResponse>(token, '/api/user/subscription')
      .then(setSub)
      .catch(() => {/* サイレント失敗 */})
  }, [token])

  return (
    <div className="home-root">
      <header className="home-header">
        <div className="home-header-left">
          <span className="home-brand">NovelAI</span>
          <span className="home-brand-sub">Image Generation</span>
        </div>
        <div className="home-header-right">
          {sub && (
            <div className="home-sub-info">
              <span className={`home-tier ${TIER_CLASSES[sub.tier] ?? ''}`}>
                {TIER_NAMES[sub.tier] ?? `Tier ${sub.tier}`}
              </span>
              {sub.perks.unlimitedImageGeneration ? (
                <span className="home-sub-badge home-sub-badge--green">画像: 無制限</span>
              ) : (
                <span className="home-sub-badge">画像: あり</span>
              )}
              <span className="home-sub-badge" title="テキスト学習ステップ残量">
                Steps: {(
                  sub.trainingStepsLeft.fixedTrainingStepsLeft +
                  sub.trainingStepsLeft.purchasedTrainingSteps
                ).toLocaleString()}
              </span>
            </div>
          )}
          <button type="button" className="home-logout-btn" onClick={logout}>
            ログアウト
          </button>
        </div>
      </header>

      <main className="home-main">
        <section className="home-welcome">
          <h1>ようこそ</h1>
          <p>NovelAI に正常にログインしました。</p>
          <ApiTokenSettings />
        </section>

        <div className="home-cards">
          <div
            className="home-card home-card--available home-card--link"
            onClick={() => navigate('/writer')}
            role="button"
            tabIndex={0}
            onKeyDown={e => e.key === 'Enter' && navigate('/writer')}
          >
            <div className="home-card-icon">✍️</div>
            <h2>物語エディタ</h2>
            <p>NovelAI の最新モデル(Xialong)と対話しながら物語を書き、そのまま漫画にできます。</p>
            <span className="home-card-badge home-card-badge--open">開く →</span>
          </div>

          <div
            className="home-card home-card--available home-card--link"
            onClick={() => navigate('/manga-draft')}
            role="button"
            tabIndex={0}
            onKeyDown={e => e.key === 'Enter' && navigate('/manga-draft')}
          >
            <div className="home-card-icon">📝</div>
            <h2>漫画ドラフト</h2>
            <p>テーマとキャラから大枠シナリオを選び、4コマの台本を書き進めて、そのまま漫画にします。</p>
            <span className="home-card-badge home-card-badge--open">開く →</span>
          </div>

          <div
            className="home-card home-card--available home-card--link"
            onClick={() => navigate('/manga-import')}
            role="button"
            tabIndex={0}
            onKeyDown={e => e.key === 'Enter' && navigate('/manga-import')}
          >
            <div className="home-card-icon">📚</div>
            <h2>作品の取り込み</h2>
            <p>PDF・画像・zip の漫画からコマ運び(構図・人数・セリフ量・役割)を読み取り、漫画ドラフトの参考にします。</p>
            <span className="home-card-badge home-card-badge--open">開く →</span>
          </div>

          <div
            className="home-card home-card--available home-card--link"
            onClick={() => navigate('/generate')}
            role="button"
            tabIndex={0}
            onKeyDown={e => e.key === 'Enter' && navigate('/generate')}
          >
            <div className="home-card-icon">🎨</div>
            <h2>画像生成</h2>
            <p>テキストプロンプトから高品質な画像を生成します。</p>
            <span className="home-card-badge home-card-badge--open">開く →</span>
          </div>

          <div className="home-card home-card--available">
            <div className="home-card-icon">🔄</div>
            <h2>Image-to-Image</h2>
            <p>既存の画像を元に新しい画像へ変換します。</p>
            <span className="home-card-badge home-card-badge--soon">近日実装</span>
          </div>

          <div
            className="home-card home-card--available home-card--link"
            onClick={() => navigate('/metadata')}
            role="button"
            tabIndex={0}
            onKeyDown={e => e.key === 'Enter' && navigate('/metadata')}
          >
            <div className="home-card-icon">📊</div>
            <h2>メタデータ</h2>
            <p>NovelAI 生成画像のメタデータを抽出・消去します。</p>
            <span className="home-card-badge home-card-badge--open">開く →</span>
          </div>

          <div
            className="home-card home-card--available home-card--link"
            onClick={() => navigate('/llm')}
            role="button"
            tabIndex={0}
            onKeyDown={e => e.key === 'Enter' && navigate('/llm')}
          >
            <div className="home-card-icon">🤖</div>
            <h2>AI アシスタント</h2>
            <p>LLM を活用したプロンプト生成・キャラ設定・物語ドラフト・リバースプロンプトを提供します。</p>
            <span className="home-card-badge home-card-badge--open">開く →</span>
          </div>

          <div
            className="home-card home-card--available home-card--link"
            onClick={() => navigate('/batch')}
            role="button"
            tabIndex={0}
            onKeyDown={e => e.key === 'Enter' && navigate('/batch')}
          >
            <div className="home-card-icon">📂</div>
            <h2>バッチ整理</h2>
            <p>フォルダ内の NAI 画像をプロンプトの類似性と作成日付でグループ分けして自動整理します。</p>
            <span className="home-card-badge home-card-badge--open">開く →</span>
          </div>

          <div
            className="home-card home-card--available home-card--link"
            onClick={() => navigate('/lora-dataset')}
            role="button"
            tabIndex={0}
            onKeyDown={e => e.key === 'Enter' && navigate('/lora-dataset')}
          >
            <div className="home-card-icon">🧬</div>
            <h2>LoRA データセット生成</h2>
            <p>トリガーワードやAI設定を指定して、顔/上半身/全身の学習用画像セットを自動生成します。</p>
            <span className="home-card-badge home-card-badge--open">開く →</span>
          </div>

          <div
            className="home-card home-card--available home-card--link"
            onClick={() => navigate('/characters')}
            role="button"
            tabIndex={0}
            onKeyDown={e => e.key === 'Enter' && navigate('/characters')}
          >
            <div className="home-card-icon">🪪</div>
            <h2>キャラ一覧</h2>
            <p>登録したキャラをカードで一覧します。参照画像の拡大、データセット・生成したデータ・出ている作品へ移れます。</p>
            <span className="home-card-badge home-card-badge--open">開く →</span>
          </div>

          <div
            className="home-card home-card--available home-card--link"
            onClick={() => navigate('/character-dataset')}
            role="button"
            tabIndex={0}
            onKeyDown={e => e.key === 'Enter' && navigate('/character-dataset')}
          >
            <div className="home-card-icon">🎎</div>
            <h2>キャラ別データセット</h2>
            <p>登場人物のキャラシートを元に、ポーズ/服装/表情を変えた画像を1枚ずつ生成・取り込みします。</p>
            <span className="home-card-badge home-card-badge--open">開く →</span>
          </div>

          <div
            className="home-card home-card--available home-card--link"
            onClick={() => navigate('/adult-patterns')}
            role="button"
            tabIndex={0}
            onKeyDown={e => e.key === 'Enter' && navigate('/adult-patterns')}
          >
            <div className="home-card-icon">🔞</div>
            <h2>R18 のパターン</h2>
            <p>成人向けの作品のプレイ・シナリオの型と、その描き文字・言い回し・参照画像を登録します(成人キャラだけで使えます)。</p>
            <span className="home-card-badge home-card-badge--open">開く →</span>
          </div>

          <div
            className="home-card home-card--available home-card--link"
            onClick={() => navigate('/chunks')}
            role="button"
            tabIndex={0}
            onKeyDown={e => e.key === 'Enter' && navigate('/chunks')}
          >
            <div className="home-card-icon">🧩</div>
            <h2>プロンプトチャンク</h2>
            <p>NovelAI 公式のプロンプトチャンクを読み取り専用で同期します（セッショントークンが必要）。</p>
            <span className="home-card-badge home-card-badge--open">開く →</span>
          </div>

          <div
            className="home-card home-card--available home-card--link"
            onClick={() => navigate('/db-status')}
            role="button"
            tabIndex={0}
            onKeyDown={e => e.key === 'Enter' && navigate('/db-status')}
          >
            <div className="home-card-icon">📊</div>
            <h2>DB状態</h2>
            <p>インポート済みチャンクの件数・カテゴリ構成・タグ付け状況を確認します。</p>
            <span className="home-card-badge home-card-badge--open">開く →</span>
          </div>

          <div
            className="home-card home-card--available home-card--link"
            onClick={() => navigate('/help')}
            role="button"
            tabIndex={0}
            onKeyDown={e => e.key === 'Enter' && navigate('/help')}
          >
            <div className="home-card-icon">❓</div>
            <h2>ヘルプ</h2>
            <p>機能ごとの手順の説明(漫画づくりの流れ、バックアップの写し先を足す・外す、保存領域の片付け、お知らせ など)と、記事を元に答えるチャット。</p>
            <span className="home-card-badge home-card-badge--open">開く →</span>
          </div>

          {/* multi では管理者だけ(サーバーも管理者以外は断る) */}
          {isAdmin && <div
            className="home-card home-card--available home-card--link"
            onClick={() => navigate('/admin')}
            role="button"
            tabIndex={0}
            onKeyDown={e => e.key === 'Enter' && navigate('/admin')}
          >
            <div className="home-card-icon">🛠️</div>
            <h2>開発管理者</h2>
            <p>サーバーの状態とログ・動いている処理・設定(.env)・再起動やデータの管理・既定値やプリセット・コンテンツガード。LAN の中から開けます。</p>
            <span className="home-card-badge home-card-badge--open">開く →</span>
          </div>}

          <div
            className="home-card home-card--available home-card--link"
            onClick={() => navigate('/select')}
            role="button"
            tabIndex={0}
            onKeyDown={e => e.key === 'Enter' && navigate('/select')}
          >
            <div className="home-card-icon">🎲</div>
            <h2>ワード選択</h2>
            <p>シナリオ・ランダム・類似・プリセットの4通りでチャンクを選び、プロンプトに結合します。</p>
            <span className="home-card-badge home-card-badge--open">開く →</span>
          </div>

          <div
            className="home-card home-card--available home-card--link"
            onClick={() => navigate('/story')}
            role="button"
            tabIndex={0}
            onKeyDown={e => e.key === 'Enter' && navigate('/story')}
          >
            <div className="home-card-icon">📖</div>
            <h2>物語 → 漫画</h2>
            <p>前提からOllamaでドラフトを作り、NovelAI公式(Kayra)で本文を執筆、V5で挿絵を生成して漫画にまとめます。</p>
            <span className="home-card-badge home-card-badge--open">開く →</span>
          </div>

          <div
            className="home-card home-card--available home-card--link"
            onClick={() => navigate('/bookshelf')}
            role="button"
            tabIndex={0}
            onKeyDown={e => e.key === 'Enter' && navigate('/bookshelf')}
          >
            <div className="home-card-icon">📚</div>
            <h2>本棚</h2>
            <p>生成・取り込みした物語と漫画を、表紙を並べた本棚から選んで読めます。</p>
            <span className="home-card-badge home-card-badge--open">開く →</span>
          </div>

          <div
            className="home-card home-card--available home-card--link"
            onClick={() => navigate('/publications')}
            role="button"
            tabIndex={0}
            onKeyDown={e => e.key === 'Enter' && navigate('/publications')}
          >
            <div className="home-card-icon">📦</div>
            <h2>出版物</h2>
            <p>ギャラリー・本棚で選んだ画像や本を、NovelAI の生成情報(メタデータ)を取り除いて ZIP にまとめたもの。</p>
            <span className="home-card-badge home-card-badge--open">開く →</span>
          </div>

          <div
            className="home-card home-card--available home-card--link"
            onClick={() => navigate('/x-posts')}
            role="button"
            tabIndex={0}
            onKeyDown={e => e.key === 'Enter' && navigate('/x-posts')}
          >
            <div className="home-card-icon">🐦</div>
            <h2>X 投稿</h2>
            <p>ギャラリー・本棚で選んだ画像や漫画を X に投稿・予約します。投稿した記録と反応もここで確かめます。</p>
            <span className="home-card-badge home-card-badge--open">開く →</span>
          </div>

          <div
            className="home-card home-card--available home-card--link"
            onClick={() => navigate('/watermarks')}
            role="button"
            tabIndex={0}
            onKeyDown={e => e.key === 'Enter' && navigate('/watermarks')}
          >
            <div className="home-card-icon">🔏</div>
            <h2>見えない透かし</h2>
            <p>X に投稿した画像・出版物に自動で入る透かしの台帳。ネットで見かけた画像が自分のものかを照合します。</p>
            <span className="home-card-badge home-card-badge--open">開く →</span>
          </div>

          <div
            className="home-card home-card--available home-card--link"
            onClick={() => navigate('/gallery')}
            role="button"
            tabIndex={0}
            onKeyDown={e => e.key === 'Enter' && navigate('/gallery')}
          >
            <div className="home-card-icon">🖼️</div>
            <h2>ギャラリー</h2>
            <p>生成した画像・漫画のコマ・挿絵を一覧で見て、ブックマークやダウンロードができます。</p>
            <span className="home-card-badge home-card-badge--open">開く →</span>
          </div>

          <div
            className="home-card home-card--available home-card--link"
            onClick={() => navigate('/studio')}
            role="button"
            tabIndex={0}
            onKeyDown={e => e.key === 'Enter' && navigate('/studio')}
          >
            <div className="home-card-icon">💬</div>
            <h2>対話生成</h2>
            <p>描きたい絵を日本語で相談しながら、タグを組み立てて直していきます。キャラを選ぶと見た目・絵柄はキャラシートから入ります。</p>
            <span className="home-card-badge home-card-badge--open">開く →</span>
          </div>

          <div
            className="home-card home-card--available home-card--link"
            onClick={() => navigate('/ugoira')}
            role="button"
            tabIndex={0}
            onKeyDown={e => e.key === 'Enter' && navigate('/ugoira')}
          >
            <div className="home-card-icon">🎞️</div>
            <h2>うごイラ</h2>
            <p>ギャラリーの絵の目・口・髪だけを描き直して、まばたき・口パクなどのパラパラ漫画にします。Pixiv 用 ZIP・GIF・WebP に書き出せます。</p>
            <span className="home-card-badge home-card-badge--open">開く →</span>
          </div>

          <div
            className="home-card home-card--available home-card--link"
            onClick={() => navigate('/compose')}
            role="button"
            tabIndex={0}
            onKeyDown={e => e.key === 'Enter' && navigate('/compose')}
          >
            <div className="home-card-icon">✂️</div>
            <h2>切り抜きと合成</h2>
            <p>ギャラリーの絵から人物だけを切り抜いて、背景の上にドラッグで並べます。NovelAI で描き直して光と輪郭をなじませることもできます。</p>
            <span className="home-card-badge home-card-badge--open">開く →</span>
          </div>

          <div
            className="home-card home-card--available home-card--link"
            onClick={() => navigate('/trash')}
            role="button"
            tabIndex={0}
            onKeyDown={e => e.key === 'Enter' && navigate('/trash')}
          >
            <div className="home-card-icon">🗑️</div>
            <h2>ごみ箱</h2>
            <p>ギャラリー・本棚・キャラで消したもの。30日のあいだは元に戻せます。</p>
            <span className="home-card-badge home-card-badge--open">開く →</span>
          </div>
        </div>

        <div className="home-sdk-info">
          <h3>novelai-sdk 連携済み機能</h3>
          <ul>
            <li><span className="dot dot--green" />テキスト → 画像生成（ストリーミング対応）</li>
            <li><span className="dot dot--green" />Anlas 消費量の事前計算</li>
            <li><span className="dot dot--green" />画像メタデータの抽出・消去</li>
            <li><span className="dot dot--green" />LLM によるプロンプト強化・キャラ設定・リバースプロンプト（vLLM）</li>
            <li><span className="dot dot--purple" />Character Reference（今後実装）</li>
            <li><span className="dot dot--purple" />ControlNet / Vibe Transfer（今後実装）</li>
          </ul>
        </div>
      </main>
    </div>
  )
}
