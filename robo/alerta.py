"""
ALERTA DE EMERGÊNCIA (simulação + Telegram)
===========================================
Sistema de emergência para idosos com dois modos de operação:

MODO TELEGRAM (padrão):
  - Lê TELEGRAM_BOT_TOKEN e TELEGRAM_CHAT_ID do ambiente ou, se ausentes,
    do arquivo de credenciais CAMINHO_DO_ENV (carregado automaticamente).
  - Usa a API oficial sendMessage do Telegram (HTTPS POST).
  - Trata erros de conexão, timeout e respostas inválidas; retorna False em falha.
  - Nunca grava nem exibe o token em arquivos, logs ou mensagens de erro.

MODO SIMULAÇÃO (MODO_ENVIO = "simulacao", ou modo="simulacao" numa chamada):
  - gerar_mensagem() monta o texto com data, hora, nome (quando disponível) e motivo.
  - enviar() só imprime no terminal — nada é enviado à internet.

Exemplo de teste manual (na pasta do projeto):
  # Telegram real (usa o arquivo de credenciais automaticamente):
  python3 -c "import robo.alerta as a; a.enviar('Maria', 'TESTE - NÃO É EMERGÊNCIA')"

  # Simulação:
  python3 -c "from robo.alerta import enviar; enviar('Maria', 'queda', modo='simulacao')"
"""

import os
import socket
import json
import urllib.request
import urllib.error
from datetime import datetime

# ---------------- Modo de operação ----------------
# "simulacao" = só imprime a mensagem
# "telegram"  = envia pela API do Telegram (exige credenciais)
MODO_ENVIO = "telegram"

# Nomes das variáveis de ambiente (valores nunca ficam no código)
VARIAVEL_DO_TOKEN = "TELEGRAM_BOT_TOKEN"
VARIAVEL_DO_CHAT = "TELEGRAM_CHAT_ID"

# Arquivo de credenciais lido automaticamente quando as variáveis não estão
# no ambiente. Pode ser trocado pela variável ROBO_TELEGRAM_ENV.
CAMINHO_DO_ENV = os.environ.get("ROBO_TELEGRAM_ENV", "/root/.config/robo-byte/telegram.env")

TELEGRAM_ENDERECO = "https://api.telegram.org"
TELEGRAM_TIMEOUT_SEGUNDOS = 10  # timeout para conectar e ler a resposta


def carregar_credenciais() -> bool:
    """Preenche as variáveis do Telegram a partir de CAMINHO_DO_ENV, se preciso.

    - Não sobrescreve variáveis já definidas no ambiente.
    - Nunca imprime valores de token ou chat_id.
    - Retorna True quando as duas credenciais ficam disponíveis.
    """
    if _tem_credenciais():
        return True
    if not os.path.isfile(CAMINHO_DO_ENV):
        return False

    try:
        from dotenv import dotenv_values
        valores = dotenv_values(CAMINHO_DO_ENV)
    except ImportError:
        valores = _interpretar_env(CAMINHO_DO_ENV)
    except Exception:
        valores = {}

    for chave in (VARIAVEL_DO_TOKEN, VARIAVEL_DO_CHAT):
        if not os.environ.get(chave) and valores.get(chave):
            os.environ[chave] = valores[chave]

    return _tem_credenciais()


def _tem_credenciais() -> bool:
    return bool(os.environ.get(VARIAVEL_DO_TOKEN) and os.environ.get(VARIAVEL_DO_CHAT))


def _interpretar_env(caminho: str) -> dict:
    """Leitor simples de KEY=VALUE, usado apenas se python-dotenv não existir."""
    valores = {}
    try:
        with open(caminho, "r", encoding="utf-8") as arquivo:
            for linha in arquivo:
                linha = linha.strip()
                if not linha or linha.startswith("#") or "=" not in linha:
                    continue
                chave, _, valor = linha.partition("=")
                valores[chave.strip()] = valor.strip().strip('"').strip("'")
    except OSError:
        pass
    return valores


def gerar_mensagem(nome: str = None, motivo: str = "pedido de ajuda") -> str:
    """Monta o texto da emergência: data, hora e, quando disponível, o nome.

    `nome` vem do reconhecimento de rostos (robo/visao.py) quando a pessoa está
    cadastrada; sem cadastro, a mensagem avisa que é alguém não identificado.
    """
    quando = datetime.now()
    data = quando.strftime("%d/%m/%Y")
    hora = quando.strftime("%H:%M:%S")
    quem = f"{nome}" if nome else "pessoa não identificada"
    local = _nome_do_lugar()
    return (
        f"🚨 EMERGÊNCIA — pedido de ajuda via {local}\n"
        f"Data: {data}\n"
        f"Hora: {hora}\n"
        f"Usuário: {quem}\n"
        f"Motivo: {motivo}"
    )


def enviar(nome: str = None, motivo: str = "pedido de ajuda", modo: str = None) -> bool:
    """Trata uma emergência conforme MODO_ENVIO (ou modo explícito).

    Args:
        nome: Nome da pessoa (quando disponível pelo reconhecimento de rostos).
        motivo: Motivo do alerta.
        modo: Modo de envio explícito. Se None, usa MODO_ENVIO global.
              Valores: "simulacao", "telegram".

    Retorna True se o alerta foi tratado (impresso no modo simulação,
    enviado com sucesso no modo telegram) e False em caso de falha
    (credenciais ausentes, erro de rede, resposta inválida, etc.).
    """
    mensagem = gerar_mensagem(nome, motivo)

    modo_usar = modo if modo is not None else MODO_ENVIO
    if modo_usar == "simulacao":
        print("[alerta] MODO SIMULAÇÃO — nada foi enviado. Mensagem que iria para o Telegram:")
        print(mensagem)
        return True

    if modo_usar == "telegram":
        carregar_credenciais()
        return _enviar_telegram(mensagem)

    print(f"[alerta] modo desconhecido: {modo_usar!r} (use \"simulacao\" ou \"telegram\").")
    return False


