# Auditoria do Trabalho 3 (GMIC / WSOD) — achados e propostas

Status: código, artigo, roteiros e slides.md corrigidos (2026-12-06). Pendente: deck do Canva (seção F), compilar LaTeX, rodar com PyTorch.

## F. Deck do Canva `DAHbBE7J4gk` (22 páginas) — mudanças propostas, ainda NÃO aplicadas

| Pág. | Trecho atual | Trocar por |
|---|---|---|
| 2 | Parte 3: "14–15 Base…", "18. Auditoria Crítica: Errata…", "19…", "20…", "21…", "22–23…" | "15. Base VinDr-Mammo • 16. Implementação, Adaptações e Protocolo WSOD • 17. Tabela 1 • 18. Tabela 2 • 19. Figura 4 • 20. TPR × FPPI • 21–22. Conclusões e Encerramento" |
| 3 | "resolução nativa de 2944 × 1920" | "imagens redimensionadas para 2944 × 1920" |
| 5 | "gerando alta taxa de FPPI = 1,55" | "medido pelos autores na VinDr: FPPI = 1,55 no GMIC com CAM" |
| 6 | XGrad "foca nos K=6 patches reais sem ruído"; Grad-CAM++ "garantindo IoU ≥ 0,3"; "Eleva a sensibilidade (TPR = 0,70)" | XGrad: "menos falsos positivos na escolha dos patches"; Grad-CAM++: "regiões maiores, que cobrem mais da massa"; "TPR praticamente igual (0,69 → 0,70) e FPPI −43,2%" |
| 9 | "GAP … ŷ_global = σ(w_gᵀ·h_global)" | "Saliência 1×1 + sigmoide; ŷ_global = média das top-2% posições (h_global por GAP vai para a fusão)" |
| 10 | "Dropout(0,5)"; "L_reg(A^c) = ‖A^c‖₁" | "Dropout(0,3)" (valor do código); "L1 sobre o mapa de saliência global"; acrescentar "(máximo entre patches: simplificação nossa; o GMIC usa atenção)" |
| 11 | "pesos estáticos da camada FC final após o GAP… espalha ativação" | "pesos fixos da camada que gera o escore (no GMIC, conv 1×1); segundo o artigo, gera regiões maiores" |
| 12 | Grad-CAM "sub-segmenta o miolo"; Grad-CAM++ "captura toda a extensão"; XGrad "suprime picos falsos"; Layer-CAM "amplifica ruídos de textura" | Grad-CAM "regiões menores"; Grad-CAM++ "regiões maiores"; XGrad "menor FPPI no artigo"; Layer-CAM "maior FPPI (4,19)" |
| 13 | XGrad "axiomas concentram energia no centro verdadeiro"; "Por que não treinar com Grad-CAM++? Derivadas… pesos iniciais instáveis…" | XGrad "menos falsos positivos → patches na lesão"; "Treinar com Grad-CAM++ foi instável (TPR 0,13 com Grad-CAM/XGrad no teste); o artigo não explica a causa" |
| 15 | "consenso de 3 radiologistas"; "Treinamento: 2.252 (1.126+1.126). Teste: 548 (274+274)" | "anotados por radiologistas"; "Treino: 1.978 (989 + 989). Teste: 474 (237 + 237)" |
| 16 | "Engenharia de Reprodução… 6 passos de 1 imagem… GPUs de 8 GB"; "Adam, LR ≈ 2×10⁻⁵… 30 épocas"; "τ = 0,25 → Componentes Conexos" | "AMP FP16 + acumulação (2 imagens × 3 passos = lote 6)"; "AdamW, LR 10⁻⁴, 50 épocas, β = 3,26"; "τ varrido de 0,1 a 0,9 (maior TPR, como no artigo) → contornos (OpenCV)"; novo tópico: "Sem treino na VinDr: código verificado em imagens sintéticas; números a seguir são do artigo"; legenda da figura: "imagem sintética (modo de verificação)" |
| 17 | "548 mamografias (274 vs. 274)"; "e última coluna = 88,52%" | "474 mamografias (237 vs. 237)"; remover a menção à última coluna |
| 18 | "Combinação Campeã… elevando a sensibilidade para 70%" | "Combinação destacada pelos autores: 0,70@0,88 — TPR praticamente igual (0,69 → 0,70) e FPPI −43,2%" |
| 19 | "(modelo treinado com XGrad-CAM)"; Grad-CAM/XGrad "caixa menor (IoU < 0,3)"; Grad-CAM++ "alinhando…"; Layer-CAM "hiper-fragmentação" | "Todos encontram a lesão; CAM gera área maior; Grad-CAM pode ficar menor que lesões grandes; Grad-CAM, Grad-CAM++ e XGrad-CAM ficam parecidos nessas imagens — a diferença aparece na Tabela 2" (é o que o artigo diz) |
| 20 | "Zona Clínica Ideal … define o regime clinicamente aceitável" | "Região verde: critério adotado pelo grupo (TPR ≥ 0,70 e FPPI < 1)" |
| 21 | "Validação… Confirmou-se… supera"; "Ganho Clínico Comprovado… Aumento da sensibilidade"; "Reprodução em PyTorch e Auditoria Matemática" | "Segundo o artigo, XGrad-CAM → Grad-CAM++ foi a melhor combinação"; "FPPI 1,55 → 0,88 (−43,2%) com TPR ~0,70; AUC 87,22%"; "Reimplementação em PyTorch (AMP + acumulação), verificada em dados sintéticos; próximo passo: treinar na VinDr" |


