# ベイリーの3Dプリント（Bambu Lab A1 用）

`out/` のファイルを Bambu Studio に読み込めばそのまま印刷できます。

| ファイル | 内容 | サイズ | おすすめ設定 |
|---|---|---|---|
| `bailey_keychain.3mf` | 顔のキーホルダー（黒/白/ピンク/赤） | 32×47×3.8 mm | 0.12〜0.16 mm, AMS lite |
| `bailey_tag.3mf` | 骨型の名札（表 BAILEY / 裏 電話番号を彫刻） | 58×26×3.8 mm | 0.12 mm, AMS lite |
| `bailey_final_box.3mf` + `bailey_illust_plates.3mf` | **イラスト版（プレゼント用・最新）**。用意してもらった白黒イラスト4枚（3d/illust/）を描き足しなしで板に。板は絵の面を上に印刷し、黒の上に白を重ねる厚み（0〜1.6mm, 0.08mm×20段階）で濃淡を出す。色替えは黒→白の1回（高さ1.40mm）。正面=舌ぺろ・左=寝顔・右=肉球・背面=鼻アップ。`bailey_illust_graytest.3mf` で先に白の透け具合を確認 | 箱 90×75×100 / 板 74,59×85×3 mm | 箱: 0.2 mm 立てたまま / 板: 0.08mm Extra Fine, 絵の面を上 |
| `bailey_final_box.3mf` + `bailey_final_plates.3mf` | **完成版（プレゼント用）: 黒い箱×白い板×黒いベイリー**。正面=舌ぺろ・左=寝顔・右=肉球（新しい写真）・背面=鼻アップ。描き足しなしで写真をそのまま白黒の線画に写し取り（bailey_sketch.py: 背景を外し、黒い毛は塗り（白い抜きは目のまわりだけ）、目・ヒゲ・毛並み・舌・肉球・ホクロは線で）、細い額縁線付き。箱の底に白で「Bailey / 2026.1.15」（箱を手前に倒して読める向き）。箱: box_black=黒, bottom_text_white=白（色替え約3回）、板: plate_white=白, art_black=黒（約3回） | 箱 90×75×100 / 板 74,59×85×3 mm | 0.2 mm, 箱は立てたまま, 板は絵の面を下に |
| `bailey_final_onepiece.3mf` | 同じ見た目を箱と一体で印刷する版（組み立てなし・色替え約420回、プープ約200g・約14〜17時間の目安） | 90×75×100 mm | 0.2 mm（0.28 mm で約300回）, 立てたまま |
| `bailey_album_box.stl` + `bailey_album_plates.3mf` | **4面アルバム・プレート差し込み式【おすすめ】**。4枚の写真を白黒のプレート（舌は白を黒で縁取り）にして、箱の4面のアリ溝へ上から差し込む。箱は好きな1色で立てて印刷（色替え0、サポートなし）、プレート4枚は絵の面を下にしてまとめて平置き（白・黒、色替え数回）。片側すき間 約0.2mm | 箱 90×75×100 mm, プレート 74/59×85×3 mm | 箱: 0.2 mm 立てたまま / プレート: 0.2 mm 平置き |
| `bailey_album_bw.3mf` | **4面とも白黒のアルバム・ペン立て【立てた向き】**。正面=舌ぺろ・左=子犬・右=たんぽぽ・背面=鼻アップを、4面とも黒（舌はピンク）ではめ込み、毛先のギザギザや小さな点を整理してくっきりさせた版。側面にも色が入るので倒しても色替えは減らず、立てて印刷（色替え約570回, サポート不要）。`python3 3d/make_bailey_album.py bw` | 90×75×100 mm | 0.2 mm, 立てたまま, 継ぎ目は角（「整列」か「背面」） |
| `bailey_album_facedown.3mf` | **4面アルバムのペン立て【倒した向き】**。正面=舌ぺろ（黒・ピンクのはめ込み）、左=子犬（切り抜き写真）、右=たんぽぽの横顔、背面=鼻アップ（3面は本体と同じ色の浅い彫り込み 0.6mm）。色替え約8回、中にツリーサポート。写真の入れ替えは make_bailey_album.py の FRONT/LEFT/RIGHT/BACK | 90×100×75 mm（倒した状態） | 0.2 mm, サポート: ツリー(自動), ビルドプレートのみオフ |
| `bailey_album.3mf` | 同じペン立ての立てた向き（色替え約490回） | 90×75×100 mm | 立てたまま |
| `bailey_penholder_puppy_green_facedown.3mf` | **子犬のころのベイリー・深緑版【倒した向き】**。本体は深緑、白い毛は白ではめ込み、犬のまわりに白いフチ。フィラメント: 1=深緑, 2=白, 3=黒。色替え約8回、中にツリーサポート | 90×100×75 mm（倒した状態） | 0.2 mm, サポート: ツリー(自動), ビルドプレートのみオフ |
| `bailey_penholder_puppy_green.3mf` | 同じペン立ての立てた向き（色替え約850回） | 90×75×100 mm | 立てたまま |
| `bailey_penholder_ears_facedown.3mf` | **耳が箱から飛び出すベイリーのペン立て【倒した向き】**。耳まで写った写真（photos/bailey_ears.jpg）から写し取り、耳は縁から約37mm上に飛び出す（写真で切れた耳先は外向きに補って丸める）。真ん中の仕切りで左右2部屋。色替え約8回、中にツリーサポート | 90×138×75 mm（倒した状態） | 0.2 mm, サポート: ツリー(自動), ビルドプレートのみオフ |
| `bailey_penholder_ears.3mf` | 同じペン立ての立てた向き（色替え約620回） | 90×75×137 mm | 立てたまま |
| `bailey_penholder_ears_in_facedown.3mf` | 耳まで写った写真の**飛び出さない版【倒した向き】**。耳まで含めて正面（70×87mm）に収めたもの。色替え約8回、中にツリーサポート | 90×100×75 mm（倒した状態） | 0.2 mm, サポート: ツリー(自動), ビルドプレートのみオフ |
| `bailey_penholder_ears_in.3mf` | 同じペン立ての立てた向き（色替え約530回） | 90×75×100 mm | 立てたまま |
| `bailey_penholder_okaeri_facedown.3mf` | **「おかえり」のベイリーのペン立て【倒した向き】**。帰宅時に飛びついてくる写真（photos/bailey_okaeri.jpg）から黒い毛・目・鼻・口と舌のピンクを写し取り、紺のズボン・床は除外。色替え約8回。中にツリーサポート | 90×100×75 mm（倒した状態） | 0.2 mm, サポート: ツリー(自動), ビルドプレートのみオフ |
| `bailey_penholder_okaeri.3mf` | 同じペン立ての立てた向き（色替え約530回） | 90×75×100 mm | 立てたまま |
| `bailey_penholder_puppy_facedown.3mf` | **子犬のころのベイリーのペン立て【倒した向き】**。写真（photos/bailey_puppy.jpg）から黒い毛・目・鼻を写し取り、背景・リードは除外。白・黒の2色で色替え約4回。中にツリーサポート | 90×100×75 mm（倒した状態） | 0.2 mm, サポート: ツリー(自動), ビルドプレートのみオフ |
| `bailey_penholder_puppy.3mf` | 同じペン立ての立てた向き（色替え約415回） | 90×75×100 mm | 立てたまま |
| `bailey_penholder_facedown.3mf` | **ベイリーの写真入りペン立て【おすすめ】顔を下に倒した向き**。絵は最初の0.8mm（4層）だけなので色替え約8回。背面が天井になるので中にツリーサポート（「ビルドプレートのみ」オフ） | 90×100×75 mm（倒した状態） | 0.2 mm, サポート: ツリー(自動) |
| `bailey_penholder.3mf` | 同じペン立ての立てた向き。サポート不要だが色替え約500回（0.20mm） | 90×75×100 mm | 立てたまま, 継ぎ目は背面 |
| `bailey_qr_charm.3mf` | **QR付き迷子札チャーム**。QR → https://tetta0410.github.io/Bailey/ 、ポップな犬の形（丸い耳・黒フチ・肉球）, 耳とフチは表裏とも黒, 裏に Dad / Mom の電話番号（黒） | 50×55×5 mm | 0.2 mm, AMS lite（白＋黒）, QR面を上にしたまま |
| `bailey_lantern.stl` | **ベイリーのリトファン・ランタン**。耳ピンの写真（背景は白に抜く）を正面の厚みにした四角い筒。LEDティーライト（直径38mm前後）にかぶせると写真が光る。窓の下の BAILEY も光る | 86×48×116 mm | 白PLA, 0.12 mm, 立てたまま, サポートなし, 壁ループ多め |
| `bailey_lithophane.stl` | 写真のリトファン（光に透かすと写真が浮かぶ） | 106×139×4.2 mm | 白PLA, 0.12 mm, インフィル100%, 縦置き |

