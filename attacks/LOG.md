# Attack log

Every attempt on an unsolved letter, appended by `attacks/run.py` whatever the outcome.
The verdict wording comes from `solver/analyze.verdict`; it never says "solved".

## capilupi1546_X / slash_drop  (2026-12-23 12:29, solver d934b40)

1410 tokens, 27 symbols. Verdict: **no signal beyond controls**.

- best language ca (margin over shuffle 0.37; next de 0.36)
- score -3.83 vs genuine text -1.81 (gap -2.03) and best shuffled control -3.98 (gap 0.14)
- held-out 25%: -4.18 with frozen key vs control keys -4.34 (gap 0.16), coverage 1.00
- restart agreement 0.33
- language scan (real / shuffled): ca -3.83/-4.21, de -3.90/-4.26, en -4.17/-4.53, la -3.68/-3.99, es -3.80/-4.09, nl -3.73/-3.97, fr -3.40/-3.60, pt -3.64/-3.81, it -3.53/-3.61
- start of best reading (ca): `|totn|eodresetrdesenosdeusdeeoestsirdeuodsioe|seuorerdetnsoesunaasaeteastsenaaeiteelonrsrouoninottonntsdeuusuaeraerinoro`
- run time 37 min

## capilupi1546_X / slash_break, doubt_keep: not run

Stopped after slash_drop. Every single-digit variant reads one digit as one sign, and cyphersolver's notes
(targets/capilupi1546/) show that this system mixes one- and two-digit codes, as its sibling system Y does.
Two layout variants that group digit pairs were queued instead (below).

## sforza1597_R5420 / slash_drop  (2026-12-23 13:07, solver d934b40)

734 tokens, 31 symbols. Verdict: **weak signal**.

- best language nl (margin over shuffle 0.59; next pt 0.53)
- score -3.03 vs genuine text -1.85 (gap -1.18) and best shuffled control -3.42 (gap 0.38)
- held-out 25%: -3.10 with frozen key vs control keys -3.87 (gap 0.77), coverage 1.00
- restart agreement 0.50
- language scan (real / shuffled): nl -3.03/-3.63, pt -2.96/-3.49, es -3.17/-3.69, de -3.36/-3.82, la -2.95/-3.38, it -2.90/-3.30, ca -3.18/-3.58, fr -2.97/-3.37, en -3.50/-3.85
- start of best reading (nl): `dewelmenuicogaterenskeernderdeseriedtenaugldroeuedienenhefteisdeneisinnereriuanietieseatoenebeneedtigegheepikriueerendus`
- run time 16 min

## capilupi1546_X / layout_2and3_null  (2026-12-23 13:07, solver d934b40)

815 tokens, 38 symbols. Verdict: **no signal beyond controls**.

- best language en (margin over shuffle 0.46; next pt 0.39)
- score -3.64 vs genuine text -1.77 (gap -1.88) and best shuffled control -3.97 (gap 0.33)
- held-out 25%: -4.52 with frozen key vs control keys -4.66 (gap 0.13), coverage 1.00
- restart agreement 0.30
- language scan (real / shuffled): en -3.57/-4.03, pt -3.12/-3.50, es -3.26/-3.64, de -3.35/-3.71, ca -3.29/-3.64, nl -3.19/-3.44, la -3.19/-3.43, it -3.04/-3.27, fr -3.18/-3.33
- start of best reading (en): `|aae|ihranreestsuramneomi|fohneaesicesyesaredaueentoelbeeastocinesenttmeesohsnste|eonnecahattirishanearohimspeeifieroide`
- run time 17 min

## sforza1597_R5420 / slash_break  (2026-12-23 13:22, solver d934b40)

734 tokens, 31 symbols. Verdict: **no signal beyond controls**.

- best language es (margin over shuffle 1.08; next nl 1.05)
- score -2.61 vs genuine text -1.72 (gap -0.89) and best shuffled control -3.57 (gap 0.96)
- held-out 25%: -3.86 with frozen key vs control keys -3.91 (gap 0.05), coverage 1.00
- restart agreement 0.60
- language scan (real / shuffled): es -2.61/-3.69, nl -2.58/-3.63, de -2.80/-3.82, en -2.85/-3.85, pt -2.53/-3.49, ca -2.66/-3.58, it -2.49/-3.30, la -2.60/-3.38, fr -2.59/-3.37
- start of best reading (es): `ie|f|au|meslopere|bacasay|aon|rianio|pdnoai|torelruineala|ioosa|rga|h|rdouie|sao|uossaco|no|les|odtoe|paebed|sa|meroai|t`
- run time 18 min

