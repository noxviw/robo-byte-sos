## 🤝 De onde veio e quem merece crédito

Este trabalho é uma **adaptação acadêmica** do projeto [**Robô Byte para BTV B13 — marcosroquerosa**](https://github.com/marcosroquerosa/robo-assistente-b13), que já oferecia a arquitetura de servidor, rosto, voz, câmera, reconhecimento facial, instalação e componentes de conversação.

Preservamos os avisos e documentos do projeto original: [licença Apache 2.0](LICENSE), [NOTICE](NOTICE), [README original](README_ORIGINAL_B13.md), [guia da TV Box](LEIA-ME-B13.md) e [configuração do celular](CONFIGURAR-CELULAR.md).

Os arquivos GIF em `assets/` foram **criados especificamente para este README** e não utilizam personagens, sprites ou conteúdos de terceiros.

<div align="center">

---

<div align="center">

<img src="assets/byte-hero.gif" alt="Robô Byte SOS: animação original de um robô, terminal e sinal de alerta" width="100%" />

<br/>

**Uma voz pode iniciar um pedido de ajuda. O Byte ajuda a fazer esse aviso chegar.**

Assistente experimental para pessoas idosas e pessoas com deficiência, construído a partir de uma **TV Box com Debian**, reconhecimento de voz em português e **alertas pelo Telegram com fotografia opcional**.

<p>
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Debian-A81D33?style=for-the-badge&logo=debian&logoColor=white" alt="Debian" />
  <img src="https://img.shields.io/badge/Telegram-26A5E4?style=for-the-badge&logo=telegram&logoColor=white" alt="Telegram" />
  <img src="https://img.shields.io/badge/Android-3DDC84?style=for-the-badge&logo=android&logoColor=white" alt="Android" />
</p>

<img src="https://img.shields.io/badge/STATUS-PROT%C3%93TIPO_ACAD%C3%8AMICO-ffbd66?style=flat-square" alt="Protótipo acadêmico" />
<img src="https://img.shields.io/badge/IDIOMA-PT--BR-54dfcf?style=flat-square" alt="Português brasileiro" />
<img src="https://img.shields.io/badge/BASE-APACHE_2.0-8f9aa8?style=flat-square" alt="Licença da base Apache 2.0" />

**[Como funciona](#-na-prática)** · **[Tecnologias](#-o-que-tem-por-trás)** · **[Executar](#-colocando-o-byte-no-ar)** · **[Histórico completo](docs/HISTORICO_TECNICO.md)**

</div>

---

## 👋 Oi, eu sou o Byte.

Eu escuto comandos, respondo por voz e reconheço expressões de emergência em **português brasileiro**. Quando alguém pede socorro, preparo um aviso pelo Telegram; se a câmera do celular estiver disponível, também tento enviar uma imagem do momento.

Não é um produto pronto para uso assistencial: este é um **experimento acadêmico**, desenvolvido, testado, depurado e documentado na prática.

> [!CAUTION]
> **Não utilize como único recurso de emergência.** O sistema não é certificado para uso médico ou monitoramento contínuo. Voz, câmera, energia, internet e envio de mensagens podem falhar. Alertas e fotos foram validados em testes controlados, não em operação assistencial real.

## 🚨 Na prática

<div align="center">
  <img src="assets/byte-fluxo.gif" alt="Animação original do fluxo: voz detectada, classificação, Telegram e foto opcional" width="100%" />
</div>

| Quando alguém diz... | O que acontece |
|:--|:--|
| **“Socorro!”** | 🔴 Emergência alta: o Byte tenta enviar o aviso imediatamente. |
| **“Não consigo respirar!”** | 🔴 Prioriza o envio, mesmo contendo a palavra “não”. |
| **“Não estou bem.”** | 🟡 Emergência média: o Byte pede confirmação. |
| **“Sim, preciso de ajuda.”** | 📩 Depois da confirmação, tenta enviar texto e foto. |
| **“Não, deixa pra lá.”** | ⛔ Cancela o alerta pendente. |
| **“No filme o socorro demorou.”** | 🧠 Reconhece como conversa comum, sem SOS. |

A **fotografia não é obrigatória** para o aviso: o texto é enviado primeiro. Quando a câmera falha ou não responde a tempo, o Byte registra o problema e mantém o alerta textual.

<details>
<summary><strong>🧭 Ver o fluxograma do sistema</strong></summary>

```mermaid
flowchart TD
    A[Pessoa fala] --> B[Microfone do Android]
    B --> C[Reconhecimento / transcrição na TV Box]
    C --> D{Pedido de ajuda?}
    D -->|Não| E[Conversa e comandos comuns]
    D -->|Alta| F[Enviar alerta de texto]
    D -->|Média| G[Solicitar confirmação]
    G -->|Sim| F
    G -->|Não| H[Cancelar]
    F --> I{Câmera disponível?}
    I -->|Sim| J[Capturar e tentar enviar foto]
    I -->|Não| K[Manter alerta textual]
```

</details>

## 🧩 O que já funciona

- **Comandos de emergência:** regras específicas para frases diretas, pedidos ambíguos, regionalismos, negações e respostas curtas.
- **Prioridade de urgência:** emergências altas disparam o fluxo sem confirmação; médias solicitam resposta.
- **Mensagem pelo Telegram:** inclui data, horário, origem e motivo; testes foram marcados explicitamente como *não emergência*.
- **Foto complementar:** captura pelo Chrome do Android e envio via `sendPhoto`; uma execução real com mensagem e foto foi confirmada.
- **Interface animada e conversação:** recursos herdados e adaptados do projeto-base.
- **Execução na TV Box:** servidor Python, navegador no Android e ligação USB com `adb reverse`.

**Ainda em validação:** repetibilidade das fotos, funcionamento prolongado sem interrupções, áudio em sessões extensas e todos os caminhos de confirmação de emergência média.

## 🛠️ O que tem por trás

| Parte do sistema | Tecnologias | Para quê? |
|:--|:--|:--|
| Sistema | **Debian, Linux ARM, Bash** | Rodar na TV Box |
| Backend | **Python 3, `asyncio`** | Coordenar o Byte e os eventos |
| Servidor | **FastAPI, Uvicorn, WebSocket** | Conversa em tempo real com a interface |
| Interface | **HTML, CSS, JavaScript, Canvas** | Rosto, câmera e áudio no navegador |
| Voz de entrada | **Vosk + Parakeet / ONNX** | Reconhecer e transcrever fala |
| Voz de saída | **Piper TTS** | Falar com a pessoa |
| Visão | **OpenCV, YuNet, SFace, ONNX** | Recursos de imagem e reconhecimento facial da base |
| Conversação | **IA remota configurada no projeto-base** | Respostas abertas quando disponível |
| Segurança / SOS | **Regex e normalização de texto** | Detectar emergências sem depender da IA generativa |
| Notificações | **Telegram Bot API + `urllib` + `python-dotenv`** | Texto, foto e credenciais externas |
| Desenvolvimento | **Git, SSH, rsync, Pop!_OS** | Evoluir, depurar e documentar |

Os modelos de reconhecimento e síntese de voz são arquivos grandes. **Eles não estão no repositório**: os procedimentos originais de instalação e obtenção dos modelos continuam na documentação da base.

## 🗂️ Arquivos que realmente importam

| Arquivo | Responsabilidade |
|:--|:--|
| [`robo/comandos.py`](robo/comandos.py) | Classificação de SOS e interpretação de confirmações |
| [`robo/robo.py`](robo/robo.py) | Fluxo de emergência, interação e pedido de fotografia |
| [`robo/alerta.py`](robo/alerta.py) | Envio de texto e JPEG pelo Telegram |
| [`rosto/rosto.js`](rosto/rosto.js) | Captação de foto, microfone e interface do celular |
| [`requirements.txt`](requirements.txt) | Dependências, incluindo `python-dotenv` |
| [`.gitignore`](.gitignore) | Exclusão de segredos, modelos e temporários |
| [`iniciar.sh`](iniciar.sh) | Inicialização da aplicação |

📚 O inventário completo de **arquivos alterados, originais e não modificados**, com os motivos e os testes, está no [histórico técnico](docs/HISTORICO_TECNICO.md).

## ▶️ Colocando o Byte no ar

A configuração demonstrada usa **TV Box com Debian + celular Android conectado diretamente por USB**. O celular fornece **microfone, câmera, tela e alto-falante**; o processamento fica na TV Box.

```bash
# Na TV Box, depois de instalar dependências e modelos
cd /root/robo-assistente-b13
adb devices                        # o Android deve aparecer como "device"
adb reverse tcp:8000 tcp:8000
bash iniciar.sh
```

No Chrome do celular, acesse **`http://localhost:8000`**, permita câmera e microfone e toque no rosto do Byte para ativá-lo, se estiver dormindo.

**Detalhe importante:** `iniciar.sh` executa o protótipo no ambiente já preparado, mas **não dispensa a instalação inicial**. A conexão USB e o acesso à internet continuam necessários para os recursos usados nos testes.

<details>
<summary><strong>🔐 Como configurar o Telegram com segurança</strong></summary>

Na TV Box, use um arquivo local protegido e não versionado:

```text
/root/.config/robo-byte/telegram.env
```

```dotenv
TELEGRAM_BOT_TOKEN=SEU_TOKEN_AQUI
TELEGRAM_CHAT_ID=CHAT_AUTORIZADO_AQUI
```

O código carrega essas variáveis automaticamente quando disponíveis. Restrinja as permissões (`chmod 600`) e **não publique tokens, fotos pessoais, identificadores de chats, gravações ou cadastros de rostos**.

A cópia do projeto preparada para GitHub não contém o Chat ID de teste fixo que existia anteriormente no envio de foto. A TV Box de demonstração poderá ter uma versão diferente e deve ser tratada separadamente.

</details>

## 🧪 Testes: a parte em que a teoria encontra a TV Box

| Verificação | Resultado observado |
|:--|:--|
| Bateria maior de frases e comandos | **134/137 aprovados** (97,8%); três falhas residuais relatadas |
| Teste pontual na TV Box | **8/8** classificações e respostas corretas |
| Telegram | Envio de mensagem real confirmado em testes |
| Foto de SOS | **Mensagem + foto recebidas** em teste real |
| Repetição de fotos | Tentativa falhou por timeout / `ClientDisconnect`; captura foi otimizada, mas a confiabilidade ainda precisa ser medida |
| Servidor na porta 8000 | Recuperou funcionamento após processo suspenso; verificado com `HTTP 200` |
| Operação contínua | **Ainda não validada** |

<details>
<summary><strong>🧯 Bugs reais, soluções reais</strong></summary>

- **Pouca RAM:** TV Box com cerca de 2 GiB; adicionados 2 GiB de swap (persistência após reinício ainda pendente).
- **Processo suspenso (`Tl`):** retomado com `kill -CONT`, restaurando resposta do servidor.
- **Sem conexão no Chrome:** diagnóstico de processo, porta 8000 e redirecionamento USB.
- **Som intermitente:** reinicialização e reconexão ajudaram, mas causa definitiva não foi comprovada.
- **`UnicodeDecodeError`:** arquivo `robo/personalidade.txt` corrigido.
- **Falsos positivos de SOS:** refinamento de expressões regulares, negações e frases comuns.
- **Foto que não chegava:** redução de 4000 px / 90% para **1280 px / 75%**, com registro de erros no navegador.
- **Telegram:** integração de `sendMessage` e `sendPhoto`, com credenciais fora do código.

➡️ [Todos os problemas, comandos, decisões, alterações e pendências no histórico técnico](docs/HISTORICO_TECNICO.md).

</details>

## 🔭 Próximas ideias

- [ ] Autoinicialização e recuperação confiável após falhas.
- [ ] Swap persistente após reinicialização.
- [ ] Proteção contra alertas repetidos e validação do recebimento.
- [ ] Testes repetidos de foto, voz e comunicação em sessões longas.
- [ ] Histórico de incidentes com cuidados de privacidade.
- [ ] Identificação da pessoa por rosto, quando houver cadastro e consentimento.
- [ ] Integração com contatos autorizados e mecanismos de escalonamento.
- [ ] Avaliação de botão físico e detecção de quedas (exigem hardware/validação apropriados).

---

**🤖 BYTE SOS**

*Tecnologia assistiva começa com uma pergunta simples: e se alguém precisar de ajuda?*

**[📖 Ver a documentação técnica completa](docs/HISTORICO_TECNICO.md)**

</div>

## 🤖 Inteligência artificial no desenvolvimento

O Robô Byte SOS foi desenvolvido a partir do projeto original
[Robô Assistente B13](https://github.com/marcosroquerosa/robo-assistente-b13).

Durante o desenvolvimento, utilizamos ferramentas de IA como apoio:

- 🟣 **Claude Code:** implementação de funcionalidades, revisão de código e testes automatizados.
- 🟢 **ChatGPT (OpenAI):** auxílio na programação, depuração, integração com o Telegram, correção de problemas e documentação.
- 🧪 **Testes práticos:** execução e validação das funcionalidades diretamente na TV Box, utilizando um celular Android.

As ferramentas de IA auxiliaram no processo, enquanto a definição dos requisitos,
a execução dos testes e a validação dos resultados foram conduzidas durante o desenvolvimento.

📖 [Leia mais sobre o processo de desenvolvimento](docs/HISTORICO_TECNICO.md).
