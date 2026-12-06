# Roteiro de Apresentação e Divisão de Falas (22 Slides)

**Título do Trabalho:** Um Estudo sobre Mapas de Ativação de Classe (CAM) para Detecção de Massas em Mamografias via Aprendizado Fracamente Supervisionado  
**Artigo Base:** Sampaio, V.; Cordeiro, F. R. *A Study on Class Activation Map Methods to Detect Masses in Mammography Images using Weakly Supervised Learning* (UFRPE, 2022)  
**Integrantes:** Walison Weudes, Hermeson Alves e Marcos Willian (`UFPI | CSHNB — Visão Computacional`)  
**Template Canva Utilizado:** *Apresentação genérica minimalista cinza* (`DAHbBE7J4gk`)

> Versão resumida das falas. A versão completa, com explicações e perguntas da banca, está em `roteiros_tex/` (PDFs `Roteiro_Parte*.pdf`).
> Regra de honestidade: os números das Tabelas 1 e 2 são os publicados por Sampaio e Cordeiro. Nossa reimplementação foi verificada em dados sintéticos, sem treino na VinDr-Mammo.

---

## Divisão entre os 3 Integrantes

| Integrante | Parte da Apresentação | Slides | Tempo Sugerido |
| :--- | :--- | :---: | :---: |
| **1. Walison Weudes** | **Parte 1 — Contexto do Artigo:** Capa, Sumário, Introdução & Problema Clínico, Gargalo da Anotação (Supervisão Total vs. WSOD), O Artigo Base (Sampaio & Cordeiro, 2022) e Resumo da Solução (Desacoplamento). | **Slides 01 a 06** (6 slides) | ~5 min |
| **2. Hermeson Alves** | **Parte 2 — Como o Modelo Funciona:** Visão Geral do GMIC (Figura 2), Módulo Global & Seleção de Patches, Módulo Local (MIL) & Fusão & Loss (Equação 2), Fundamentos do CAM (Figura 1 e Equação 1), os 4 CAMs de Gradiente e o Desacoplamento Treino vs. Teste. | **Slides 07 a 13** (7 slides) | ~6 min |
| **3. Marcos Willian** | **Parte 3 — Implementação, Resultados e Conclusão:** Base VinDr-Mammo (Figura 3), Implementação PyTorch, Adaptações & Protocolo WSOD, Classificação Global (Tabela 1), Matriz $\text{TPR}@\text{FPPI}$ (Tabela 2), Figura 4, Síntese TPR × FPPI e Conclusões. | **Slides 14 a 22** (9 slides, sendo 2 divisores/encerramento) | ~6 min |

---

## Parte 1 — Contexto do Artigo (Walison Weudes — Slides 01 a 06)

### Slide 01 — Capa (`Pág. 01/22`)
- **Fala sugerida:**
  > "Olá a todos, somos o grupo formado por Walison Weudes, Hermeson Alves e Marcos Willian. Neste trabalho final de Visão Computacional na UFPI/CSHNB, analisamos e reimplementamos em PyTorch o artigo de Vicente Sampaio e Filipe Cordeiro (2022), que investiga métodos de Mapas de Ativação de Classe (CAMs) para detectar massas em mamografias com aprendizado fracamente supervisionado (WSOD)."

### Slide 02 — Sumário (`Pág. 02/22`)
- **Fala sugerida:**
  > "Organizamos a apresentação em três blocos: na Parte 1, apresento o contexto clínico, o problema da anotação em mamografia, o artigo base e o resumo da solução. Na Parte 2, o Hermeson explica a arquitetura GMIC, sua função de perda e a matemática dos 5 mapas de ativação. Na Parte 3, o Marcos apresenta a base VinDr-Mammo, nossa reimplementação em PyTorch e o que adaptamos, os resultados das Tabelas 1 e 2 do artigo e as conclusões."

