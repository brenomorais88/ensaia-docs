#!/usr/bin/env python3
"""
Gera os diagramas de infraestrutura AWS do Ensa.ia como SVG autocontido, usando os
ícones oficiais da AWS (Architecture Icons, pacote de 2026-07-31) que estão em
docs/assets/aws/.

Uso:
    python3 tools/gerar-diagramas-aws.py

Saída (commitada, para o site e o GitHub renderizarem sem build extra):
    docs/assets/diagramas/aws-hml.svg
    docs/assets/diagramas/aws-planejado.svg

Cada ícone é embutido como data URI (base64) para que o SVG funcione dentro de <img>
sem carregar arquivos externos e sem colisão de ids entre ícones.

Os ícones da AWS não devem ser alterados (termos de uso em
https://aws.amazon.com/architecture/icons/). Este script só os posiciona e redimensiona.
"""

from __future__ import annotations

import base64
from pathlib import Path
from xml.sax.saxutils import escape

RAIZ = Path(__file__).resolve().parent.parent
ICONES = RAIZ / "docs" / "assets" / "aws"
SAIDA = RAIZ / "docs" / "assets" / "diagramas"

# Cores das convenções de grupo da AWS.
COR_TEXTO = "#232F3E"
COR_SUB = "#5F6B7A"
COR_LINHA = "#232F3E"
COR_CLOUD = "#232F3E"
COR_REGION = "#00A4A6"
COR_VPC = "#8C4FFF"
COR_SUBNET = "#7AA116"
COR_EC2 = "#ED7100"
COR_EXT = "#6B7280"
COR_DOCKER = "#2496ED"
FONTE = "Helvetica, Arial, sans-serif"


class Diagrama:
    def __init__(self, largura: int, altura: int, titulo: str, subtitulo: str):
        self.w, self.h = largura, altura
        self.partes: list[str] = []
        self.defs: list[str] = []
        self._rect(0, 0, largura, altura, fill="#FFFFFF", stroke="#D5DBDB", rx=10)
        self.texto(24, 34, [titulo], tam=19, peso="700")
        self.texto(24, 54, [subtitulo], tam=11, cor=COR_SUB)

    # ---------- primitivas ----------
    def _rect(self, x, y, w, h, fill="none", stroke="none", rx=0, dash=None, sw=1.5):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.partes.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}"{d}/>'
        )

    def texto(self, x, y, linhas, tam=13, peso="400", cor=COR_TEXTO, ancora="start", entre=None):
        entre = entre or tam + 3
        tspans = []
        for i, linha in enumerate(linhas):
            dy = 0 if i == 0 else entre
            tspans.append(f'<tspan x="{x}" dy="{dy}">{escape(linha)}</tspan>')
        self.partes.append(
            f'<text x="{x}" y="{y}" font-family="{FONTE}" font-size="{tam}" font-weight="{peso}" '
            f'fill="{cor}" text-anchor="{ancora}">{"".join(tspans)}</text>'
        )

    def icone(self, nome: str, x: float, y: float, tam: int = 56):
        dados = (ICONES / f"{nome}.svg").read_bytes()
        b64 = base64.b64encode(dados).decode("ascii")
        self.partes.append(
            f'<image x="{x}" y="{y}" width="{tam}" height="{tam}" '
            f'href="data:image/svg+xml;base64,{b64}"/>'
        )

    def servico(self, nome, cx, y, rotulo, sub=None, tam=56, largura_rot=None):
        """Ícone centralizado em cx, com rótulo (negrito) e sublinhas abaixo."""
        self.icone(nome, cx - tam / 2, y, tam)
        ty = y + tam + 16
        self.texto(cx, ty, [rotulo], tam=12, peso="700", ancora="middle")
        if sub:
            self.texto(cx, ty + 15, sub, tam=11, cor=COR_SUB, ancora="middle", entre=13)

    def grupo(self, nome_icone, x, y, w, h, cor, rotulo, dash=None, fill="none"):
        self._rect(x, y, w, h, fill=fill, stroke=cor, dash=dash, sw=1.6)
        self.icone(nome_icone, x, y, 32)
        self.texto(x + 40, y + 21, [rotulo], tam=12, peso="700")

    def caixa(self, x, y, w, h, linhas, cor=COR_EXT, fill="#F8F9FA", dash=None, titulo_cor=COR_TEXTO):
        self._rect(x, y, w, h, fill=fill, stroke=cor, rx=6, dash=dash, sw=1.5)
        self.texto(x + 12, y + 22, [linhas[0]], tam=13, peso="700", cor=titulo_cor)
        if len(linhas) > 1:
            self.texto(x + 12, y + 40, linhas[1:], tam=11, cor=COR_SUB, entre=14)

    def seta(self, pontos, numero=None, rotulo=None, tracejada=False, dupla=False, cor=COR_LINHA,
             pos_numero=None):
        pts = " ".join(f"{px},{py}" for px, py in pontos)
        dash = ' stroke-dasharray="6 4"' if tracejada else ""
        ms = ' marker-start="url(#ponta-i)"' if dupla else ""
        self.partes.append(
            f'<polyline points="{pts}" fill="none" stroke="{cor}" stroke-width="1.8"{dash}'
            f'{ms} marker-end="url(#ponta)"/>'
        )
        if numero is not None:
            nx, ny = pos_numero or pontos[len(pontos) // 2 - 1 if len(pontos) > 2 else 0]
            if pos_numero is None:
                (x1, y1), (x2, y2) = pontos[0], pontos[1]
                nx, ny = (x1 + x2) / 2, (y1 + y2) / 2
            self.partes.append(
                f'<circle cx="{nx}" cy="{ny}" r="9" fill="{COR_TEXTO}"/>'
                f'<text x="{nx}" y="{ny + 4}" font-family="{FONTE}" font-size="11" font-weight="700" '
                f'fill="#FFFFFF" text-anchor="middle">{numero}</text>'
            )
        if rotulo:
            rx, ry = rotulo[0], rotulo[1]
            self.texto(rx, ry, [rotulo[2]], tam=10, cor=COR_SUB, ancora=rotulo[3] if len(rotulo) > 3 else "start")

    def legenda(self, x, y, itens):
        for i, (tracejada, texto) in enumerate(itens):
            yy = y + i * 18
            dash = ' stroke-dasharray="6 4"' if tracejada else ""
            self.partes.append(
                f'<line x1="{x}" y1="{yy}" x2="{x + 34}" y2="{yy}" stroke="{COR_LINHA}" stroke-width="1.8"{dash}/>'
            )
            self.texto(x + 44, yy + 4, [texto], tam=11, cor=COR_SUB)

    def salvar(self, caminho: Path):
        marcadores = (
            f'<marker id="ponta" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
            f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{COR_LINHA}"/></marker>'
            f'<marker id="ponta-i" viewBox="0 0 10 10" refX="1" refY="5" markerWidth="8" markerHeight="8" '
            f'orient="auto-start-reverse"><path d="M10,0 L0,5 L10,10 z" fill="{COR_LINHA}"/></marker>'
        )
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
            f'width="{self.w}" height="{self.h}" role="img">'
            f"<defs>{marcadores}</defs>{''.join(self.partes)}</svg>\n"
        )
        caminho.parent.mkdir(parents=True, exist_ok=True)
        caminho.write_text(svg, encoding="utf-8")
        print(f"gerado {caminho.relative_to(RAIZ)} ({len(svg) // 1024} KB)")