def _enviar_telegram(mensagem: str) -> bool:
    """Envia a mensagem pela API sendMessage do Telegram.

    Lê token e chat_id do ambiente, faz HTTPS POST com timeout,
    valida a resposta JSON e trata erros de rede/protocolo.
    Nunca loga o token.
    """
    token = os.environ.get(VARIAVEL_DO_TOKEN)
    chat_id = os.environ.get(VARIAVEL_DO_CHAT)

    if not token or not chat_id:
        print("[alerta] Envio real recusado: credenciais ausentes. Defina "
              f"{VARIAVEL_DO_TOKEN} e {VARIAVEL_DO_CHAT} no ambiente ou no arquivo "
              f"{CAMINHO_DO_ENV}.")
        return False

    url = f"{TELEGRAM_ENDERECO}/bot{token}/sendMessage"
    payload = json.dumps({
        "chat_id": chat_id,
        "text": mensagem,
        "parse_mode": "HTML",  # permite negrito/itálico se quiser no futuro
        "disable_web_page_preview": True
    }).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=TELEGRAM_TIMEOUT_SEGUNDOS) as resp:
            corpo = resp.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        # Erro HTTP (4xx, 5xx) — tenta ler o corpo para diagnóstico
        try:
            detalhe = e.read().decode("utf-8")
        except Exception:
            detalhe = "(sem corpo)"
        print(f"[alerta] Erro HTTP {e.code} ao enviar para o Telegram: {detalhe}")
        return False
    except urllib.error.URLError as e:
        # Erro de rede (DNS, conexão recusada, timeout, etc.)
        print(f"[alerta] Erro de rede ao contactar o Telegram: {e.reason}")
        return False
    except Exception as e:
        # Qualquer outra exceção inesperada (não deve acontecer, mas seguro)
        print(f"[alerta] Erro inesperado no envio: {type(e).__name__}: {e}")
        return False

    # Valida resposta JSON do Telegram
    try:
        data = json.loads(corpo)
    except json.JSONDecodeError:
        print("[alerta] Resposta do Telegram não é JSON válido.")
        return False

    if not data.get("ok"):
        descricao = data.get("description", "sem descrição")
        print(f"[alerta] API do Telegram retornou erro: {descricao}")
        return False

    # Sucesso — não loga detalhes da mensagem (pode conter dados pessoais)
    print("[alerta] Mensagem de emergência enviada ao Telegram com sucesso.")
    return True


def _nome_do_lugar() -> str:
    """Nome do computador que originou o alerta (ex.: a TV Box B13).

    Ajuda a saber de onde veio a emergência quando houver mais de um robô.
    """
    try:
        return socket.gethostname() or "robô"
    except OSError:
        return "robô"


def enviar_foto(foto: bytes, legenda: str = "TESTE — NÃO É EMERGÊNCIA") -> bool:
    """Envia uma fotografia JPEG ao chat de testes do Telegram."""
    if not isinstance(foto, bytes) or not foto.startswith(bytes.fromhex("ffd8ff")):
        print("[alerta] Fotografia JPEG inválida.")
        return False

    if len(foto) > 10 * 1024 * 1024:
        print("[alerta] Fotografia excede 10 MB.")
        return False

    if MODO_ENVIO != "telegram":
        print("[alerta] Modo simulação: fotografia não enviada.")
        return False

    if not carregar_credenciais():
        print("[alerta] Credenciais indisponíveis.")
        return False

    token = os.environ[VARIAVEL_DO_TOKEN]
    chat_id = os.environ[VARIAVEL_DO_CHAT]

    boundary = "ByteSOS" + os.urandom(8).hex()

    def campo(nome, valor):
        return (
            f"--{boundary}\\r\\n"
            f'Content-Disposition: form-data; name="{nome}"\\r\\n\\r\\n'
            f"{valor}\\r\\n"
        ).replace("\\r\\n", "\r\n").encode("utf-8")

    cabecalho = (
        f"--{boundary}\\r\\n"
        'Content-Disposition: form-data; name="photo"; filename="alerta.jpg"\\r\\n'
        "Content-Type: image/jpeg\\r\\n\\r\\n"
    ).replace("\\r\\n", "\r\n").encode("utf-8")

    corpo = (
        campo("chat_id", chat_id)
        + campo("caption", legenda[:1024])
        + cabecalho
        + foto
        + b"\r\n"
        + f"--{boundary}--\r\n".encode("utf-8")
    )

    req = urllib.request.Request(
        f"{TELEGRAM_ENDERECO}/bot{token}/sendPhoto",
        data=corpo,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=TELEGRAM_TIMEOUT_SEGUNDOS) as resp:
            resultado = json.loads(resp.read().decode("utf-8"))
        if resultado.get("ok") is True:
            print("[alerta] Fotografia enviada ao Telegram.")
            return True
    except urllib.error.HTTPError as e:
        print(f"[alerta] Falha no envio da foto: HTTP {e.code}")
    except Exception:
        print("[alerta] Falha de rede ou resposta inválida ao enviar fotografia.")

    return False
