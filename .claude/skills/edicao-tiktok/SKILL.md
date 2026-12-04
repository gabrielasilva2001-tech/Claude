---
name: edicao-tiktok
description: Edita de verdade os vídeos brutos dela para TikTok/Reels (rotina, unboxing, falando pra câmera) no estilo aprovado — decupagem, legenda dinâmica, títulos, rótulos, cor, sons que seguem a imagem e fechamento. Use quando ela mandar vídeo bruto (upload ou pasta do Dropbox) para editar, ou pedir ajuste numa edição.
---

# Edição TikTok/Reels — estilo dela

Estilo construído e aprovado no vídeo "tripé com inteligência artificial" (versão 11 postada; v13 com título e kit de sons novos).
O script `scripts/editar_exemplo_tripe.py` é a edição aprovada completa: **copie e adapte**, não comece do zero.

## Fluxo

1. **Receber os brutos.** Upload no chat aceita só ~30 s; vídeos maiores vêm por pasta do Dropbox
   (baixar o link da pasta com `dl=1`, que vem como .zip). Conferir se algum arquivo é cópia/trecho de outro
   (comparar a transcrição) e usar cada trecho uma vez só.
2. **Cópias de trabalho** 1080x1920 (`proxy/`), áudio 16 kHz mono (`audio/`).
3. **Transcrever** com `scripts/transcrever.py` (Whisper `medium`, palavra a palavra; o `small` erra muito).
   O Whisper erra gírias/termos: ex. ela disse "carrinho laranja" e ele ouviu "carro em laranja".
   **Nunca inventar fala**: trecho duvidoso fica sem legenda e eu pergunto pra ela.
4. **Decupar**: tirar pausas, falas repetidas (mesma frase dita duas vezes → fica uma) e tentativas.
   Ver quadros (folha de contato a 1 fps) para achar o momento exato de gestos (ex.: joinha) e do sorriso final.
5. **Montar** com o script (SEGS, FIX, overlays, sfx), renderizar, **conferir quadros e volume antes de mandar**.

## O que ela APROVOU

- **Gancho (título de abertura) — aprovado na v13:** estilo "capa de Pinterest" que ela trouxe de referência:
  minúsculas grossas e arredondadas, linhas encostadas, cores pastel. 3 linhas no topo:
  `um tripé com` (Poppins Black 130, branco) / `inteligência` (Poppins Black 158, **rosa pastel** `&HE6B8F7&`) /
  `artificial` (Playfair Display SemiBold Itálico 110, **amarelo manteiga** `&H8CECF2&`, inclinado -6°, deslocado à direita, como assinatura).
  Entrada suave: cada linha sobe 30 px crescendo 92→100% com fade (0,15 s / 0,45 s / 0,80 s), sai com fade em 3,6 s. **Sem som.**
  Rejeitados: título digitado letra por letra em Montserrat itálico, caixinhas estilo TikTok, marca-texto, manuscrito + palavras pulando.
- **Legenda da fala (ela ama):** Poppins SemiBold 68, branca com contorno, 2–3 palavras por vez, centro-baixo (MarginV 620).
  **Dinâmica:** cada bloco entra com pulinho (85%→100%) e a **palavra falada fica amarela e 8% maior**.
  Termina dentro da própria cena.
- **Rótulos soltos no meio (ela gosta):** Caveat 104 creme, levemente inclinados, curtos e com personalidade:
  "com IA?!", "tem na vitrine!", "joinha!", "ué?", "ligando", "montando... (4x)".
  Informação técnica em Poppins com colchetes rosa: "[ sensor de rastreamento ]".
- **Cortes secos + zoom alternado** (1.0 ↔ 1.10–1.20 a cada corte). Tela renova a cada 1–2 s.
- **Partes longas de ação (montar algo):** acelerar 4x.
- **Cor:** levemente mais quente e saturada (`eq=contrast=1.06:saturation=1.14`, colorbalance quente).
- **Quando algo dá errado** ("por que ele não tá me seguindo?"): cena em **preto e branco** + rótulo "ué?".
- **Fechamento:** congelar no sorriso dela (no meio do quadro!), frase de fechamento no topo com
  **palavras chegando uma a uma com pulinho** (desfoque→nítido, estica e assenta), 2ª linha maior em rosa,
  "plim" quando a palavra-chave chega, escurecer até o preto (~3 s no total).
  Ex. aprovado: "Isso daqui vale / **CADA CENTAVO** ✦". Se ela não falou nada de fechamento, propor uma frase curta.
- **Volume:** normalizar para -14 LUFS.

## Som: SEMPRE segue a imagem (regra mais importante)

Cada som precisa de um motivo na tela, no quadro exato. Um som por vez.
Kit aprovado na v12 (regras tiradas dos tutoriais de SFX que ela mandou), em `sons/kit/`:
- **clique** (remotion `mouse-click`) → quando algo aparece/liga (ex.: "ligando").
- **obturador** (remotion `shutter-modern`) → corte rápido / transição de cena.
- **UI** (uisfx tema `studio`, `notification`) → animação/informação técnica ("[ sensor de rastreamento ]").
- **whoosh** (remotion `whoosh`) → zoom in/out forte entre cortes.
- **riser** (sintetizado) → tensão antes de algo importante; **hit** (sintetizado) logo depois da revelação ("ELE TÁ ME SEGUINDO").
- **deu errado** (remotion `record-scratch`, baixo) → início da cena preto e branco.
- **plim/bling** (sinos sintetizados no script) → joinha, rótulo de destaque, palavra-chave do fechamento.
- Parte acelerada → **o próprio áudio acelerado** (asetrate 2x + atempo 2 = 4x), só durante a aceleração.

