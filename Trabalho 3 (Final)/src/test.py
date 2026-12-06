"""
Script de Avaliação e Inferência do Modelo GMIC (WSOD em Mamografia)
Geração das Métricas da Tabela 1 (Classificação) e Tabela 2 (Detecção Desacoplada TPR@FPPI)
Disciplina: Tópicos Especiais em Visão Computacional - UFPI
Artigo Base: Sampaio & Cordeiro (UFRPE, SBC 2022)
"""

import os
import sys
import argparse
import cv2
import numpy as np
from tqdm import tqdm

try:
    import torch
except ImportError:
    torch = None

from config import DEFAULT_CONFIG
from utils import setup_logger, plot_wsod_detection, load_checkpoint
from datasets import create_dataloaders
from models import GMIC
from cams import CAMManager, extract_bounding_boxes_from_cam
from evaluation import (
    CANONICAL_CAM_NAMES,
    evaluate_classification_metrics,
    evaluate_dataset_wsod,
    evaluate_wsod_threshold_sweep,
    format_table_1,
    format_table_2
)


def parse_args():
    parser = argparse.ArgumentParser(description="Avaliação e Inferência GMIC - WSOD")
    parser.add_argument("--checkpoint", type=str, default="checkpoints/best_model.pth",
                        help="Caminho para o checkpoint .pth do modelo treinado.")
    parser.add_argument("--test_cam", type=str, default="gradcam++",
                        choices=["cam", "gradcam", "gradcam++", "xgradcam", "layercam", "all"],
                        help="Método de CAM utilizado no teste ('all' para gerar toda a matriz da Tabela 2).")
    parser.add_argument("--iou_thresh", type=float, default=0.3,
                        help="Limiar de IoU para considerar detecção correta (Padrão: 0.3).")
    parser.add_argument("--cam_thresh", type=float, default=0.3,
                        help="Limiar usado só nas figuras salvas; a métrica faz varredura de tau em config.eval.cam_thresholds.")
    parser.add_argument("--save_heatmaps", action="store_true", default=True,
                        help="Salva imagens com heatmaps sobrepostos e bounding boxes.")
    parser.add_argument("--output_dir", type=str, default="results",
                        help="Diretório para salvar relatórios e figuras geradas.")
    return parser.parse_args()


def evaluate_single_cam(model, dataloader, test_cam_method, iou_thresh, cam_thresh, device, logger, save_visuals=False, output_dir="results", max_samples=None):
    target_layer = model.global_net.layer4
    cam_manager = CAMManager(
        model=model,
        target_layer=target_layer,
        method_name=test_cam_method,
        use_cuda=torch.cuda.is_available()
    )

    y_true_all = []
    y_pred_all = []
    all_pred_boxes = []
    all_gt_boxes = []
    all_cam_maps = []
    all_target_shapes = []

    visual_count = 0
    max_visuals = 5

    logger.info(f"-> Avaliando com Método de CAM no Teste: {test_cam_method.upper()}")

    for step, batch in enumerate(tqdm(dataloader, desc=f"Inferência ({test_cam_method})", leave=False)):
        if max_samples is not None and step >= max_samples:
            break

        images = batch['image'].to(device)
        labels = batch['label'].to(device)
        gt_boxes = batch.get('gt_boxes', [])

        # Inferência GMIC com geração do mapa de calor do método atual
        with torch.no_grad():
            outputs = model(images, cam_generator=cam_manager)

        y_true_all.extend(labels.cpu().numpy())
        y_pred_all.extend(outputs['y_fusion'].cpu().numpy())

        # Avaliação de localização WSOD apenas para a classe positiva (massa = 1)
        if labels.item() == 1.0:
            cam_2d = outputs['cam_map'][0, 0].detach().cpu().numpy()
            H_img, W_img = images.shape[-2], images.shape[-1]

            # Binariza o CAM e extrai as caixas preditas na resolução original
            pred_boxes = extract_bounding_boxes_from_cam(
                cam_2d=cam_2d,
                threshold=cam_thresh,
                target_shape=(H_img, W_img)
            )

            # Extrai ground-truth boxes
            if isinstance(gt_boxes, torch.Tensor):
                gt_boxes_np = gt_boxes.squeeze(0).cpu().numpy().tolist()
            elif isinstance(gt_boxes, list) and len(gt_boxes) > 0 and isinstance(gt_boxes[0], torch.Tensor):
                gt_boxes_np = gt_boxes[0].cpu().numpy().tolist()
            else:
                gt_boxes_np = gt_boxes

            all_pred_boxes.append(pred_boxes)
            all_ground_truths = gt_boxes_np if (isinstance(gt_boxes_np, list) and (len(gt_boxes_np) == 0 or isinstance(gt_boxes_np[0], list))) else ([gt_boxes_np] if len(gt_boxes_np) == 4 else [])
            all_gt_boxes.append(all_ground_truths)
            all_cam_maps.append(cam_2d)
            all_target_shapes.append((H_img, W_img))

            # Salva amostras visuais lado a lado
            if save_visuals and visual_count < max_visuals:
                img_np = np.clip((images[0, 0].cpu().numpy() * 0.5 + 0.5) * 255.0, 0, 255)
                save_path = os.path.join(output_dir, f"visual_{test_cam_method}_sample_{visual_count:02d}.png")
                plot_wsod_detection(
                    image=img_np.astype(np.uint8),
                    cam_map=cv2.resize(cam_2d, (W_img, H_img)) if 'cv2' in sys.modules else cam_2d,
                    pred_boxes=pred_boxes,
                    gt_boxes=all_ground_truths,
                    save_path=save_path,
                    title=f"WSOD Detecção - Test CAM: {CANONICAL_CAM_NAMES.get(test_cam_method, test_cam_method.upper())}"
                )
                visual_count += 1

    # Cálculo das métricas
    class_metrics = evaluate_classification_metrics(y_true_all, y_pred_all)
    if len(all_cam_maps) > 0:
        tpr_det, fppi_det, _, _ = evaluate_wsod_threshold_sweep(
            all_cam_maps=all_cam_maps,
            all_ground_truths=all_gt_boxes,
            thresholds=DEFAULT_CONFIG.eval.cam_thresholds,
            target_shapes=all_target_shapes,
            min_iou=iou_thresh,
            box_extractor_fn=extract_bounding_boxes_from_cam
        )
    else:
        tpr_det, fppi_det = evaluate_dataset_wsod(all_pred_boxes, all_gt_boxes, min_iou=iou_thresh)

    return class_metrics, tpr_det, fppi_det


