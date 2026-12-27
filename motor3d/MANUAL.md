# Motor 3D realista das Historinhas do Céu (português + inglês)

Aprovado pelo Tiago em 25/12/2026. Gera, com UMA animação, dois vídeos de ~7 min em 1080p: português (Historinhas do Céu) e inglês (Little Stories from Heaven). Cada um com voz, lábios, legenda e textos de tela no idioma. Exemplo completo: Zaqueu (`roteiro.py` + `historia.js.part`).

## Passo a passo
1. `cp -r <repo>/motor3d ~/m3d && cd ~/m3d && bash setup.sh` (3–5 min: baixa vozes, MakeHuman, three.js e gera o elenco em `gente_*.bin`).
2. Leia inteiros `roteiro.py`, `kit.js.part` e `historia.js.part` antes de escrever: o exemplo mostra todas as técnicas.
3. Reescreva `roteiro.py`. Uma linha de FALAS = uma cena, no formato `quem|português|inglês`. 65 a 75 cenas, 950 a 1.080 palavras em português. O inglês é natural para crianças, não tradução ao pé da letra, com tamanho parecido ao do português. Nunca use `|` dentro da fala. Ajuste VOZES, PRE, EXTRA, TEXTOS_EN, marcas, MUSICA, MULTIDAO e EFEITOS (índice = número da cena, começando em 0). Se não usar efeitos ou marcas: `EFEITOS=""` e `def marcas(quando,lg): return {}`.
4. `python3 falas.py > falas.log 2>&1` em segundo plano (~10 min) e depois `python3 tempo.py`. Alvo: 390 a 450 s. Linhas CONFERIR mostram o que o reconhecimento entendeu: nome próprio estranho é normal; frase trocada, reescreva. Nome mal pronunciado: use PRONUNCIA.
5. Reescreva `historia.js.part` (tomadas `T_`, lista `ROT` com uma entrada por cena, `TROCAS`, `TITULOS`). `bash monta.sh` e veja TODAS as cenas: `node filma.mjs ver 0,1,2@.3,2@.8 pt` gera `q_<cena>.jpg`; junte com `montage ... -tile 3x7 -geometry 660x+3+3 m.jpg` e abra. Confira em inglês as cenas com texto na tela.
6. Só depois de tudo certo: `bash limpa.sh; setsid nohup bash render.sh pt,en >/dev/null 2>&1 &`. Leva ~2 h. Acompanhe com `sleep 580; ls ok_* | wc -l; tail -qn1 lb_*.txt` até existir `render_fim.txt`. NÃO mexa em cena.html, tl.json nem nas vozes durante o render. Se o falas.py der "Protobuf parsing failed", o modelo whisper baixou pela metade: apague ~/vz/sherpa-onnx-whisper-small e rode setup.sh de novo. Se a sessão cair, apague as pastas `tr_*` sem `ok_*` correspondente e rode de novo: ele continua de onde parou.
7. Veja grades de cada bloco (`ffmpeg -i b_pt_0.mp4 -vf "fps=0.55,scale=400:-1,tile=7x4" -frames:v 1 g.jpg`). Bloco com defeito: corrija, `rm -r tr_N ok_N` e rode render.sh de novo.
8. `bash junta.sh pt Nome.mp4` e `bash junta.sh en Name.mp4` (som + vídeo, sempre < 95 MB). O português ganha sozinho, no fim, a tela "Para os pais" (`tela_pais.png`, 25 s) com a imagem do produto e o QR do site do Tiago (https://historinhasdoceu.netlify.app, pedido dele em 26/12/2026; em 27/12/2026 ele confirmou que NÃO quer o QR direto para a Hotmart, e que o link no início da descrição em português também passa a ser https://historinhasdoceu.netlify.app); o inglês não. Ela não entra no tl.json nem nos capítulos. Vídeo feito por outro motor: `bash tela_pais.sh entrada.mp4 saida.mp4`.
9. Capas: crie a tomada `T_.capa` (use `pisca:0`, rostos grandes, espaço livre no alto à esquerda) e, no fim da história, `if(location.hash==='#capa')ROT[N]=['capa'];`. Rode `CAPA=1 node filma.mjs limpo N`, depois `python3 capa.py q_N.jpg Capa.jpg "TÍTULO" "linha menor" 70 235 230` e o mesmo em inglês. Abra as duas e confira que o título não cobre rosto nem mão.

## Tomada
`nome: vila({cam:[x,y,z, alvoX,alvoY,alvoZ, fov], zoom:[1,1.1], pan:[x0,y0,x1,y1], bl:1.4, luz:[x,z,raio], lod:1, f(u,k,C){...}, fundo(){...}})`
- `u` = segundos dentro da tomada, `k` = 0..1, `C.dur/C.voz/C.fim` = fala. Tudo depende só do tempo: nada de Math.random.
- A câmera é parada e o movimento vem do `zoom`/`pan` (rápido de renderizar). Câmera andando: `din:[[câmera inicial],[câmera final]]` no lugar de `cam` — é 4x mais lenta, use em no máximo 4 cenas.
- `bl` desfoca o fundo (1 a 1.8 em closes; sem `bl` em planos abertos). `lod:1` usa personagens leves: OBRIGATÓRIO em plano aberto ou com mais de 3 pessoas. `fundo()` põe gente parada e desfocada atrás.
- `clima:'noite'|'amanhecer'`, `raio:1` (raios de luz do céu, presença de Deus), `sonho:1` (lembrança), `brilho:1` + `GL=[x,y,força]` (brilho quente na tela, em pixels), `idi:1` se a animação usa `TL.marcas`.
- Cenários prontos: `vila` (praça em 0,0; câmera em +z), `arv` (figueira em x=2.9, z=30), `casa_` (interior em x=300; use `cx`; `comida:1` ou `rico:1` na mesa), `moe` (mesa com moedas). `banca:1`/`banca2:1`/`feira:1` = barraca.
- Cenário novo: `const s=novoSet('templo',{x:700,ceu:true,interior:false})` com x de 600 em 600 (600, 1200, 1800...). `add(geometria, material, x,y,z, s.fixa)` = parado; `s.viva` = muda a cada quadro (água, barco, porta, fogo). Na tomada use `set:'templo'`, a câmera relativa ao cenário (sem somar x) e os personagens em x ABSOLUTO (700+...), com y explícito: `pos(p,700,0,rot,0)`. Mar: `const ag=agua(s.viva,{larg:260,prof:160,z:-81.5,seg:120})` e `ag.anima(TT,.12)` no `f`.
- Materiais: `mPed` (pedra), `mMad` (madeira), `M_.ouro`, `M_.pano('#cor')`, `M_.barro`, `M_.couro`, `std({color})`, `tex(std(...),'código GLSL com fb/n2/h2 e vW')`. Peças: `casa`, `arvore`, `vaso`, `mesa`, `saco`, `pao`, `pilha`, `moeda`. Capriche nos cenários novos com o mesmo nível de detalhe da vila (textura com ruído, nunca cor lisa).
- Animais e objetos que faltarem: modele com formas arredondadas (esferas/lathe deformadas, bastante segmento, textura com ruído, olhos com brilho), num grupo, e confira de perto. Não use blocos low-poly.

## Voz e música (pedido do Tiago, 26/12/2026)
- Narradora (`n`) com a voz da Dora dos vídeos antigos (Kokoro `pf_dora`; em inglês `af_heart`): linha `KOKORO=...` do `roteiro.py`. Os personagens continuam com as vozes de `VOZES`. Mantenha sempre a linha KOKORO.
- Música de fundo: piano leve, agudo e alegre, baixinho (`MUSICA_SUAVE=True`). Mantenha essa linha; `MUSICA` só escolhe o clima de cada trecho.

## Personagens
- `const p=use('jesus')` (sempre o mesmo Jesus), `menina`, `menino`, `homem`, `mulher`, `velho`, `zaqueu`; multidão `c0`..`c9`, `povo(n,z,x,olha,riso,andando)`, `costas(z,n)`. Altura: adulto 2,0; criança 1,2.
- Já definidos em `elenco.py` (gerar com `python3 elenco.py pedro pedro_l joao joao_l maria maria_l egipcio egipcio_l` e carregar com `await novo('pedro','pedro')` etc.): `pedro` (barba grisalha, túnica laranja), `joao` (jovem, verde), `maria` (mãe de Jesus, azul), `egipcio` (estrangeiro de turbante), `coxo` (homem magro de barba e cabelo compridos, túnica bege gasta: o mendigo da Porta Formosa; sentado na esteira as pernas ficam cobertas por uma manta, veja `naEsteira` em historias/o-milagre-na-porta-formosa). Histórias já feitas ficam em `historias/<slug>/` (roteiro.py + historia.js.part) e têm cenários prontos para copiar: sala de cima com cortinas ao vento, lamparinas e línguas de fogo, e tanque de batismo com colunata (Pentecostes); Porta Formosa do templo com escadaria, portas de bronze e santuário ao fundo, e Pórtico de Salomão com colunata dupla (o-milagre-na-porta-formosa).
- Personagem novo: acrescente em `E` no `elenco.py` (idade, pele, cabelo, barba, cores da roupa) antes de `for n in list(E)`, rode `python3 elenco.py nome nome_l` e, no começo da história, `await novo('davi','davi');await novo('davi_l','davi_l');`. Trocar só a cor da roupa: `await novo('pedro','homem',TINTA(1.3,.8,.6))` e o mesmo com `_l`. Protagonistas precisam ser fáceis de distinguir (roupa, cabelo, barba).
- Pele de tom do Oriente Médio, roupas compridas, nada de texto/logotipo.
- Posição: `pos(p,x,z,rotação,y)`; andar/correr: `anda(p,x0,z0,x1,z1,k,frequência,amplitude)` (andar .42/6, correr .95/11). Sentado atrás de mesa: baixe o y (ex. -.55) e esconda as pernas.
- Rosto: `cara(p,{sorriso,triste,sobe,abre,bico,pisca})`; quem fala usa `fala(p,{...})` (mexe a boca com o áudio). Só use `fala` no personagem da linha; em narração use `cara`. `mira(p,x,y,z)` vira cabeça e olhos: chame sempre, e depois de `fala`/`cara`.
- Braços: `gesto`, `abertos`, `aceno`, `aponta`, `juntas`, `orar`, `peito`, `queixo`, `cintura`, ou `p.braco('L'|'R',[braço],[antebraço])` com direções (x = lado esquerdo do personagem, y = cima, z = frente). Objeto na mão: `naMao(p,'L',ob.x)`.
- Distâncias: close 1,6–1,8 (adulto y 1,75; criança y 1,08); dois personagens 2,0–3,3; plano aberto 5–7.

## Regras de conteúdo
- Texto próprio a partir da Bíblia, sem copiar traduções. Nada de personagens, falas ou imagens de outros canais. Deus nunca aparece como pessoa: use `raio`, brilho e voz. Não ponha na boca de Jesus frases inventadas fora da história.
- Violência só sugerida, nunca mostrada.
- Abertura "Olá, criançada!" / "Hello, friends!", livro e capítulo; pergunta para a criança; "Vamos relembrar?"; lição do dia a dia; oração curta; final "até a próxima história!" / "see you in the next story!".

## Defeitos que já aconteceram (confira)
Turbante/cabeça cortados com o zoom no fim da cena (veja `@.95`); pés aparecendo na frente da mesa; objeto cobrindo quem fala; personagem de olhos fechados na capa; mão atravessando outra pessoa; texto grande por cima do rosto; fundo preto em cenário novo (feche paredes e teto).
