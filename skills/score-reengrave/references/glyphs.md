# 参考譜の形を取り出す(グリフのトレース)

参考譜はラスタ画像(`pdfimages -png` でそのまま取れる、300dpi)。ベクター化は `tracelib.py`(potrace経由、複数パス対応: SVGの全 `d=` を結合すること。最初の1つだけだと欠ける)。
- 符頭・休符・♯♮・ト音記号・強弱(f,p,mp,mf,ff)・8分旗: `build_glyphs.py`/`gen_ily.py` → `glyph_data.ily`、`glyphs.ily` で LilyPond のステンシルに差し替え。白符頭の穴は専用の楕円(`p-half-hole`)。
- swing記号(♫=♩³♪): `mk_swing.py`(参考の該当部分を切り出し、付点と16分連桁を消して「8分2つ」にして原譜の意味に合わせる) → `glyph_data2.ily`。縦線の長さを含め形は参考のまま。
- 練習番号(枠+文字 A〜X): `mk_marks.py` → `glyph_data3.ily`。枠は自前の矩形(外寸59.4×59.5px@300dpi=約3.37譜線間隔、太さ約3.4px)、文字はトレース。LilyPond 側は `RehearsalMark.stencil` を `reh-stencil` に。F と Q は他の線に接していて自動検出できないので座標を手で指定。
- まだ取っていないもの: 16分休符・16分旗(近似)・拍子記号C・全音符・♭。必要になったら同じ方法で追加する。
- 検証: 参考と作ったPDFを同じ解像度で重ね、赤=参考のみ・青=自作のみで差を可視化。
