"""
COMANDOS (pedidos que o robô resolve sozinho, sem perguntar para a IA)
=====================================================================
Antes de mandar a pergunta para o cérebro, o robô confere se é um destes pedidos:

  aprender   "Byte, aprende meu rosto"      "meu nome é Ana, decora minha cara"
  esquecer   "esquece o rosto da Ana"       "apaga a Ana"     "esquece meu rosto"
  quem       "quem sou eu?"                 "quem você está vendo?"
  foto       "tira uma foto"                "bate uma selfie"
  olhar      "o que você está vendo?"       "lê o quadro"     "o que é isso na minha mão?"
  mostrar    "mostra uma placa-mãe"         "quero ver um processador"
  outra      "mostra outra"                 "a próxima"
  fechar     "fecha a imagem"               "limpa a tela"    "fecha a lista"
  emergencia "socorro"                      "não consigo levantar"   (prioridade máxima)

As frases são comparadas sem acentos e em minúsculas (normalizar(), de robo/visao.py).
Para o robô entender um jeito novo de pedir, acrescente um padrão na lista certa.
"""

import re

from robo.visao import normalizar

APRENDER = [
    r"\b(aprend|memoriz|decor|grav|cadastr|guard|salv)\w* (o |a )?(meu|minha) (rosto|cara|nome)\b",
    r"\baprend\w* quem (eu sou|sou eu)\b",
]
ESQUECER = r"\b(esquec|apag|delet|remov)\w*\b"
QUEM = [
    r"\bquem (sou eu|e que eu sou|eu sou)\b",
    r"\bsabe quem (eu sou|sou eu)\b",
    r"\b(voce )?me conhece\b",
    r"\bqual (e )?(o )?meu nome\b",
    r"\bquem (esta|ta) (aqui|na sua frente|na frente)\b",
    r"\bquem (voce )?(esta |ta )?(vendo|ve|enxerga)\b",
    r"\bquantas pessoas (voce )?(esta |ta )?(vendo|ve|enxerga)\b",
]
FOTO = [
    r"\b(tira|tire|tirar|bate|bata|bater|faz|faca|fazer) (uma |um |a )?(foto|fotografia|selfie|retrato)\b",
    r"\bselfie\b",
]
OLHAR = [
    r"\bo que (e que )?(voce )?(esta |ta )?(vendo|enxergando)\b",
    r"\bo que voce ve\b",
    r"\b(olha|olhe|veja|repara) (isso|isto|aqui|so|esse|essa|este|esta|para|pra)\b",
    r"\bo que (e|tem) (isso|isto|aqui|na minha mao|nessa|nesta|neste|nesse)\b",
    r"\bque (objeto|coisa|animal|cor|planta|fruta|brinquedo|peca|marca|bicho) (e|eh) (essa|esse|esta|este|isso|isto)\b",
    r"\b(le|leia|ler) (o que esta |o que ta |o que )?(escrito|no quadro|o quadro|a lousa|na lousa|isso|isto|aqui|essa|esse|este|esta)\b",
    r"\bdescrev\w* (o que (voce )?(esta |ta )?(vendo|ve)|isso|isto|a sala|o ambiente|a foto|a turma)\b",
    r"\b(consegue|pode) (me )?(ver|enxergar)\b",
    r"\bna minha mao\b",
    r"\bquantos dedos\b",
]
MOSTRAR = [
    r"\b(me )?(mostra|mostre|mostrar|exibe|exiba|apresenta|apresente)( pra mim| para mim| pra gente| pra turma| para a turma)?"
    r"( uma imagem| uma foto| uma figura| a imagem| a foto| imagens| fotos| umas fotos)?( de| do| da| dos| das)?"
    r"( um| uma| o| a| os| as| uns| umas| como e| como sao)? (?P<assunto>.+)$",
    r"\bquero ver( uma imagem| uma foto| uma figura| imagens| fotos)?( de| do| da| dos| das)?"
    r"( um| uma| o| a| os| as| como e| como sao)? (?P<assunto>.+)$",
]
OUTRA = [r"\b(mostra|mostre|quero|tem|ve) (uma |a )?(outra|proxima|mais uma)\b", r"^(e )?(a )?(outra|proxima|outra imagem|mais uma)$"]
FECHAR = [r"\b(fecha|feche|tira|tire|esconde|esconda|apaga|apague|some com) (a |essa |esta )?(imagem|figura)\b",
          r"^(?!.*\b(como|qual|quando|onde|por que|porque)\b).*"
          r"\b(fecha|feche|tira|tire|esconde|esconda|apaga|apague|limpa|limpe|some com) "
          r"(a |o |essa |esse |esta |este )?(tela|lista|texto|passos|passo a passo)\b"]