Fontes conferidas: `src/` (todo o código), `docs/relatorio_sbc/main.tex`, `generate_figures.py`, os 3 roteiros `.tex`, `slide/slides.md` e o texto do artigo original (`docs/artigos/artigo txt/artigo_gmic_text_clean.txt`).
A errata da Tabela 1 (FNR × TNR) foi ignorada como critério de correção, mas os lugares onde ela ainda aparece estão listados (seção E) para remoção.

Legenda: **C** = crítico (integridade/afirmação falsa), **A** = erro factual ou inconsistência, **M** = desvio de implementação, **B** = estilo/menor.

---

## 0. Bloqueio: o link do Canva é de outra apresentação

O design `DAHaQjBHidE` ("Apresentacao_Artigos_Visao_Computacional.pdf", 28 páginas) é a apresentação de **ViT com patches dinâmicos + CNN de tumor cerebral** (trabalho anterior), não a do GMIC. Os slides do trabalho 3 no Canva não foram revisados. Usei `slide/slides.md` e os roteiros como referência.
**Proposta:** mandar o link certo (o deck de 23 slides citado nos roteiros) para eu revisar o texto real.

---

## A. Integridade dos resultados (o mais grave)

| # | Sev. | Onde | Problema | Proposta |
|---|---|---|---|---|
| A1 | C | `test.py:220-262`, `metrics.py:236-252`, `results/relatorio_avaliacao_tabelas.txt` | Sem base real + checkpoint, o `test.py` roda 2 imagens sintéticas e **imprime os números do artigo original** como se fossem resultado. Mesmo no modo real, `format_table_2` preenche as 10 células que não foram medidas com os números do artigo, sem marcar. O arquivo de resultados versionado é cópia do artigo. | Modo sintético imprime "N/A — sem execução real" (ou uma tabela "Valores do artigo original", com esse título). Remover os `default_map` de `format_table_1/2`. Renomear o .txt atual para `valores_artigo_original.txt`. |
| A2 | C | `train.py:190-208` | Em modo sintético, as épocas 2..50 **inventam** perda e métricas que convergem exatamente para 80,12% / 87,22% (valores do artigo) e o log diz "TREINAMENTO CONCLUÍDO COM SUCESSO! Melhor AUC". Isso é a "simulação" que você mencionou, mas **nenhum roteiro, slide ou o artigo diz isso**. | Apagar a curva fabricada: em modo sintético, rodar 1 passo de verificação e encerrar com aviso "verificação estrutural, sem métricas". |
| A3 | C | `main.tex` resumo (l.38, 42), intro (l.62), Tab. 1 (l.222), conclusões (l.319-321); roteiro Marcos slides 16 e 22; roteiro Walison slide 01 | Texto afirma que "os resultados confirmam empiricamente", "validamos a hipótese", "nossa reprodução" com 80,12% / 0,70@0,88. Não houve treino na VinDr-Mammo (não há base, checkpoint nem log real no repositório). | Reescrever como: "reimplementação do pipeline, verificada estruturalmente em dados sintéticos; os números das Tabelas 1 e 2 são os reportados por Sampaio e Cordeiro". Se vocês rodaram de fato em algum lugar, me passem os logs que eu corrijo para os números reais. |
| A4 | C | `main.tex:223-224`; `slides.md` slide 14 | Linhas "Apenas Módulo Global" (76,45/82,10/...) e "Apenas Módulo Local" (69,30/74,80/...) **não existem no artigo original nem são geradas pelo código**. Números sem origem. | Remover as duas linhas e o parágrafo "superando modelos que usam visão global ou local isolados". |
| A5 | C | `main.tex` Fig. 2 e Fig. 3; `slides.md` slides 10 e 16; roteiro Marcos slide 16 ("saída real do nosso pipeline") | `fig2_vindr_projections.png` e `fig3_cam_comparison.png` são **fantomas sintéticos** (`make_mammogram_phantom`), mas as legendas dizem "incidências conforme protocolo VinDr-Mammo", "casos de teste", "BI-RADS 4/5". A imagem do slide 16 vem do `test.py` em imagem sintética com pesos aleatórios. | Ou trocar pelas Figuras 3 e 4 do artigo original (citando a fonte), ou manter e escrever na legenda "ilustração sintética, não é exame real". |
| A6 | A | `main.tex:270` | "IoU ≥ 0,45" para o par XGrad/Grad-CAM++: valor não medido em lugar nenhum. | Remover o número. |
| A7 | A | `main.tex:181,185`; `slides.md` slide 12 | "> 18 GB de VRAM" e "economia de 45% de VRAM" não foram medidos. | Remover os números ou dizer "estimativa". |