## マルチカラーの読み込み方
1. `.3mf` を Bambu Studio にドラッグ。「1つのオブジェクトとして読み込みますか？」→ **はい**。
2. 右の「オブジェクト」一覧の各パーツ（`black_base`, `white`, `pink_tongue` …）にフィラメントを割り当てる。
3. AMS lite がない場合は、色替えしたい高さ（3.0 mm）に「一時停止」を入れて手動でフィラメント交換。

## QRチャームのコツ
- `charm_white` に白、`charm_black` に黒を割り当てる。黒は上面と裏面の 0.6mm だけなので色替えは最初と最後の数層だけ。
- QR面を上にしたまま印刷する（裏の電話番号はベッド側の最初の3層）。アイロン（ironing）は不要。
- 同じ時間で何個か並べて印刷しても、色替え回数はほぼ同じ。
- 生成スクリプト `make_bailey_qr.py` の `URL` を変えれば別のページにも使える。`preview_bailey_qr.py` で読み取りテストができる。

## リトファンのコツ
- 必ず**白PLA**・**インフィル100%**。ブリムを付け、縦（写真が立つ向き）に置くと綺麗に出ます。
- 窓辺やLEDライトの前に置くと写真が見えます。

## 作り直し
```
pip install trimesh shapely manifold3d mapbox_earcut matplotlib pillow
python3 3d/make_bailey.py   # out/ に再生成
python3 3d/preview.py       # out/preview.png を描く
```
サイズや厚みは `make_bailey.py` 内の数値で調整できます。


