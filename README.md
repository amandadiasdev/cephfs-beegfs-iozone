# CephFS, BeeGFS e IOZone

![Capa com o gráfico de vazão de EXT4 e NTFS](figuras/capa.png)

**Trabalho de disciplina** de Sistemas Operacionais (AL0071), na Unipampa, Campus Alegrete, novembro de 2026. Feito por Amanda Dias de Souza e Rafaela de Menezes, com o professor Claudio Schepke.

A Parte 1 compara dois sistemas de arquivos distribuídos, CephFS e BeeGFS. A Parte 2 mede a velocidade de EXT4 e NTFS com o IOZone, uma ferramenta que testa leitura e escrita em disco.

[Abrir a página de estudo](https://amandadiasdev.github.io/cephfs-beegfs-iozone/estudo-apresentacao.html)

## Resultados da Parte 2

Média e desvio padrão de três repetições, em MB/s, com um arquivo de 8 GB.

| Teste                              | EXT4       | NTFS      |
| ---------------------------------- | ---------- | --------- |
| Escrita sequencial, blocos de 1 MB | 347 ± 22   | 75 ± 17   |
| Leitura sequencial, blocos de 1 MB | 1500 ± 387 | 1794 ± 12 |
| Escrita aleatória, blocos de 4 KB  | 237 ± 15   | 59 ± 18   |
| Leitura aleatória, blocos de 4 KB  | 45 ± 3     | 26 ± 4    |

O EXT4 gravou 4,6 vezes mais rápido no teste sequencial e 4,0 vezes no aleatório. Na leitura sequencial, a diferença cabe na variação do EXT4 e não indica um vencedor.

Os testes rodaram em um só notebook (Ryzen 5 5500U, 6,6 GB de RAM, SSD NVMe), em discos virtuais. O NTFS usou o `ntfs-3g`, que roda fora do kernel do Linux, então os números não representam o driver do Windows.

## Comparação da Parte 1

![Como o CephFS e o BeeGFS guardam cópias dos dados](figuras/fig4-replicacao.png)

O texto completo está em [`entrega/Parte 1 - CephFS e BeeGFS.pdf`](<entrega/Parte 1 - CephFS e BeeGFS.pdf>).

## Como repetir os testes

Requer Linux com IOZone, `ntfs-3g`, Python e Matplotlib. O script pede permissão de administrador porque cria e monta dois discos virtuais.

```bash
sudo bash parte2/rodar_iozone.sh
python parte2/graficos.py
sudo bash parte2/rodar_iozone.sh limpar
```

O segundo comando calcula as médias e gera o gráfico. O terceiro apaga os discos virtuais.

## Estrutura

| Caminho                    | Conteúdo                                                |
| -------------------------- | ------------------------------------------------------- |
| `entrega/`                 | Texto da Parte 1, relatório da Parte 2 e slides, em PDF |
| `figuras/`                 | Figuras do texto, dos slides e deste README             |
| `parte2/`                  | Scripts de teste e de gráfico                           |
| `parte2/resultados/`       | Saída bruta do IOZone e `resumo.csv` com as médias      |
| `estudo-apresentacao.html` | Página de estudo, que também abre sem internet          |