## Formato sério / impacto (vídeo "metas 2026", v4) — `scripts/editar_exemplo_metas_serio.py`

- **Imagem original, sem filtro**: nada de `eq`/colorbalance nem preto e branco (ela pediu para tirar). Só corte do 4K + lanczos.
  Zoom máximo 2.0 no 4K vertical (= pixel nativo em 1080, sem ampliar).
- **Cortes justos**: só a melhor tomada de cada frase (normalmente a última); tirar respiros pela energia da fala
  (limite -48 dB, pausa ≥0,26 s); transcrever cada pedaço entre pausas separado para achar frases recomeçadas
  (o Whisper "esconde" tentativas dentro de palavras longas).
- **Foco nas frases importantes**: push-in lento (zoompan no 4K, 1.75→2.0) + palavras-chave em rosa na legenda
  (rosa claro parada, rosa forte e 118% quando falada).
- **Sons profissionais** (ela pediu "sons de corte profissionais, impactantes"): kit `sons/kit_pro/` (Mixkit, licença gratuita
  para vídeo): 1490/166/168 whoosh de transição na troca de assunto; 1143 whoosh + impacto grave ao entrar no close de frase-chave;
  790 riser que corta seco antes da frase principal; 498 batida grave em frase séria; 772 impacto de zoom; 1464 swoosh curto em
  texto/item de lista; 2909 impacto de trailer no fechamento. Pico do som alinhado no quadro do corte, volume 0,2–0,4.
- Correção de fala errada (ex.: ano trocado): corrigir na legenda + caixinha "[ correção: ... ]".
- **Legenda formal** (v6, aprovada para vídeo sério): Poppins SemiBold 58 branca, sem contorno, sombra suave, blocos de até 5 palavras,
  palavras ainda não ditas apagadas (alpha 9A), palavra-chave em rosa claro. Sem amarelo, sem pulinho. (Amarelo dinâmico fica para unboxing/rotina.)
- **Sem rótulos soltos em Caveat** ("e tá tudo bem", "outra Gabriela"...) — ela não gosta das "palavras perdidas" no vídeo.
- **Checklist de verdade** quando ela lista coisas: bolinha branca que vira círculo verde (#34C759) com check branco,
  texto Poppins à direita, título pequeno rosa ("fora da lista:"), som de interface no check. Desenho ASS (\p1) no script.
- **Cortar quando ela olha pro iPad/roteiro**: `scripts/olhar_pra_baixo.py` (MediaPipe FaceLandmarker, blendshape eyeLookDown > 0.5
  por ≥0,25 s; piscada é 1 quadro). Trocar por outra tomada em que ela olha pra câmera, aparar o começo/fim, ou tirar a frase.
  Precisa de `pip install mediapipe` + `apt-get install libegl1 libgles2` + modelo face_landmarker.task (storage.googleapis.com).
- Não repetir a mesma ideia no final: só a última frase de fechamento.
- **v9 (versão final dela)**: menos poluído — só 3 impactos graves (vol ~0,15–0,2) nas frases mais fortes + 2 whooshes bem baixos (~0,1);
  sem riser, batida, impacto de trailer. Check do checklist = Mixkit 1120 "Modern click box check" (`sons/kit_pro/check_1120.mp3`).
  Final seco (corta depois da última palavra, sem congelar/texto) — mas NUNCA aparar a última palavra: deixar ~0,45 s depois dela
  e fade de áudio de 0,3 s (o "próximo" dela termina baixinho e foi comido na v10). Transições: impactos ~0,1, whooshes ~0,05. Sem caixinha de correção (só a legenda corrigida).
- **Música**: ela mesma coloca no app (não gostou da trilha que escolhi). Entregar sem música.
- **Ruído de fundo (passarinhos)**: `scripts/tirar_ruido.py` com DeepFilterNet3, 2 passadas, aplicado só na voz (efeitos não passam).
  Modelo: huggingface.co/niobures/DeepFilterNet → models/onnx/DeepFilterNet/DeepFilterNet3.zip (o GitHub oficial está bloqueado);
  `pip install deepfilternet` + stub de torchaudio (rodar com PYTHONPATH apontando para um torchaudio falso; só precisa de AudioMetaData).

## O que ela NÃO quer (não repetir)

- O primeiro áudio que ela mandou (a gravação de "passando/whoosh" do CapCut) — **nunca usar**.
- "Pop" em todo texto que entra.
- **Som de teclado/digitação** (sintetizado ou do uisfx `typing`) — ela achou péssimo nas duas tentativas.
- Som solto sem nada acontecendo na tela; som longo (tipo música inteira) em transição.
- Título grande ocupando a tela.
- Repetir "tem na minha vitrine" no final / cartão "Gostou? / me segue".
- Congelar o final num quadro vazio (sem ela).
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