ベイリーの写真入りペン立て（`bailey_penholder*`）は、どれも真ん中の仕切りで左右2部屋（仕切りは縁より10mm低い）。


## ベイリーの鼻のキーホルダー

`out/bailey_nose_keychain.3mf`（`.stl`）: 写真 photos/bailey_nose_close.jpg から鼻の輪郭・左右の鼻の穴・真ん中の縦の溝を写した立体（32×24×11.7mm＋キーリングの輪）。表面は写真で測った約1mmのシボ。黒1色（nose_black＝フィラメント2）、裏が平らなので置いたまま印刷・サポートなし。0.08〜0.12mm 推奨。`python3 3d/make_bailey_nose_keychain.py`

## ベイリーの看板「Welcome to Bailey's House」

`python3 3d/make_bailey_sign.py`（`--preview` で見え方だけ）。イラスト版と同じく黒の上に白を重ねて濃淡（舌も白黒）。厚さ4mm、四隅にワイヤー用のφ3mmの穴。
色: sign_white=1(白), sign_black=2(黒)（B を `--with-b` で作ると舌が赤 tongue_red=3）。0.08mm Extra Fine、絵の面を上、サポートなし、プライムタワーはオフ（板がプレートいっぱいのため）。

| ファイル | 内容 | 大きさ |
|---|---|---|
| `bailey_sign_A.3mf` | **1枚もの（採用）**。A1 mini のプレートいっぱい。左に全身、右に文字、四隅にワイヤー穴 | 179×179×4 mm |
| `bailey_sign_B_left.3mf` + `bailey_sign_B_right.3mf` | 2枚つなぎ。左に顔、右に文字。裏側のアリ継ぎ（左の板の右に出たほぞを、右の板の裏のありに上からはめる）| 合わせて 340×174×4 mm |

## ペットゲートの継ぎ目キャップ

`python3 3d/make_gate_clips.py`。ゲートの横木（ゲージで測って 11mm）を包む U 字の溝（深さ20mm、壁・底 2.4mm、入口は面取り）。きつさは溝の幅で合わせる。
上は溝を下にしてかぶせ、下は同じ部品を溝を上にして床に置き、その中にゲートを立てる。

| ファイル | 中身 |
|---|---|
| `gate_clip_straight.3mf` | まっすぐの継ぎ目用 100mm × 4個（2か所 × 上下）。溝 11.5mm（テストで決定） |
| `gate_clip_corner.3mf` | L字の角用（各腕65mm）× 2個（上下。対角線で対称なので同じ形） |
| `gate_clip_fittest.3mf` | はめ具合テスト（長さ20mm、溝の幅 10 / 10.5 / 11 / 11.5 / 12 / 13mm、側面に数字）。合った幅を make_gate_clips.py の GATE にして本番を作り直す |
| `gate_gauge.3mf` | 横木の幅を測るゲージ（溝 16〜25mm） |