## birago1571 / single_signs  (2026-12-23 13:41, solver d934b40)

507 tokens, 30 symbols. Verdict: **weak signal**.

- best language la (margin over shuffle 0.66; next en 0.53)
- score -2.95 vs genuine text -1.76 (gap -1.19) and best shuffled control -3.29 (gap 0.34)
- held-out 25%: -3.42 with frozen key vs control keys -3.82 (gap 0.40), coverage 0.98
- restart agreement 0.39
- language scan (real / shuffled): la -2.95/-3.61, en -3.57/-4.10, es -3.30/-3.72, de -3.36/-3.70, ca -3.14/-3.47, nl -3.25/-3.55, fr -2.95/-3.24, it -3.11/-3.34, pt -3.23/-3.42
- start of best reading (la): `|odcgratienauesibunasiunaastiuniaeetsperintiitimutaeasneetscithiaauidlotiiasainiasauittiitiuetisitsiuiueeueemeneeiaiunep`
- run time 74 min

## capilupi1546_X / layout_keep_2and3  (2026-12-23 13:23, solver d934b40)

1166 tokens, 46 symbols. Verdict: **no signal beyond controls**.

- best language en (margin over shuffle 0.50; next de 0.43)
- score -3.79 vs genuine text -1.77 (gap -2.02) and best shuffled control -4.08 (gap 0.30)
- held-out 25%: -4.82 with frozen key vs control keys -4.63 (gap -0.19), coverage 1.00
- restart agreement 0.23
- language scan (real / shuffled): en -3.68/-4.17, de -3.50/-3.93, ca -3.33/-3.75, la -3.13/-3.53, es -3.29/-3.68, pt -3.15/-3.52, nl -3.24/-3.60, it -3.01/-3.33, fr -3.11/-3.38
- start of best reading (en): `|auat|tuossarosmtuhowhomusafromouofut|bousromathutsteihipmehasteesadeutrduoutlucuttahowosetrimyturundfetheoisherhene|tor`
- run time 100 min

## birago1571 / single_no_letters  (2026-12-23 14:54, solver d934b40)

492 tokens, 24 symbols. Verdict: **weak signal**.

- best language pt (margin over shuffle 0.51; next en 0.40)
- score -3.00 vs genuine text -1.64 (gap -1.36) and best shuffled control -3.37 (gap 0.37)
- held-out 25%: -3.93 with frozen key vs control keys -4.32 (gap 0.39), coverage 0.98
- restart agreement 0.69
- language scan (real / shuffled): pt -3.00/-3.51, en -3.64/-4.04, de -3.36/-3.72, es -3.47/-3.79, fr -3.02/-3.31, it -3.17/-3.39, la -3.21/-3.42, ca -3.45/-3.61, nl -3.33/-3.46
- start of best reading (pt): `|inilhaeusoaasdraoadraoaadeuaouassedisquoerueraeasadossediuepraaarneceuradarouadaateeuueraseudueduarassasssossuauaosaeas`
- run time 13 min

## birago1571 / pairs_offset0  (2026-12-23 15:07, solver d934b40)

236 tokens, 63 symbols. Verdict: **no signal beyond controls**.

- best language de (margin over shuffle 0.58; next it 0.47)
- score -1.77 vs genuine text -1.68 (gap -0.08) and best shuffled control -2.25 (gap 0.49)
- held-out 25%: -4.34 with frozen key vs control keys -3.37 (gap -0.98), coverage 0.90
- restart agreement 0.27
- language scan (real / shuffled): de -1.80/-2.38, it -1.79/-2.26, nl -1.76/-2.20, pt -1.82/-2.25, fr -1.81/-2.23, ca -1.84/-2.24, en -2.01/-2.40, es -1.85/-2.23, la -1.83/-2.15
- start of best reading (de): `||zruberd|nrherenwartiert|tdrseinskurfurgerutenhernnursa|sawas|tdd|inrrecheinigl|oaenheu|deewiem|m|eeoestun|neoale|meien`
- run time 4 min

