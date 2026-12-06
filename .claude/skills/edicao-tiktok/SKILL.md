---
name: edicao-tiktok
description: Edita de verdade os vídeos brutos dela para TikTok/Reels (rotina, unboxing, falando pra câmera) no estilo aprovado — decupagem, legenda dinâmica, títulos, rótulos, cor, sons que seguem a imagem e fechamento. Use quando ela mandar vídeo bruto (upload ou pasta do Dropbox) para editar, ou pedir ajuste numa edição.
---

# Edição TikTok/Reels — estilo dela

Estilo construído e aprovado no vídeo "tripé com inteligência artificial" (versão 11 postada; v13 com título e kit de sons novos)
e ajustado no vídeo de receita "Supercafé Baratex" (sem cor, sem final congelado, aceleração só no silêncio).
Scripts de exemplo: `scripts/editar_exemplo_receita.py` (o mais recente, já com as regras novas) e `scripts/editar_exemplo_tripe.py`.
**Copie e adapte**, não comece do zero — mas no do tripé tire a cor (LOOK) e o final congelado.

## Fluxo

1. **Receber os brutos.** Upload no chat aceita só ~30 s; vídeos maiores vêm por pasta do Dropbox
   (baixar o link da pasta com `dl=1`, que vem como .zip). Conferir se algum arquivo é cópia/trecho de outro
   (comparar a transcrição) e usar cada trecho uma vez só.
2. **Cópias de trabalho** 1080x1920 (`proxy/`), áudio 16 kHz mono (`audio/`).
3. **Transcrever** com `scripts/transcrever.py` (Whisper `medium`, palavra a palavra; o `small` erra muito).
   O Whisper erra gírias/termos: ex. ela disse "carrinho laranja" e ele ouviu "carro em laranja".
   **Nunca inventar fala**: trecho duvidoso fica sem legenda e eu pergunto pra ela.
4. **Decupar**: tirar pausas, falas repetidas e tentativas. **Ela repete as frases de propósito para eu escolher
   a melhor tomada** (mais fluida, sem pausa no meio, mais energia): usar só uma de cada.
   Ver quadros (folha de contato a 1 fps) para achar o momento exato de gestos (ex.: joinha) e do sorriso final.
5. **Montar** com o script (SEGS, FIX, overlays, sfx), renderizar, **conferir quadros e volume antes de mandar**.

## O que ela APROVOU

- **Gancho (título de abertura) — aprovado na v13:** estilo "capa de Pinterest" que ela trouxe de referência:
  minúsculas grossas e arredondadas, linhas encostadas, cores pastel. 3 linhas no topo:
  `um tripé com` (Poppins Black 130, branco) / `inteligência` (Poppins Black 158, **rosa pastel** `&HE6B8F7&`) /
  `artificial` (Playfair Display SemiBold Itálico 110, **amarelo manteiga** `&H8CECF2&`, inclinado -6°, deslocado à direita, como assinatura).
  Entrada suave: cada linha sobe 30 px crescendo 92→100% com fade (0,15 s / 0,45 s / 0,80 s), sai com fade em 3,6 s. **Sem som.**
  Rejeitados: título digitado letra por letra em Montserrat itálico, caixinhas estilo TikTok, marca-texto, manuscrito + palavras pulando.
- **Legenda da fala (ela ama):** Poppins SemiBold 68, branca com contorno, 2–3 palavras por vez, centro-baixo, **mais para baixo** (MarginV 430; pedido no Supercafé).
  **Dinâmica:** cada bloco entra com pulinho (85%→100%) e a **palavra falada fica amarela e 8% maior**.
  Termina dentro da própria cena.
- **Rótulos soltos no meio (ela gosta):** Caveat 104 creme, levemente inclinados, curtos e com personalidade:
  "com IA?!", "tem na vitrine!", "joinha!", "ué?", "ligando", "misturando...". **Nunca escrever "(4x)"/"vezes 4" na tela.**
  Informação técnica em Poppins com colchetes rosa: "[ sensor de rastreamento ]".
- **Cortes secos + zoom alternado** (1.0 ↔ 1.10–1.20 a cada corte). Tela renova a cada 1–2 s.
  **Cortes rápidos (ela pediu, prende mais):** cortar toda pausa real dentro da fala — `silencedetect=n=-35dB:d=0.22`
  no áudio, deixando ~0,08 s de respiro (não usar só os tempos do Whisper: ele gruda as palavras e esconde as pausas).
  Ver `tighten()` em `scripts/editar_exemplo_receita.py`. Conferir que nenhuma palavra da legenda sumiu.
- **Fala estourada (muito perto do microfone):** medir o pico de cada trecho (`astats`); o que bate 0 dB leva
  `adeclip,volume=-6dB,acompressor` só naquele trecho, para ficar no nível das outras falas.
