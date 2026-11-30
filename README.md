# Japanese IT Pathway — キャリアトーク（CADT向け）

CADTの学生向けキャリアトークのスライド（HTML）と、紹介動画の作成一式です。

## フォルダ構成
- トップ（`index.html`）は鍵なしでは「404」と表示されるだけのページです。鍵つきリンク（`…/#k=…`）で開いたときだけ、各回へのリンク集が出ます（AES-GCMで暗号化。鍵はURLの # 部分にあり、サーバーには送られません）。
- 各回のスライドは推測されにくい名前のフォルダにあります: `talk1-*/`（第1回）、`talk2-*/`（第2回）。
- リンク集の作り直し: `private/hub.html`（git管理外）を編集して `python3 tools/build_hub.py`。鍵は `private/hub.key` か環境変数 `HUB_KEY`。

## 第1回スライド（`talk1-*/`）
- `index.html` をChromeで開き、**F** で全画面。→ / Space で次へ、← で戻る、G で一覧、P で発表者ウィンドウ、B で黒画面。
- 2枚目で紹介動画（ショート版）が音つきで自動再生されます。動画をクリックで一時停止、→ で次へ（動画は止まります）。
- オンラインで見る: 鍵つきのリンク集から（検索エンジンには出ない設定です）
- 2枚目の動画は、Web用に軽くした版（`video/japanese-it-pathway-program_short.mp4`）を同梱しています。元の高画質版は **Releases** にあります。
- ネットなしで動きます（フォント・画像はすべてフォルダ内）。持ち出すときはフォルダごとコピー。
- 2026-10-27の発表では8枚（AI関連4枚・不安/サポート/コミュニティ/体験クラス4枚）を外しました。外す前の全32枚版は `index_full_2026-10-27.html`（ローカルのみ・git管理外）に保管しています。

## 第2回スライド（`talk2-*/`）「AI writes the code. What will you bring?」
- `index.html` を開いて操作は第1回と同じ（F 全画面、P 発表者ウィンドウ、N ノート、G 一覧）。全40枚・約60分（本編 約49分＋Japanese IT Pathway 約9分）。Japanese IT Pathway 部分（29〜38枚目）は Google Slides「Japanese IT Pathway Program」の内容と写真（`img/jitp/`）から作成。質問用QRは載せていません。
- 30枚目はプログラム紹介の映像（約65秒・BGMつき、`video/jitp_highlights.mp4`）。スライドに入ると音つきで自動再生、クリックで一時停止。映像のあと、31枚目以降で第1回からの新しい情報（活動・提携企業・インターン・1期生・1月のCADTインターン・今後の説明会）を説明する流れです。
- 映像の作り直し: `video/src/highlights.html`（場面・文言・写真）を編集して `node video/src/build.js`（Playwright・ffmpeg・numpy が必要）。BGM は `video/src/music.py` で自作した曲（素材なし・ライセンス不要）。手持ちの曲に替えるなら `node video/src/build.js --music 曲.mp3`。ブラウザで `highlights.html` を開くとそのまま再生プレビューできます。
- 質問タイム（19枚目のQR → スマホで質問 → 20枚目のダッシュボード）はネット接続が必要です。それ以外はオフラインで動きます。
- **リハーサル**はURLに `?s=test` を付けて開く（例 `index.html?s=test`）。QRコードも同じセッションを指すので、本番（セッション `live`）のデータと混ざりません。
- イラストは `img/<名前>.jpg`（なければ `.png`）を自動で読みます。まだないものは薄い仮画像が出ます。作成指示は `img/_codex/PROMPTS.md`。
- `ask/` スマホ用の質問フォーム、`live/` ダッシュボード単体ページと共通部品（`config.js`, `live.js`, `live.css`）。