## birago1571 / pairs_offset1  (2026-12-23 15:11, solver d934b40)

223 tokens, 62 symbols. Verdict: **no signal beyond controls**.

- best language en (margin over shuffle 0.54; next nl 0.54)
- score -1.90 vs genuine text -1.77 (gap -0.13) and best shuffled control -2.30 (gap 0.40)
- held-out 25%: -6.47 with frozen key vs control keys -5.38 (gap -1.08), coverage 0.93
- restart agreement 0.11
- language scan (real / shuffled): en -1.85/-2.40, nl -1.68/-2.21, fr -1.79/-2.26, ca -1.80/-2.27, de -1.79/-2.26, es -1.88/-2.33, la -1.80/-2.23, pt -1.80/-2.22, it -1.83/-2.19
- start of best reading (en): `||crrash|htewithoathstu|epdhermisforitertainterletwhe|ifoe|ep|tbsausentires|oendure|imogest||lmhowift|hdoalm|unoneinthis`
- run time 3 min

## birago1571 / one_opens_pair  (2026-12-23 15:14, solver d934b40)

422 tokens, 17 symbols. Verdict: **weak signal**.

- best language en (margin over shuffle 0.55; next la 0.52)
- score -3.61 vs genuine text -1.77 (gap -1.84) and best shuffled control -4.05 (gap 0.44)
- held-out 25%: -4.02 with frozen key vs control keys -4.57 (gap 0.54), coverage 1.00
- restart agreement 0.63
- language scan (real / shuffled): en -3.61/-4.16, la -3.14/-3.66, ca -3.34/-3.73, es -3.35/-3.69, de -3.40/-3.73, it -3.12/-3.40, nl -3.16/-3.41, fr -3.16/-3.38, pt -3.29/-3.49
- start of best reading (en): `||dwrsionaientr|eaitreaiitoeasinnornnsahsh|eunitannowsiriierdtworitirasitieelsshenotsoserennenn|nannsisean|eunin|nseeite`
- run time 9 min

## birago1571 / one_two_open_pair  (2026-12-23 15:24, solver d934b40)

402 tokens, 25 symbols. Verdict: **no signal beyond controls**.

- best language en (margin over shuffle 0.53; next ca 0.42)
- score -3.36 vs genuine text -1.77 (gap -1.59) and best shuffled control -3.76 (gap 0.40)
- held-out 25%: -4.56 with frozen key vs control keys -4.26 (gap -0.30), coverage 0.99
- restart agreement 0.29
- language scan (real / shuffled): en -3.36/-3.89, ca -3.06/-3.48, pt -3.09/-3.44, nl -3.10/-3.39, de -3.29/-3.57, la -2.99/-3.26, es -3.33/-3.57, it -3.05/-3.21, fr -3.02/-3.10
- start of best reading (en): `||ydgsotasetil|easinassioearsttahtrauru|entsiattadrumselidomisersiseeorruetoirarenttett|tattrsreat|entst|treesietonedotr`
- run time 6 min

## sforza1597_R5441 / slash_drop  (2026-12-23 15:30, solver d934b40)

436 tokens, 28 symbols. Verdict: **no signal beyond controls**.

- best language ca (margin over shuffle 0.62; next es 0.58)
- score -2.92 vs genuine text -1.81 (gap -1.12) and best shuffled control -3.33 (gap 0.40)
- held-out 25%: -3.89 with frozen key vs control keys -4.19 (gap 0.30), coverage 0.98
- restart agreement 0.47
- language scan (real / shuffled): ca -2.93/-3.55, es -2.98/-3.56, nl -3.01/-3.54, en -3.33/-3.82, pt -2.95/-3.41, de -3.26/-3.60, it -2.84/-3.17, la -2.98/-3.28, fr -2.94/-3.18
- start of best reading (ca): `dioiadusealleicsoaototaisamentiaseinaldosenoaneslaulerenamesantiatoreconaialaisosemeimaes|faiacocalobaeliouseplerereaius`
- run time 6 min

## grumbach1553_f304r / codes_break  (2026-12-23 15:36, solver d934b40)

307 tokens, 28 symbols. Verdict: **weak signal**.

