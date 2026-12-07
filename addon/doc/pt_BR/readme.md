# BT-Batterytics

O BT-Batterytics informa a bateria de dispositivos Bluetooth, registra por quanto tempo cada um fica conectado entre duas recargas e mostra estatísticas.

É uma versão modificada do [BlueToothBatteryReport](https://github.com/haitun001/BlueToothBatteryReport), de haitun001 e cary-rowen (veja Créditos e licença).

Suporta vários dispositivos e anuncia em sequência todos os dispositivos Bluetooth cuja bateria pode ser detectada. Ordem: conectados, desconhecidos, desconectados.

## Atalho

- `NVDA+Shift+B` em computadores sem bateria (desktops), `NVDA+Alt+B` em computadores com bateria (notebooks ou tablets) — Pressione uma vez para ouvir o status, duas para copiar o relatório à área de transferência e três para abrir as configurações.

NVDA+Shift+B é o comando de bateria do próprio NVDA. Como desktops não têm bateria, o complemento usa esse gesto neles. Em computadores com bateria, usa NVDA+Alt+B para preservar o comando do NVDA. A escolha é feita ao iniciar o NVDA, com base no Windows; se ele não puder determinar, presume-se que há bateria. Altere o gesto em NVDA → Preferências → Gestos de entrada, categoria BT-Batterytics. Ela também contém “Abrir as estatísticas da bateria Bluetooth”, sem gesto padrão.

## Formato falado

Quando há informação de bateria, cada dispositivo é anunciado assim:

- `nome do dispositivo bateria xx%`

Opcionalmente, podem ser mostrados o tipo e o tempo de conexão:

- `nome do dispositivo (Classic) bateria xx%`
- `nome do dispositivo (LE) bateria xx%`
- `nome do dispositivo bateria xx% (conectado 2 h 5 min)`

O volume da saída de áudio também pode ser dito, logo após o nível da bateria (veja Configurações e Volume de áudio):

- `nome do dispositivo bateria xx%, volume 40%`
- `nome do dispositivo bateria xx%, volume silenciado`

Se você atribuiu um nome próprio ao dispositivo (veja Estatísticas da bateria), ele é anunciado no lugar do nome dado pelo Windows.

## Configurações

Há uma página dedicada em NVDA → Preferências → Configurações → BT-Batterytics.

### Quais dispositivos informar

- **Informar dispositivos conectados** — Anuncia os atualmente conectados (ativado por padrão).
- **Informar dispositivos desconectados** — Anuncia os emparelhados, mas desconectados.
- **Informar dispositivos com status desconhecido** — Anuncia aqueles cujo status não pode ser determinado. Dispositivos Bluetooth LE geralmente aparecem assim.

### O que anunciar para cada dispositivo

- **Mostrar o volume de áudio dos dispositivos** — Diz o volume da saída de áudio de cada dispositivo que tem uma, como fones ou alto-falantes, e se está silenciada (desativado por padrão, veja Volume de áudio).
- **Mostrar tipo de conexão (Classic / LE)** — Acrescenta uma indicação de Bluetooth Classic ou Bluetooth Low Energy.
- **Mostrar duração da conexão** — Anuncia há quanto tempo o dispositivo está conectado.
- **Falar o tempo total conectado desde a última recarga** — Escolhe qual tempo anunciar e ativa a medição (ativado por padrão).
  - Marcado: tempo total conectado desde a última recarga. Preservado entre desconexões e reinícios do NVDA; funciona com Classic e LE.
  - Desmarcado: somente o tempo da conexão atual informado pelo Windows. O Windows fornece esse valor apenas para Classic; LE não tem tempo neste modo.
- **Mostrar a estimativa do estojo de recarga no relatório** — Acrescenta as recargas restantes estimadas do estojo à linha dos fones (desativado por padrão, veja Estojo de recarga).

### Estatísticas

- **Ver estatísticas da bateria...** — Abre a janela de estatísticas (abaixo).
- **Número máximo de ciclos concluídos a manter por dispositivo** — De 5 a 5000, padrão 500. Ciclos mais antigos são excluídos acima desse número.
- **Excluir ciclos concluídos mais antigos que este número de dias** — 0 mantém todos (padrão).
- **Registrar leituras detalhadas da bateria (um arquivo por dispositivo)** — Grava o nível da bateria, o status de conexão e o volume de cada dispositivo em um arquivo próprio, para análise (desativado por padrão, veja Leituras detalhadas).
- **Excluir leituras detalhadas mais antigas que este número de dias** — Padrão 90; 0 mantém todas.
- Uma linha informa quanto espaço as leituras detalhadas ocupam.
- **Abrir a pasta de dados...** — Abre a pasta com os registros e as leituras detalhadas (veja Dados e configurações).

### Alertas

- **Ativar alerta de bateria fraca (padrão para todos os dispositivos)** — Alerta quando a bateria de um dispositivo conectado cai abaixo de seu nível de alerta. Cada dispositivo segue esta opção, salvo configuração individual (veja Alertas). O diálogo de bateria fraca é sempre mostrado.
- **Limite padrão de bateria fraca** — Porcentagem que dispara o alerta nos dispositivos sem nível próprio (5–50%, padrão 20%).
- **Métodos de alerta (para todos os alertas)** — Caixas de seleção combináveis:
  - **Falar o alerta** (marcado por padrão)
  - **Reproduzir dois bipes**
  - **Reproduzir o som do alerta** (veja Sons dos alertas)
- **Abrir pasta de sons...** — Abre a pasta dos arquivos para substituí-los.
- **Alertas de queda de nível: alertar a cada queda deste número de pontos da bateria** — De 1 a 50, padrão 10.
- **Verificar os níveis de bateria em segundo plano a cada número de minutos** — De 1 a 10, padrão 5. É a frequência com que alertas, tempo conectado e estatísticas são atualizados enquanto o complemento trabalha em segundo plano.
- **Verificar mudanças na conexão dos dispositivos a cada número de segundos** — De 5 a 300, padrão 15. Usado apenas enquanto algum dispositivo tiver alerta de conexão ou desconexão.

## Acompanhamento do tempo conectado

O complemento registra o tempo conectado entre duas recargas, permitindo ver a autonomia real por carga. Funciona em segundo plano e é controlado por **Falar o tempo total conectado desde a última recarga**.

- O acompanhamento começa na primeira detecção do dispositivo, em qualquer nível. Por isso, o primeiro ciclo pode ser menor que o real se a bateria não estava cheia.
- Conta apenas o tempo em que o dispositivo é visto como conectado. O tempo desconectado não conta, mas o total anterior é preservado.
- Uma recarga é detectada quando a bateria está pelo menos 22 pontos percentuais acima do menor nível visto no ciclo atual. A margem é ampla de propósito: alguns dispositivos informam um nível que sobe 20 pontos por um tempo e volta, e isso não é uma recarga. Funciona também para dispositivos que nunca chegam a 100%. O ciclo concluído é salvo e a contagem reinicia do zero. Não conta enquanto o nível sobe (carregamento).
- Se o Windows informar que um dispositivo Classic está conectado há mais tempo do que o contado, usa-se o maior valor. LE não tem esse valor, então seu total cobre apenas o período observado pelo complemento.
- Lacunas de mais de 15 minutos entre observações (como durante a suspensão) não contam.
- Ciclos menores que 30 minutos não são salvos como concluídos.
- Dispositivos são identificados pelo endereço Bluetooth, não pelo nome. Dois nomes iguais têm registros separados; renomear no Windows preserva os dados.
- A medição pode ser interrompida (veja Estatísticas da bateria). Os dados ficam preservados, e o tempo conectado passa a ser o informado pelo Windows, se houver.

### Dispositivos que nem sempre ficam conectados

Alguns ficam ligados, mas raramente conectados ao computador. Por exemplo, um teclado de três modos usado com receptor de 2,4 GHz, conectado por Bluetooth apenas para verificar a bateria. Seu tempo conectado é muito curto; ciclos com menos de 30 minutos não são salvos, e não há registros úteis. Para eles, escolha **Contar tempo decorrido** no menu Medição do dispositivo na janela de estatísticas. Desativado por padrão, definido por dispositivo.

Com essa opção:

- O ciclo vai da recarga ao último momento em que o nível foi visto caindo. Um nível mais baixo conta quando é lido duas vezes seguidas, o que a verificação em segundo plano faz em poucos minutos. Não vai até a próxima verificação, pois o nível só é conhecido ao ser lido, e o Windows pode mostrar um valor antigo para um dispositivo desconectado.
- A recarga é detectada na primeira leitura posterior. Seu momento é estimado no meio entre a última leitura anterior e essa leitura.
- As estimativas (carga completa, taxa de consumo, tempo restante, tendência) e a coluna Intervalo entre recargas usam esses tempos, mostrados em dias a partir de dois dias. O primeiro ciclo começa na primeira detecção, qualquer que seja o nível.
- No relatório, a linha mostra o tempo desde a última recarga em vez do tempo conectado.
- Cada ciclo lembra como o tempo foi contado. As estatísticas usam apenas ciclos contados do modo atual do dispositivo. Os demais permanecem na lista, com o método em Tempo contabilizado.
- Mudar o método reinicia o ciclo atual.

Leia a bateria de tempos em tempos: conecte por Bluetooth e pressione o atalho. Quanto menos frequente a leitura, menor a precisão; se houver duas recargas entre leituras, os dois ciclos serão contados como um.

### Dispositivos que não chegam a 0%

Alguns informam um nível que não diminui uniformemente. Por exemplo, um teclado fica em 100% por muito tempo, depois cai rápido e para em 55% ou 60%. Você aprende a recarregá-lo antes, por exemplo a 70%, por segurança. As estimativas (Carga completa, Tempo restante) pressupõem queda uniforme até 0% e ficam excessivamente longas: a duração real entre suas recargas é muito menor.

Escolha **Nível habitual de recarga...** no menu Medição do dispositivo e informe o nível em que recarrega, por exemplo 70. Desativado (0) por padrão, definido por dispositivo.

Com essa opção:

- Carga completa (est.) passa a ser o tempo da bateria cheia até seu nível, ou seja, o intervalo entre suas recargas.
- Tempo restante (est.) passa a ser o tempo até atingir seu nível. É zero se a bateria já estiver nele ou abaixo.
- Taxa de consumo, duração dos ciclos e detecção de recargas não mudam.
- A coluna Medição no resumo mostra o nível, como “ativada, recarregar a 70%”.

Mantenha desativado para dispositivos com queda uniforme. As estimativas continuam aproximadas devido à queda irregular; os números mais confiáveis são os tempos reais entre recargas: Média, Mais curto, Mais longo e Intervalo entre recargas.

## Volume de áudio

Para dispositivos que reproduzem som, como fones e alto-falantes, o BT-Batterytics também lê o volume da saída de áudio, porque ele influencia a duração da bateria. A leitura é feita em segundo plano, junto com os níveis de bateria. Dizê-lo no relatório é opcional (**Mostrar o volume de áudio dos dispositivos** nas configurações).

- O Windows tem uma saída de áudio para cada dispositivo de áudio, com um nome como "Headphones (Rose Stereo)". O volume é associado a um dispositivo Bluetooth quando o nome do dispositivo faz parte do nome da saída. Se dois dispositivos têm o mesmo nome, ou o nome da saída não contém o nome do dispositivo, o dispositivo fica sem volume.
- É o volume do Windows para essa saída, de 0 a 100%, e se está silenciada. Não é um nível sonoro no ouvido. Se um dispositivo tem duas saídas, por exemplo uma para música e outra para chamadas, usa-se a que o Windows está reproduzindo.
- Dispositivos sem saída de áudio ativa (teclado, mouse, fones desconectados) não têm volume.
- O volume é lido quando os níveis de bateria são verificados; uma mudança breve entre duas verificações não é vista.
- Para cada ciclo, guarda-se o volume médio durante o tempo contabilizado. O tempo em que o dispositivo está silenciado conta como 0. O menor e o maior volume do ciclo (sem contar o tempo silenciado) também são guardados e aparecem nas exportações com valores detalhados.
- A média fica vazia quando o volume é conhecido por menos da metade do tempo contabilizado no ciclo, por exemplo em um ciclo iniciado antes de o volume ser registrado, e em dispositivos que contam tempo decorrido.
- O volume pode ser comparado entre ciclos do mesmo dispositivo. Não pode ser comparado com o volume usado nos testes de um fabricante, nem entre dispositivos diferentes. Outros fatores que mudam a duração da bateria, como o cancelamento de ruído, não são registrados: escreva-os em uma nota do ciclo.

## Leituras detalhadas

As estatísticas guardam um resumo de cada ciclo. Para quem quer analisar a fundo a bateria de um dispositivo, por exemplo em uma planilha ou com uma ferramenta de IA, o BT-Batterytics também pode registrar as próprias leituras. Vem desativado: ative **Registrar leituras detalhadas da bateria** nas configurações.

- Um arquivo por dispositivo, na pasta `readings` da pasta de dados (veja Dados e configurações). Recebe o nome do dispositivo como você o vê, por exemplo `Rose.jsonl`: o nome que você deu ou, se não houver, o do Windows. Dois dispositivos com o mesmo nome ficam com `Rose.jsonl` e `Rose (2).jsonl`. Ao renomear um dispositivo, o arquivo é renomeado junto. O arquivo de cada dispositivo é registrado nos registros, então o nome é apenas um rótulo.
- Cada linha é uma leitura no formato JSON Lines, por exemplo `{"t":1767225600,"l":80,"s":0,"v":45}`:
  - `t` — O horário, em segundos desde 1970 (UTC).
  - `l` — O nível da bateria, como o Windows informa, antes de qualquer filtro.
  - `s` — O status de conexão: 0 conectado, 1 desconhecido, 2 desconectado.
  - `e` — Somente quando uma recarga foi detectada: `"recharge"`. Marca a verificação que a detectou, não o momento da recarga.
  - `v` — O volume da saída de áudio em porcentagem, apenas para dispositivo com saída ativa.
  - `m` — 1 quando essa saída está silenciada.
- Uma linha só é gravada quando traz informação nova: o nível, o status, o volume ou o silenciamento mudou desde a linha anterior, uma recarga foi detectada, ou passou meia hora sem mudança. Um longo intervalo sem linhas significa que nada mudou.
- Dispositivo com a medição desativada não é registrado, nem um dispositivo desconectado que o complemento nunca viu conectado.
- O nível de um dispositivo desconectado é o último que o Windows guardou; por isso, leia o nível junto com o status.
- Leituras mais antigas que **Excluir leituras detalhadas mais antigas que este número de dias** (90 por padrão, 0 mantém todas) são excluídas uma vez por dia enquanto o complemento registra, e ao salvar as configurações. Uma linha danificada é excluída junto. **Excluir dispositivo** nas estatísticas exclui também o arquivo do dispositivo.
- Os arquivos ficam no seu computador. Eles podem mostrar quando você usou seus dispositivos.

## Estatísticas da bateria

**Ver estatísticas da bateria...** nas configurações abre uma janela com duas listas. O comando “Abrir as estatísticas da bateria Bluetooth” em Gestos de entrada abre-a diretamente. Os registros são mostrados mesmo com a medição desativada.

A ordem é a do relatório falado: conectados, desconhecidos, desconectados e, depois, por nome. Dispositivos ausentes na última busca ficam por último.

### O nível no relatório e nas estatísticas

O relatório do atalho busca os dispositivos quando você o pressiona, então informa o nível que o Windows relata agora. As estatísticas mostram outra coisa e são um retrato do momento em que a janela foi aberta (F5 busca novamente):

- A coluna Bateria dos ciclos é o nível no início do ciclo e o menor nível do ciclo. Não é o nível atual, então pode ser menor que o do relatório.
- Um dispositivo desconectado, ou com a medição desativada, mantém o último nível lido.

### Resumo por dispositivo

Uma linha por dispositivo:

- **Status** — Estado de conexão na última busca.
- **Medição** — Desativada, ativada ou ativada com tempo decorrido. O nível habitual de recarga é acrescentado quando definido, como “recarregar a 70%”.
- **Alertas** — Os ativos, como “bateria fraca 20%, queda de nível” ou “nenhum”.
- **Ciclos** — Número de ciclos concluídos.
- **Média**, **Mais curto**, **Mais longo** — Tempo conectado dos ciclos concluídos.
- **Carga completa (est.)** — Autonomia estimada com carga completa, calculada pela bateria usada em cada ciclo. Permite comparar ciclos que não começaram em 100%.
- **Taxa de consumo** — Pontos de bateria por hora conectada ou por dia, quando o consumo é lento.
- **Volume (méd.)** — O volume médio dos ciclos concluídos, cada um com peso igual à sua duração (veja Volume de áudio). Fica vazio até que um ciclo concluído tenha volume. Se você já escolheu suas colunas, adicione-a em Escolher colunas.
- **Intervalo entre recargas** — Tempo médio entre duas recargas.
- **Última recarga** — Quando foi detectada a última recarga.
- **Tendência** — Últimos 3 ciclos comparados aos anteriores, como “12% menor” ou “estável” (diferença inferior a 5%). Requer pelo menos 4 ciclos.
- **Tempo restante (est.)** — Tempo conectado restante na taxa habitual de consumo, a partir do último nível observado.
- **Estojo usado (recargas, est.)** e **Estojo restante (recargas, est.)** — Recargas usadas e restantes, apenas para dispositivos com estojo (veja Estojo de recarga). Colunas adicionadas na primeira ativação do estojo; podem ser ocultadas.

### Ciclos

Inicialmente, só aparece o ciclo em andamento (“atual”) de cada dispositivo. Os concluídos ficam recolhidos, mais recentes primeiro. Pressione Space em qualquer linha do dispositivo, clique duas vezes ou use o menu de contexto (tecla Applications) para expandir; repita para recolher. O NVDA diz “Expandido” ou “Recolhido”. Colunas:

- **Ciclo** — Número do ciclo.
- **Estado** — “recolhido” ou “expandido” na linha do ciclo atual; vazio em dispositivos sem ciclos concluídos.
- **Duração** — Tempo conectado do ciclo.
- **Bateria** — Nível inicial e menor nível atingido, como “100% a 23%”. O menor nível conta quando é lido duas vezes seguidas, ou logo antes de uma recarga: alguns dispositivos informam uma queda que volta de imediato, por exemplo 70%, 60%, 70%, e ela não é contada.
- **Taxa de consumo** — Pontos de bateria usados por hora nesse ciclo.
- **Carga completa (est.)** — Autonomia estimada com carga completa nesse ciclo.
- **Volume (méd.)** — O volume médio durante o ciclo (veja Volume de áudio). Se você já escolheu suas colunas, adicione-a em Escolher colunas.
- **Término** — Quando foi detectada a recarga que encerrou o ciclo.
- **Tempo contabilizado** — Tempo conectado ou decorrido (veja Dispositivos que nem sempre ficam conectados). Adicionada ao usar tempo decorrido pela primeira vez; pode ser ocultada.
- **Nota** — A nota que você escreveu para o ciclo (veja Nota do ciclo). Esta coluna é adicionada na primeira vez que você escreve uma nota; pode ser ocultada.

As estimativas ignoram ciclos que usaram menos de 10 pontos, pois a bateria Bluetooth costuma ser informada em passos grandes. O ciclo em andamento exige 20 pontos, porque acabou de começar e um único passo grande daria uma velocidade muito errada. A estimativa de carga completa e a tendência contam cada ciclo em proporção aos pontos de bateria que ele usou, de modo que um ciclo curto pesa menos que um longo. Célula vazia significa dados insuficientes. Mais ciclos tornam as estimativas mais confiáveis.

## Comandos da janela de estatísticas

As duas listas compartilham comandos. A maioria tem tecla; todos estão no menu de contexto (Applications). Os que abrem submenus ou diálogos vêm primeiro; os que têm tecla ficam por último.

### Medição

Submenu com dois itens marcáveis para o dispositivo:

- **Medir este dispositivo** — Interrompe ou reinicia a medição, preservando dados.
- **Contar tempo decorrido (para dispositivos que nem sempre ficam conectados)** — Conta desde a última recarga em vez do tempo conectado. Veja a seção correspondente.
- **Nível habitual de recarga...** — Nível em que você costuma recarregar dispositivos com informação irregular. Veja Dispositivos que não chegam a 0%.

### Alertas

Alertas do dispositivo. Veja Alertas abaixo.

### Selecionar

Alternar seleção da linha atual (**Control+Space**), Selecionar todas (**Control+A**), Não selecionar nenhuma, Inverter seleção, Selecionar linhas deste dispositivo. As listas permitem seleção múltipla, e o NVDA diz “selecionada” nas linhas escolhidas. Mover só com setas seleciona apenas a linha atual. Para compor uma seleção, use Control+setas e Control+Space em cada linha.

### Ordenar

Sem tecla. Escolha a ordem dos dispositivos (relatório, nome, número de ciclos, tempo médio, estimativa de carga completa, última recarga, tempo do ciclo atual, consumo ou manual) e dos ciclos concluídos de cada dispositivo (mais recentes, antigos, longos, curtos primeiro ou manual). A opção marcada está em uso, e a escolha é lembrada. Com **Manual**, você decide a ordem (veja Mover dispositivo ou ciclo).

### Mover dispositivo ou ciclo

**Control+Shift+Seta para cima** e **Control+Shift+Seta para baixo**.

- No resumo e na linha do ciclo atual da lista de ciclos, as teclas movem o dispositivo com todas as suas linhas. Exige ordenação manual dos dispositivos: em Ordenar, escolha Manual em Dispositivos por. Ao escolhê-la pela primeira vez, a ordem atual vira sua ordem.
- Em um ciclo concluído de dispositivo expandido, movem esse ciclo entre os concluídos do dispositivo, qualquer que seja a ordenação dos ciclos. A ordenação dos ciclos passa a Manual automaticamente e mantém a ordem que era mostrada, para todos os dispositivos. Escolher Manual em Ciclos por, no menu Ordenar, faz o mesmo.

O NVDA anuncia a posição, como “2 de 5”; um bipe indica que a linha já está no limite. A ordem é lembrada. Dispositivo detectado pela primeira vez e ciclo recém-concluído ficam primeiro.

### Mover as listas

**Control+Shift+Seta para a esquerda** e **Control+Shift+Seta para a direita** movem a lista com foco antes ou depois da outra. A janela abre na primeira lista, permitindo priorizar a mais consultada. A ordem é lembrada.

### Nota do ciclo

**Control+Shift+N** em uma linha da lista de ciclos, ou **Nota do ciclo...** no menu de contexto, escreve uma nota para o ciclo: por exemplo, “bateria nova”, “muito usado com a tela ligada” ou “firmware atualizado”. A nota de um ciclo existente é mostrada para ser alterada, e uma nota vazia a remove. A nota do ciclo em andamento acompanha o ciclo quando ele termina. Um ciclo curto demais para ser salvo (menos de 30 minutos) perde sua nota. As notas aparecem na coluna Nota da lista de ciclos, adicionada na primeira vez que você escreve uma nota; pode ser ocultada. Elas são copiadas e exportadas com as outras colunas.

### Escolher colunas

Sem tecla. Abre caixas de seleção para cada coluna opcional de cada lista. Dispositivo e Ciclo sempre aparecem. Use Control+Shift+Seta para cima ou para baixo para mover uma coluna; a ordem vale para exibição, cópia e exportação. A escolha é lembrada.

### Expandir e recolher

**Space** na lista de ciclos mostra ou oculta os ciclos concluídos do dispositivo.

### Renomear dispositivo

**F2** atribui um nome ao dispositivo da linha atual. Um nome vazio ou o original restaura o nome do Windows. É usado nas estatísticas, relatório falado e alertas.

### Copiar

- **Control+C** copia a linha atual.
- **Control+Shift+C** copia tudo sobre o dispositivo atual (resumo e todos os ciclos, inclusive recolhidos).

Apenas as colunas visíveis são copiadas, em pares “Cabeçalho: valor”.

### Marcar estojo como carregado

**Control+Shift+R**, apenas em dispositivo com estojo. Informa que você carregou o estojo para reiniciar do zero as recargas usadas. Veja Estojo de recarga.

### Exportar

**Control+E** abre o menu Exportar do dispositivo atual, e **Control+Shift+E** o abre para todas as linhas da lista. Ele tem estas partes:

- **O que exportar** — Linhas selecionadas, dispositivo atual ou todas as linhas da lista. O menu abre com marcada a opção da tecla que você pressionou. Escolher outra mostra o menu novamente, para que você então escolha o formato. No submenu Exportar do menu de contexto, a opção marcada é a usada por último (a do dispositivo atual, no início).
- **Incluir valores detalhados** — Marcado por padrão e lembrado. Acrescenta às colunas da lista a identificação do dispositivo (endereço e ambos os nomes) e valores exatos: segundos, porcentagens de bateria, pontos de bateria usados, volume médio, mínimo e máximo, datas ISO 8601. Sem isso, exporta as colunas visíveis na lista.
- **Incluir notas sobre os valores** — Marcado por padrão e lembrado. Termina a exportação com notas que explicam como os valores foram medidos e o que eles não podem dizer: os níveis de bateria são os informados pelo Windows, como os tempos são contados, que as estimativas são extrapoladas, o que o volume é e não é, e que outras condições não são registradas, a menos que você as escreva em uma nota do ciclo. Servem às pessoas e às ferramentas de IA que analisam a exportação, para que você não precise explicá-la a cada vez. Em JSON, são a lista `notes`. Em CSV e valores separados por tabulação, são linhas após uma linha em branco: desmarque este item se não as quiser em uma planilha.
- **Copiar para a área de transferência como** e **Salvar em arquivo como** — Texto simples, tabela Markdown, CSV, valores separados por tabulação (para colar em planilhas), JSON (números permanecem números) ou tabela HTML. CSV é salvo com marca de ordem de bytes para o Excel mostrar todos os caracteres corretamente.
- **Abrir como relatório HTML no navegador** — Cria uma página com título e tabela e abre no navegador.

As exportações podem ser entregues diretamente a uma pessoa ou ferramenta de IA.

### Atualizar

**F5** busca novamente e atualiza a janela; caso contrário, ela retrata apenas o momento em que foi aberta.

### Excluir

- **Control+Delete** exclui a linha atual, ou todas as selecionadas em uma seleção múltipla.
- **Control+Shift+Delete** exclui o dispositivo da linha atual com todos os dados.

Sempre há uma confirmação (Sim ou Não). No ciclo em andamento, “excluir” reinicia o ciclo do zero. No resumo, excluir uma linha exclui o dispositivo. Se a medição estiver ativa, ele recomeça do zero na próxima verificação.

## Alertas

Cada dispositivo pode ter os alertas abaixo. São escolhidos individualmente na janela de estatísticas (menu de contexto, **Alertas**; a coluna Alertas do resumo mostra os ativos). Todos usam os métodos marcados nas configurações.

### Bateria fraca

Alerta uma vez quando a bateria de um dispositivo conectado fica fraca, sem repetir até a recuperação. Também mostra um diálogo de aviso. **Nível de bateria fraca...**, no menu Alertas, oferece:

- **Usar o padrão** — Segue **Ativar alerta de bateria fraca** e o limite padrão das configurações. Se estiver desativado nelas, não alerta.
- **Usar um nível personalizado** — De 5 a 50%. Alerta nesse nível mesmo com o alerta geral desativado.
- **Nunca alertar para este dispositivo** — Sem alerta de bateria fraca, independentemente das configurações.

### Quedas do nível da bateria

Desativado por padrão. Alerta a cada queda do número de pontos configurado desde o último alerta, a partir do nível da primeira detecção e novamente sempre que subir (carregamento). O passo informado depende do dispositivo: alguns a cada 1%, outros a cada 10% ou mais. Com o padrão de 10 pontos, dispositivos com passos de 10% alertam a cada passo. Se o mesmo dispositivo disparar bateria fraca na mesma verificação, só esse alerta é emitido.

### Dispositivo conecta e dispositivo desconecta

Desativados por padrão. Alertam na mudança entre conectado e desconectado. Como no tempo conectado, considera-se conectado salvo quando se sabe que está desconectado. Assim, LE (status desconhecido) só alerta desconexão quando o Windows o informa como desconectado. A primeira verificação após iniciar o NVDA apenas memoriza o estado. As demais ocorrem a cada poucos segundos (veja configurações).

### Estojo de recarga

Para fones totalmente sem fio com estojo. Desativado por padrão, por dispositivo. O Windows informa a bateria dos fones, não do estojo; o complemento estima quantas vezes o estojo os carregou. **Estojo de recarga...** no menu Alertas abre:

- **Alertar sobre o estojo de recarga** — Ativa estimativa e alerta.
- **Autonomia dos fones por recarga (horas)** e **Autonomia total com o estojo (horas)** — Por exemplo, 10 e 52 horas. O estojo pode então recarregar cerca de 4,2 vezes: 52 dividido por 10, menos a carga inicial dos próprios fones.
- **Usar estatísticas** — Preenche a autonomia por carga com a estimativa de carga completa, arredondada para meia hora.
- **Alertar quando restarem menos recargas que** — Padrão 1.

A cada recarga observada dos fones, os pontos ganhos são somados às recargas usadas (100 pontos equivalem a uma carga). O alerta ocorre quando os fones estão fracos, no nível próprio ou padrão, e a estimativa restante do estojo fica abaixo do campo acima. É hora de carregar ambos. Alerta uma vez até a recuperação da bateria e mostra aviso como o de bateria fraca.

Depois do alerta, ao observar a próxima recarga dos fones (retirados do estojo e conectados), o complemento pergunta se você também carregou o estojo. **Sim** reinicia a contagem do zero. **Não**, a resposta padrão, continua contando.

A qualquer momento, use **Marcar estojo como carregado** (Control+Shift+R nas estatísticas) para reiniciar. A cada marcação, o complemento lembra quantas recargas o estojo forneceu naquela rodada. A partir da terceira rodada concluída, usa o valor típico das últimas cinco no lugar das autonomias informadas.

Limites da estimativa:

- Funciona bem apenas se os fones forem usados principalmente neste computador. Recargas enquanto usados com outro dispositivo, como celular, não contam; o estojo parece mais cheio que o real.
- É preciso informar cada recarga do estojo, respondendo ou marcando, pois o complemento não pode saber.
- O tempo conectado precisa ser medido, como nas estatísticas.
- É uma estimativa, não uma medição.

### Sons dos alertas

A fala anuncia, por exemplo, “nome do dispositivo conectado” ou “nome do dispositivo bateria 80%”; os dois bipes são iguais em todos os alertas; o som próprio é um arquivo .wav da pasta `sounds` do complemento (ao lado de `globalPlugins`). Use **Abrir pasta de sons...** e substitua um arquivo para mudar o som. Se faltar, toca um bipe. Vários alertas tocam em sequência. A fala e os sons são dados separadamente: o NVDA cancela a fala quando você pressiona uma tecla ou quando uma janela recebe o foco, então você pode ouvir apenas o som. A fala de um alerta com janela é dada logo depois que a janela abre. Se um som não toca, ou toca sem a fala, consulte o log do NVDA: com o nível de log Debug, cada alerta acrescenta uma linha que começa com BT-Batterytics, e um som que o NVDA não conseguiu tocar acrescenta uma linha sobre o arquivo wave. Arquivos:

- `lowBattery.wav`
- `levelDrop.wav`
- `deviceConnected.wav`
- `deviceDisconnected.wav`
- `chargingCase.wav`

## Monitoramento em segundo plano

Quando o alerta de bateria fraca, o acompanhamento do tempo conectado, o registro de leituras detalhadas ou algum alerta de dispositivo está ativo, o complemento verifica os níveis de bateria em segundo plano a cada poucos minutos (5 por padrão, veja as configurações). Enquanto houver alerta de conexão ou desconexão, verifica as conexões mais frequentemente (a cada poucos segundos, veja as configurações); o restante continua no ritmo mais lento.

A verificação a cada poucos minutos também monta a lista de dispositivos do Windows, que toma a maior parte do tempo de uma busca, e lê os volumes. O relatório (o atalho) reutiliza essa lista e apenas relê os níveis de bateria e o status de conexão, por isso responde rápido. Um dispositivo Classic emparelhado ou removido é notado de imediato, mas um dispositivo Bluetooth LE recém-emparelhado pode faltar no relatório até a próxima verificação. O relatório relê o volume somente quando o diz (**Mostrar o volume de áudio dos dispositivos**); caso contrário, usa o volume lido na última verificação.

## Dados e configurações

Todos os dados ficam na pasta `btBatterytics`, dentro da pasta de configuração do usuário do NVDA:

- `usage.json` — Os registros: os ciclos de cada dispositivo e suas notas, e o que você escolheu para cada dispositivo (nome, alertas, modo de contar o tempo, estojo, ordem).
- `readings` — As leituras detalhadas, um arquivo por dispositivo (veja Leituras detalhadas). Só existe se você as ativou.

Para fazer backup, copie a pasta. Para recomeçar, exclua a pasta inteira com o NVDA fechado, não apenas `usage.json`, porque os arquivos de leituras pertencem aos dispositivos dos registros. **Abrir a pasta de dados**, nas configurações, abre essa pasta.

Na primeira vez que a versão 2.0 é executada, o arquivo de registros da versão 1.0 (`btBatterytics_usage.json`, na pasta de configuração do NVDA) é movido para a pasta de dados, como `usage.json`. Na primeira execução, o BT-Batterytics incorpora o que foi salvo no nome anterior: copia registros de `blueToothBatteryReport_usage.json` (preservando o original) e usa a antiga seção de configurações. Registros anteriores à identificação por endereço migram para o endereço do dispositivo de mesmo nome na primeira detecção.

## Créditos dos sons

Os sons incluídos são do Pixabay:

- `levelDrop.wav` — Efeito por [Vadim](https://pixabay.com/users/vadim_makes_sound-54823268/?utm_source=link-attribution&utm_medium=referral&utm_campaign=music&utm_content=614159), do [Pixabay](https://pixabay.com/sound-effects/?utm_source=link-attribution&utm_medium=referral&utm_campaign=music&utm_content=614159)
- `lowBattery.wav` — Efeito por [Shagor Miah](https://pixabay.com/users/u_31vnwfmzt6-31480456/?utm_source=link-attribution&utm_medium=referral&utm_campaign=music&utm_content=126627), do [Pixabay](https://pixabay.com/sound-effects/?utm_source=link-attribution&utm_medium=referral&utm_campaign=music&utm_content=126627)
- `deviceConnected.wav` — Efeito por [juniorsoundays](https://pixabay.com/users/juniorsoundays-19205462/?utm_source=link-attribution&utm_medium=referral&utm_campaign=music&utm_content=527856), do [Pixabay](https://pixabay.com/sound-effects/?utm_source=link-attribution&utm_medium=referral&utm_campaign=music&utm_content=527856)
- `deviceDisconnected.wav` — Efeito por [juniorsoundays](https://pixabay.com/users/juniorsoundays-19205462/?utm_source=link-attribution&utm_medium=referral&utm_campaign=music&utm_content=527837), do [Pixabay](https://pixabay.com/sound-effects/?utm_source=link-attribution&utm_medium=referral&utm_campaign=music&utm_content=527837)
- `chargingCase.wav` — Efeito por [Vadim](https://pixabay.com/users/vadim_makes_sound-54823268/?utm_source=link-attribution&utm_medium=referral&utm_campaign=music&utm_content=614153), do [Pixabay](https://pixabay.com/sound-effects/?utm_source=link-attribution&utm_medium=referral&utm_campaign=music&utm_content=614153)

## Créditos e licença

O BT-Batterytics é baseado no [BlueToothBatteryReport](https://github.com/haitun001/BlueToothBatteryReport), Copyright (C) haitun001 e cary-rowen, modificado em 2026 por NVDATH. É coberto pela GNU General Public License versão 2, como o original.

### Como as modificações foram feitas

As ideias, decisões sobre o comportamento e todos os testes com NVDA foram realizados por NVDATH. Todas as modificações do código original foram escritas por Claude, assistente de IA da Anthropic, seguindo suas instruções. O código não foi escrito manualmente por um programador; informe qualquer problema a NVDATH.

## Versões do NVDA compatíveis

- Mínima: `2025.1.0`
- Testado até: `2026.3.2`