### 36枚目の映像（`talk2-hyho55ic/video/jitp_highlights.mp4`、約4分）
- 第1回の紹介動画を「もう一歩掘り下げる」映像。デザインは第1回と同じ（実写・暗めの色調・白い字幕・番号つき章タイトル・コーラル色の強調・NEXT MAKEロゴ・同じエンドカード）で、スライドとはあえてテイストを変えています。
- 流れ: オープニング「Two Years. One Journey.」→ 01 1年目・日本語（英語での説明、読む・書く・聞く、アプリ、目標JLPT N3）→ 02 2年目・IT（AIの使い方、日本の商慣習と仕事の進め方、eラーニングの実際の画面：空気読み〜IT業界編〜・まんが「連絡」・報告メモ・AI松井社長と話そう・朝礼ミーティング・NEXMAX IT QUEST の定期券、「Not just IT. Japanese IT.」）→ 03 インターン → 04 運動会・交流イベント（「The fastest way to learn a language? Make friends.」）→ 05 就職・まとめ（「Two years that change your life.」「Let's begin the journey, together.」）。
- 授業・音読・インターンのレビュー・eラーニング（松井社長、朝礼のヘンディさん）など、素材そのものの音声が流れる場面は日本語＋英語の字幕つき。
- 作り直し: `talk2-hyho55ic/video/src/` で `python3 build.py`（ffmpeg（libass入り）と python3 の numpy・pillow・fonttools が必要。`--plan` で尺だけ確認、`--remix` で映像を作り直さず字幕と音だけやり直し）。
  - 言葉（ナレーションと字幕）: `story.py`。場面・写真・実音声・強調文・パネル: `build.py` の `SCENES`。
  - ナレーション: Kokoro TTS（オープンモデル、声 am_michael）。文を変えたら `python3 tts.py <キー>`（`pip install kokoro-onnx soundfile` とモデル2ファイルが必要。手順は `tts.py` の先頭）。WAVはコミット済みなので、文を変えなければ不要。第1回と同じ Gemini の声（Charon）にしたい場合は `narration/<キー>.wav` を差し替えて `build.py` を実行。
  - 素材: `it-talk-2-movie-src/` の動画・写真と、同じフォルダのPowerPoint内の写真（ビルド時に直接読み込み）。N3合格証の氏名・生年月日はぼかしています。
  - eラーニングの画面: `it-talk-2-movie-src/eラーニング/`（nexmax-academy と NEXMAX IT QUEST を実際に動かして、音声ごと録画したもの）。録り直し方は `video/src/elearning/README.md`。朝礼ミーティングの「あなた」のカメラは、いただいた画像（`video/src/elearning/camera.png`。Zoomの上下のバーを除いて16:9に整えたもの）です。
  - エンドカード: `cards/final.html` を編集して `node render_card.js`。
  - `はじめての日本語.MOV` には編集アプリで入れた音楽が入っているため、その場面は声だけを取り出した音（`video/src/voice/hajimete_voice.flac`、Demucs で分離）を使っています。BGM は映像の最初から流れます。
  - BGM: GT-K「Recollections」（OpenTracks〈旧DOVA-SYNDROME〉、https://opentracks.com/bgm/detail/3312 ）。音源ファイル単体の再配布はできない規約のため git には入れていません。作り直すときは上のページからダウンロードして `video/src/music/Recollections.mp3` に置いてください。エンドカードに「BGM: “Recollections” by GT-K (OpenTracks)」と表記。写真2枚は Wikimedia Commons（富士山: Supanut Arunoprayote, CC BY 4.0／東京の夜景: Syced, CC0。`photos/CREDITS.md`）。日本語字幕のフォントは Noto Sans JP（SIL OFL）を常用漢字程度に絞ったもの。

### 終了後アンケート（`survey/`）
- 39枚目（アンケート用QR＋回答数がリアルタイムで増える）と40枚目（お礼。小さいQRつき）から、スマホで1分のアンケートに答えてもらいます。
- 質問: 学年、役立ち度(1-5)、役立った内容(最大2つ)、日本で働くことへの関心(1-5)、関心の変化、体験授業に参加したいか、第3回で聞きたいこと、質問・感想、（任意）連絡先。
- 回答は Supabase のテーブル `survey_responses`（セッション `session2`。リハーサルは `?s=test`）。公開キーでは「回答の追加」と「件数・集計（自由記述・連絡先を除く）」しかできません。中身は Supabase ダッシュボードの Table Editor で見る／CSV で書き出す。
- 1台につき1回だけ回答できます（同じ端末からの2回目は「回答済み」になります）。

### 質問の自動分類（Supabase + gemini-decision-1）
- Supabase プロジェクト `it-pathway-live`（シンガポール）。テーブル `questions`（ダッシュボードが読む）と `questions_private`（元の文章。サービスロールのみ）。
- Edge Function `questions`（ソース: `server/supabase/functions/questions/index.ts`）が保存 → `gemini-decision-1` で8つの観点に分類＋「オープンな質問か」「本質に迫るか（0〜3）」「話題に沿っているか」「不適切か」を1回で判定 → Flash-Lite で英訳・和訳。
- **必要な設定**: Supabase ダッシュボード → Edge Functions → Secrets に `GEMINI_API_KEY`（Google AI Studio のキー）。未設定の間はキーワードによる簡易分類（画面に「keywords (backup)」と表示）。設定後、ダッシュボードの「↻ Re-sort」で分類し直せます。
- 無料プランのプロジェクトは7日間使わないと自動停止します。発表の前日にダッシュボードを開くか、Supabase で Restore してください。
- 本番データを消すとき（SQL Editor）: `delete from questions where session = 'live';`

## 紹介動画（`talk1-*/video/`）
- `video/src/build.py` — 動画を組み立てるスクリプト（ffmpeg-full が必要）。
  - ロング版: `python build.py`
  - ショート版: `VARIANT=short python build.py`
  - MPTCを文字で出す版: `MPTC=text`、後半ピアノ: `--remix --piano`
  - 字幕・音の差し替えだけ: `--remix`（映像の書き出しを省略）
- `video/src/titles.py` — 字幕・章タイトル・パネルなどの文字デザイン（ASS）。
- ナレーション: Gemini 3.8 Flash TTS（声 Charon）。1日の回数制限があるため、台本をまとめて2回で生成し、文ごとに切り分けたもの（`video/src/narration/`, `video/short/narration/`）。
- 学生スピーチ・写真・動画の元素材は `~/Downloads/CADT JapaneseIT Pathway動画` を参照します（このリポジトリには入っていません）。
- BGM: Pixabay（NastelBom「Corporate Music」 https://pixabay.com/music/corporate-corporate-corporate-music-602439/ 、alex-morgan「Calm Piano」 https://pixabay.com/music/modern-classical-calm-piano-541028/ ）。Pixabay Content License により元ファイル単体の再配布はできないため、このリポジトリには入れていません。作り直すときは上のページから `video/src/music/` にダウンロードしてください。

## 主な出典（スライド内にも記載）
- METI（2019）IT人材需給、Human Holdings（2024）調査、MHLW 賃金構造基本統計調査 2025、Paylab Cambodia、出入国在留管理庁 在留外国人基礎調査 FY2025、TokyoDev。為替 ¥157 = $1（2026年9月）。