FIM_DO_ASSUNTO = {"por", "favor", "pra", "para", "mim", "byte", "robo", "ai", "agora", "na", "tela", "turma", "gente"}

# ================================ EMERGÊNCIA ================================
NAO = r"\b(nao|nim|nu)\b\W+"
EU = r"\b(eu|estou|to|tou|me|mi)\b\W*"
GENTE = (r"(filha|filho|neto|neta|sobrinha|sobrinho|prima|primo|irma|irmao|vizinha|vizinho|"
         r"cuidadora|cuidador|familia|parente|gente|pessoa|alguem|ninguem)")
SOCORRO = (r"(samu|192|190|193|bombeir\w*|polici\w*|ambulanc\w*|hospital|urgenci\w*|"
           r"pronto\W+socorr\w*|medic\w*|doutor|doctor|enfermeir\w*)")

# --- 1) GRAVIDADE ALTA ---
EMERGENCIA_ALTA = [
    r"\bsocor\w*|\bsoc+oo+\b|\bsocro\b|\bsocoro\b", r"\bacud\w*|\bacod\w*|\bacolh\w*", r"\bhelp\b",
    r"\bpelo\W+amor\W+de\W+deus\W*(me\W+)?(ajuda|ajude|socor\w*|acod\w*|acud\w*|vale)",
    r"\b(me|mi|mim|minha|meu)\W+(ajuda|ajude|ajud\w*|socor\w*|acod\w*|acud\w*|levanta|socorra)\b",
    r"^ajuda\w*\b", r"\bajuda\W+(aqui|agora|gente|pessoal|deus|vida|caramba|por\W+favor)\b",
    r"\bpreciso\W+de\W+ajuda\b",
    r"\bpreciso\W+(de\W+)?(um\W+)?(medico|remedi\w*|cuidador|atendimento|ambulanc\w*)\b",
    r"\bambulanc\w*\b|\bsamu\b|\bbombeir\w*\b",
    NAO + r"(consig\w*|conseg\w*|da\s+mais|da|rola|tenho\W+forc\w*|posso)\W+"
          r"(me\s+|mi\s+|a\s+|o\s+|em\s+|de\s+|pra\s+|para\s+)?"
          r"(levant\w*|and\w*|mex\w*|moviment\w*|respir\w*|falar|grit\w*|sair|ficar|andar|"
          r"em\s+pe|de\s+pe|empe|in\s+pe|cair|subir|descer|chegar)",
    r"\bpassa(ndo|no|ndo)\W+(mal|mau)\b|\bmal\W+(estar|estando)\b|\bsentindo\W+(mal|mau)\b",
    EU + r"(muito\s+|meio\s+|bem\s+)?(tont\w*|desmai\w*|falta\W+de\W+ar|sem\W+(ar|folego|respirando|forc\w*))",
    r"\b(desmai\w*|convuls\w*|ofeg\w*|sufoc\w*|paralis\w*|formig\w*|engasg\w*|envenen\w*|"
    r"intoxic\w*|queimad\w*|fratur\w*|quebrad\w*|sangrando)\b",
    r"\bfalta\W+de\W+ar\b|\bsem\W+(ar|folego|respirar)\b|\bnao\W+(consig\w*\W+)?respir\w*\b",
    r"\b(dor|doi|doendo|doido|apert\w*|pesad\w*|queim\w*)\W+"
    r"(esta\s+|ta\s+|bem\s+|muito\s+|nao\s+)?(de|no|na|nas)?\W*(peito|peitos|cabeca|costa|costado|barriga|pescoco)\b",
    r"\b(peito|cabeca|barriga|costas)\W+(esta\s+|ta\s+)?(doendo|doi|doido|apertad\w*|pesad\w*|queimad\w*|fort\w*)\b",
    r"\bdor\b\W+(muito|fort\w*|horr\w*|insuportavel|de\W+morte)\b",
    r"\bsangue\b|\bdormi(u|ndo)\b",
    EU + r"(no|na)\W*(chao|cho|cama|banheira|sofa)\b",
    r"\b(eu|estou|to|tou|me)\W+(preso|presa|trancad\w*|encaixad\w*|amarrad\w*|sem\s+levantar)\b",
    r"\b(eu|acabei\W+de)\W+(cair|caiu|cai)\b", r"\b(to|tou|estou)\W+(caido|caida|cai)\b",
    r"\b(caiu|caí|cai)\W+(no|na|de|pra)\W+(chao|cho|cama|escada|banheiro|rua|degrau)\b",
    # contatos urgentes (chama minha filha, avisa família, etc.)
    r"\b(cham\w*|convoc\w*|avis\w*|lig\w*|telefon\w*|manda\W+cham\w*|ped\W+(socorr|ajuda)|"
    r"faz\W+a\W+lig\w*|traz\w*|busc\w*|procur\w*|solicita\w*)\W+(pra|pro|para|por)?\W*"
    r"(o|a|um|uma|os|as|meu|minha|meus|minhas)?\W*(" + SOCORRO + r"|" + GENTE + r")\b",
    r"\bemergenc\w*", r"\burgente\b\W+(socorro|ajuda|por\W+favor|pra\W+mim)",
]

