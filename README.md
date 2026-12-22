# quitop

Monitor de terminal que junta temperaturas e uso de CPU e GPU numa tela só. Fiz porque o `sensors` solto não mostra tendência e o btop não cobre disco, placa-mãe e GPU juntos.

São duas abas. A primeira lista as temperaturas (CPU, GPU, NVMe e SATA, placa-mãe, wifi). A segunda mostra uso por thread, frequência, RAM, swap e a GPU (uso, VRAM, potência, clock, ventoinha).

![Aba Temperaturas](assets/captura-temps.png)

![Aba CPU / GPU](assets/captura-usage.png)

## Instalação

Precisa de Python 3.11+ e do `lm-sensors`. O `nvidia-smi` é opcional, só para os dados da GPU.

```bash
git clone https://github.com/luizfpq/quitop.git
cd quitop
uv venv && uv pip install -e .
.venv/bin/quitop
```

Com pipx também vai: `pipx install .`

## Uso

```bash
quitop          # atualiza a cada 2 s
quitop -i 1     # a cada 1 s
```

Teclas: `1` e `2` trocam de aba, `p` pausa, `q` sai. Para abrir numa janela própria, `xterm -e quitop`.

## Lendo a tela

A barra de nível é proporcional ao limite crítico (temperatura) ou a 100% (uso). Fica verde, amarela ou vermelha.

A tendência mostra as últimas 30 leituras. Nas temperaturas a escala é a da própria janela do sensor, então 1 °C de variação pode parecer um salto. No uso a escala é fixa, 0 a 100%.

O limite vem do próprio sensor, no formato alto/crítico. Valores acima de 200 °C são descartados, porque alguns NVMe reportam lixo ali.

## Sensores sem nome

Algumas placas expõem `temp1`, `temp2` e não dizem o que cada um mede. Dá para nomear em `~/.config/quitop/labels.toml` (ou apontar outro arquivo com `QUITOP_LABELS`):

```toml
[labels]
"gigabyte_wmi temp5" = { name = "VRM", highlight = true }
"gigabyte_wmi temp3" = "Socket CPU"
```

A chave é o chip e o label, como aparecem na tela. Tem um exemplo da minha placa em `examples/`.

Para descobrir qual é qual, rode uma carga pesada na CPU e veja quem sobe primeiro. O sensor do socket acompanha a CPU na hora. O VRM sobe mais devagar, mas continua subindo. É inferência, não garantia.

## O que não funciona

Ventoinhas (RPM) e tensões da placa não aparecem. Elas dependem do chip Super I/O ser reconhecido pelo kernel (`it87` ou `nct6775`), e na minha placa não é. Se a sua for suportada, o `sensors` já mostra e dá para estender.

Discos SATA só aparecem com o módulo `drivetemp` carregado (`sudo modprobe drivetemp`, e um arquivo em `/etc/modules-load.d/` para persistir).

Em GPU AMD ou Intel só a temperatura vem, via `sensors`. Uso e potência usam o `nvidia-smi`.

## Desenvolvimento

```bash
uv venv && uv pip install -e '.[dev]'
.venv/bin/pytest
```

O código está em `src/quitop/`: `app.py` (Textual), `sensors.py` e `usage.py` (coleta), `render.py` (painéis), `model.py` (leituras e histórico) e `config.py` (rótulos).
