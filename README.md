# quitop

> **Autor:** Luiz Fernando P. Quirino
> **Versão:** 0.1.0
> **Licença:** GPL-3.0
> **Plataforma:** Linux (lm-sensors, opcionalmente nvidia-smi)

---

Monitor de temperaturas e uso de CPU e GPU para o terminal. Duas abas com o mesmo layout: painéis por grupo, valor, barra de nível colorida e minigráfico de tendência.

- **Temperaturas:** CPU, GPU, armazenamento (NVMe e SATA), placa-mãe e rede.
- **CPU / GPU:** uso por núcleo, frequência, load, RAM e swap, uso da GPU, VRAM, potência, clock e ventoinha.

---

## Capturas

Aba Temperaturas (a carga na CPU durante a captura mostra a tendência subindo no socket e no VRM):

![Aba Temperaturas](assets/captura-temps.png)

Aba CPU / GPU:

![Aba CPU / GPU](assets/captura-usage.png)

---

## Instalação

Requisitos: Python 3.11+, `lm-sensors` (comando `sensors`). `nvidia-smi` é opcional.

```bash
git clone https://github.com/luizfpq/quitop.git
cd quitop
uv venv && uv pip install -e .
.venv/bin/quitop
```

Com pipx: `pipx install .`

## Uso

```bash
quitop                # atualiza a cada 2 s
quitop -i 1           # intervalo de 1 s
```

| Tecla | Ação |
|-------|------|
| `1` | aba Temperaturas |
| `2` | aba CPU / GPU |
| `p` | pausar e retomar |
| `q` | sair |

Para abrir em uma janela própria: `xterm -e quitop`.

## Como ler a tela

- **Nivel:** barra proporcional ao limite crítico (temperatura) ou a 100% (uso). Verde, amarelo e vermelho.
- **Tendencia:** últimas 30 leituras. Na aba de temperaturas a altura é relativa à janela de cada sensor (uma variação de 1 °C pode parecer grande). Na aba de uso a escala é fixa, de 0 a 100%.
- **Limite:** `alto/crítico` quando o sensor informa. Valores absurdos (acima de 200 °C) são descartados.

## Rótulos para sensores sem nome

Algumas placas expõem sensores genéricos (`temp1`, `temp2`) sem dizer o que medem. Crie `~/.config/quitop/labels.toml` (ou aponte `QUITOP_LABELS`):

```toml
[labels]
"gigabyte_wmi temp5" = { name = "VRM", highlight = true }
"gigabyte_wmi temp3" = "Socket CPU"
```

A chave é `<chip> <label>`, como aparece na tela. Há um exemplo em `examples/labels-gigabyte-q370m.toml`.

Dica para descobrir o que cada sensor mede: rode uma carga pesada na CPU e veja qual sobe primeiro e mais rápido. O VRM acompanha o consumo da CPU e esquenta mais devagar que o sensor do socket. É inferência, não confirmação.

## Limitações

| Item | Situação | Motivo |
|------|----------|--------|
| Ventoinhas (RPM) e tensões da placa | não exibidos | dependem do chip Super I/O estar suportado pelo kernel (`it87`, `nct6775`) |
| Discos SATA | precisam do módulo `drivetemp` | `sudo modprobe drivetemp` (persistir em `/etc/modules-load.d/`) |
| GPU AMD e Intel | só temperatura via `sensors` | uso e potência usam `nvidia-smi` |

## Desenvolvimento

```bash
uv venv && uv pip install -e '.[dev]'
.venv/bin/pytest
```

Estrutura:

```
src/quitop/
  app.py       Textual: abas, atalhos, atualização em thread
  sensors.py   leitura de sensors -j e nvidia-smi (temperaturas)
  usage.py     uso de CPU, RAM e GPU
  render.py    painéis (layout comum às abas)
  model.py     Reading, histórico, cores e barras
  config.py    rótulos opcionais
```

## Changelog

- **0.1.0:** versão inicial com abas Temperaturas e CPU / GPU.