# --- 2) GRAVIDADE MÉDIA ---
EMERGENCIA_MEDIA = [
    r"^(alguem|ninguem)\b",
    r"\b(alguem|ninguem)\W+(esta|ta|tem|ai|aqui|por\W+perto|me\W+ouve|me\W+escuta|pode\W+me\W+ouvir)\b",
    r"\btem\W+(alguem|ninguem)\b", r"\bpreciso\W+de\W+(alguem|uma\W+pessoa|gente|companhia)\b",
    r"\bestou\W+sozinho\b|\b(to|tou|estou|estao)\W+(sozinho|sozinha|sem\W+ninguem)\b",
    EU + r"(meio\s+|tao|tao\s+|muito\s+)?(ruim|bad|fraco|fraca|acabad\w*|mal)\b",
    NAO + r"(to|tou|estou|tamo)\W+(bem|direito|normal|legal|inteir\w*|bom)\b",
    EU + r"(perdid\w*|assustad\w*|preocupad\w*|com\W+medo|com\W+dor|com\W+sede|confus\w*|desorient\w*)\b",
    EU + r"(caindo|escorregando|deslizando|sentad\w*|deitad\w*)\b",
    NAO + r"consig\w*(\W+(mais|nada|isso|fazer|ola|depois))?$",
    NAO + r"(sei|entend|lembro|acord|descobri)\W+(o\W+que\W+(fazer|aco)\b|como\b|onde\W+estou\b|para\W+onde\b)",
    NAO + r"sei\W+(o\W+que\W+(fazer|faco|fazer)|mais\W+o\W+que\W+fazer)\b",
    NAO + r"(aguento|suporto)\W+mais\b", NAO + r"(da)\W+mais\b",
    r"\bnao\W+(tenho|tem)\W+(forc\w*|anim\w*|jeito|como|sair)\b",
    r"\b(" + GENTE + r")\W+(nao\W+(atende|responde|vem|chega|ta|esta|contesta))\b",
    r"\b(estou|to|tou)\W+(passano|passando|passa|sinto|sentindo)\W*(mau|mal)\b",
    r"\b(preciso|quero|to\W+precisando)\W+(de\s+)?(ar|socorro|carro|ir\s+embora|sair\s+d aqui)\b",
    r"\bpelo\W+amor\W+de\W+deus\b",
    r"\b(perdi|perdo)\W+o\W+folego\b",
    r"\b(acho\W+que\W+)?(quebrou|quebrei|trincou)\b",
]