### Slide 03 — 1. Introdução e Problema Clínico na Mamografia (`Pág. 03/22`)
- **Fala sugerida:**
  > "O câncer de mama é a principal causa de morte por neoplasias em mulheres no mundo, e a mamografia digital (FFDM) é o exame padrão para rastreamento. Para a Visão Computacional, ela traz dois desafios: primeiro, a resolução muito alta — neste estudo as imagens são redimensionadas para 2944 por 1920 pixels —, em que uma lesão inicial ocupa uma fração pequena da imagem; segundo, em mamas densas, o tecido fibroglandular saudável aparece tão branco quanto a massa."

### Slide 04 — 2. Gargalo da Anotação: Supervisão Total vs. WSOD (`Pág. 04/22`)
- **Fala sugerida:**
  > "Detectores totalmente supervisionados, como Faster R-CNN, YOLO ou U-Net, exigem milhares de caixas delimitadoras desenhadas por radiologistas. Na prática hospitalar (sistemas PACS), esse tipo de anotação é raro e caro; o que existe em abundância são laudos dizendo se o exame é Normal ou tem Massa. É aí que entra o WSOD (*Weakly Supervised Object Detection*): treinamos a rede só com o rótulo da imagem ($y \in \{0, 1\}$), sem caixas no treino, e usamos Mapas de Ativação de Classe (CAMs) no teste para localizar a lesão."

### Slide 05 — 3. O Artigo Base: Sampaio & Cordeiro (UFRPE, 2022) (`Pág. 05/22`)
- **Elemento Visual no Slide:** Print real do título, autores e *Abstract* do artigo original.
- **Fala sugerida:**
  > "Sampaio e Cordeiro observaram uma lacuna: os modelos WSOD para mamografia — incluindo o GMIC de Shen et al. (2021) — usavam só o CAM clássico de 2016. O CAM tende a gerar regiões grandes ao redor da massa, o que produz muitos alarmes falsos: medido pelos autores na VinDr-Mammo, o GMIC com CAM teve 1,55 Falsos Positivos por Imagem (FPPI). O artigo compara então 5 métodos de mapa de ativação dentro do GMIC, na base pública VinDr-Mammo."

### Slide 06 — 4. Resumo da Solução: Desacoplamento Treino vs. Teste (`Pág. 06/22`)
- **Elemento Visual no Slide:** Diagrama do Desacoplamento Treino (`XGrad-CAM`) vs. Teste (`Grad-CAM++`).
- **Fala sugerida:**
  > "Para fechar a Parte 1: Sampaio e Cordeiro mostraram que o mapa de ativação usado no TREINAMENTO (para escolher os recortes que a rede analisa) não precisa ser o mesmo do TESTE (para desenhar a caixa da lesão). Usando o XGrad-CAM no treino, o método com menos falsos positivos, e o Grad-CAM++ no teste, que gera regiões maiores, o modelo mantém a sensibilidade praticamente igual (70% contra 69%) e reduz os falsos positivos por imagem em 43,2% (de 1,55 para 0,88). Passo a palavra ao Hermeson para explicar como o modelo funciona."

---

## Parte 2 — Como o Modelo Funciona (Hermeson Alves — Slides 07 a 13)

### Slide 07 — Divisor Parte 2: Modelo GMIC e Mapas de Ativação (`Pág. 07/22`)
- **Fala sugerida:**
  > "Obrigado, Walison. Nesta segunda parte, vamos abrir o modelo GMIC (*Globally-Aware Multiple Instance Classifier*) e entender como ele processa imagens de quase 6 megapixels e como cada um dos 5 métodos de mapa de ativação funciona."

### Slide 08 — 5. Visão Geral do Modelo GMIC (Figura 2 do Artigo) (`Pág. 08/22`)
- **Elemento Visual no Slide:** Print real da **Figura 2** do artigo original.
- **Fala sugerida:**
  > "Se reduzirmos uma mamografia de $2944 \times 1920$ para $224 \times 224$ pixels, a lesão pequena some; se passarmos a imagem inteira numa CNN pesada, estouramos a memória da GPU. Como mostra a Figura 2, o GMIC resolve isso imitando o radiologista em duas etapas: uma rede global lê a imagem inteira e gera um mapa de saliência de baixa resolução; depois, o modelo recorta os $K=6$ patches mais ativados direto da imagem em alta resolução e junta o diagnóstico global com o local."

