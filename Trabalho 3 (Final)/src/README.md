# GMIC + CAMs para detecção de massas em mamografia (WSOD)

Trabalho final de Tópicos Especiais em Visão Computacional (UFPI / CSHNB), Prof. Dr. José Denes Lima Araújo.

Grupo 4: Walison Weudes, Hermeson Alves e Marcos Willian.

Reimplementação em PyTorch do artigo *"A Study on Class Activation Map Methods to Detect Masses in Mammography Images using Weakly Supervised Learning"* (Sampaio & Cordeiro, SBC 2022). O modelo é o GMIC (Globally-Aware Multiple Instance Classifier), e o mapa usado para escolher os patches no treino pode ser diferente do mapa usado para localizar as massas no teste. Os métodos de CAM implementados são CAM, Grad-CAM, Grad-CAM++, XGrad-CAM e Layer-CAM.

## Estrutura

```
src/
├── config.py               # hiperparâmetros (resolução, batch, beta = 3.26, limiares)
├── utils.py                # seed, logging, checkpoints e figuras
├── datasets/vindr_mammo.py # leitura DICOM/PNG, augmentations e caixas
├── models/backbones.py     # ResNet-22 (global) e ResNet-18 (local)
├── models/gmic.py          # GMIC: ramo global, recorte de patches, ramo local e fusão
├── models/losses.py        # BCE dos três ramos + regularização L1 (beta)
├── cams/cam_manager.py     # os 5 métodos de CAM
├── evaluation/metrics.py   # acurácia, AUC, TPR, TNR, IoU e FPPI
├── train.py
└── test.py
```

## Instalação

Python 3.10 ou mais novo.

```bash
python -m venv venv
source venv/bin/activate        # Windows: .\venv\Scripts\activate
pip install -r requirements.txt
```

## Dados (VinDr-Mammo)

Por padrão os dados ficam em `data/vindr-mammo/` (dá para mudar em `config.py`):

```
data/vindr-mammo/
├── images/{image_id}.png   (ou .dicom)
├── train_metadata.csv      # 1.978 imagens (989 normais, 989 com massa)
└── test_metadata.csv       # 474 imagens (237 normais, 237 com massa)
```

Colunas do CSV: `image_id`, `label` (0 = normal, 1 = massa) e `boxes` (`[[xmin, ymin, xmax, ymax], ...]`).

As caixas só são lidas no `test.py`, para calcular o IoU. No treino o modelo vê apenas o rótulo da imagem.

## Treino

```bash
python train.py --train_cam xgradcam --epochs 50 --batch_size 2 --accum_steps 3 \
    --lr 0.0001 --beta 3.26 --amp --save_dir checkpoints
```

`--train_cam` aceita `cam`, `gradcam`, `gradcam++`, `xgradcam` e `layercam`. Batch 2 com 3 passos de acumulação dá um batch efetivo de 6, como no artigo. O `--amp` usa precisão mista para caber na memória da GPU.

## Teste

Um método de CAM no teste:

```bash
python test.py --checkpoint checkpoints/best_model.pth --test_cam gradcam++ \
    --iou_thresh 0.3 --cam_thresh 0.3 --save_heatmaps --output_dir results
```

Todos os métodos de uma vez (`--test_cam all`):

```bash
python test.py --checkpoint checkpoints/best_model.pth --test_cam all --output_dir results
```

O resultado sai no terminal e em `results/relatorio_avaliacao_tabelas.txt`. Cada checkpoint preenche só a linha da Tabela 2 correspondente ao CAM usado no treino. Para a tabela completa, treine um checkpoint por CAM (`cam`, `gradcam++`, `xgradcam`) e teste cada um.

O TPR@FPPI testa os limiares τ de 0,1 a 0,9 (`config.eval.cam_thresholds`) e reporta o de maior TPR, como no artigo. Como τ é escolhido no próprio conjunto de teste, o valor fica otimista. O `--cam_thresh` só muda as figuras salvas.

`results/valores_artigo_original.txt` tem os números publicados no artigo, só para comparação. Não foram gerados por este código.

## Rodando sem a base

Se `data/vindr-mammo/train_metadata.csv` não existir, os scripts usam 10 imagens sintéticas só para checar se o código roda: o `train.py` faz um passo de treino e para, e o `test.py` processa 2 imagens por CAM e salva as figuras, sem gerar tabela. Esses números não valem como resultado.

## Diferenças em relação ao artigo

| Item | Artigo | Aqui |
|---|---|---|
| Pesos iniciais | GMIC pré-treinado (NYU) | treino do zero |
| Código | repositório oficial do GMIC | reimplementação própria |
| Batch 6 | batch físico 6 | 2 × 3 passos de acumulação (o BatchNorm vê 2 imagens) |
| Precisão | FP32 | AMP (FP16) |
| Otimizador | configuração do GMIC | AdamW, lr 1e-4, weight decay 1e-5, 50 épocas |
| Agregação local | atenção com portão | max-pooling entre os 6 patches |
| Fusão | FC + sigmoide | MLP 1024→256→1 com dropout |
| Ramo global | saliência 1×1 + top-t% | igual (t = 2%) |
| Layer-CAM | várias camadas | só a layer4 |