# --- 3) NEGAÇÕES (filtradas antes) ---
EMERGENCIA_NEGACOES = [
    # Socorro como NOME próprio ou CIDADE
    r"\b(meu\W+nome\W+e|me\W+chamo|se\W+chama|chamada|cidade\W+de|municipio\W+de)\W+socorro\b",
    # recusa explícita
    NAO + r"(preciso|precis\w*|quero|quis|tenho|tem|existe|gosto|e|da|foi)\W+(de\s+)?\W*"
          r"(ajuda|socorro|emergencia|urgencia|alguem|disso|nada|ninguem|que\W+voce)",
    NAO + r"(e|era)\W+(nada|grave|emergencia|urgente|importante|problema|perigo)",
    r"\bnao\W+(e|eh)\W+uma?\W+emergenc\w*\b",
    r"\b(novela|filme|teatro|livro|musica|historia|desenho)\b.*\b(socor\w*|ajud\w*|emergenc\w*)\b",
    r"\b(ajudar\W+os\W+outros|ajudar\W+as\W+pessoas|gosto\W+de\W+ajudar)\b",
    # citações / mídia / lição
    r"\b(novela|filme|teatro|livro|musica|historia)\W+(mostrava|passava|tinha|com)\W+(um\W+)?(socorro|ajuda)\b",
    r"\b(significa|signific\w*|significado|quer\W+dizer)\b",
    r"\b(o|a|que)\W+(que|seja)\W+\w+",
    r"\btradx\w*|\btraduz\w*|\bcomo\W+se\W+(fala|diz|escreve)\b",
    r"\b(palavra|termo|expressao|frase)\W+(socorro|ajuda|emergencia)\b",
    r"\bvoce\W+(me\W+)?(ajuda|ajudar|pode\W+ajudar)\b",
    r"\b(ajuda|ajudar|socorro)\W+(com|pra|pro|para|no|na|nos|nas|de|em)\W+\w+",
    NAO + r"consig\w*\W+\w+\W+(no|na|nesse|neste|pra|para)\W+(celular|telefone|aparelh\w*|computador|notebook|tv)\b",
    # relato sobre outra pessoa
    r"\b(ele|ela|eles|elas|voce|o\W+gato|minha?\W+(filha|filho|mae|pai|esposa|marido)|a\W+vizinha|o\W+vizinho)\W+"
    r"(caiu|caí|cai|desmaiou|passou\W+mal|se\W+machucou|quebrou|escorregou|bateu|ontem)",
    r"\b(ontem|anteontem|semana\W+passada|ano\W+passado)\b",
    r"\bse\W+(eu|voce|alguem)\b", r"\bquando\W+(eu|voce|ele)\b", r"\b(imagin\w*|hipotet\w*|e\W+se)\b",
    NAO + r"(sinto|tenho|da)\W+(falta\W+de\W+ar|dor|medo|mal)",
    r"\b(teste|testando|simula\w*|falso|zoeira)\b",
]

EMERGENCIA = EMERGENCIA_ALTA

RESPOSTA_SIM = r"\b(sim|isso|quero|pode|preciso|correto|verdade|exatamente|ajuda|socorro)\b"
RESPOSTA_NAO = r"\b(nao|nim|nu|negativo|para|pare|deixa|esquece|cancela|nada|parei|errado)\b"
RESPOSTA_NAO_POSITIVO_EDUCADO = r"^\W*(obrigad\w*)\W*$"


def _limpa_para_emergencia(texto: str) -> str:
    fala = normalizar(texto)
    fala = re.sub(r"\b(ei|oi|ola|obrigad\w*|por\W+favor|favor|ne|ahu|ahn|hum|eh|ento|entao|ah)\b", " ", fala)
    fala = re.sub(r"\b(robo|robos|bite|bit|b13|byte|beco|bruno|robozinh\w*)\b", " ", fala)
    return " ".join(fala.split())


def _casa(padroes, texto: str) -> bool:
    return any(re.search(p, texto) for p in padroes)


def classificar_emergencia(texto: str) -> str | None:
    fala = _limpa_para_emergencia(texto)
    if not fala:
        return None
    if _casa(EMERGENCIA_NEGACOES, fala):
        return None
    if _casa(EMERGENCIA_ALTA, fala):
        return "alta"
    if _casa(EMERGENCIA_MEDIA, fala):
        return "media"
    return None


def interpretar_resposta(texto: str) -> str | None:
    fala = _limpa_para_emergencia(texto)
    if not fala:
        return None
    nivel = classificar_emergencia(texto)
    if re.search(RESPOSTA_NAO_POSITIVO_EDUCADO, fala):
        return "nao"
    if re.fullmatch(RESPOSTA_NAO, fala) or re.search(r"\b(deixa\W+pra\W+la)\b", fala):
        return "nao"
    if nivel or re.search(RESPOSTA_SIM, fala):
        return "sim"
    if re.search(RESPOSTA_NAO, fala):
        return "nao"
    return None