## B. Implementação (`src/`), considerando as adaptações locais

Adaptações aceitas como legítimas (manter, só documentar certo): AMP FP16 + `GradScaler`, acumulação de gradiente (2 × 3 = 6), leitura do DICOM em `float32`, `num_workers=0` no Windows, fallback sintético **desde que rotulado**.

| # | Sev. | Onde | Problema | Proposta |
|---|---|---|---|---|
| B1 | C | `losses.py:56-63` + `cam_manager.py:170-200` | Para CAMs de gradiente (XGrad-CAM, Grad-CAM++, ...), o mapa é calculado sobre `feat_base.detach()` com pesos sem grafo. A regularização L1 vira **constante sem gradiente**: no treino com XGrad-CAM (o "campeão"), β = 3,26 não tem efeito nenhum. | Aplicar o L1 sempre no CAM nativo diferenciável (`fc_global` × `feat_map`) e usar o `train_cam` só para escolher os patches. Mudança de ~5 linhas em `gmic.py`. |
| B2 | C | `cam_manager.py:127-218` | Os 5 CAMs **não são os métodos canônicos**: máscara de fundo, "prior de densidade" `x^2.2` multiplicando as features, pesos em módulo `|w|`, suavização 5×5 no CAM, expoentes ad hoc (`**1.4` no Grad-CAM, `**1.15` no XGrad-CAM), escore falso `exp(sigmoid(linear + 0,5·logsumexp))` para derivar, e Layer-CAM somando média da `layer3` (sem gradiente). Parecem ajustes para os mapas "parecerem" com a descrição do artigo. O artigo e os slides mostram as equações canônicas. | Opção 1 (recomendo): usar a `pytorch-grad-cam` que já está no `requirements.txt` (hoje nunca é chamada, porque `feat_map` sempre é passado em `cam_manager.py:99`) e apagar as heurísticas. Opção 2: manter e documentar cada heurística no artigo como desvio. |
| B3 | M | `train.py:167`, `config.py`, artigo original §3.4 | O artigo original usa **pesos pré-treinados na NYU** e o código dos autores; aqui o treino é do zero, com AdamW lr 1e-4 e weight decay 1e-5. Não está documentado como desvio. | Acrescentar uma tabela "Desvios em relação ao artigo" no relatório e no slide 16. |
| B4 | M | `backbones.py`, `gmic.py` | Simplificações do GMIC não declaradas: ramo global com GAP + linear (o GMIC de Shen usa mapa de saliência 1×1 + pooling top-t%), MIL por max-pooling (o GMIC usa atenção com portão), fusão MLP 1024→256→1 com dropout. *A confirmar no paper de Shen / repositório nyukat/GMIC antes de escrever.* | Declarar como simplificação na mesma tabela de desvios. |
| B5 | A | `main.tex:186-189`; roteiro Marcos slide 16 ("matematicamente idêntico") | A acumulação **não é exatamente** igual a batch 6: o BatchNorm calcula estatísticas com 2 imagens. | Trocar "≡ exatamente" por "≈ (exceto estatísticas do BatchNorm)". |
| B6 | A | `test.py:219` | No modo real, o resultado sempre vai para a linha "GMIC (XGradCAM)", qualquer que seja o CAM do checkpoint. | Ler `ckpt['train_cam']` e montar a chave com ele. |
| B7 | M | `test.py:132`, `metrics.py:144-184` | O limiar τ é escolhido pelo maior TPR **no próprio conjunto de teste**. O artigo diz "foram considerados os maiores valores de TPR", então é fiel ao artigo, mas é otimista. | Manter e citar isso como limitação no relatório (1 frase). |
| B8 | M | `vindr_mammo.py:189-193` | Se o CSV existe mas a imagem não, entra um fantoma sintético em silêncio e o log diz "VinDr-Mammo Real". | Lançar erro (`FileNotFoundError`) quando o CSV é real. |
| B9 | B | `gmic.py:62-63` | O centro do patch usa o canto da célula do CAM (`cy/H·H_img`), deslocando ~16 px. | `(cy + 0.5)`. Opcional. |
| B10 | B | `README.md:96-97` vs `test.py` | README diz `--cam_thresh 0.3`, mas o teste real faz varredura 0,1–0,9 e ignora esse argumento na métrica. | Ajustar o README. |