### Slide 09 — 6. Módulo Global (ResNet-22) e Seleção Gulosa de Patches (`Pág. 09/22`)
- **Elemento Visual no Slide:** Print real da **Figura 2** do artigo original.
- **Fala sugerida:**
  > "A mamografia entra numa ResNet-22 leve que, na nossa implementação, reduz a imagem 32 vezes e gera um tensor $S_g$ de 512 canais por $92 \times 60$. Uma convolução $1 \times 1$ com sigmoide gera o mapa de saliência da classe massa, e a probabilidade global é a média dos 2% de posições mais ativadas (top-t pooling). Para recortar os patches, o CAM escolhido para o treino gera o mapa $A^c$ ($92 \times 60$), e um algoritmo guloso, em $K=6$ iterações, pega o pico de maior ativação, converte a coordenada para $2944 \times 1920$, recorta um patch de $256 \times 256$ pixels e zera aquela vizinhança no mapa, para que os 6 recortes sejam diferentes."

### Slide 10 — 7. Módulo Local (ResNet-18 MIL), Fusão e Função de Perda (Eq. 2) (`Pág. 10/22`)
- **Elemento Visual no Slide:** Print real da **Equação 2** do artigo original.
- **Fala sugerida:**
  > "Os 6 patches passam por uma ResNet-18, que gera 6 vetores de características. Pela ideia de *Multiple Instance Learning* (MIL) — basta um patch ter tumor para o exame ser positivo —, na nossa versão juntamos os 6 vetores pelo máximo de cada característica, formando $\mathbf{h}_{\text{local}}$ e $\hat{y}_{\text{local}}$; o GMIC original usa atenção nessa etapa. A fusão concatena $[\mathbf{h}_{\text{global}} ; \mathbf{h}_{\text{local}}] \in \mathbb{R}^{1024}$ e gera a predição final $\hat{y}_{\text{fusao}}$. Tudo é treinado pela Equação 2: a soma da Entropia Cruzada Binária (BCE) dos 3 ramos mais uma regularização L1 sobre o mapa de saliência global, com peso $\beta = 3{,}26$, que favorece mapas com poucas regiões ativas."

### Slide 11 — 8. Fundamentos dos Mapas de Ativação (CAM — Figura 1 e Eq. 1) (`Pág. 11/22`)
- **Elemento Visual no Slide:** Print real da **Figura 1** e da **Equação 1** do artigo original.
- **Fala sugerida:**
  > "Como o mapa $A^c$ é construído? A Equação 1 combina linearmente os $N_l = 512$ canais $A_k$, cada um com um peso de importância $\alpha_k$, e aplica ReLU para descartar influências negativas. No CAM clássico de Zhou et al. (2016), os $\alpha_k$ são os pesos fixos da camada que gera o escore da classe — no GMIC, a convolução $1 \times 1$ de saliência. Esses pesos são os mesmos para qualquer imagem, e segundo o artigo o CAM tende a gerar regiões maiores que a lesão."

### Slide 12 — 9. Evolução: Grad-CAM, Grad-CAM++, XGrad-CAM e Layer-CAM (`Pág. 12/22`)
- **Elemento Visual no Slide:** Painel comparativo dos 5 métodos.
- **Fala sugerida:**
  > "O artigo avalia 4 variantes baseadas em gradiente:
  > 1) O **Grad-CAM** usa a média espacial dos gradientes; no artigo, gerou regiões menores, que em lesões grandes ficam menores que a massa.
  > 2) O **Grad-CAM++** usa derivadas de ordem superior sobre os gradientes positivos e tende a gerar regiões maiores.
  > 3) O **XGrad-CAM** parte dos axiomas de Sensibilidade e Conservação e pondera cada gradiente pela ativação normalizada; no artigo, foi o que gerou menos falsos positivos.
  > 4) O **Layer-CAM** multiplica ponto a ponto cada ativação pelo seu gradiente positivo; no artigo, teve o maior FPPI (4,19)."