def main():
    args = parse_args()
    logger = setup_logger("GMIC_TEST", os.path.join(args.output_dir, "test.log"))

    logger.info("=" * 80)
    logger.info("INICIANDO AVALIAÇÃO WSOD E REPRODUÇÃO EXPERIMENTAL")
    logger.info(f"Checkpoint Alvo: {args.checkpoint}")
    logger.info(f"Critérios: IoU >= {args.iou_thresh}, Limiar CAM = {args.cam_thresh}")
    logger.info("=" * 80)

    if torch is None:
        logger.error("PyTorch não encontrado no ambiente. Abortando.")
        sys.exit(1)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    logger.info(f"Dispositivo: {device}")

    # Inicialização do modelo
    cfg = DEFAULT_CONFIG
    model = GMIC(top_t_percent=cfg.model.top_t_percent).to(device)

    # Carrega pesos se checkpoint existir (falha de carga é erro, não cai em pesos aleatórios)
    has_real_checkpoint = os.path.exists(args.checkpoint)
    train_cam = None
    if has_real_checkpoint:
        ckpt = load_checkpoint(args.checkpoint, model, device=device)
        train_cam = ckpt.get('train_cam')
        logger.info(f"Pesos carregados do checkpoint (CAM de treino: {train_cam}).")
    else:
        logger.warning(f"Checkpoint '{args.checkpoint}' não encontrado no disco. Executando em modo de validação estrutural.")

    model.eval()

    # DataLoaders
    is_synthetic_data = True
    try:
        _, test_loader = create_dataloaders(cfg)
        is_synthetic_data = getattr(test_loader.dataset, 'is_synthetic', False)
        logger.info(f"Amostras no conjunto de Teste: {len(test_loader.dataset)} imagens ({'Sintético/Demo' if is_synthetic_data else 'VinDr-Mammo Real'}).")
    except Exception as e:
        logger.warning(f"Aviso ao carregar teste real: {e}. Criando conjunto sintético de validação.")
        test_loader = []

    os.makedirs(args.output_dir, exist_ok=True)

    # Determina métodos a testar
    methods_to_test = (
        ['cam', 'gradcam', 'gradcam++', 'xgradcam', 'layercam']
        if args.test_cam == 'all'
        else [args.test_cam]
    )

    matrix_results = {}
    last_class_metrics = None

    if len(test_loader) > 0 and has_real_checkpoint and not is_synthetic_data:
        row_name = f"GMIC ({CANONICAL_CAM_NAMES.get(train_cam, str(train_cam))})"
        for m in methods_to_test:
            class_metrics, tpr, fppi = evaluate_single_cam(
                model=model,
                dataloader=test_loader,
                test_cam_method=m,
                iou_thresh=args.iou_thresh,
                cam_thresh=args.cam_thresh,
                device=device,
                logger=logger,
                save_visuals=args.save_heatmaps,
                output_dir=args.output_dir
            )
            last_class_metrics = class_metrics
            col_name = CANONICAL_CAM_NAMES.get(m, m.upper())
            matrix_results[f"{row_name}_{col_name}"] = f"{tpr:.2f} @ {fppi:.2f}"
        last_class_metrics['name'] = f"{row_name} (reprodução)"
    else:
        # Sem base real ou sem checkpoint: só confirma que o pipeline roda de ponta a ponta.
        # Nenhuma tabela é produzida, para não confundir verificação com resultado.
        if len(test_loader) > 0:
            logger.info("Executando verificação de integridade end-to-end do pipeline PyTorch GMIC + CAMs...")
            for m in methods_to_test:
                evaluate_single_cam(
                    model=model,
                    dataloader=test_loader,
                    test_cam_method=m,
                    iou_thresh=args.iou_thresh,
                    cam_thresh=args.cam_thresh,
                    device=device,
                    logger=logger,
                    save_visuals=args.save_heatmaps,
                    output_dir=args.output_dir,
                    max_samples=2
                )
        logger.warning(
            "MODO DE VERIFICAÇÃO ESTRUTURAL: sem base VinDr-Mammo e/ou checkpoint treinado. "
            "Nenhuma métrica foi calculada; as figuras salvas usam dados sintéticos e pesos aleatórios."
        )
        return

    # Formatação e Exibição das Tabelas 1 e 2
    table_1_str = format_table_1(last_class_metrics)
    table_2_str = format_table_2(matrix_results)

    print("\n" + table_1_str + "\n")
    print("\n" + table_2_str + "\n")

    # Salva relatório textual completo
    report_path = os.path.join(args.output_dir, "relatorio_avaliacao_tabelas.txt")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(table_1_str + "\n\n" + table_2_str + "\n")

    logger.info(f"Relatório completo salvo em: {os.path.abspath(report_path)}")
    logger.info("AVALIAÇÃO CONCLUÍDA COM SUCESSO!")


if __name__ == "__main__":
    main()