- best language de (margin over shuffle 0.79; next nl 0.78)
- score -2.78 vs genuine text -1.68 (gap -1.09) and best shuffled control -3.33 (gap 0.56)
- held-out 25%: -3.70 with frozen key vs control keys -4.25 (gap 0.54), coverage 0.95
- restart agreement 0.78
- language scan (real / shuffled): de -2.78/-3.56, nl -2.48/-3.26, ca -2.70/-3.43, es -2.73/-3.44, en -2.95/-3.50, fr -2.64/-3.05, la -2.73/-3.11, pt -2.76/-3.13, it -2.66/-3.03
- start of best reading (de): `||aenisdnasste||machbiendeimichenundneten|ktetnstensichenum||hanierndar||etnechtferrellen|||deiuerhaniene|gfum||arteneph`
- run time 5 min

## grumbach1553_f304r / codes_symbols  (2026-12-23 15:41, solver d934b40)

328 tokens, 41 symbols. Verdict: **weak signal**.

- best language de (margin over shuffle 0.72; next en 0.55)
- score -2.67 vs genuine text -1.68 (gap -0.99) and best shuffled control -3.07 (gap 0.40)
- held-out 25%: -3.49 with frozen key vs control keys -4.28 (gap 0.79), coverage 0.94
- restart agreement 0.57
- language scan (real / shuffled): de -2.60/-3.33, en -2.90/-3.45, ca -2.55/-3.09, es -2.74/-3.22, nl -2.61/-3.00, fr -2.51/-2.85, la -2.62/-2.95, it -2.57/-2.91, pt -2.74/-2.91
- start of best reading (de): `|pienasdnisstde|michdaendeamachenundnegenzugetnstensachentm|fhinaerndir|legnechtuerressenbtodeauerhinaendiluume|irgenebh`
- run time 5 min

## grumbach1553_f304r / follow-up checks (solver d934b40)

- deeper search (64 restarts x 5 rounds): -2.78 per letter, objective -672.2 vs -672.2 in the first attempt
- first quarter held back: -3.53 with the frozen key vs control keys -4.28 (gap 0.75)
- first attempt: 11% of letters fall in German corpus words when cut at the letter's own word divisions; 200 permuted keys reach at most 5% (mean 1%); the same letters cut at shuffled word lengths reach at most 9% (mean 5%). Agrees with 11 of the 14 hand-crib values.
  words: `aenis dnasst e mach b ien dei michen undneten k tetnsten sichen um haniern dar e tnecht ferrellen dei uerhanien e g fum ar teneph hatt iafdasshen etdas erswiren tan h derret im hel erfnetenlt erdirten und iasen trael iiran g k trennuni s s uermerie hell tapa u fesean ar deriret ius b trael in nernem`
- deep search: 11% of letters fall in German corpus words when cut at the letter's own word divisions; 200 permuted keys reach at most 6% (mean 1%); the same letters cut at shuffled word lengths reach at most 9% (mean 4%). Agrees with 11 of the 14 hand-crib values.
  words: `aenis dnasst e mach b ien dei michen undneten k tetnsten sichen um haniern dar e tnecht ferrellen dei uerhanien e g fum ar teneph hatt iafdasshen etdas erswiren tan h derret im hel erfnetenlt erdirten und iasen trael iiran g k trennuni s s uermerie hell tapa u fesean ar deriret ius b trael in nernem`
- the three crib values this key disagrees with all lower the model's score when swapped in (Z=a -0.10,
  H=k -0.26, C=p -0.01 per letter; all three -0.34). Either those crib values or the German model's fit
  to this writer is wrong; the search cannot settle which.
- reading: not read. Consistent German signal over two tokenisations and two held-out sections, and a stable
  optimum, but only 11% of letters fall in German words at the letter's own divisions (chance 9%).


## sforza1597_R5420 / slash_drop, forced it, 64 restarts x 5 rounds (solver d934b40)

- score -2.90 vs genuine text -1.81; shuffled controls up to -3.25
- held-out 25%: -3.27 vs control keys -3.84
- restart agreement (top two) 1.00
- start of reading: `tadelsanuificolerensoeorctertouarietdocoucltrieuetionecheqmaistaneisinneroriuoniadiaueolianepacoetdicochoagioriuearentus`