### Slide 13 — 10. Por que Desacoplar o CAM entre Treino e Teste? (`Pág. 13/22`)
- **Elemento Visual no Slide:** Diagrama do fluxo desacoplado Treino vs. Teste.
- **Fala sugerida:**
  > "Por que desacoplar? No TREINO, o mapa só decide de onde recortar os 6 patches; o XGrad-CAM, com menos falsos positivos, faz os patches caírem mais na lesão. No TESTE, o mapa precisa cobrir a lesão o bastante para atingir $\text{IoU} \ge 0{,}3$: com XGrad-CAM no teste o TPR fica em $0{,}60$; com Grad-CAM++, que gera regiões maiores, sobe para $0{,}70$. E por que não treinar com Grad-CAM++? A Tabela 2 mostra que esse modelo ficou instável (TPR de 0,13 testado com Grad-CAM ou XGrad-CAM); o artigo não explica a causa, e a nossa hipótese é que regiões grandes mandam para a rede local patches de tecido saudável rotulados como massa. Passo a palavra ao Marcos."

---

## Parte 3 — Implementação, Resultados e Conclusão (Marcos Willian — Slides 14 a 22)

### Slide 14 — Divisor Parte 3 (`Pág. 14/22`)
- **Fala sugerida:**
  > "Obrigado, Hermeson. Nesta terceira parte, vou mostrar a base VinDr-Mammo, nossa reimplementação em PyTorch e o que adaptamos, os resultados das Tabelas 1 e 2 e da Figura 4 do artigo, e as conclusões."

### Slide 15 — 11. Base de Dados VinDr-Mammo e Pré-Processamento (Figura 3) (`Pág. 15/22`)
- **Elemento Visual no Slide:** Print real da **Figura 3** do artigo original.
- **Fala sugerida:**
  > "A base pública VinDr-Mammo (Nguyen et al., 2022) tem 5.000 exames com 4 projeções cada (20.000 imagens DICOM), anotados por radiologistas. A Figura 3 mostra as 4 vistas: MLO-D/E e CC-D/E. Sampaio e Cordeiro usaram a divisão oficial da base, só com imagens Normais e com Massa, balanceadas: 1.978 imagens de treino (989 de cada classe) e 474 de teste (237 de cada classe). As imagens são redimensionadas para $2944 \times 1920$ pixels e, no treino, recebem flip horizontal, recorte aleatório e normalização."

### Slide 16 — 12. Implementação PyTorch, Adaptações e Protocolo WSOD (`Pág. 16/22`)
- **Elemento Visual no Slide:** Figura gerada pelo nosso código no modo de verificação (**imagem sintética**, `visual_gradcampp_wsod.png`).
- **Fala sugerida:**
  > "Reimplementamos o GMIC e os 5 CAMs em PyTorch. Para rodar localmente imagens de $2944 \times 1920$ com o lote de 6 do artigo, usamos precisão mista (AMP: convoluções em 16 bits em vez de 32) e acumulação de gradientes (2 imagens × 3 passos = lote efetivo de 6), com AdamW, taxa $10^{-4}$, 50 épocas e $\beta = 3{,}26$. Diferente do artigo, não usamos os pesos pré-treinados do GMIC e simplificamos a agregação local e a fusão. Importante: não treinamos na VinDr-Mammo. Para validar o código sem a base de 20 GB, criamos um modo de verificação com mamografias sintéticas; a figura ao lado vem desse modo. Por isso, os números a seguir são os do artigo. Na avaliação, o mapa de $92 \times 60$ é redimensionado para $2944 \times 1920$, normalizado e binarizado por um limiar $\tau$; cada região vira uma caixa, que é acerto se tiver $\text{IoU} \ge 0{,}3$ com a anotação. Como no artigo, testamos $\tau$ de 0,1 a 0,9 e ficamos com o de maior TPR."