# =====================================================================================
# Diagrama 1: HML hoje
# =====================================================================================
def diagrama_hml() -> Diagrama:
    d = Diagrama(
        1500, 900,
        "Ensa.ia · HML na AWS (estado atual)",
        "Conforme o guia da Fase 8 e o CI/CD, verificado em 2026-10-16. Região e Elastic IP: confirmar no console. "
        "Números ligam o desenho à legenda.",
    )

    # ---- coluna esquerda (fora da AWS) ----
    d.caixa(24, 76, 226, 62, ["Registro.br", "registro de ensaia.ia.br"])
    d.servico("client", 94, 178, "Aluno", ["navegador"], tam=48)
    d.caixa(24, 330, 226, 96, ["Vercel · Front Next.js", "hml.ensaia.ia.br (develop)", "ensaia.ia.br (main)"])
    d.caixa(24, 560, 226, 96, ["GitHub Actions", "build, testes, versão", "deploy por SSH"], cor=COR_DOCKER)
    d.caixa(24, 700, 226, 96, ["GHCR e Docker Hub", "ensaia-ia no GHCR", "ensaia-back no Docker Hub"], cor=COR_DOCKER)

    # ---- AWS Cloud / Região ----
    d.grupo("group-aws-cloud", 300, 70, 830, 810, COR_CLOUD, "AWS Cloud")
    d.grupo("group-region", 320, 110, 790, 750, COR_REGION, "Região sa-east-1 (São Paulo)", dash="6 4")

    d.servico("route53-hosted-zone", 378, 150, "Route 53", ["zona ensaia.ia.br", "api-hml · voz-hml"], tam=48)
    d.servico("iam", 760, 150, "IAM", ["usuário ensaia-ia-voz-service", "polly:SynthesizeSpeech"], tam=48)
    d.servico("polly", 1008, 150, "Amazon Polly", ["voz Camila (pt-BR)"], tam=48)

    d.grupo("group-vpc", 340, 290, 750, 560, COR_VPC, "VPC padrão")
    d.grupo("group-public-subnet", 360, 330, 710, 510, COR_SUBNET, "Sub-rede pública", fill="#F4F9EC")
    d.grupo("group-ec2-instance", 385, 380, 660, 440, COR_EC2, "", dash="6 4")

    d.icone("ec2", 395, 392, 48)
    d.texto(452, 412, ["ensaia-hml-ec2"], tam=13, peso="700")
    d.texto(452, 428, ["t3.micro · Ubuntu · Docker"], tam=11, cor=COR_SUB)
    d.icone("ebs", 395, 446, 30)
    d.texto(432, 466, ["EBS gp3 20 GB"], tam=11, cor=COR_SUB)

    d.icone("firewall", 700, 392, 36)
    d.texto(744, 404, ["Security group"], tam=11, peso="700")
    d.texto(744, 417, ["ensaia-hml-ec2-sg"], tam=11, cor=COR_SUB)
    d.texto(744, 430, ["entrada 22, 80, 443"], tam=11, cor=COR_SUB)
    d.icone("elastic-ip", 900, 392, 36)
    d.texto(944, 404, ["Elastic IP"], tam=11, peso="700")
    d.texto(944, 417, ["recomendado no guia"], tam=11, cor=COR_SUB)
    d.texto(944, 430, ["(confirmar no console)"], tam=11, cor=COR_SUB)

    # Contêineres
    d.caixa(405, 520, 190, 120, ["Nginx + Certbot", "no host", ":80 e :443", "HTTPS e WebSocket"])
    d._rect(635, 480, 410, 270, stroke=COR_DOCKER, dash="3 4", rx=6)
    d.texto(645, 743, ["rede Docker ensaia-hml-net"], tam=11, cor=COR_DOCKER, peso="700")
    d.caixa(650, 500, 200, 90, ["ensaia-api", "Kotlin/Ktor · :8080"])
    d.caixa(650, 630, 200, 100, ["ensaia-ia", "FastAPI · :8081", "256 MB · 0,5 CPU"])
    d.caixa(900, 500, 130, 90, ["Postgres", "ensaia-hml-db", "container"])

    # ---- coluna direita (fora da AWS) ----
    d.caixa(1180, 200, 290, 80, ["Asaas", "assinaturas, checkout, webhook"])
    d.caixa(1180, 320, 290, 70, ["Resend", "e-mail transacional"])
    d.caixa(1180, 520, 290, 80, ["OpenAI", "Whisper (STT) e gpt-5-nano"])
    d.caixa(1180, 640, 290, 70, ["LangSmith", "traces (observabilidade)"])

    # ---- setas (numeração = legenda em docs/01-arquitetura/aws.md) ----
    d.seta([(94, 266), (94, 330)], "1", pos_numero=(94, 298))
    d.seta([(250, 380), (262, 380), (262, 590), (405, 590)], "2", pos_numero=(262, 480))
    d.seta([(138, 202), (275, 202), (275, 545), (405, 545)], "3", pos_numero=(275, 380))
    d.seta([(595, 545), (650, 545)], "4", pos_numero=(622, 545))
    d.seta([(595, 620), (622, 620), (622, 680), (650, 680)], "5", pos_numero=(622, 650))
    d.seta([(850, 545), (900, 545)], "6", pos_numero=(875, 545))
    d.seta([(750, 590), (750, 630)], "7", pos_numero=(750, 610))
    d.seta([(850, 650), (1080, 650), (1080, 178), (1036, 178)], "8", pos_numero=(1080, 420))
    d.seta([(850, 690), (1150, 690), (1150, 560), (1180, 560)], "9", pos_numero=(1000, 690))
    d.seta([(850, 715), (1160, 715), (1160, 675), (1180, 675)], "10", tracejada=True, pos_numero=(1000, 715))
    d.seta([(750, 500), (750, 490), (1140, 490), (1140, 240), (1180, 240)], "11", dupla=True, pos_numero=(950, 490))
    d.seta([(1140, 355), (1180, 355)], None)
    d.seta([(250, 620), (385, 620)], "12", cor=COR_DOCKER, pos_numero=(320, 620))
    d.seta([(385, 745), (250, 745)], "13", cor=COR_DOCKER, pos_numero=(320, 745))
    d.seta([(250, 120), (312, 120), (312, 178), (354, 178)], "14", tracejada=True, pos_numero=(312, 150))
    d.seta([(784, 178), (984, 178)], None, tracejada=True)

    d.legenda(1180, 770, [(False, "Chamada ativa"), (True, "Opcional / observabilidade")])
    return d


