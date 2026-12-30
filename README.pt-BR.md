# DSperate-Pi4

*[English](README.md)*

Emulador de Nintendo DS para o **Raspberry Pi 4**: 3D em três vezes a resolução
do DS, texturas ampliadas em até quatro vezes e imagem enviada direto para a
tela (KMS).

É um fork do [DSperate](https://github.com/beebono/DSperate), de beebono,
baseado na **v4.6.0**. O emulador é deles; aqui está o que o Pi 4 precisava.
Tudo o que o original faz está em [README.upstream.md](README.upstream.md), em
inglês.

> [!IMPORTANT]
> Testado em um único Pi 4, **com overclock**: `arm_freq=2100`, `v3d_freq=850`,
> `core_freq=850`. Na velocidade de fábrica, comece com o 3D em 2x e suba a
> partir daí. Testes posteriores no mesmo Pi mostraram que a GPU pode congelar por
> cerca de um segundo a partir de 840 MHz, com mais de uma versão do driver Mesa:
> use **820 ou menos** nos dois, sempre com o mesmo valor.
> Overclock exige boa refrigeração e é por sua conta e risco.

Assim como o original, foi escrito com muita ajuda de IA.

## O que há de novo

| | O que faz | Como desligar |
|---|---|---|
| **3D pela GPU no Pi 4** | O 3D em Vulkan do original não abre no Pi 4. Aqui abre, com um caminho feito para a GPU dele | menu: `GPU 3D` · `gpu3d = false` |
| **3D em até 4x** | Em 3x, os jogos medidos ficaram em 60 fps | menu: `GPU 3D SCALE` · `gpu3d_scale = 1` |
| **Texturas em até 4x** | De qualquer jogo, sem preparar nada. Cada uma é ampliada uma vez e fica na memória | menu: `3D TEXTURES` · `gpu3d_textures = 1` |
| **Filtro 2D** | Alisa o serrilhado do que não é 3D: textos, cenários, personagens. Em tempo real, em qualquer jogo | menu: `FILTER` · `filter_2d = off` |
| **Filtros de tela** | No lugar do filtro 2D, a cara de uma tela: dois LCDs e duas TVs de tela reta. Em todos os layouts | menu: `FILTER` · `filter_2d = off` |
| **Ampliação pelo controlador de vídeo** | A GPU desenha uma imagem menor e o KMS estica até o tamanho da TV | `DS_KMS_SCALE=0` |
| **Cada tela em seu plano do KMS** | Com telas de tamanhos diferentes (`side`, `dominant`, `pip`), a GPU desenha cada uma no tamanho que rende melhor e o KMS põe cada uma no lugar | `DS_KMS_PARTS=0` |
| **Água e vidro escondidos ficam de fora** | O 3D translúcido atrás de algo sólido não vai para a GPU, que faria a conta dele mesmo assim | `DS_LEAN_HIDE=0` |
| **Layout `SIDE`** | Tela principal na altura toda e a outra pequena ao lado, sem cobrir nada | menu: `LAYOUT` · `layout = vertical` |
| **Ajuste por jogo à vista** | O menu diz se cada opção vale para todos os jogos ou só para este, e o botão de cima do controle troca | |
| **Menu em pé** | Com o jogo girado, para quem segura o DS de lado, o menu continua legível | `DS_UI_UPRIGHT=0` |

As chaves ficam em `[video]`, no arquivo `~/.config/dsperate/dsperate.ini`; o
menu muda as mesmas coisas com o jogo aberto. Os nomes em maiúsculas com `=`
são variáveis de ambiente. Para comparar com o código de GPU do original:
`DS_LEAN_V3D=0` (3D) e `DS_PRESENT_V3D=0` (imagem final).

### Texturas em 4x

Desligado à esquerda, 4x à direita. Arbustos, caminho e placas perdem o
serrilhado:

![New Super Mario Bros., o mapa, sem e com texturas em 4x](docs/pi4/textures-off-4x-nsmb.png)

O filtro alisa contornos, não inventa detalhe: grama ou pelo, que são quase só
ruído, mudam pouco. Só o **3D** é ampliado aqui; o resto é do filtro 2D.

### Filtro 2D

Desligado à esquerda, `2D STRONG` à direita. `2D LIGHT` mexe só nas bordas a 45
graus; o custo é o mesmo:

![Sonic Rush e Phantom Hourglass, sem e com o filtro 2D](docs/pi4/filter-2d.png)

Custa até 3,5 ms de GPU por quadro. Desenhos pontilhados, como a grama de
Kirby: Squeak Squad, viram risquinhos: nesses, prefira `OFF`.

### Filtros de tela

Ficam na mesma opção, `FILTER`, e é um ou outro: o padrão da tela é desenhado
sobre os pixels do próprio jogo, sem alisar nada antes.

![Kirby Super Star Ultra sem filtro e com cada um dos quatro](docs/pi4/screen-filters.png)

| Menu | `filter_2d =` | O que é | GPU por quadro, a mais que sem filtro |
|---|---|---|---|
| `LCD GRID` | `lcd_grid` | Uma linha escura em volta de cada pixel | 2,5 ms |
| `DS LITE` | `ds_lite` | Listras vermelhas, verdes e azuis em cada pixel e as cores mais suaves daquela tela | 3,0 ms |
| `CRT PI` | `crt_pi` | Linhas de TV suaves, no estilo do crt-pi, sem o escurecimento dele | 2,0 ms |
| `CRT ULTRA` | `crt_ultra` | Linhas que engrossam com o brilho, máscara de fósforo e um leve halo, no estilo do crt-royale | 2,9 ms |

Medido no mapa de New Super Mario Bros., com 3D em 3x e texturas em
4x: 60 fps com os quatro. Em outros jogos pode chegar a 4 ms. São desenhados
na resolução da própria TV, em todas as linhas dela, e nas duas telas.

Em uma segunda tela pequena, todos menos o `CRT ULTRA` ficam bem mais fracos. O
desenho precisa de pontos da TV: em 1080p, a segunda tela tem menos de dois para
cada pixel do DS no `SIDE`, e dois e meio no `DOMINANT H`. No tamanho original do
DS não cabe desenho nenhum. O `HORIZONTAL` mostra as duas telas iguais.

### Só este jogo ou todos

No pé de cada página do menu está escrito `ALL GAMES` ou `ONLY THIS GAME`, e um
`*` marca as opções que este jogo tem só para si. O botão de cima do controle
(X no teclado do DS) troca uma opção de lado. Uma opção com `*` é sempre mudada
só para o jogo; as outras valem para todos, ou só para ele com
`NEW CHANGES FOR < THIS GAME >` na página `OPTIONS`.

### Polígonos finos em alta resolução

O DS desenha como linha o polígono mais fino que um pixel. Acima de 1x, isso
quebrava rostos feitos de muitos deles. Antes e depois:

![Style Savvy, um rosto antes e depois](docs/pi4/narrow-polygons-style-savvy.png)

Mais imagens em [docs/pi4](docs/pi4/README.md), em inglês.

## Velocidade

Tempo de GPU por quadro, 3D em 3x, saída em 1080p, `timing = exact`. A 60 fps,
cada quadro tem 16,7 ms.

| Cena | Layout | Sem filtro | `CRT ULTRA` |
|---|---|---|---|
| New Super Mario Bros., mapa | `SIDE` | 8,5 ms | 11,4 ms |
| Nintendogs, três cachorros | `SIDE` | 8,9 ms | 12,2 ms |
| Mario Kart DS, corrida | `SIDE` | 7,7 ms | 11,9 ms |
| Style Savvy, título | `VERTICAL` | 8,6 ms | 10,6 ms |

Medido na TV, com texturas em 4x, no Pi 4 com o overclock acima. Todos rodam a
60 fps; de vez em quando um único quadro atrasa, com ou sem filtro (um em 17.700
em cinco minutos do mapa com `CRT ULTRA`). Com o código de GPU do original, fora da
tela, os cachorros levavam 31,1 ms e uma corrida do Mario Kart DS, 22,1 ms.

Um jogo que só desenha 20 ou 30 imagens novas por segundo no DS
continua assim: Animal Crossing: Wild World roda na velocidade certa e desenha 20.

## Instalar

Precisa de um Raspberry Pi OS de 64 bits baseado no **Debian 13** (Lite, ou com
o RetroPie por cima).

```bash
sudo apt install libsdl2-2.0-0 libvulkan1 mesa-vulkan-drivers
```

O RetroAchievements também precisa de `libcurl4t64`.

Baixe o pacote em [releases](https://github.com/JeffQCD/DSperate-Pi4/releases) e:

```bash
tar xf dsperate-pi4-v1.1.1-linux-aarch64.tar.gz
cd dsperate-pi4-v1.1.1-linux-aarch64
mkdir -p ~/.config/dsperate
cp -n dsperate.ini ~/.config/dsperate/
```

Abra a partir de um console (não de dentro de uma área de trabalho):

```bash
./dsperate-kms.sh "/caminho/do/jogo.nds"
```

O seu usuário precisa estar nos grupos `video`, `render` e `input`. Não é
preciso ter arquivos de BIOS. Se algo falhar, o motivo fica em
`/tmp/dsperate-<seu uid>.log`.

### RetroPie

Acrescente em `/opt/retropie/configs/nds/emulators.cfg`, com o seu caminho:

```
dsperate-kms = "/caminho/dsperate-kms.sh %ROM%"
dsperate-kms-vertical = "/caminho/dsperate-kms.sh %ROM% vertical"
default = "dsperate-kms"
```

`vertical` é para jogos em que se segura o DS de lado, como Style Savvy. Se a
imagem sair de cabeça para baixo, ponha `DS_ROTATE=90` na frente do comando.

## Controles

O modificador é o botão Home do controle (dá para trocar em `modifier`, na seção
`[padhotkeys]`).

| Botões | O que fazem |
|---|---|
| Home + Start | menu |
| Home + Select | próximo layout |
| Home + X | layout anterior |
| Home + Y | troca qual tela é a principal |
| Home + Start + Select | sair |

## Para manter 60 fps firmes

Cada quadro tem 16,7 ms. Um jogo pode ter média de 60 fps e mesmo assim engasgar
por motivos que nada têm a ver com o emulador. Vale conferir, nesta ordem:

**Governor da CPU.** O padrão baixa a velocidade sempre que pode e demora um
instante para subir de novo. Para jogar, use `performance`:

```bash
echo performance | sudo tee /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor
```

Vale até reiniciar. Para manter, acrescente `cpufreq.default_governor=performance`
no fim da linha única de `/boot/firmware/cmdline.txt`.

**Programas em segundo plano.** Todos contam, até os inofensivos. Um programa desses
acorda de tempos em tempos, ou põe outro para trabalhar, e o jogo engasga em
intervalos regulares: um servidor de mídia, por exemplo, que lê a biblioteca por uma
pasta de rede. Não há nada de errado com eles; só dividem o Pi com o jogo, e não é
preciso removê-los. Se houver engasgos que voltam de tempos em tempos, olhe o `top`
na hora em que acontecem, e deixe varreduras, backups, downloads e atualizações do
sistema para horários em que ninguém joga. Também dá para parar um serviço por um
tempo com `sudo systemctl stop NOME` e trazê-lo de volta com `start`.

**Frequência da TV.** Deve ser **60 Hz**. Em 50 ou 30 Hz, quadros são pulados ou
repetidos, faça o emulador o que fizer; uma TV 4K pode acabar em 30 Hz com o Pi 4.
O registro mostra o modo em uso, como `1920x1080@60`:

```bash
grep "drm: display" /tmp/dsperate-$(id -u).log
```

Para forçar, acrescente `video=HDMI-A-1:1920x1080@60` à mesma linha do
`cmdline.txt` (`HDMI-A-2` na segunda porta) e reinicie. Mandar 4K não traz ganho:
os números daqui são para 1080p.

**Modo jogo da TV.** Não muda os quadros por segundo, mas reduz o atraso entre o
botão e a imagem. Desligue também a suavização de movimento.

**Temperatura e fonte.** As duas derrubam a velocidade sozinhas, ainda mais com
overclock. Depois de jogar um pouco:

```bash
vcgencmd measure_temp; vcgencmd get_throttled
```

O certo é `throttled=0x0`. Outro valor quer dizer que o Pi foi freado desde que
ligou: veja a refrigeração (ele começa a frear em 80 °C) e a fonte (5,1 V, 3 A).

**Sem desktop.** O console ou o RetroPie é o melhor caso, e não pede mais nada: o
RetroPie tira o EmulationStation da tela enquanto o jogo roda. Um desktop segura a
tela e usa a mesma GPU.

**Armazenamento e controle.** Jogos e saves ficam melhor em um SSD do que no cartão
SD. Se o controle sem fio falhar, afaste o receptor, ou o Pi, no caso do Bluetooth,
de discos e cabos USB 3, que interferem em 2,4 GHz.

## Se um jogo ficar lento ou com defeito

Primeiro, veja a seção acima. Depois:

1. Baixe `GPU 3D SCALE` para 2.5 ou 2.
2. Ponha `FILTER` em `OFF`, e `3D TEXTURES` em `2X` ou `OFF`.
3. Deixe `ANTI-ALIASING` desligado: em 2x ou mais, ele não cabe em um quadro.
4. Em `[emu]`, `timing = fast` pesa menos na CPU e é menos preciso.
5. Ponha `GPU 3D` em `OFF`: a CPU desenha o 3D, na resolução do DS. Se o defeito
   sumir, ele é do código deste fork. Diga isso ao relatar.

O menu pode salvar cada opção só para um jogo.

## Compilar

### Dependências

| Pacote (Debian 13) | Para que serve | No PC | No Pi |
|---|---|---|---|
| `git` | o código e a versão que o programa mostra | sim | se compilar nele |
| `cmake` (3.16 ou mais novo), `ninja-build` | a compilação | sim | se compilar nele |
| `pkg-config` | encontra a SDL2 | sim | se compilar nele |
| `g++-aarch64-linux-gnu` | compilador para o Pi, na **mesma versão do GCC dele** (14.2) | sim | não |
| `g++` | compilador | não | se compilar nele |
| `libsdl2-dev` | cabeçalhos e biblioteca da SDL2 | não | sempre |
| `libvulkan-dev` | cabeçalhos do Vulkan | não | sempre |
| `rsync` | copia as bibliotecas do Pi para o PC | sim | se compilar no PC |

O resto já está neste repositório. Sem os cabeçalhos do Vulkan ele ainda
compila, mas sem o 3D pela GPU: confira se as primeiras linhas dizem
`Vulkan presenter and 3D raster enabled`. O `glslang-tools` só é necessário para
mudar os shaders, que já vêm compilados.

### No PC, para o Pi

Cerca de um minuto em um PC de oito núcleos.

No Pi:

```bash
sudo apt install rsync libsdl2-dev libvulkan-dev
```

No PC, as ferramentas:

```bash
sudo apt install git cmake ninja-build pkg-config rsync g++-aarch64-linux-gnu
```

Depois, uma cópia das bibliotecas do Pi (cerca de 2,5 GB) e a compilação:

```bash
rsync -a --relative pi@raspberrypi:/usr/include pi@raspberrypi:/usr/lib/aarch64-linux-gnu pi@raspberrypi:/usr/share/pkgconfig ~/pi-sysroot/
git clone -b v1.1.1 https://github.com/JeffQCD/DSperate-Pi4
cd DSperate-Pi4
PI_SYSROOT=~/pi-sysroot tools/pi4/build.sh
```

O emulador fica em `build/pi4/src/frontend/sdl/dsperate`. Dá para escolher a
pasta e o número de threads: `tools/pi4/build.sh /tmp/build 10`.

### No próprio Pi

Cerca de dez minutos, e ele esquenta.

```bash
sudo apt install git cmake ninja-build g++ pkg-config libsdl2-dev libvulkan-dev
git clone -b v1.1.1 https://github.com/JeffQCD/DSperate-Pi4
cd DSperate-Pi4
cmake --preset host -DDSPERATE_PI4=ON -DDSPERATE_CHEEVOS_VERSION=4.6.0
cmake --build --preset host --target dsperate
```

O emulador fica em `build/host/src/frontend/sdl/dsperate`. Para usar o script,
ponha-o ao lado de `tools/pi4/dsperate-kms.sh`.

## Licença e créditos

GPLv3, como o original: veja [LICENSE](LICENSE) e as
[notas do original](README.upstream.md#licence) sobre as partes com termos
próprios. O [DSperate](https://github.com/beebono/DSperate) é de beebono e
colaboradores. O filtro de texturas segue a ideia do xBR, de Hyllian.

Não há jogos, arquivos de BIOS nem saves aqui ou nas releases. As imagens são
recortes pequenos que mostram o efeito de cada mudança; os jogos e a arte são
dos seus donos. Sem ligação com a Nintendo ou a Raspberry Pi.
