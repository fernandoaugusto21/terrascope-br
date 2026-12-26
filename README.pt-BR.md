[English](README.md) | Português (Brasil)

# TerrascopeBr

A aba **BRASIL** do [Terrascope](https://github.com/a-shygun/Terrascope), como plugin, com fontes brasileiras
nacionais: contornos do IBGE, focos de queimada do INPE, sismos do IAG-USP, avisos do INMET, e chuva global e
temperaturas das cidades recortadas no Brasil. O próprio Terrascope não precisa mudar para carregá-lo.

Ele é um de três pacotes:

| Pacote | O que tem |
|---|---|
| [TerrascopeBrCore](https://github.com/fernandoaugusto21/TerrascopeBrCore) (`terrascope-br-core`) | Código compartilhado e as camadas que as duas abas usam: contornos do IBGE, avisos do INMET, chuva e temperatura globais, e o clima de cada município (INMET, CPTEC/INPE). Sem aba. |
| **TerrascopeBr** (este, distribuição `terrascope-br`) | A aba BRASIL, os focos de queimada do INPE e os sismos do IAG-USP; os builds únicos de Windows e Linux. |
| [TerrascopeRmsp](https://github.com/fernandoaugusto21/TerrascopeRmsp) (`terrascope-rmsp`) | A aba GRANDE SP: fontes da Grande São Paulo e do estado de São Paulo (viário, radar Chuva Online, risco de alagamento do CGE e clima da capital). |

Requer o Terrascope 1.1, o primeiro core com a API de plugins (`terrascope.api`, com os entry points
`terrascope.layers` e `terrascope.tabs`). Ele está na branch `main` do fork.

## Instalação

### Windows e Linux: build independente

Cada build junta o core do Terrascope e os três pacotes. Windows (Scoop):

    scoop install https://github.com/fernandoaugusto21/TerrascopeBr/releases/latest/download/terrascope-br.json
    scoop update terrascope-br    # para passar a um build mais novo

O app do Scoop se chama `terrascope-br` (ele instala o `terrascope.exe`), para não conflitar com o app `terrascope` do
próprio core; não instale os dois. O repositório se chamava `terrascope-br` até 23/12/2026, e o GitHub
redireciona o endereço antigo, então um build instalado por ele continua se atualizando. Linux (x86_64 e arm64, glibc 2.35 ou mais nova): baixe o
`terrascope-br_<versão>_linux_<arch>.tar.gz` da
[release mais recente](https://github.com/fernandoaugusto21/TerrascopeBr/releases/latest) e:

    tar -xzf terrascope-br_<versão>_linux_x86_64.tar.gz    # cria a pasta terrascope/
    ./terrascope/terrascope -t brasil

Mantenha o `terrascope` ao lado da pasta `_internal`; para atualizar, extraia um arquivo mais novo por cima da pasta. O
`checksums.txt` da release lista o SHA-256 de cada arquivo.

Como os builds são gerados, nomeados e publicados (`.github/workflows/build-windows.yml`, que gera os dois sistemas)
está em [`docs/RELEASING.md`](docs/RELEASING.md) (em inglês). O build roda a cada merge na `main` daqui, e quando o
core, o TerrascopeBrCore ou o TerrascopeRmsp sinalizam uma mudança na `main` deles.

### A partir do código-fonte

O Terrascope 1.0.0 do PyPI não tem suporte a plugins; por isso, instale antes a `main` do fork, depois o
TerrascopeBrCore e então este pacote (e o TerrascopeRmsp, para a aba GRANDE SP), no mesmo ambiente:

    pip install "terrascope @ git+https://github.com/fernandoaugusto21/Terrascope@main"
    pip install "terrascope-br-core @ git+https://github.com/fernandoaugusto21/TerrascopeBrCore@main"
    pip install -e .                 # from a checkout of this repository
    python -m terrascope_br          # checks the core, the tab and the layers of both packages
    terrascope --list-tabs           # BRASIL appears with origin plugin:terrascope-br
    terrascope -t brasil             # open the tab (it starts on Brazil)

O `python -m terrascope_br` termina com código 1 e diz o que falta quando uma linha da verificação falha.
`pip uninstall terrascope-br` remove a aba e as camadas dela; as camadas do TerrascopeBrCore continuam registradas para
os outros plugins.

## Camadas

| Camada (`--disable-layer`) | Tecla | Fonte | Atualização | Observações |
|---|---|---|---|---|
| `br_fires` | F | INPE Queimadas | 10 min | focos das últimas 3 h |
| `br_quakes` | B | catálogo do IAG-USP, ou USGS se o IAG-USP falhar | 30 min | últimos 30 dias, Brasil e vizinhos |

A aba também lista as camadas do TerrascopeBrCore: `br_ufs` e `br_municipios` (contornos do IBGE), `br_inmet_alerts`
(avisos do INMET), `br_global_rain` e `br_global_temp` (chuva e temperaturas das cidades recortadas no Brasil). A
documentação delas, e a do clima dos municípios brasileiros, está no README do TerrascopeBrCore.

### Sismos: duas fontes

O catálogo do IAG-USP é a fonte principal. Ele tem eventos pequenos que o feed do USGS não mostra. Quando a consulta
ao IAG-USP falha (erro de rede, erro HTTP, resposta vazia ou ilegível), a camada usa o feed `all_month` do USGS para a
mesma área e o mesmo período. O título da legenda e a caixa de informações de cada sismo dizem qual fonte está em uso
(`IAG-USP` ou `USGS (fallback)`, em pt-BR `USGS (reserva)`). Se as duas falharem, a camada mantém os últimos dados
bons, ou fica vazia com o motivo na legenda quando não há nenhum.
Depois de uma consulta ao IAG-USP que falhou, o catálogo só é consultado de novo no ciclo seguinte de 30 minutos,
como pediu o Centro de Sismologia do IAG-USP; as novas tentativas nesse meio-tempo vão só ao feed do USGS.

## Legenda

Cada camada usa no máximo duas linhas da legenda: o seu título e, em seguida, ou a sua chave de cores, ou uma mensagem
quando os dados pedem atenção (ainda sem dados, a última atualização falhou, ou sem atualização desde um horário). Os
créditos não se repetem na legenda; eles ficam na linha de atribuição da aba BRASIL.

## Vista inicial e zoom

A aba BRASIL define `view: {lat: -14, lon: -52, zoom: 3}`, então o mapa abre sobre o Brasil, e `zoom_max: 256`: os
contornos do IBGE param de ganhar detalhe ali (`maxima`, um vértice a cada 250 m). Os zooms mais próximos do viário
ficam na aba GRANDE SP do TerrascopeRmsp. A vista é aplicada toda vez que a aba é aberta; veja a seção sobre plugins do
README do Terrascope.

## Comportamento

- Os dados ficam em cache em `<cache-dir>/br`, a mesma pasta que o TerrascopeBrCore usa. `terrascope --offline` mostra
  os dados em cache sem nenhuma requisição.
- Um download que falha mantém os últimos dados bons, mostra o motivo na legenda e espera um intervalo crescente antes
  de tentar de novo. Ele nunca gera erro na tela.
- As requisições usam o User-Agent do Terrascope, gzip, um limite de tamanho de 40 MB e no mínimo 1 s entre
  requisições ao mesmo host.
- A coluna de horário do CSV do INPE é lida como UTC. O arquivo não diz qual fuso horário usa; o horário local
  mostrado é UTC-3.

## Idioma

Todos os textos são escritos em inglês no código-fonte e marcados com `_()`. O catálogo em português é
`src/terrascope_br/locale/pt_BR/LC_MESSAGES/terrascope_br.po` (domínio `terrascope_br`), lido pelo `translator()` do
TerrascopeBrCore. O idioma é o mesmo que o core do Terrascope usa (`--lang`, `app.language`). O build compila os
catálogos com o Babel, como faz o core.

Para atualizar o catálogo depois de mudar textos:

    pybabel extract -F babel.cfg -k _ -k N_ -k ngettext:1,2 --no-wrap -o src/terrascope_br/locale/terrascope_br.pot .
    pybabel update -i src/terrascope_br/locale/terrascope_br.pot -d src/terrascope_br/locale -D terrascope_br --no-wrap --ignore-obsolete --no-fuzzy-matching
    # fill in the new msgstr entries in the .po, then reinstall (the build hook compiles the .mo)

## Testes

    pip install -e ".[dev]"
    pytest tests

Os testes leem amostras reduzidas de `tests/data` (veja o README de lá) e não usam a rede. Eles rodam em todo pull
request e na `main` (Ubuntu e Windows, `.github/workflows/ci.yml`), contra a `main` do core e do TerrascopeBrCore.

## Desenvolvimento e releases

Como uma mudança chega a uma release, e por que o merge na `main` espera as checagens, está em [`docs/RELEASING.md`](docs/RELEASING.md) (em inglês).

## Fontes e termos

Cada fonte mantém os seus próprios termos. O [`docs/data-terms.md`](docs/data-terms.md) lista, para cada endpoint que
os três pacotes leem, o que a fonte publica sobre reuso, atribuição, limites de requisições, uso comercial e cache, com
a URL e a data de acesso de cada afirmação. Onde uma fonte não publica termos, o documento diz isso. Os créditos
aparecem na atribuição da aba BRASIL; a fonte do clima da cidade selecionada é citada na sua própria linha do mapa
enquanto aparece (o CPTEC/INPE sempre que a previsão dele está na tela, como os termos dele pedem).

## Licença

MIT. Cada fonte de dados mantém os seus próprios termos; veja [`docs/data-terms.md`](docs/data-terms.md) e os créditos
mostrados no app.