# =====================================================================================
# Diagrama 2: planejado (HML pendente + PROD)
# =====================================================================================
def diagrama_planejado() -> Diagrama:
    d = Diagrama(
        1500, 820,
        "Ensa.ia · AWS planejado (ainda não existe)",
        "Itens pendentes de HML (tracejado laranja) e o ambiente de PROD da Fase 9. Nada aqui está implementado.",
    )
    d.grupo("group-aws-cloud", 24, 76, 1452, 710, COR_CLOUD, "AWS Cloud")
    d.grupo("group-region", 44, 116, 1412, 650, COR_REGION, "Região sa-east-1 (São Paulo)", dash="6 4")

    # ---------------- HML: melhorias pendentes ----------------
    d._rect(64, 160, 640, 590, stroke=COR_EC2, dash="6 4", rx=8)
    d.texto(80, 184, ["HML · melhorias pendentes"], tam=14, peso="700", cor=COR_EC2)

    # EventBridge: ícone à esquerda, texto à direita
    d.icone("eventbridge", 84, 215, 52)
    d.texto(146, 234, ["EventBridge Scheduler"], tam=12, peso="700")
    d.texto(146, 249, ["ensaia-hml-start e ensaia-hml-stop"], tam=11, cor=COR_SUB)
    d.texto(146, 262, ["job diário de limpeza de contas"], tam=11, cor=COR_SUB)

    d.servico("budgets", 600, 205, "AWS Budgets", ["alerta de billing (US$ 5)"], tam=52)

    d.grupo("group-ec2-instance", 250, 320, 440, 240, COR_EC2, "", dash="6 4")
    d.icone("ec2", 262, 332, 44)
    d.texto(316, 352, ["ensaia-hml-ec2"], tam=13, peso="700")
    d.texto(316, 368, ["já existe; ganha as ligações abaixo"], tam=11, cor=COR_SUB)
    d.icone("elastic-ip", 640, 332, 36)
    d.texto(630, 384, ["Elastic IP"], tam=11, peso="700", ancora="start")
    d.caixa(272, 400, 180, 60, ["ensaia-api", "POST /internal/cleanup-…"])
    d.caixa(472, 400, 190, 60, ["ensaia-ia", "lê segredos do SSM"])
    d.caixa(272, 480, 390, 60, ["Postgres (container)", "sem backup gerenciado (risco aceito em HML)"])

    d.servico("systems-manager", 200, 600, "Systems Manager",
              ["Parameter Store (SecureString)"], tam=52)
    d.servico("iam", 470, 600, "IAM", ["instance profile da EC2", "ssm:GetParameters"], tam=52)

    d.seta([(110, 270), (110, 340), (250, 340)], "1", tracejada=True, pos_numero=(110, 305))
    d.seta([(330, 252), (362, 252), (362, 400)], "2", tracejada=True, pos_numero=(362, 300))
    d.seta([(330, 560), (330, 580), (200, 580), (200, 600)], "3", tracejada=True, pos_numero=(265, 580))
    d.seta([(470, 600), (470, 560)], "4", tracejada=True, pos_numero=(470, 580))

    # ---------------- PROD ----------------
    d._rect(740, 160, 696, 590, stroke=COR_CLOUD, dash="6 4", rx=8)
    d.texto(756, 184, ["PROD · Fase 9 (nada iniciado)"], tam=14, peso="700")
    d.servico("route53", 1000, 200, "Route 53", ["registros de PROD (a definir)"], tam=52)
    d.grupo("group-vpc", 790, 330, 600, 410, COR_VPC, "VPC")
    d.grupo("group-public-subnet", 810, 370, 560, 160, COR_SUBNET, "Sub-rede pública", fill="#F4F9EC")
    d.icone("ec2", 826, 410, 44)
    d.texto(880, 430, ["EC2 de PROD (separada da de HML)"], tam=12, peso="700")
    d.caixa(826, 460, 160, 56, ["ensaia-api", "Kotlin/Ktor"])
    d.caixa(1000, 460, 160, 56, ["ensaia-ia", "FastAPI"])
    d.icone("firewall", 1320, 380, 30)
    d.texto(1286, 428, ["Security group"], tam=11, peso="700")
    d.grupo("group-private-subnet", 810, 556, 560, 164, "#00A4A6", "Sub-rede privada do banco", fill="#EAF7F7")
    d.servico("rds", 1090, 590, "Amazon RDS", ["PostgreSQL gerenciado", "instância separada da API"], tam=48)

    d.seta([(1000, 300), (1000, 370)], "5", pos_numero=(1000, 335))
    d.seta([(906, 516), (906, 616), (1066, 616)], "6", pos_numero=(906, 538))
    d.seta([(1080, 516), (1080, 560), (1090, 590)], None)

    d.legenda(60, 800, [(True, "Planejado, não implementado")])
    return d


if __name__ == "__main__":
    diagrama_hml().salvar(SAIDA / "aws-hml.svg")
    diagrama_planejado().salvar(SAIDA / "aws-planejado.svg")
