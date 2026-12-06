"""
Gerenciador Modular de Mapas de Ativação de Classe (CAM) e Desacoplamento Treino/Teste
Métodos Suportados (fórmulas canônicas, calculadas sobre S_g = saída da layer4 global):
1. CAM Clássico (Zhou et al., 2016)
2. Grad-CAM (Selvaraju et al., 2017)
3. Grad-CAM++ (Chattopadhay et al., 2018)
4. XGrad-CAM (Fu et al., 2020)
5. Layer-CAM (Jiang et al., 2021) — aplicado só à última camada (versão de camada única)

O escore derivado é a predição global do GMIC (saliência sigmoide + pooling top-t%).
Os gradientes são tomados em relação a uma cópia de S_g, sem tocar nos .grad dos
parâmetros do modelo (seguro durante a acumulação de gradientes no treino).
"""

import numpy as np
import cv2

try:
    import torch
    import torch.nn.functional as F
except ImportError:
    torch = None
    F = None


class CAMManager:
    """
    Interface única para gerar o mapa de ativação de qualquer um dos 5 métodos.
    O mesmo modelo pode usar um método no treino (seleção de patches) e outro no teste.
    """
    VALID_METHODS = ['cam', 'gradcam', 'gradcam++', 'xgradcam', 'layercam']

    def __init__(self, model, target_layer=None, method_name: str = 'xgradcam', use_cuda: bool = True):
        # target_layer e use_cuda ficam na assinatura por compatibilidade com train.py/test.py;
        # o mapa é sempre calculado sobre S_g (saída da layer4), que o GMIC já entrega.
        self.model = model
        self.method_name = method_name.lower().strip()
        if self.method_name not in self.VALID_METHODS:
            raise ValueError(f"Método de CAM inválido: '{self.method_name}'. Válidos: {self.VALID_METHODS}")

    def __call__(self, input_tensor, feat_map=None):
        """Gera o mapa 2D normalizado em [0, 1], formato [B, 1, Hg, Wg], sem grafo."""
        if torch is None:
            raise ImportError("PyTorch necessário para gerar mapas de ativação.")
        if feat_map is None:
            feat_map, _ = self.model.global_net(input_tensor)

        with torch.enable_grad(), torch.autocast(device_type=feat_map.device.type, enabled=False):
            A = feat_map.detach().float().requires_grad_(True)  # [B, C, H, W]

            if self.method_name == 'cam':
                # Eq. 1 com alpha_k = pesos da convolução 1x1 de saliência
                w = self.model.saliency_conv.weight.float().view(1, -1, 1, 1)
                cam = F.relu(torch.sum(w * A, dim=1, keepdim=True))
                return self._normalize_cam(cam.detach())

            score, _ = self.model.global_score(A)  # [B]
            grads = torch.autograd.grad(score.sum(), A)[0]  # dY/dA_ij^k

        A = A.detach()

        if self.method_name == 'gradcam':
            alpha = grads.mean(dim=[-2, -1], keepdim=True)
            cam = F.relu(torch.sum(alpha * A, dim=1, keepdim=True))

        elif self.method_name == 'gradcam++':
            # Forma fechada do Grad-CAM++ (aproximação exponencial do artigo original)
            g2 = grads ** 2
            g3 = grads ** 3
            sum_A = A.sum(dim=[-2, -1], keepdim=True)
            aij = g2 / (2.0 * g2 + sum_A * g3 + 1e-7)
            aij = torch.where(grads != 0, aij, torch.zeros_like(aij))
            weights = torch.sum(aij * F.relu(grads), dim=[-2, -1], keepdim=True)
            cam = F.relu(torch.sum(weights * A, dim=1, keepdim=True))

        elif self.method_name == 'xgradcam':
            sum_A = A.sum(dim=[-2, -1], keepdim=True) + 1e-7
            alpha = torch.sum((A / sum_A) * grads, dim=[-2, -1], keepdim=True)
            cam = F.relu(torch.sum(alpha * A, dim=1, keepdim=True))

        else:  # layercam
            cam = F.relu(torch.sum(F.relu(grads) * A, dim=1, keepdim=True))

        return self._normalize_cam(cam)

    @staticmethod
    def _normalize_cam(cam_tensor):
        """Normalização Min-Max por amostra para [0, 1] (mapa constante vira zeros)."""
        min_v = torch.amin(cam_tensor, dim=[-2, -1], keepdim=True)
        max_v = torch.amax(cam_tensor, dim=[-2, -1], keepdim=True)
        rng = max_v - min_v
        return torch.where(rng > 1e-12, (cam_tensor - min_v) / rng.clamp(min=1e-12), torch.zeros_like(cam_tensor))


def extract_bounding_boxes_from_cam(
    cam_2d: np.ndarray,
    threshold: float = 0.3,
    min_area: int = 100,
    target_shape: tuple = None
) -> list:
    """
    Binariza o mapa de calor contínuo A^c pelo limiar especificado,
    extrai os componentes conexos e devolve bounding boxes: [xmin, ymin, xmax, ymax].
    Opcionalmente redimensiona para a resolução target_shape (H, W).
    """
    H_cam, W_cam = cam_2d.shape

    # Redimensiona para resolução alvo se solicitado
    if target_shape is not None and (H_cam, W_cam) != target_shape:
        H_target, W_target = target_shape
        cam_resized = cv2.resize(cam_2d, (W_target, H_target), interpolation=cv2.INTER_LINEAR)
    else:
        cam_resized = cam_2d

    # 1. Binarização
    binary_mask = (cam_resized >= threshold).astype(np.uint8) * 255

    # 2. Componentes Conexos via contornos externos
    contours, _ = cv2.findContours(binary_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    pred_boxes = []
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area >= min_area:
            x, y, w, h = cv2.boundingRect(cnt)
            pred_boxes.append([x, y, x + w, y + h])

    return pred_boxes