黒（フィラメント2）、0.2mm Standard、溝を上にしたまま、サポートなし。

## 油ボトルの受け皿

`python3 3d/make_oil_tray.py` → `out/oil_tray.3mf`。底が直径80mmのボトル用の丸い受け皿（外径99×高さ11mm）。
真ん中の台（直径76mm、溝の底から3mm）にボトルを乗せると、ボトルのふちが2mmはみ出し、ガラスを伝った油はその外の溝（幅9mm、約7ml）に落ちる。ボトルの底は油に浸からない。
黒（フィラメント2）、0.2mm Standard、そのまま置いてサポートなし。油がしみ出さないよう壁のループ3以上・底の層を多めに。食洗機・熱いものは不可（PLA）。

## フェンスに掛けるペットボトルホルダー（おしっこ流し用の水）

`python3 3d/make_bottle_holder.py`。500ml 丸ボトル（直径68mmまで）を立てて入れるカップ（内径70×深さ70mm、底に水抜き穴7個、入口は面取り）。
フェンスの横の棒を、手前の脚（背板）と奥の脚でまたいで掛ける「くら型」。奥の脚が下まであるので、立てたままサポートなしで印刷でき、持ち上げない限り外れない。

| ファイル | 掛ける所 | 大きさ |
|---|---|---|
| `bottle_holder_gate.3mf` | 門扉の上の太いパイプ（実測φ40mm、φ38〜43mmまで入る）。天井が45°の山形でパイプが真ん中に収まる。手前の脚の下の「つっかえ」（先に幅74×高さ24mmの当て板。ひし形の目にはまり込まない）がパイプ真下の金網に当たり、まっすぐ立つ | 75×129×100 mm |
| `bottle_holder_mesh.3mf` | ジグザグの金網パネルの、いちばん上の横の針金（すぐ下は奥へ引っ込み、17cm下でまた出ている）。**2部品**: ハンガー（寝かせて印刷）とカップ（立てて印刷）を1枚のプレートに。ハンガーの長い脚が17cm下の出っ張りまで届いてまっすぐ立ち、奥は短いつめで針金を押さえる。カップは脚の下の台にのせる（底の溝に台の出っ張りがはまる）。幅40mmで縦の針金のあいだに掛ける | 組み立てて 75×89×173 mm |

白（フィラメント1）、0.2mm Standard、サポートなし（門扉用は立てたまま、金網用はプレートに並べたまま）。壁のループ3以上推奨。PLAは夏の直射日光で柔らかくなることがある。

## 「It’s a dangerous monster.」看板

`python3 3d/make_monster_sign.py` で4種類できる（見比べ: `out/preview_monster_sign_compare.png`、`out/preview_monster_sign_shadows.png`）。「恐竜にえさをやらないで」サインのボーダーコリー版。文字は「It’s a / dangerous / monster.」の3行（`LINES` で変えられる）。150×178×5.0mm、上下のまん中にネジ穴φ4.2。

| ファイル | 絵 |
|---|---|
| `monster_sign_highfive.3mf` | 影の絵 `illust/bailey_shadow_highfive.png`（Gemini で作った影・ハイタッチ、人の手も入る）。犬の頭と手が丸いっぱいになるよう拡大。腕が絵の右端で切れているので、そこは丸に入れない |
| `monster_sign_sit.3mf` | 影の絵 `illust/bailey_shadow_sit.png`（Gemini で作った影・おすわりの横顔）。頭が丸の右上、斜線は首から胸 |
| `monster_sign_profile.3mf` | （候補）横顔の影。写真 `photos/bailey_highfive.jpg`（右向き・両耳が立って前足を上げてハイタッチ）から切り抜き。人の手は入れない。頭が丸の右上、斜線は首の後ろを通り、上げた前足は丸の外へ |
| `monster_sign.3mf` | **採用**。イラスト `illust/bailey_tongue_illust.png`（正面・舌ぺろ）を黒く塗りつぶした影。左右まん中で、耳の先を丸の上に合わせて大きく置く（体の下は丸で切れる） |

影の切り抜きは `python3 3d/bailey_silhouette.py`（`photos/bailey_highfive_silhouette.png` など。前の版のタンポポの写真の横顔も作る）。
白い下地が一番低く、黒と赤が浮き出る。色は高さで分けて色替え2回だけ: 白の板（0〜3.2）→ 黒の影・文字・赤の土台（〜4.2、白より1.0mm高い）→ 赤のふち・丸・斜線（〜5.0、白より1.8mm高い）。
sign_white=1(白), art_black=2(黒), frame_red=3(赤)。0.2mm Standard、絵の面を上、サポートなし、プライムタワーはオフ（板がプレートいっぱい）。