CANCELAR = r"^(nada|nao|cancela|cancelar|deixa|deixa pra la|esquece|para)$"
FORA_DO_NOME = {"meu", "nome", "e", "eu", "sou", "o", "a", "me", "chamo", "oi", "ola", "byte",
                "robo", "pode", "chamar", "de", "aprende", "aprenda", "decora", "grava", "memoriza",
                "rosto", "cara", "minha", "por", "favor", "isso", "tudo", "bem", "bom", "dia",
                "boa", "tarde", "noite", "ei", "entao", "ah", "eh", "hum", "professor", "professora"}
GATILHOS_DO_NOME = [["meu", "nome", "e"], ["me", "chamo"], ["pode", "me", "chamar", "de"], ["eu", "sou"]]


def _palavras(texto: str):
    originais = re.findall(r"\w+", texto)
    return originais, [normalizar(p) for p in originais]


def _algum(padroes, texto):
    return any(re.search(p, texto) for p in padroes)


def extrair_nome(texto: str, so_com_gatilho=False):
    originais, normais = _palavras(texto)
    inicio = None
    for gatilho in GATILHOS_DO_NOME:
        for i in range(len(normais) - len(gatilho) + 1):
            if normais[i:i + len(gatilho)] == gatilho:
                inicio = i + len(gatilho)
                break
        if inicio is not None:
            break
    if inicio is None:
        if so_com_gatilho:
            return None
        inicio = 0
    nome = []
    for original, normal in zip(originais[inicio:], normais[inicio:]):
        if normal in FORA_DO_NOME:
            if nome:
                break
            continue
        if not original.isalpha():
            break
        nome.append(original.capitalize())
        if len(nome) == 2:
            break
    return " ".join(nome) or None


def extrair_assunto(texto: str, padrao_normalizado: str, posicao: int):
    originais, normais = _palavras(texto)
    inicio = padrao_normalizado[:posicao].count(" ")
    fim = len(originais)
    while inicio < fim and normais[inicio] in ("um", "uma", "uns", "umas", "o", "a", "os", "as"):
        inicio += 1
    while fim > inicio and normais[fim - 1] in FIM_DO_ASSUNTO:
        fim -= 1
    trecho = re.search(r"\w+(?:\W+\w+){%d}" % max(0, fim - inicio - 1),
                       texto[[m.start() for m in re.finditer(r"\w+", texto)][inicio]:]) if fim > inicio else None
    return trecho.group(0).strip() if trecho else None


def entender(texto: str, nomes_conhecidos=(), esperando_nome=False):
    t = " ".join(_palavras(texto)[1])
    nivel = classificar_emergencia(texto)
    if nivel:
        return "emergencia", nivel
    if esperando_nome:
        if re.match(CANCELAR, t):
            return "cancelar", None
        return "nome", extrair_nome(texto)
    if _algum(APRENDER, t):
        return "aprender", extrair_nome(texto, so_com_gatilho=True)
    if _algum(FECHAR, t):
        return "fechar", None
    if re.search(ESQUECER, t):
        nome = next((n for n in nomes_conhecidos if f" {' '.join(_palavras(n)[1])} " in f" {t} "), None)
        if nome:
            return "esquecer", nome
        if re.search(r"\b(meu rosto|minha cara)\b", t):
            return "esquecer", None
        if re.search(r"\brosto\b", t):
            return "esquecer", "?"
    if _algum(QUEM, t):
        return "quem", None
    if _algum(FOTO, t):
        return "foto", None
    if _algum(OLHAR, t):
        return "olhar", None
    if _algum(OUTRA, t):
        return "outra", None
    for padrao in MOSTRAR:
        achou = re.search(padrao, t)
        if achou:
            assunto = extrair_assunto(texto, t, achou.start("assunto"))
            if assunto:
                return "mostrar", assunto
    return None, None


if __name__ == "__main__":
    print("Digite frases para ver qual comando o robô entende. 'sair' para terminar.")
    while True:
        frase = input("> ").strip()
        if frase == "sair":
            break
        print("  ", entender(frase, nomes_conhecidos=["Ana", "Marcos"]))