## C. Artigo SBC (`main.tex`) — além do que já está em A e B

| # | Sev. | Linha | Problema | Proposta |
|---|---|---|---|---|
| C1 | A | 24, 30 | Autor "Grupo 4" e e-mail `grupo4.visao@ufpi.edu.br` (provavelmente inexistente). | Nomes dos 3 integrantes e e-mails reais. |
| C2 | A | 175 | Diz "rotações ±5°"; o código faz flip + `RandomResizedCrop` (sem rotação), e o artigo original fala em flip, random crop e normalização. | Trocar por "flip horizontal, recorte aleatório redimensionado e normalização". |
| C3 | A | 52, 54, 56 | Números sem fonte: 15,5% dos óbitos, sobrevida >90% / <30%, "até 30% passam despercebidas", "menos de 1% das bases têm coordenadas". | Citar fonte para cada um ou remover. |
| C4 | A | 255, 319-321 | "campeã absoluta", "plenamente validada", "atenua fortemente": o ganho de TPR é 0,69→0,70 (~2 imagens em 237), sem teste estatístico, uma execução. | Tom neutro: "reduziu o FPPI de 1,55 para 0,88 com TPR semelhante (0,69→0,70)". |
| C5 | B | 113, 290 | Afirmações causais sem evidência ("β=0 inviabilizaria a convergência", "XGrad-CAM garante que os 6 patches contenham estritamente tecido tumoral"). | Escrever como hipótese ("os autores sugerem que..."). |
| C6 | B | geral | Vocabulário inflado típico de texto gerado ("fulcral", "sinérgica", "elegante", "sagrou-se", "harmonizar"). Banca percebe. | Passada de revisão de estilo (skill `revisor-corretor-texto-ptbr`) depois das correções de conteúdo. |
| C7 | B | Fig. 4 | O gráfico FROC usa os números do artigo; a legenda diz "no conjunto de teste VinDr" como se fosse medição de vocês. | Legenda: "dados da Tabela 2 de Sampaio e Cordeiro (2022)". |

## D. Roteiros de fala

**Walison (slides 01–06)**
- D1 (A) Slide 03: "resolução nativa de 2944×1920". Não é nativa: as imagens foram **redimensionadas** para isso. → "redimensionadas para 2944×1920".
- D2 (A) Slide 06 e arguição 3: "elevou o TPR para 70%" passa a ideia de grande ganho. → "manteve o TPR (0,69→0,70) e reduziu o FPPI em 43,2%".
- D3 (B) Slide 05: "GMIC original gerava FPPI 1,55": esse número foi medido por Sampaio e Cordeiro na VinDr, não por Shen. → "o baseline GMIC com CAM, medido pelos autores na VinDr, teve FPPI 1,55".