## 一鉄の看板「Welcome to Ittetsu's House」

**採用: `out/ittetsu_welcome_sign.3mf`**（`preview_ittetsu_welcome_sign.png`）… 用意してもらった絵 `illust/ittetsu_welcome_illust.png`（黒地に白の線画、一鉄ともう1匹・文字と肉球入り）を、黒い縁の内側いっぱい（173mm角）にそのまま置いた版。ベイリーの看板と同じ 179×179×4mm・四隅の穴・白の厚みで濃淡。

以下は写真から切り抜いた前の版（`out/ittetsu_sign.3mf`）:

`python3 3d/make_ittetsu_sign.py`（`--preview` で見え方だけ）→ `out/ittetsu_sign.3mf`（`preview_ittetsu_sign.png`）。ベイリーの看板 A と同じ作り: 179×179×4mm、黒い縁、四隅にワイヤー用のφ3mmの穴、黒の上に白を重ねる厚みで濃淡（色替え1回）。
絵は写真 `ittetsu/ittetsu_ball.jpg`（頭にボール）から一鉄の頭とボールを切り抜いた白黒（`python3 3d/ittetsu/ittetsu_cutout.py` → `illust/ittetsu_ball_cutout.png`）。部屋・人の上着・クッション・着ている服は入れない。右の耳の先は写真の端で切れているのでまっすぐ。
文字は WELCOME / to / Ittetsu’s / HOUSE（ベイリーの看板と同じ書体と並び）。
sign_white=1(白), sign_black=2(黒)。0.08mm Extra Fine、絵の面を上、サポートなし、プライムタワーはオフ（板がプレートいっぱい）。

## お客様駐車場の看板「CUSTOMER PARKING」

`python3 3d/make_parking_sign.py` → `out/parking_sign.3mf`（`preview_parking_sign.png` 上から / `preview_parking_sign_3d.png` 斜めと拡大）。179×179×5.0mm（A1 mini のプレートいっぱい）、四隅にワイヤー用のφ3mmの穴。
絵は ChatGPT で作ってもらった `illust/customer_parking_green_window.png`（赤い車をベイリーが運転、窓の中は濃い緑）。画素ごとに 濃い緑・白・黒・赤 の一番近い色に分けて、色ごとに高さを変えた凹凸にする:
緑の下地（0〜3.0）→ 黒（〜3.6）→ 赤（〜4.2）→ 白（〜5.0、文字が一番浮き出る）。色は高さで分けて色替え3回だけ。上の色の下には下の色の土台（0.4mm 内側）。
（窓を白にした比較用の絵 `illust/customer_parking_white_window.png` は、ベイリーの白が窓に溶けるので不採用）
base_green=4(緑), art_black=2(黒), art_red=3(赤), art_white=1(白)。0.2mm Standard、絵の面を上、サポートなし、プライムタワーはオフ。

**赤を使わない3色の版: `out/parking_sign_3color.3mf`**（`preview_parking_sign_3color_3d.png`）… 赤の印刷がうまくいかないときの版。赤だった車の体・ミラー・舌は白、車のほっぺ（赤に囲まれた白い丸）は緑（下地まで凹んだ丸）。緑（0〜3.0）→ 黒（〜3.8）→ 白（〜5.0）で色替え2回。base_green=4, art_black=2, art_white=1。

## 門扉の看板「PLEASE KEEP GATE CLOSED」

`python3 3d/make_gate_sign.py` → `out/gate_sign.3mf`（`preview_gate_sign.png` 上から / `preview_gate_sign_3d.png` 斜めと拡大）。179×68.9×4.2mm（A1 mini で刷れる最大の幅、縦横比は絵のまま）。
絵は用意してもらった `illust/gate_closed_sign.png`（黒地に赤い肉球・文字・ふち）。黒の下地（0〜3.0）の上に赤が 1.2mm 浮き出る。色替え1回。
四隅の赤い四角の中に、結束バンドやワイヤー用の細長い穴（6.5×2.4mm）。赤い四角は穴のふち（1mm）として残る。
board_black=2(黒), art_red=3(赤)。0.2mm Standard、絵の面を上、サポートなし。