- **Partes de ação sem fala (despejar, olhar a balança para ver a gramatura): TIRAR.** Em vídeo de receita ela quer
  **só as partes em que está falando**. (Acelerar 4x só se ela pedir, e só onde está em silêncio.)
  Contagem em voz alta (ex.: scoops) → **acelerar 4x o trecho inteiro** (com o som acelerado, que ela pediu) e o número
  grande na tela trocando no instante de cada número falado; clique baixo em cada número. Sem "(4x)" escrito.
- **Cor: NÃO MEXER.** Nada de filtro/efeito de cor (ela chama de "efeito"). Sai com a cor original do celular.
- **Quando algo dá errado** ("por que ele não tá me seguindo?"): cena em **preto e branco** + rótulo "ué?".
- **Fechamento: CORTE SECO depois da última palavra dela** (ex.: "Beijo!"). Sem congelar, sem frase de fechamento,
  sem escurecer, sem fade de áudio. (Ela pediu para tirar o final congelado de vez: "tô ficando horrível".)
  A última palavra tem que estar **inteira**: o Whisper erra o tempo de palavra curta solta (marcou "Beijo" 0,5 s atrasado
  e o corte comeu o "bei-"). Achar início/fim pelo volume a cada 100 ms (`asetnsamples=1600,astats=reset=1`)
  e conferir transcrevendo o último segundo do vídeo pronto.
- **Volume:** normalizar para -14 LUFS.

## Vídeo de receita (Supercafé Baratex — `scripts/editar_exemplo_receita.py`)

- **Abertura:** a frase de apresentação dela ("isso daqui é tudo que você vai precisar...") e depois o "vem comigo".
  **Não** abrir com o resultado/cena do final (ela não gostou). Título "capa de Pinterest" que **bate na tela** (entra grande e desfocado, assenta),
  com whoosh no "supercafé" e hit na etiqueta. ("Meu / supercafé / [etiqueta de preço rosa: baratex]").
  Palavra da etiqueta **menor e centralizada no corpo da etiqueta** (sem contar a ponta): etiqueta 420x130, texto 90 em cx+32.
- **Nada importante nos ~250 px de cima**: o "Seguindo / Para você" do TikTok cobre. Lista da receita começa em y 270.
- **Ingredientes:** etiqueta de preço pastel **pequena e no alto** (centro em x 745, y 310, à direita da lista; altura 112; gramatura Poppins Black 82;
  nome Caveat 70 logo abaixo), uma cor por ingrediente, que carimba com som de "check" na hora em que ela
  fala a quantidade; nome à mão (Caveat) embaixo. **A etiqueta fica na tela, sem encolher**, enquanto ela estiver naquele
  ingrediente; quando sai, vira uma linha da lista no canto superior esquerdo (✓ quantidade + nome), que vai montando a receita.
- **Conferir se a palavra está mesmo no áudio** antes de usar o tempo do Whisper: ele inventou um "Bicarbonato." num trecho
  quase mudo (RMS -37 dB) e a fala de verdade estava 5 s antes. Medir com `astats` quando a palavra é importante.
- Momentos dela falando **direto no microfone** (vira para o lado e fala perto) entram. Quando a descrição dela for vaga,
  pedir uma **gravação de tela do trecho** (ela grava o bruto tocando no celular) e casar pela transcrição — não chutar.
- Muletas do começo da frase ("Então, vem comigo") podem sair: começar no "Vem comigo..." (ajustar a maiúscula na legenda).
- Quando ela mostra a medida com a mão/um pote ("um pote desse tamanho, isso aqui de água"), usar **a fala e o gesto dela**,
  sem inventar número (nada de "50 ml" na tela).
- Momentos com objeto na mão que ela comenta (voltar com a colher de pau, "uhul!") entram — dão vida.
- Começar cada ingrediente **quando ela já está falando a quantidade**; tirar o "vou ver quanto é / esse aqui".
- Comentário pessoal que não ajuda a receita (ex.: "tenho alergia a canela") sai; fica só a informação ("fica opcional canela").
- Quantidade na tela é a que **ela usou de verdade**. Se ela erra/passa do peso, **manter a fala dela** ("passou 2 gramas")
  e a etiqueta troca 20 g → 22 g carimbando de novo nessa hora (só a final entra na lista).
- Rótulo de opinião que não acrescenta (ex.: "bem forte!", "sem dó!") ela não gostou — rótulo só quando tem graça ou informação.