**Hermeson (slides 07–13)**
- D4 (A) Slide 09: "ResNet-22 com 512 canais, mapa 92×60". É o que **o código de vocês** faz; o GMIC original (a confirmar) gera mapa menor. → dizer "na nossa implementação".
- D5 (A) Slide 10: "Max-Pooling ... fusão 1024→256 ReLU Dropout" é a versão simplificada de vocês; falar como tal (ver B4).
- D6 (A) Slide 13: "por que não treinar com Grad-CAM++? pesos instáveis geram mapas caóticos". Não está no artigo; o artigo diz só que no treino importa ter menos falso positivo. → apresentar como hipótese do grupo ou trocar pela explicação do artigo.
- D7 (B) Slides 12/13: "XGrad-CAM suprime ruído do parênquima e crava os patches na lesão" é afirmação forte demais. → "tende a gerar mapas mais concentrados".

**Marcos (slides 14–23)**
- D8 (A) Slide 15: **números errados**: "2.252 treino (1.126/1.126) e 548 teste (274/274)". O artigo original, o `main.tex` e o `slides.md` dizem **1.978 treino (989/989) e 474 teste (237/237)**.
- D9 (A) Slide 16: hiperparâmetros errados: "batch 1 × 6 micro-batches, Adam, lr 2e-5, 30 épocas". O código usa **batch 2 × 3 passos, AdamW, lr 1e-4, 50 épocas** (o artigo original: 50 épocas, batch 6).
- D10 (A) Slide 16: "limiar τ = 0,25" e "`connectedComponentsWithStats`". O código faz **varredura τ ∈ {0,1…0,9}** escolhendo o maior TPR e usa `findContours`.
- D11 (A) Slide 16: "8 GB de VRAM" — nenhum lugar do código/relatório registra a GPU usada. Confirmar ou remover.
- D12 (C) Slide 16 e 22: "saída real do nosso pipeline", "validamos a hipótese", "entregamos a implementação ... viabilizada para 8 GB" → alinhar com A3/A5.
- D13 (A) Slide 22: "supera significativamente". → "reduz o FPPI mantendo o TPR"; sem teste estatístico não dá para dizer "significativamente".
- D14 (B) Slide 15: "anotados por consenso de três radiologistas" — conferir no paper da VinDr-Mammo antes de falar.
- D15 (B) Slide 21: a "Zona Clínica Ideal" (TPR ≥ 0,70 e FPPI < 1) é critério do grupo, não do artigo. → dizer "critério que adotamos".

**Faltando em todos os roteiros:** nenhum fala das adaptações locais além de AMP/acumulação. Falta 1 slide (ou 1 bloco no slide 16) "O que mudamos e por quê": FP16/AMP, acumulação 2×3, treino do zero (sem pesos NYU), GMIC simplificado, CAMs com ajustes (ou trocados pela biblioteca), modo sintético para verificação sem a base de 20 GB, e que as tabelas mostradas são do artigo.

## E. Remoção da errata (pedido do usuário)

Lugares onde ainda aparece:
- `roteiro_walison.tex:86` (slide 02, "uma errata matemática...")
- `roteiro_marcos.tex:57, 64, 70, 95, 121, 127, 133-153 (slide 18 inteiro), 223, 239-240 (pergunta 1)`
- `main.tex:38, 42, 62, 220-222 (colunas TNR/FNR Real → voltar ao formato do artigo ou só Acc/AUC/TPR), 284, 294-306 (subseção 5.2 inteira)`
- `metrics.py:206-207` (nota técnica impressa na Tabela 1)
- `slides.md:159` e slides 12, 14 ("Tabela 1 Retificada", coluna "FNR Real")
- Renumerar os slides do Marcos (sai o 18; total 22) e a capa do Walison ("Pág. xx/23").

---

## Ordem sugerida de execução (depois da sua aprovação)
1. Código: A1, A2, B1, B6, B8 (pequenos, eu faço direto) + decisão sobre B2 (biblioteca × documentar).
2. Artigo: A3–A7, C1–C5, C7, E; depois C6 (estilo).
3. Roteiros: D1–D15 + bloco de adaptações + E; recompilar os 3 PDFs.
4. Slides no Canva: depois de receber o link certo.
