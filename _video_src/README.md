# 研究概要ページの動画の作成スクリプト

`sh _video_src/build.sh` で4本の動画と静止画を `assets/videos/` に作り直します（上書き）。
試すだけなら `sh _video_src/build.sh /tmp/test` のように出力先を指定します。
このフォルダは `_` で始まるため、Jekyll のサイトには公開されません。

| 動画 | 描画 | モデル |
|---|---|---|
| offspring_drift | draw_offspring.py | 同じファイル内（N=400、60世代、α=1.5。太線は見やすい例を選択、薄線は無選別の6回） |
| reaction_network | draw_crn.py | crn.py（46反応、反応速度は例示用の値） |
| information_transmission | draw_info.py | info.py（確率的ブールネットワーク、反転確率12%） |
| transmission_inference | draw_epi.py | epi.py（合成データ、最小二乗法による推定） |

- 色、文字サイズ、画面サイズの共通設定は `common.py`（draw_offspring.py だけは独自に持つ）。
- `python3 crn.py` で、応答の広がり方が `ecoli.jpg` の階層図と一致するかを確認できます。
- `icon1〜6.npy` は `offsp.jpg` から切り出した生き物のアイコンです。