- **Versão enxuta (Reels de teste, ~40 s; a 1ª de 54 s ela achou que dava para reduzir mais)** — `scripts/editar_exemplo_receita_enxuta.py`: mesma edição, tirando falas
  de apoio (explicações extras, comentários, 2ª frase do mesmo assunto; contagem acelerada). Mantém título,
  todos os ingredientes com etiqueta/lista, as partes que ela pediu explicitamente (microfone, "não me irrita", "passou 2 gramas"),
  a revelação "11–12 dias" e o "Beijo!".

## Som: SEMPRE segue a imagem (regra mais importante)

Cada som precisa de um motivo na tela, no quadro exato. Um som por vez.
Kit aprovado na v12 (regras tiradas dos tutoriais de SFX que ela mandou), em `sons/kit/`:
- **clique** (remotion `mouse-click`) → quando algo aparece/liga (ex.: "ligando").
- **obturador** (remotion `shutter-modern`) → corte rápido / transição de cena.
- **UI** (uisfx tema `studio`, `notification`) → animação/informação técnica ("[ sensor de rastreamento ]").
- **whoosh** (remotion `whoosh`) → zoom in/out forte entre cortes.
- **riser** (sintetizado) → tensão antes de algo importante; **hit** (sintetizado) logo depois da revelação ("ELE TÁ ME SEGUINDO").
- **deu errado** (remotion `record-scratch`, baixo) → início da cena preto e branco.
- **plim/bling** (sinos sintetizados no script) → joinha, rótulo de destaque, rótulo que aparece.
- Parte acelerada → **o próprio áudio acelerado** (asetrate 2x + atempo 2 = 4x), só durante a aceleração.

## O que ela NÃO quer (não repetir)

- O primeiro áudio que ela mandou (a gravação de "passando/whoosh" do CapCut) — **nunca usar**.
- "Pop" em todo texto que entra.
- **Som de teclado/digitação** (sintetizado ou do uisfx `typing`) — ela achou péssimo nas duas tentativas.
- Som solto sem nada acontecendo na tela; som longo (tipo música inteira) em transição.
- Título grande ocupando a tela.
- Repetir "tem na minha vitrine" no final / cartão "Gostou? / me segue".
- **Congelar o final / frase de fechamento / escurecer até o preto** — tirar sempre.
- Filtro ou correção de cor.
- "(4x)" escrito na tela; acelerar trecho em que ela está falando.
- Legenda inventada quando a transcrição não tem certeza.

## Sons dela

Ela grava a tela do CapCut tocando sons. Gravações com voz por cima não dão para recortar limpo —
pedir os sons tocando sozinhos. A 2ª gravação dela (um vídeo de referência tocando no celular, narrado)
serviu para ensinar a regra: "se liga", "check" em cada item de lista, "bling", passando no corte de cena,
barulho de acelerada na parte acelerada.

## Ambiente

- Fontes em `fonts/` (Montserrat, Caveat, Poppins SemiBold/Black, Playfair Display Itálico — licença OFL; nomes de família no ASS: "Poppins Black", "Playfair Display SemiBold"); o script aponta para essa pasta.
- Rede: Dropbox entrega arquivos por servidores com nome aleatório; Whisper baixa modelo de
  `openaipublic.azureedge.net`; instalar `openai-whisper` pelo PyPI (o servidor do PyTorch pode estar bloqueado).
- Renders longos: rodar em segundo plano (o processo pode reiniciar) e mandar o vídeo só depois de conferir quadros.
- Kit de sons em `sons/kit/` (o script lê de `EDIT_WORK/sons/kit`; copiar para lá). Origem: uisfx (npm, CC0),
  remotion.media (`https://remotion.media/<nome>.wav`, licença por som não confirmada — conferir antes de uso comercial),
  riser/hit sintetizados com ffmpeg `aevalsrc`.

## Qualidade de exportação (ela reclamou que ficava estranho depois de postar)

- **Cortar e dar zoom a partir do original 4K**, nunca da cópia 1080: cada trecho vai para um intermediário
  (`crop` do zoom no 4K → `scale` lanczos para 1080x1920, x264 crf 8) e só então monta. Montar os 15 trechos
  direto do 4K num único ffmpeg estoura a memória (SIGKILL).
- **Manter o fps do original** (iPhone dela grava 24): converter 24→30 repete quadros e o vídeo dá trancos.
- Original vem em `yuvj420p` (faixa cheia): converter para `tv` no scale e **marcar a cor** na saída
  (`-color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709`), senão o app adivinha e muda a cor.
- Final: H.264 high 4.2, crf 16, maxrate 25M, GOP 2 s, AAC 256k 48 kHz, `+faststart`, 1080x1920.
- Dicas para ela: TikTok "Permitir upload em alta qualidade"; Instagram "Carregar com a mais alta qualidade";
  postar no Wi-Fi; não passar o arquivo pelo WhatsApp; não reaplicar filtros/cortes dentro do app.
