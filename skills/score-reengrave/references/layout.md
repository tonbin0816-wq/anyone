# 参考譜の体裁(平成キッズコーナー Winds Score)

- A4 (595.32×841.92pt)、譜線間隔 4.26pt(LilyPond `set-global-staff-size 17.04`)、左余白 37.4 / 右 37.3pt、字下げ 25.5pt。
- 1ページ目: 左上に楽器名(Alto Saxophone 2 等)、中央にタイトル(日本語)と副題、右に編曲者。第1段の最上線 y≈136.6pt。WindsScoreのロゴは載せない(権利)。
- 2ページ目以降: ヘッダは中央「<曲名> - N」、右に楽器名、y≈8.6pt。最初の五線は最上線 y≈64.9pt(私は 60.3pt、1ページ13段に収めるため段間隔約60.25pt)。
- 小節番号: 斜体・小さめ・段頭のみ(`barNumberVisibility`、`begin-of-line`)。練習番号: 枠付き太字。
- 三連符: 連桁でつながるものは括弧なし、数字のみ(太字斜体、連桁側)。
- 複数小節休符: 太い横棒+上に太字の数字。`\compressMMRests`、`MultiMeasureRest.thickness≈4`、番号は太字斜体 size 2。
- LilyPond: `top-margin 0`、`bottom-margin 28pt`、`system-system-spacing.basic-distance 14.2`、`top-system-spacing.basic-distance 16.2`、`\autoBeamOff`(連桁は原譜どおり明示)、`TupletBracket.bracket-visibility = ##f`。
- 段・ページ割りは `\break`/`\pageBreak` で固定。原譜の段区切りが不自然になるなら(複数小節休符だけで1段、など)組み替えてよいが、必ず報告する。

## クレジット(作曲・編曲)の右上ブロック(「カイト」見本に倣う)

- 見本: 曲名の右下、右端(五線の右端)に右揃えで「◯◯　作曲」「◯◯　編曲」の2行(全角スペースでラベルを区切る)。
- 作曲者が2人のとき: 名前2行を右揃えにして「作曲」はその2行の中間の高さに置く(例: `\right-column {名前…} \hspace #1.6 \left-column { \translate #'(0 . -1.55) "作曲" \null "編曲" }`)。「&」は入れない。編曲者は3行目に右揃えで、ラベル「編曲」は「作曲」と縦の列を揃える。
- `common.ily` の `bookTitleMarkup` を `\overlay` にして、クレジット側の列は `\with-dimensions #'(0 . 0) #'(0 . 0)` で寸法を0に(入れ忘れると楽譜全体が下がる)。縦位置は `credit-y`(譜線間隔単位。1行増えたら約1行ぶん上げる)。
- 書体: 見本はゴシック系だが、ユーザーは最終的に**曲名と同じ書体(Noto Serif CJK JP Bold)**を選んだ。ゴシックにするなら、この環境の Noto Sans CJK JP は Regular/Bold のみ(Medium 指定は Regular にフォールバック)。中間の太さは、同じ文字を±0.015譜線間隔ずらして4回重ねる `\semibold`(`common.ily` に定義例)で作り、見本と同解像度で「編曲」の字の縦横ピクセル数・インク率を一致させた(64×130px、0.535)。
- 見本にない英字(欧文の名前)の書体は照合できない。その旨を伝える。
