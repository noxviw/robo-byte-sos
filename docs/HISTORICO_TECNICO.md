# Robô Byte SOS

**Protótipo acadêmico de assistente por voz com alertas de emergência via Telegram, captura de fotografias e interface Android, executado em uma TV Box BTV B13 com Debian.**

> **Estado da documentação:** registro técnico consolidado até **04/12/2026**, baseado no repositório de origem e nas saídas de terminal e trechos de código compartilhados durante a adaptação. O inventário Git da TV Box foi conferido (arquivos modificados, arquivo novo `robo/alerta.py`, backups e permissões de execução). O código completo ainda precisa de revisão antes da publicação; resultados não executados diretamente estão indicados como relatados.
>
> **Aviso de segurança:** é um **protótipo educacional**, e **não** um dispositivo médico, um sistema certificado de segurança ou substituto para acompanhamento humano, telefone, SAMU (192), Bombeiros (193) ou demais serviços de emergência. Não foi validado para operação desassistida com pessoas vulneráveis.

## 1. Visão geral

O Robô Byte SOS é uma adaptação do [Robô Byte para BTV B13](https://github.com/marcosroquerosa/robo-assistente-b13), desenvolvido originalmente como assistente educacional de informática. O projeto-base permite conversar em português brasileiro, exibir expressões em um celular Android, transcrever áudio, sintetizar a resposta, reconhecer rostos, utilizar a câmera e buscar informações.

Esta adaptação acrescenta um **fluxo de pedidos de socorro para idosos brasileiros e pessoas que possam ter dificuldades de comunicação**, com classificação de gravidade, confirmação de falas ambíguas e notificações de **teste** pelo Telegram. Nos testes práticos, foram recebidas **mensagens acompanhadas de fotografias**; a confiabilidade em repetições ainda precisa de validação.

### Objetivos da adaptação

- Identificar pedidos de ajuda em linguagem cotidiana e variações de português brasileiro.
- Distinguir emergências **altas** de pedidos **médios/ambíguos**.
- Pedir confirmação apenas nos casos ambíguos, sem atrasar pedidos graves.
- Enviar uma notificação via Telegram com data, horário, origem e motivo.
- Tentar enviar uma foto da câmera após o alerta de texto, sem torná-la obrigatória.
- Preservar o máximo possível das funcionalidades originais do robô.
- Trabalhar nos limites de hardware de uma TV Box com aproximadamente 2 GB de RAM.

## 2. Autoria, proveniência e licença

- **Base utilizada:** [marcosroquerosa/robo-assistente-b13](https://github.com/marcosroquerosa/robo-assistente-b13) — versão do Robô Byte para a BTV B13.
- **Origem anterior:** projeto `robo-assistente`, creditado no README do repositório-base.
- **Adaptação documentada aqui:** integração experimental de socorro por voz, Telegram, fotografia e lógica de confirmação.
- **Licença da base:** **Apache License 2.0**, conforme o repositório de origem. **Preservar os arquivos `LICENSE` e `NOTICE` e os créditos exigidos pela licença.** Conferir os direitos de todos os demais componentes, modelos, imagens e recursos antes da publicação.
- **Instituição/contexto:** projeto acadêmico desenvolvido sobre uma TV Box utilizada em ambiente de estudos; não implica endosso institucional.

Este projeto **não foi criado do zero**. A documentação deve atribuir ao projeto original a interface, os mecanismos de visão, a infraestrutura de voz, o servidor, a integração com modelos de IA e demais funcionalidades que já existiam.

## 3. Equipamentos e arquitetura

| Componente | Utilização |
|---|---|
| TV Box BTV B13 | Servidor e execução dos modelos de áudio/visão e código Python |
| Amlogic S905X4, quatro núcleos, 2 GB RAM, 16 GB de armazenamento | Especificação descrita no projeto-base; confirmar o equipamento utilizado |
| Debian 13 | Sistema da TV Box, conforme projeto-base |
| Celular Android | Rosto, Chrome, microfone, câmera e saída de áudio |
| Cabo USB de dados | Conexão Android ↔ TV Box pelo ADB |
| Rede/internet | Acesso à IA remota, ao Telegram e a serviços externos |
| Notebook Pop!_OS | Administração remota via SSH, edição, cópias e Git/GitHub; não é necessário para o fluxo USB direto |

### Diagrama simplificado

```text
Pessoa / voz / toque
       │
       ▼
Celular Android — Chrome
(microfone, câmera, tela e alto-falante)
       │ USB + ADB reverse tcp:8000
       ▼
TV Box BTV B13 — Debian
 ├── Servidor FastAPI / Uvicorn / WebSocket
 ├── Vosk (ativação) e Parakeet (transcrição)
 ├── comandos.py (regras determinísticas de emergência)
 ├── robo.py (estados, confirmações e orquestração)
 ├── Piper (voz)
 ├── OpenCV / modelos de visão
 ├── Gemini (conversa, se houver internet)
 └── alerta.py
       │ HTTPS / API do Telegram
       ▼
Chat previamente configurado
 ├── Mensagem de alerta
 └── Foto opcional (sendPhoto)
```

**Importante:** a câmera e o microfone utilizados nos testes são **do celular**. A TV Box, sem uma fonte externa equivalente, não escuta pedidos nem produz fotografias por conta própria.

## 4. Tecnologias utilizadas

| Área | Tecnologia | Finalidade |
|---|---|---|
| Sistema | Debian 13 / Linux ARM | Execução na TV Box |
| Backend | Python 3 | Lógica principal, modelos locais e alertas |
| Web | FastAPI, Uvicorn e WebSocket | Interface web e comunicação em tempo real com Android |
| Interface | HTML, CSS, JavaScript, Canvas 2D | Rosto animado, legendas, câmera e áudio no navegador |
| Integração Android | Android Debug Bridge (`adb reverse`) | Exposição local da porta 8000 no celular por USB |
| Ativação/escuta | Vosk | Detecção das expressões de ativação |
| Transcrição | Parakeet TDT 0.6B v3 `int8`, via `onnx-asr` | Reconhecimento da fala em português |
| Alternativa existente no projeto-base | `faster-whisper` | Outro mecanismo de transcrição, caso configurado |
| Síntese de voz | Piper, voz `faber` | Transformação de texto em áudio |
| Respostas abertas | Google Gemini, por API compatível com OpenAI | Conversas e funcionalidades de IA conectadas |
| Visão | OpenCV, YuNet, SFace, modelos ONNX | Rostos e detecção de presença/mãos, conforme base |
| Busca de imagens | Wikipédia / Wikimedia Commons | Recursos do assistente educacional original |
| Classificação de SOS | Expressões regulares (`re`) e normalização de texto | Regras locais, independentes da IA generativa |
| Notificações | Telegram Bot API (`sendMessage`, `sendPhoto`) | Alertas de teste com texto e imagem |
| HTTP do Telegram | `urllib.request`, `urllib.error`, `json` | Requisições HTTPS e checagem de respostas |
| Configuração de credenciais | `python-dotenv` com leitura alternativa manual | Carregamento do arquivo de ambiente protegido |
| Administração | SSH, Bash, `systemctl`/systemd (quando instalado), `curl`, `ss`, `ps`, `free` | Diagnóstico e operação |
| Controle de versão | Git / GitHub | Histórico e publicação do código |

A versão e a origem de cada dependência Python devem ser conferidas no `requirements.txt` e no ambiente real antes da publicação. O nome do modelo Gemini observado em uma inicialização foi `gemini-3.5-flash-lite`, sujeito à configuração efetiva.

## 5. Funcionalidades herdadas da base

Conforme a documentação do projeto original:

- Rosto animado e estados como dormindo, ouvindo, pensando e falando.
- Ativação por palavra/frase ou toque na tela.
- Transcrição de voz e respostas em português brasileiro.
- Síntese de voz no servidor e reprodução pelo Android.
- Reconhecimento de rostos cadastrados e cumprimentos.
- Captura de fotos, análise visual e busca de imagens.
- Expressões, cartões informativos, legendas e detecção de mãos/presença.
- Ferramentas de instalação e scripts para modo automático **disponíveis no repositório-base**.

**Não presumir que o modo automático está instalado nesta TV Box:** na adaptação testada, `systemctl restart robo-byte` anteriormente informou que a unidade não existia, e o robô foi iniciado manualmente com `bash iniciar.sh`.

## 6. Funcionalidades desenvolvidas na adaptação SOS

### 6.1. Reconhecimento determinístico de emergências

Arquivo: `robo/comandos.py`.

- Listas de padrões de **emergência alta**, **emergência média** e **expressões sem emergência**.
- Normalização de fala, pontuação, acentos e vocativos como “Byte”, “robô” e “ei”.
- Consideração de regionalismos, frases curtas, falas imperfeitas e transcrições incompletas.
- Proteções contra menções sem pedido de ajuda, como “isso não é uma emergência” ou situações fictícias em filmes.
- Prioridade de comandos de SOS em relação à entrada de nomes do reconhecimento facial.
- Regras locais (`regex`), sem exigir resposta de LLM para decidir se há um SOS.

A função `classificar_emergencia(texto)` retorna `"alta"`, `"media"` ou `None`. A função `entender()` retorna `("emergencia", nivel)` para pedidos detectados. `interpretar_resposta(texto)` reconhece afirmação/negação na confirmação.

**Exemplos testados na TV Box:**

| Frase | Classificação observada |
|---|---|
| `Socorro!` | `alta` |
| `Não consigo respirar` | `alta` |
| `Não estou bem` | `media` |
| `Estou me sentindo mal` | `alta` |
| `Isso não é uma emergência` | `None` |
| `No filme o socorro demorou` | `None` |
| `sim` (interpretação de resposta) | `sim` |
| `não` (interpretação de resposta) | `nao` |

A cobertura de frases não é completa. Falsos positivos e negativos são possíveis; há risco especial em negações e frases não previstas.

### 6.2. Fluxo de confirmação

Arquivo: `robo/robo.py`.

- **Alta:** inicia o alerta diretamente.
- **Média:** pergunta “Você precisa de ajuda? Responda sim ou não.”
- **Resposta positiva:** envia o alerta.
- **Resposta negativa:** cancela o alerta.
- **Sem resposta:** janela configurada de **30 segundos**; o estado expira na próxima interpretação de uma fala.
- **Pedido grave durante confirmação:** tem prioridade sobre a confirmação pendente.

Foi adicionado o estado `self.confirmacao_emergencia_ate`. As regras anteriores de reconhecimento facial, aprendizado do nome e demais comandos foram mantidas. **A lógica foi verificada sintaticamente e em testes de classificação; não há evidência registrada de uma bateria ponta a ponta completa do fluxo média → sim/não no dispositivo.**

### 6.3. Telegram — alerta de texto

Arquivo: `robo/alerta.py`.

- `MODO_ENVIO = "telegram"` na configuração observada.
- `gerar_mensagem()` reúne horário, data, nome quando fornecido, origem e motivo.
- `enviar()` permite modo de simulação ou Telegram.
- `carregar_credenciais()` lê o arquivo externo `/root/.config/robo-byte/telegram.env` quando necessário.
- HTTPS POST para `sendMessage`, com timeout e validação da resposta JSON `ok`.
- Mensagens do estágio atual são identificadas como **TESTE — NÃO É EMERGÊNCIA**.
- **Importante:** durante os testes, o nome enviado pelo `robo.py` foi `None` (pessoa não identificada), mesmo com a possibilidade de reconhecimento facial herdada da base.

**Não retirar a indicação “TESTE” e não configurar familiares para dependência real antes de validação específica de segurança, conectividade, consentimento e resposta.**

### 6.4. Telegram — fotografia complementar

Arquivos: `robo/alerta.py`, `robo/robo.py`, `rosto/rosto.js`.

- Foi adicionada `enviar_foto(foto: bytes, legenda=...)`, que usa `sendPhoto` com multipart/form-data.
- Valida a assinatura JPEG (`ffd8ff`), tipo `bytes` e limite implementado de **10 MiB**.
- Obtém o identificador do chat e o token da configuração, sem colocá-los no README.
- Na primeira versão da TV Box, a função de foto tinha uma restrição de destinatário **hardcoded**. **Na cópia destinada ao GitHub, esse trecho foi removido e o destino é lido de `TELEGRAM_CHAT_ID`**. Essa correção **não foi aplicada à TV Box**; conferir permissões e autorização do destinatário ao configurar novo chat.
- `robo.py` envia **primeiro o texto**, depois solicita foto ao celular pelo `pedir_foto(contagem=0, mostrar=False)` e tenta enviá-la ao Telegram.
- O envio de texto usa `asyncio.to_thread` para não bloquear o loop principal enquanto realiza o POST HTTPS.
- A tentativa de foto é opcional; falha de câmera não cancela o alerta de texto já tentado.
- A foto é recebida como bytes, sem necessidade de salvá-la no disco por esse fluxo.
- A captura depende de `camera_ok`, `visao.ligada`, conexão do rosto e retorno do Android.

**Nota técnica:** a tentativa de fotografia acontece após a tentativa do texto, mesmo se o POST do texto retornar falha. O comportamento deve ser revisado de acordo com os requisitos futuros de entrega e privacidade.

### 6.5. Otimização de foto no Android

Arquivo: `rosto/rosto.js`, função `tirarFoto()`.

- Antes: `fotografar(4000, 0.9, ...)`.
- Depois: `fotografar(1280, 0.75, ...)`.
- Passou a registrar falhas de captura e HTTP no console, em vez de ignorar silenciosamente todas as exceções do `fetch()`.
- Motivo: reduzir tamanho do JPEG e possíveis atrasos na transferência.

**Limitação:** o erro de timeout de foto foi registrado antes dessa otimização. Não há resultado conclusivo informado após a última alteração sobre repetibilidade da captura.

## 7. Inventário de arquivos e alterações conhecidas

| Caminho | Responsabilidade | Situação na adaptação |
|---|---|---|
| `robo/comandos.py` | Regras e classificação de comandos | **Modificado**: padrões de SOS, negativas, níveis e respostas |
| `robo/robo.py` | Orquestração | **Modificado**: envio real de teste, confirmação média, envio opcional de foto |
| `robo/alerta.py` | API do Telegram | **Criado/retrabalhado na adaptação**: texto, credenciais e foto |
| `rosto/rosto.js` | Interface Android | **Modificado**: redução do JPEG e logs de falha |
| `requirements.txt` | Dependências | **Modificado** anteriormente: `python-dotenv>=1.0` |
| `.gitignore` | Arquivos excluídos do Git | **Modificado**: `*.env` na TV Box; na cópia Pop!_OS, `modelos/`, `.venv/`, `__pycache__/`, `*.pyc`, `*.bak*` adicionados |
| `robo/personalidade.txt` | Personalidade do robô | **Corrigido localmente**: bytes inválidos de codificação UTF-8; preservar backup |
| `/root/.config/robo-byte/telegram.env` | Token e chat do bot | **Criado fora do projeto**; permissões restritas; **NUNCA PUBLICAR** |
| `/swapfile` | Memória virtual Linux | **Criado/ativado**: 2 GiB; persistência pós-reinício ainda não confirmada |
| `iniciar.sh`, `ativar_modo_automatico.sh`, `desativar_modo_automatico.sh` | Inicialização e automação | Apenas **permissão de execução** alterada de `100644` para `100755`, sem alteração de conteúdo no diff |
| `robo/servidor.py` | API/servidor | Utilizado; **sem alteração comprovada** |
| `robo/voz.py`, `robo/ouvido.py`, `robo/transcricao.py` | Voz e transcrição | Utilizados; **sem alteração comprovada** |
| `robo/visao.py`, `robo/config.py` | Visão e parâmetros | Utilizados; **sem alteração comprovada** |
| `ferramentas/automatico.py`, `ativar_modo_automatico.sh` | Automação da base | Disponíveis na origem; implantação local não confirmada |
| `LICENSE`, `NOTICE` | Licença e atribuição | **Preservar na publicação** |
| `COMANDOS-ROBO-BYTE.md`, `LEIA-ME-B13.md`, `CONFIGURAR-CELULAR.md` | Documentação original | Preservar ou atualizar com atribuição, conforme revisão |

### Conferência concreta do Git na TV Box (04/12/2026)

`git status --short` mostrou como modificados `.gitignore`, `ativar_modo_automatico.sh`, `desativar_modo_automatico.sh`, `iniciar.sh`, `requirements.txt`, `robo/comandos.py`, `robo/personalidade.txt`, `robo/robo.py`, `rosto/rosto.js`; como novo, `robo/alerta.py`; e diversos backups não rastreados. `git diff --stat` (que não inclui arquivos ainda não rastreados) registrou **9 arquivos rastreados, 233 linhas adicionadas e 35 removidas**. `git diff --summary` confirmou **somente troca de modo `100644 → 100755`** nos três scripts `.sh`. O diff de `requirements.txt` mostra `python-dotenv>=1.0`; o de `.gitignore`, `*.env`.

O projeto foi copiado para o Pop!_OS em `~/Documentos/projetos/robo-byte-sos` por `rsync`, com **70 arquivos efetivamente transferidos** e cerca de **833,52 MB** recebidos, incluindo modelos ONNX necessários à execução local, mas **ignorados pelo Git**. Foram excluídos do `rsync`: `.git/`, `.venv/`, `__pycache__/`, `*.pyc`, `*.env`, `*.bak*`, `dados/`, `fotos/`, `*.wav`, `chave_web.txt`. O repositório independente foi iniciado no notebook com `git init -b main`.

Esta tabela registra **somente o que foi evidenciado**. Para uma auditoria exaustiva das mudanças de conteúdo em relação à origem, ainda é necessário analisar o `git diff` completo e quaisquer configurações locais, sem publicar segredos nem dados pessoais.

## 8. Principais problemas encontrados e soluções

| Problema / sintoma | Diagnóstico observado | Solução aplicada ou situação |
|---|---|---|
| Projeto pesado para 2 GB de RAM | Memória quase esgotada; processos lentos ou encerrados | Criado/ativado `/swapfile` de 2 GiB; checar persistência e otimização |
| Swap ausente após nova sessão/reinício | `free -h` mostrou `Swap: 0B` | `swapon /swapfile` restaurou 2 GiB; inicialização automática não verificada |
| Processo Python suspenso | `ps` mostrava `STAT=Tl`; requisição web não respondia | `kill -CONT <PID>` retomou o processo (`Sl`); `curl` voltou com HTTP 200 |
| Chrome: `ERR_CONNECTION_REFUSED` | Porta 8000 sem servidor respondendo | Iniciar com `bash iniciar.sh`, testar `curl`, depois `adb reverse` |
| Chrome: “sem conexão com o computador” | Servidor travado/suspenso ou enlace interrompido | Inspecionar porta, processos, memória, conexão USB e WebSocket |
| Áudio sem som no celular | Áudio depende do AudioContext no Chrome; houve episódios de desconexão | Reinício/retomada e reconexão ajudaram; causa definitiva **não comprovada** |
| Entrada de voz não era reconhecida via túnel do notebook | Fluxo de microfone funcionou quando Android foi ligado diretamente à TV Box | Passar a usar o USB direto com `adb reverse tcp:8000 tcp:8000` |
| Bytes inválidos em `personalidade.txt` | `UnicodeDecodeError` ao carregar UTF-8 | Corrigidos os bytes problemáticos e mantido backup |
| Alertas não chegavam de verdade | Código usava `modo="simulacao"` | Integração `telegram` configurada, credenciais carregadas e envio de teste recebido |
| Credenciais inicialmente não carregadas automaticamente | Variáveis ausentes do processo ou arquivo incompleto | Arquivo protegido e `carregar_credenciais()`; checagem posterior mostrou token e chat configurados |
| Token exposto em fase de desenvolvimento | Risco de comprometimento de credenciais | Token rotacionado; não registrar ou publicar o valor |
| `systemctl restart robo-byte` falhou | Serviço não instalado/registrado na TV Box utilizada | Usar `bash iniciar.sh`; automação permanece pendente |
| Diversas frases SOS não reconhecidas | Lacunas nas expressões regulares e transcrição | Ampliação de `EMERGENCIA_ALTA`, `EMERGENCIA_MEDIA`, negativas e normalização |
| Falsos positivos de SOS | Menções em nomes, filmes, negações e conversas comuns | Regras específicas de exclusão e testes |
| Problemas em testes de import de staging | `sys.path`/pacote mal configurado; uso de `__file__` em teste | Ajustado o modo de validação; não confundir falha do harness com falha funcional |
| Testes de regex com erro | Combinações regex inválidas e padrões mal concatenados | Correções de sintaxe; validações automatizadas e casos isolados |
| Foto enviada somente algumas vezes | `ClientDisconnect`, timeout `o celular não mandou a foto a tempo` | Redução 4000→1280 px, qualidade 0,9→0,75 e logs; precisa de reteste |
| Erro no shell: `]python3: command not found` | Caractere extra antes de `python3` | Comando reenviado corretamente; não alterou arquivos na primeira tentativa |

### Diagnóstico útil

```bash
# Na TV Box
cd /root/robo-assistente-b13
adb devices
adb reverse tcp:8000 tcp:8000
curl -sS -o /dev/null -w 'HTTP %{http_code}\n' --max-time 10 http://127.0.0.1:8000/
ss -ltnp | grep ':8000'
free -h
ps -eo pid,stat,pcpu,pmem,comm --sort=-pcpu | head
```

**Atenção:** um processo com estado `T` está parado/suspenso. O comando `kill -CONT` apenas retoma o PID indicado; use o PID atual, nunca um número antigo copiado de outro teste.

## 9. Testes registrados

### Testes de classificação e scripts

- Uma bateria intermediária obteve **115/137**.
- Após ajustes, outra execução obteve **128/137**.
- Foi relatada uma etapa posterior com **134/137** testes aprovados (**97,8%**). As três falhas restantes devem ser identificadas pela bateria exata, caso ainda exista.
- Uma verificação pontual posterior na própria TV Box confirmou **seis classificações e duas respostas** (`sim`/`não`), todas com resultados esperados.
- `robo.py` e `alerta.py` passaram em verificações de **sintaxe** após as alterações mostradas; sintaxe válida **não equivale** a teste funcional completo.

### Testes simulados de Telegram/foto

- `sendPhoto` foi testado por *mock* do `urllib.request.urlopen`.
- Teste conferiu JPEG aceito, endpoint `/sendPhoto`, campos multipart e interpretação de `{"ok": true}`.
- **Nenhuma conexão real foi realizada nesse teste simulado.**

### Teste real relatado

- Usuário confirmou recebimento de **mensagem e fotografia no Telegram**, após pedir ajuda por voz no celular ligado por USB à TV Box.
- Em tentativa posterior, houve `ClientDisconnect` e timeout de imagem; o alerta de texto tinha fluxo independente.
- `rosto.js` foi otimizado depois desse problema; **a confiabilidade após a mudança não foi comprovada no histórico**.

### Roteiro de aceitação pendente (ambiente controlado)

1. Conferir que o robô está em **modo de teste** e que o único destinatário configurado é autorizado.
2. Pedir “Socorro!”: observar reconhecimento, tentativa de texto e eventual foto.
3. Dizer “Não estou bem” e responder “não”: nenhum alerta deve ser enviado.
4. Dizer “Não estou bem” e responder “sim”: deve enviar o alerta de teste.
5. Testar câmera indisponível: texto precisa funcionar mesmo sem foto.
6. Testar internet ausente e reconexão: registrar comportamento e evitar falsa confirmação de entrega.
7. Repetir tentativas de foto para medir sucesso e latência, **sem envio em massa**.
8. Verificar áudio, WebSocket e estabilidade ao longo do uso; documentar resultados.

Os testes que resultam em notificações devem ser feitos **somente com autorização do dono do chat** e com a identificação explícita “TESTE — NÃO É EMERGÊNCIA”.

## 10. Como executar no ambiente utilizado

### Conectar à TV Box a partir do Pop!_OS

```bash
ssh root@<IP_DA_TV_BOX>
```

O IP local da TV Box varia conforme a rede e deve ser identificado durante a configuração.

### Iniciar manualmente

```bash
cd /root/robo-assistente-b13
adb devices                           # confirmar Android autorizado
adb reverse tcp:8000 tcp:8000         # mapear localhost:8000 no celular
swapon /swapfile                      # somente se o swap existir e estiver inativo
bash iniciar.sh
```

No celular Android, abrir `http://localhost:8000` no Chrome, conceder permissões de microfone/câmera e tocar no rosto para acordar o Byte, se necessário. **Manter o terminal de inicialização aberto** enquanto estiver usando o processo em primeiro plano.

### Verificações rápidas

```bash
curl -I --max-time 5 http://127.0.0.1:8000/
free -h
```

O próprio `iniciar.sh` também pode executar `adb reverse`, de acordo com sua versão local.

## 11. Configuração do Telegram e proteção de dados

**Exemplo ilustrativo de configuração** (não publicar credenciais verdadeiras):

```dotenv
TELEGRAM_BOT_TOKEN=COLOQUE_SEU_TOKEN_AQUI
TELEGRAM_CHAT_ID=COLOQUE_O_CHAT_ID_AUTORIZADO
```

- Na instalação documentada, o arquivo real está **fora do repositório**, em `/root/.config/robo-byte/telegram.env`, com permissão restrita (`600`).
- O token e o `chat_id` reais não devem constar no README, em capturas de terminal, logs públicos, exemplos de código ou commits.
- Um bot do Telegram **não envia mensagens para um número telefônico arbitrário**. O destinatário precisa ter iniciado conversa com o bot e autorizado o envio, conforme fluxo da plataforma.
- **Corrigido na cópia do Pop!_OS:** a ocorrência de `chat_id` de testes escrita diretamente em `enviar_foto()` foi removida, com validação de sintaxe; a TV Box permaneceu inalterada. Revalidar a proteção de destinatários antes de distribuir para terceiros, porque o destino agora segue o ambiente configurado.
- Auditar também `robo/config.py`, URLs, chaves de IA, backups e os arquivos eventualmente ignorados pelo Git.
- As fotografias enviadas podem mostrar pessoas e o interior de uma residência. Estabelecer finalidade, consentimento, retenção e controles de acesso adequados; observar a LGPD e demais regras aplicáveis.

### Não publicar

```text
/root/.config/robo-byte/telegram.env
*.env
chave_web.txt
.venv/
__pycache__/
modelos/
dados/
fotos/
*.wav
*.bak.*
/swapfile
```

**A lista é preventiva, não dispensa auditoria.** Se os dados de testes contiverem tokens ou identificadores em arquivos rastreados anteriormente, o `.gitignore` **não remove informações já existentes no histórico do Git**. Trocar qualquer token exposto e revisar o histórico antes de publicar.

## 12. O que não foi implementado ou não está validado

| Item | Situação |
|---|---|
| Detecção automática de quedas ou inconsciência | **Não implementada** |
| Monitoramento 24 h com tolerância a falhas | **Não validado** |
| Uso sem celular/microfone/câmera externos | **Não disponível nesta montagem** |
| Confirmação real de atendimento por familiares | **Não implementada** |
| Envio a múltiplos contatos reais | **Não implementado** |
| Chamadas telefônicas, SMS ou WhatsApp | **Não implementados** |
| Reconhecimento facial no nome do alerta SOS | **Não integrado**: `None` nos envios observados |
| Envio persistente/retentativas confiáveis com internet fora | **Não implementado** |
| Proteção robusta contra alertas repetidos | **Não comprovada** |
| Inicialização automática via systemd | **Não instalada/confirmada nesta TV Box** |
| Swap persistente após reinicialização | **Não confirmado** |
| Envio de foto em sucessivas emergências | **Funcionou uma vez; falha posterior; otimização não revalidada** |
| Reprodução de áudio sem intermitências | **Não validada** |
| Operação clínica/assistiva real | **Não validada; uso educacional** |

## 13. Recomendações técnicas futuras

Prioridade sugerida:

1. **Auditoria do código e publicação segura:** inspecionar `git diff`, `.gitignore`, eventuais dados pessoais e credenciais hardcoded, preservar créditos e licença.
2. **Estabilidade:** serviço de inicialização automática, watchdog, swap persistente e verificação da câmera/Chrome/ADB.
3. **Teste de ponta a ponta:** confirmar emergência alta, média/sim, média/não, perda de internet, timeouts e mensagens duplicadas.
4. **Observabilidade:** logs estruturados, sem dados pessoais ou tokens, e identificação clara dos erros de foto/áudio.
5. **Telegram:** chat configurável, confirmação de recebimento, prevenção de duplicatas e, somente depois de validação, múltiplos responsáveis.
6. **Recursos opcionais:** botão SOS acessível, nome via reconhecimento facial, histórico com retenção mínima e lembretes.

## 14. Como copiar os arquivos da TV Box para o Pop!_OS

**Fazer a cópia no terminal do Pop!_OS (não dentro do SSH)**. Usar `rsync` se ele estiver instalado nas duas máquinas. Este comando copia o **código-fonte e arquivos de documentação**, sem ambientes virtuais, modelos grandes, fotos pessoais, dados biométricos, chaves, backups e metadados Git da origem:

```bash
mkdir -p ~/Documentos/projetos/robo-byte-sos
rsync -avh --progress \
  --exclude='.git/' \
  --exclude='.venv/' \
  --exclude='__pycache__/' \
  --exclude='modelos/' \
  --exclude='dados/' \
  --exclude='fotos/' \
  --exclude='chave_web.txt' \
  --exclude='*.env' \
  --exclude='*.bak.*' \
  --exclude='*.wav' \
  root@<IP_DA_TV_BOX>:/root/robo-assistente-b13/ \
  ~/Documentos/projetos/robo-byte-sos/
```

**Antes de executar de fato:** confirmar a existência de `rsync` nos dois computadores e listar arquivos locais que podem conter dados pessoais ou credenciais em outros nomes. O inventário/auditoria deve vir antes de qualquer publicação. Essa cópia **não é um backup integral pronto para rodar sem instalar os modelos**, pois `modelos/` e `.venv/` foram excluídos de propósito. Para backup privado integral, usar um destino separado e com acesso restrito, nunca o repositório público.

### Publicação no GitHub — somente depois da auditoria

1. Atualizar este README e conservar o `LICENSE`, `NOTICE` e atribuições originais.
2. Confirmar que a cópia publicada é a versão local sem `chat_id` hardcoded e que os destinatários são configurados com autorização.
3. Revisar `git status`, os arquivos a incluir e os segredos antes do commit.
4. Criar um repositório próprio e usar Git a partir do diretório copiado, sem reutilizar por engano o `origin` do professor.
5. Cadastrar o novo repositório remoto e enviar os commits após confirmar os arquivos selecionados.

Exemplo de comandos **somente após validar os arquivos e criar o destino no GitHub**:

```bash
cd ~/Documentos/projetos/robo-byte-sos
git status --short # git init -b main já foi executado na cópia local
# revisar conteúdo, .gitignore, LICENSE, NOTICE e segredos
git add .
git diff --cached --stat
# revisar novamente: git diff --cached
git commit -m "docs: documenta adaptacao Robô Byte SOS"
# configurar o remoto próprio antes de git push
```

**Não execute `git add .` antes da revisão de segurança.** Se houver dúvida, comece por `git add` selecionando explicitamente apenas arquivos seguros.

## 15. Auditoria final obrigatória para fechar esta documentação

Executar na TV Box e conferir as saídas (evitar colar conteúdos secretos em chats públicos):

```bash
cd /root/robo-assistente-b13
printf '\n=== GIT ===\n'
git status --short
printf '\n=== ALTERAÇÕES ===\n'
git diff --stat
printf '\n=== ARQUIVOS DO PROJETO ===\n'
find . -maxdepth 2 -type f \
  ! -path './.git/*' ! -path './.venv/*' \
  ! -path './modelos/*' ! -path './dados/*' ! -path './fotos/*' \
  | sort
```

Complementar com inspeção segura de `git diff` **sem compartilhar chaves, tokens ou informações pessoais**. Essa etapa permite registrar com precisão tudo o que foi alterado em relação ao projeto-base e o estado de cada módulo.

---

**Referência principal:** [Robô Byte para BTV B13, repositório-base](https://github.com/marcosroquerosa/robo-assistente-b13). Este README documenta uma adaptação acadêmica e não substitui as instruções, créditos e termos de licença do projeto original.

## 16. Preparação comprovada para publicação no Pop!_OS

- Destino dos fontes: `~/Documentos/projetos/robo-byte-sos/`.
- Git local novo criado com branch inicial `main`; nenhum push confirmado nesta etapa.
- Arquivo `README.md` original foi copiado da TV Box; **preservar uma cópia sob nome diferente** antes de substituir por este documento.
- Permanecem no diretório local modelos grandes (~833 MB transferidos no total), mas `modelos/` consta no `.gitignore`; isso não os remove do disco e não os envia para o GitHub.
- `robo/alerta.py` foi ajustado somente na cópia Pop!_OS para deixar de exigir um `chat_id` de teste fixo na função de fotografia. Essa mudança ainda não passou por teste ponta a ponta com destino configurável.
- Antes do commit, revisar `git status --short`, `git check-ignore -v modelos/parakeet-ptBR/encoder-model.int8.onnx`, `git diff --cached --stat` e uma varredura de arquivos de texto/configuração. A varredura inicial encontrou apenas o chat fixo, **mas esse resultado não prova ausência total de segredos**.
- Não publicar os tokens reais, dados de reconhecimento facial, fotos da pessoa, arquivos `.env`, nem chaves de serviços de IA.

**Nota de documentação:** horários de arquivos, resultados de testes e saídas de terminal são evidências do ambiente observado; não representam certificação de confiabilidade para uso assistivo real.

## Ferramentas de inteligência artificial utilizadas

### Claude Code

Utilizado principalmente nas etapas iniciais de implementação e testes:

- Ampliação das expressões de emergência em português brasileiro.
- Implementação e revisão de padrões de reconhecimento.
- Desenvolvimento de testes automatizados.
- Identificação de falsos positivos e falsos negativos.
- Apoio na configuração inicial dos alertas pelo Telegram.

Durante a evolução do reconhecimento de emergências, foram executadas
baterias de 137 casos, com um resultado relatado de 134 aprovações.

### ChatGPT (OpenAI)

Utilizado como ferramenta de apoio técnico, com orientações passo a passo:

- Diagnóstico e correção de problemas na TV Box.
- Integração dos níveis de emergência alta e média.
- Implementação do envio de fotografias pelo Telegram.
- Análise de falhas de conexão, áudio e memória.
- Otimização da captura de fotografias.
- Preparação do Git, GitHub e documentação.
- Orientação para testes e validação das funcionalidades.

### Validação humana

Os resultados gerados com auxílio das ferramentas foram conferidos
por meio da execução de comandos, análise de logs e testes práticos.

A utilização de inteligência artificial não substitui a necessidade
de verificar o funcionamento, a segurança e a confiabilidade do sistema.