### Slide 17 — 13. Resultados de Classificação Global (Tabela 1) (`Pág. 17/22`)
- **Elemento Visual no Slide:** Print real da **Tabela 1** do artigo original.
- **Fala sugerida:**
  > "A Tabela 1 do artigo avalia a classificação da imagem inteira pelo ramo de fusão, nas 474 imagens de teste: segundo os autores, o GMIC teve 80,12% de acurácia, 87,22% de AUC e 71,88% de sensibilidade (TPR). O modelo separa bem as classes, mas ainda deixa passar cerca de 28% das imagens com massa."

### Slide 18 — 14. Resultados de Detecção WSOD: Matriz $\text{TPR}@\text{FPPI}$ (Tabela 2) (`Pág. 18/22`)
- **Elemento Visual no Slide:** Print real da **Tabela 2** do artigo original.
- **Fala sugerida:**
  > "A Tabela 2 traz o resultado principal: a detecção das massas com $\text{IoU} \ge 0{,}3$, em $\text{TPR}@\text{FPPI}$. Linhas: CAM do treino; colunas: CAM do teste. Três destaques:
  > 1) O GMIC original (CAM no treino e no teste) atinge $0{,}69@1{,}55$.
  > 2) Treinar com Grad-CAM++ foi instável: a sensibilidade cai para $0{,}13$ quando testado com Grad-CAM ou XGrad-CAM.
  > 3) Treinar com XGrad-CAM e testar com Grad-CAM++ dá **$0{,}70@0{,}88$**: sensibilidade praticamente igual (0,69 → 0,70) e **43,2%** menos falsos positivos por imagem."

### Slide 19 — 15. Comparação Visual dos 5 CAMs (Figura 4 do Artigo) (`Pág. 19/22`)
- **Elemento Visual no Slide:** Print real da **Figura 4** do artigo original.
- **Fala sugerida:**
  > "A Figura 4 do artigo mostra as regiões de cada método em duas imagens de teste (caixa verde = anotação). Os autores observam que todos encontram a região da lesão, mas o CAM gera uma área maior, o que explica seus falsos positivos, e o Grad-CAM gera uma região menor, que em lesões grandes fica menor que a massa. Nessas duas imagens, Grad-CAM, Grad-CAM++ e XGrad-CAM ficam parecidos; a diferença aparece no conjunto de teste inteiro, na Tabela 2."

### Slide 20 — 16. Síntese Quantitativa: TPR × FPPI e Ablação (`Pág. 20/22`)
- **Elemento Visual no Slide:** Gráfico duplo (`fig4_froc_tradeoff.png`), com dados da Tabela 2 do artigo.
- **Fala sugerida:**
  > "Organizamos os números da Tabela 2 em dois gráficos. À esquerda, TPR × FPPI: a região verde é um critério que nós adotamos (TPR ≥ 0,70 com menos de 1 falso positivo por imagem), e a combinação XGrad-CAM → Grad-CAM++ é a única dentro dela. À direita, trocar só o mapa de teste no GMIC original já reduz o FPPI de 1,55 para 1,43 (Grad-CAM++) e 1,05 (XGrad-CAM), mas é a troca nas duas fases que chega a 0,88 mantendo o TPR."

### Slide 21 — 17. Conclusões Gerais e Trabalhos Futuros (`Pág. 21/22`)
- **Fala sugerida:**
  > "Concluindo: (1) o artigo mostra que o mapa de ativação do treino não precisa ser o mesmo do teste, e XGrad-CAM → Grad-CAM++ foi a melhor combinação; (2) ela reduziu o FPPI em 43,2% ($1{,}55 \to 0{,}88$) mantendo o TPR em torno de 0,70, e o GMIC teve AUC de 87,22% na classificação; (3) entregamos uma reimplementação modular em PyTorch, adaptada para GPUs com pouca memória via AMP e acumulação de gradientes, verificada em dados sintéticos — o próximo passo é treiná-la na VinDr-Mammo; e (4) como trabalhos futuros, escolher o limiar em um conjunto de validação, repetir com várias sementes, estender para microcalcificações e combinar as vistas CC e MLO."

### Slide 22 — Encerramento (`Pág. 22/22`)
- **Fala sugerida:**
  > "Muito obrigado pela atenção! Estamos à disposição para perguntas."
