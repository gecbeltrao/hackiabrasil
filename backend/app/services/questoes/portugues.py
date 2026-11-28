"""Língua Portuguesa: conteúdos básicos da BNCC e modelos de questão.

Foco nos conteúdos introdutórios que mais geram lacunas: relação entre sons e
letras, sílabas, segmentação de palavras, ortografia, acentuação, pontuação,
classes de palavras, tempos verbais, concordância, coesão, conectivos e as
habilidades básicas de leitura (localizar, inferir, ideia central, fato e
opinião, finalidade do texto).

Os códigos em ``bncc`` são habilidades oficiais da BNCC (MEC). Este arquivo é só
dado: quem executa é o motor (``motor.py``), via ``catalogo.py``.

Português não tem conta: cada modelo traz a alternativa certa e as erradas
prontas, e cada errada diz qual é o erro (``lacuna``), qual conteúdo o aluno
precisa revisar (``habilidade_base``) e uma descrição curta do erro.
"""

from __future__ import annotations

from typing import Any

MATERIA = "portugues"
CONTEUDOS: list[dict[str, Any]] = []
MODELOS: list[dict[str, Any]] = []


def conteudo(id: str, titulo: str, anos: str, eixo: str, bncc: str, *prerequisitos: str) -> None:
    inicio, _, fim = anos.partition("-")
    CONTEUDOS.append({
        "id": id, "materia": MATERIA, "titulo": titulo, "etapa": "EF",
        "anos": list(range(int(inicio), int(fim or inicio) + 1)), "unidade": eixo,
        "bncc": bncc.split(), "prerequisitos": list(prerequisitos),
    })


def texto(habilidade: str, enunciado: str, correta: str, erros: list[tuple]) -> None:
    """Cada erro é (lacuna, habilidade_base, descrição, texto da alternativa)."""
    numero = sum(m["habilidade_id"] == habilidade for m in MODELOS) + 1
    MODELOS.append({
        "id": f"{habilidade}_{numero}", "materia": MATERIA, "habilidade_id": habilidade,
        "enunciado": enunciado, "texto_correto": correta,
        "erros": [{"lacuna": l, "habilidade_base": b, "descricao": d, "texto": t} for l, b, d, t in erros],
    })


ANALISE = "Análise linguística/semiótica"
LEITURA = "Leitura"

# =========================================================================== #
# CONTEÚDOS
# =========================================================================== #
conteudo("som_letra", "Relação entre sons e letras (sistema alfabético)", "1-2", ANALISE,
         "EF01LP02 EF01LP05 EF01LP07 EF01LP08 EF02LP03")
conteudo("silabas", "Sílabas: separação e contagem", "1-3", ANALISE,
         "EF01LP06 EF01LP09 EF01LP13 EF02LP02 EF02LP04 EF03LP02 EF03LP05", "som_letra")
conteudo("segmentacao", "Segmentação de palavras na escrita (palavras juntas ou separadas)", "1-5", ANALISE,
         "EF01LP12 EF02LP08", "som_letra")
conteudo("ortografia_regular", "Ortografia: regras regulares (r/rr, s/ss, m antes de p e b, c/qu, g/gu, til)",
         "2-5", ANALISE, "EF02LP05 EF03LP01 EF03LP03 EF04LP01 EF04LP02 EF05LP01", "som_letra", "silabas")
conteudo("ortografia_irregular", "Ortografia: casos irregulares (x/ch, s/z, g/j) e palavras que confundem",
         "3-9", ANALISE, "EF35LP13 EF67LP32 EF08LP04", "ortografia_regular")
conteudo("acentuacao", "Sílaba tônica e acentuação gráfica", "3-5", ANALISE,
         "EF03LP04 EF03LP06 EF04LP04 EF05LP03", "silabas")
conteudo("pontuacao", "Pontuação: ponto final, interrogação, exclamação e vírgula", "1-7", ANALISE,
         "EF01LP14 EF02LP09 EF03LP07 EF04LP05 EF05LP04 EF67LP33")
conteudo("classes_palavras", "Classes de palavras: substantivo, adjetivo, verbo, artigo, advérbio", "3-7", ANALISE,
         "EF03LP08 EF03LP09 EF06LP04 EF07LP04 EF07LP09")
conteudo("tempos_verbais", "Verbos: presente, passado e futuro", "5-7", ANALISE,
         "EF05LP05 EF06LP05 EF07LP10", "classes_palavras")
conteudo("concordancia_nominal", "Concordância nominal (artigo, substantivo e adjetivo)", "4-7", ANALISE,
         "EF04LP06 EF04LP07 EF06LP06 EF07LP06", "classes_palavras")
conteudo("concordancia_verbal", "Concordância verbal (sujeito e verbo)", "5-9", ANALISE,
         "EF05LP06 EF07LP06 EF08LP04 EF09LP04", "classes_palavras", "tempos_verbais")
conteudo("coesao_referencial", "Coesão: a quem os pronomes e sinônimos se referem no texto", "3-8", ANALISE,
         "EF35LP06 EF35LP08 EF05LP27 EF06LP12 EF07LP12 EF07LP13 EF08LP15", "classes_palavras")
conteudo("conectivos", "Conectivos e relações de sentido (adição, oposição, causa, conclusão)", "5-9", ANALISE,
         "EF05LP07 EF08LP13 EF09LP08 EF09LP11", "coesao_referencial")
conteudo("localizar_informacao", "Localizar informações explícitas no texto", "1-5", LEITURA, "EF15LP03")
conteudo("inferencia", "Inferir informações implícitas e o sentido de palavras pelo contexto", "3-5", LEITURA,
         "EF35LP04 EF35LP05 EF05LP02", "localizar_informacao")
conteudo("ideia_central", "Identificar a ideia central do texto", "3-5", LEITURA, "EF35LP03",
         "localizar_informacao")
conteudo("fato_opiniao", "Distinguir fato de opinião", "4-7", LEITURA, "EF04LP15 EF67LP04", "ideia_central")
conteudo("finalidade_texto", "Finalidade e função social dos textos (receita, convite, notícia, aviso)", "1-5",
         LEITURA, "EF15LP01", "localizar_informacao")


# =========================================================================== #
# MODELOS — Relação som-letra
# =========================================================================== #
texto("som_letra", "Qual letra começa a palavra BOLA?", "B", [
    ("troca_surda_sonora", "som_letra", "Trocou B por P, sons parecidos (um vibra a garganta, o outro não).", "P"),
    ("espelhamento", "som_letra", "Confundiu B com D, letras espelhadas.", "D"),
    ("troca_labial", "som_letra", "Trocou por V, outro som feito com os lábios.", "V"),
])
texto("som_letra", "Qual palavra começa com o mesmo som de FACA?", "FOCA", [
    ("troca_surda_sonora", "som_letra", "Trocou F por V, sons parecidos.", "VACA"),
    ("rima_nao_e_inicio", "som_letra", "Escolheu uma palavra que rima (termina igual), não que começa igual.",
     "MACA"),
    ("troca_labial", "som_letra", "Trocou F por P, outro som feito com os lábios.", "PATO"),
])
texto("som_letra", "Quantas letras tem a palavra CASA?", "4", [
    ("contou_silabas", "silabas", "Contou as sílabas (CA-SA) em vez das letras.", "2"),
    ("letra_a_menos", "som_letra", "Pulou uma letra repetida.", "3"),
    ("letra_a_mais", "som_letra", "Contou uma letra a mais.", "5"),
])

# --- Sílabas ----------------------------------------------------------------- #
texto("silabas", "Como se separam as sílabas de PÁSSARO?", "pás-sa-ro", [
    ("ss_juntos", "silabas", "Não separou o SS (dígrafos RR e SS se separam).", "pá-ssa-ro"),
    ("separou_vogal", "silabas", "Deixou uma vogal sozinha onde não devia.", "páss-a-ro"),
    ("silaba_errada", "silabas", "Juntou letras de sílabas diferentes.", "pás-sar-o"),
])
texto("silabas", "Como se separam as sílabas de CARRO?", "car-ro", [
    ("rr_juntos", "silabas", "Não separou o RR (ele se separa: car-ro).", "ca-rro"),
    ("vogal_sozinha", "silabas", "Separou a vogal final da consoante.", "carr-o"),
    ("letra_sozinha", "silabas", "Deixou uma consoante sozinha (toda sílaba tem vogal).", "c-ar-ro"),
])
texto("silabas", "Quantas sílabas tem a palavra BORBOLETA?", "4", [
    ("contou_letras", "som_letra", "Contou as letras em vez das sílabas.", "9"),
    ("silaba_a_menos", "silabas", "Juntou duas sílabas numa só.", "3"),
    ("silaba_a_mais", "silabas", "Separou uma sílaba em duas.", "5"),
])
texto("silabas", "Qual destas palavras tem três sílabas (trissílaba)?", "janela", [
    ("monossilaba", "silabas", "SOL tem uma sílaba só.", "sol"),
    ("dissilaba", "silabas", "CA-SA tem duas sílabas.", "casa"),
    ("polissilaba", "silabas", "BOR-BO-LE-TA tem quatro sílabas.", "borboleta"),
])

# --- Segmentação ------------------------------------------------------------- #
texto("segmentacao", "Qual frase está escrita corretamente?", "De repente, o cachorro latiu.", [
    ("juntou_palavras", "segmentacao", "Juntou duas palavras numa só (hipossegmentação).",
     "Derrepente, o cachorro latiu."),
    ("separou_demais", "segmentacao", "Separou uma palavra em pedaços (hipersegmentação).",
     "De re pente, o cachorro latiu."),
    ("escreveu_como_fala", "ortografia_regular", "Escreveu o 'e' como 'i', do jeito que fala.",
     "Di repente, o cachorro latiu."),
])
texto("segmentacao", "Complete: '___ vai ao cinema hoje.' (no sentido de 'nós')", "A gente", [
    ("juntou_palavras", "segmentacao", "AGENTE junto é outra palavra (quem age, como agente de saúde).", "Agente"),
    ("troca_g_j", "ortografia_irregular", "Trocou G por J.", "A jente"),
    ("escreveu_como_fala", "ortografia_regular", "Escreveu o 'e' final como 'i'.", "A genti"),
])
texto("segmentacao", "Qual é a escrita correta?", "com certeza", [
    ("juntou_palavras", "segmentacao", "Juntou as palavras numa só.", "concerteza"),
    ("troca_c_s", "ortografia_irregular", "Trocou C por S.", "com serteza"),
    ("escreveu_como_fala", "ortografia_regular", "Escreveu 'com' como se fala.", "cum certeza"),
])

# --- Ortografia regular ------------------------------------------------------ #
texto("ortografia_regular", "Qual é a escrita correta do nome do veículo de quatro rodas?", "carro", [
    ("r_entre_vogais", "ortografia_regular", "Com um R só entre vogais o som é fraco: CARO é outra palavra.",
     "caro"),
    ("troca_c_k", "ortografia_regular", "Usou K no lugar de C.", "karro"),
    ("o_final_como_u", "ortografia_regular", "Escreveu o O final como U, do jeito que se fala.", "carru"),
])
texto("ortografia_regular", "Qual é a escrita correta?", "pássaro", [
    ("s_entre_vogais", "ortografia_regular", "Um S só entre vogais tem som de Z (PÁSARO soaria 'pázaro').",
     "pásaro"),
    ("troca_ss_c", "ortografia_irregular", "Usou Ç no lugar de SS.", "páçaro"),
    ("o_final_como_u", "ortografia_regular", "Escreveu o O final como U.", "pássaru"),
])
texto("ortografia_regular", "Qual é a escrita correta?", "campo", [
    ("n_antes_de_p", "ortografia_regular", "Antes de P e B se usa M, não N.", "canpo"),
    ("esqueceu_nasal", "ortografia_regular", "Esqueceu a marca do som nasal.", "capo"),
    ("o_final_como_u", "ortografia_regular", "Escreveu o O final como U.", "campu"),
])
texto("ortografia_regular", "Qual é a escrita correta?", "queijo", [
    ("c_antes_de_e", "ortografia_regular", "C antes de E tem som de S: para o som de K usa-se QU.", "ceijo"),
    ("troca_qu_k", "ortografia_regular", "Usou K no lugar de QU.", "keijo"),
    ("reduziu_ditongo", "ortografia_regular", "Tirou o I, como em muitas falas ('quejo').", "quejo"),
])
texto("ortografia_regular", "Qual é a escrita correta?", "guerra", [
    ("g_antes_de_e", "ortografia_regular", "G antes de E tem som de J: para o som de G usa-se GU.", "gerra"),
    ("r_simples", "ortografia_regular", "Usou um R só entre vogais (som fraco).", "guera"),
    ("troca_surda_sonora", "som_letra", "Trocou G por Q, sons parecidos.", "querra"),
])
texto("ortografia_regular", "Qual é a escrita correta?", "pão", [
    ("esqueceu_til", "ortografia_regular", "Esqueceu o til, que marca o som nasal.", "pao"),
    ("escreveu_como_fala", "ortografia_regular", "Escreveu o O final como U.", "pãu"),
    ("nasal_com_m", "ortografia_regular", "Marcou o som nasal com M no fim.", "pam"),
])

# --- Ortografia irregular ---------------------------------------------------- #
texto("ortografia_irregular", "Qual é a escrita correta?", "xícara", [
    ("troca_x_ch", "ortografia_irregular", "Trocou X por CH (os dois têm o mesmo som).", "chícara"),
    ("engoliu_silaba", "ortografia_regular", "Pulou uma sílaba, como na fala rápida.", "xícra"),
    ("sem_acento", "acentuacao", "Esqueceu o acento (é proparoxítona).", "xicara"),
])
texto("ortografia_irregular", "Qual é a escrita correta?", "casa", [
    ("troca_s_z", "ortografia_irregular", "Trocou S por Z (entre vogais os dois soam como Z).", "caza"),
    ("troca_c_k", "ortografia_regular", "Usou K no lugar de C.", "kasa"),
    ("acento_indevido", "acentuacao", "Pôs acento onde não tem (paroxítona terminada em A não leva acento).",
     "cása"),
])
texto("ortografia_irregular", "Qual é a escrita correta?", "gente", [
    ("troca_g_j", "ortografia_irregular", "Trocou G por J (antes de E os dois soam igual).", "jente"),
    ("e_final_como_i", "ortografia_regular", "Escreveu o E final como I.", "genti"),
    ("m_antes_de_t", "ortografia_regular", "Usou M antes de T (M só antes de P e B).", "gemte"),
])
texto("ortografia_irregular", "Complete: 'Não fui à aula ___ estava doente.'", "porque", [
    ("por_que_separado", "ortografia_irregular", "POR QUE separado é para perguntas ('Por que você faltou?').",
     "por que"),
    ("porque_com_acento", "ortografia_irregular", "PORQUÊ com acento é substantivo ('o porquê').", "porquê"),
    ("por_que_no_fim", "ortografia_irregular", "POR QUÊ é usado no fim de frase.", "por quê"),
])
texto("ortografia_irregular", "Complete: 'Eu queria ir à praia, ___ choveu o dia todo.'", "mas", [
    ("mais_quantidade", "conectivos", "MAIS indica quantidade (o contrário de menos), não oposição.", "mais"),
    ("mas_com_acento", "ortografia_irregular", "MÁS é o plural de MÁ (pessoas más).", "más"),
    ("escreveu_como_fala", "ortografia_regular", "Escreveu do jeito que fala.", "maz"),
])
texto("ortografia_irregular", "Complete: 'Ele se comportou muito ___ na festa.'", "mal", [
    ("mau_com_u", "ortografia_irregular", "MAU é o contrário de BOM; aqui o contrário é BEM, então é MAL.", "mau"),
    ("acento_indevido", "acentuacao", "Pôs acento onde não tem.", "mál"),
    ("escreveu_como_fala", "ortografia_regular", "Juntou L e U por causa do som.", "maul"),
])

# --- Acentuação -------------------------------------------------------------- #
texto("acentuacao", "Na palavra CAFÉ, a sílaba mais forte é a última. Ela é:", "Oxítona", [
    ("paroxitona", "acentuacao", "Paroxítona tem a penúltima sílaba mais forte (ca-sa).", "Paroxítona"),
    ("proparoxitona", "acentuacao", "Proparoxítona tem a antepenúltima mais forte (lâm-pa-da).",
     "Proparoxítona"),
    ("monossilaba", "silabas", "CA-FÉ tem duas sílabas, não uma.", "Monossílaba"),
])
texto("acentuacao", "A palavra LÂMPADA é:", "Proparoxítona", [
    ("oxitona", "acentuacao", "Oxítona tem a última sílaba mais forte.", "Oxítona"),
    ("paroxitona", "acentuacao", "Paroxítona tem a penúltima sílaba mais forte.", "Paroxítona"),
    ("sem_tonica", "acentuacao", "Toda palavra com mais de uma sílaba tem uma sílaba tônica.",
     "Não tem sílaba tônica"),
])
texto("acentuacao", "Qual palavra está acentuada corretamente?", "médico", [
    ("sem_acento", "acentuacao", "Toda proparoxítona tem acento.", "medico"),
    ("tonica_errada", "acentuacao", "Pôs o acento na sílaba errada.", "medíco"),
    ("acento_grave", "acentuacao", "Usou o acento grave (`), que é da crase.", "mèdico"),
])
texto("acentuacao", "Por que a palavra SOFÁ tem acento?", "Porque é oxítona terminada em A", [
    ("confundiu_tonica", "acentuacao", "SO-FÁ tem a última sílaba forte: é oxítona.",
     "Porque é paroxítona terminada em A"),
    ("generalizou", "acentuacao", "Nem toda palavra terminada em A tem acento (casa, mesa).",
     "Porque toda palavra terminada em A tem acento"),
    ("contou_silabas", "silabas", "O número de sílabas não decide o acento.", "Porque tem duas sílabas"),
])

# --- Pontuação --------------------------------------------------------------- #
texto("pontuacao", "Qual frase é uma pergunta e deve terminar com ponto de interrogação?", "Você vai à festa amanhã", [
    ("afirmativa", "pontuacao", "É uma afirmação: termina com ponto final.", "Eu vou à festa amanhã"),
    ("exclamativa", "pontuacao", "Expressa emoção: termina com ponto de exclamação.", "Que festa animada"),
    ("imperativa", "pontuacao", "É uma ordem ou pedido, não uma pergunta.", "Vá à festa amanhã"),
])
texto("pontuacao", "Qual frase está pontuada corretamente?", "Maria, venha jantar.", [
    ("sem_virgula_vocativo", "pontuacao", "Faltou a vírgula depois do nome de quem é chamado (vocativo).",
     "Maria venha jantar."),
    ("virgula_lugar_errado", "pontuacao", "A vírgula separou o verbo do complemento.", "Maria venha, jantar."),
    ("virgula_demais", "pontuacao", "Pôs vírgula onde não precisa.", "Maria, venha, jantar."),
])
texto("pontuacao", "Qual frase está pontuada corretamente?", "Os alunos da escola fizeram a prova.", [
    ("virgula_sujeito_verbo", "pontuacao", "Não se separa o sujeito do verbo com vírgula.",
     "Os alunos da escola, fizeram a prova."),
    ("virgula_dentro_sujeito", "pontuacao", "A vírgula cortou o sujeito ao meio.",
     "Os alunos, da escola fizeram a prova."),
    ("virgula_verbo_complemento", "pontuacao", "Não se separa o verbo do complemento com vírgula.",
     "Os alunos da escola fizeram, a prova."),
])
texto("pontuacao", "Qual frase está pontuada corretamente?", "Comprei arroz, feijão e batata.", [
    ("sem_virgula_enumeracao", "pontuacao", "Faltou a vírgula entre os itens da lista.",
     "Comprei arroz feijão e batata."),
    ("virgula_verbo_complemento", "pontuacao", "A vírgula separou o verbo do que foi comprado.",
     "Comprei, arroz, feijão e batata."),
    ("virgula_demais", "pontuacao", "Pôs vírgula em volta do 'e'.", "Comprei arroz, feijão, e, batata."),
])

# --- Classes de palavras ----------------------------------------------------- #
texto("classes_palavras", "Na frase 'O menino alegre correu', qual palavra é um adjetivo?", "alegre", [
    ("substantivo", "classes_palavras", "MENINO é substantivo: nomeia um ser.", "menino"),
    ("verbo", "classes_palavras", "CORREU é verbo: indica ação.", "correu"),
    ("artigo", "classes_palavras", "O é artigo.", "O"),
])
texto("classes_palavras", "Na frase 'Ana estuda todos os dias', qual palavra é o verbo?", "estuda", [
    ("substantivo_proprio", "classes_palavras", "ANA é substantivo próprio.", "Ana"),
    ("substantivo_comum", "classes_palavras", "DIAS é substantivo comum.", "dias"),
    ("pronome", "classes_palavras", "TODOS indica quantidade, não ação.", "todos"),
])
texto("classes_palavras", "Qual destas palavras é um substantivo próprio?", "Brasil", [
    ("substantivo_comum", "classes_palavras", "PAÍS é substantivo comum (nomeia qualquer país).", "país"),
    ("adjetivo", "classes_palavras", "BONITO é adjetivo.", "bonito"),
    ("verbo", "classes_palavras", "VIAJAR é verbo.", "viajar"),
])
texto("classes_palavras", "Na frase 'Ele chegou cedo', a palavra CEDO indica:", "Tempo (é um advérbio)", [
    ("lugar", "classes_palavras", "Advérbio de lugar seria 'aqui', 'lá'.", "Lugar"),
    ("adjetivo", "classes_palavras", "CEDO não caracteriza um substantivo; modifica o verbo.",
     "Uma característica de quem chegou (adjetivo)"),
    ("acao", "classes_palavras", "A ação é CHEGOU, não CEDO.", "Uma ação (é um verbo)"),
])

# --- Tempos verbais ---------------------------------------------------------- #
texto("tempos_verbais", "Complete: 'Ontem eu ___ bolo de chocolate.'", "comi", [
    ("presente", "tempos_verbais", "COMO está no presente, mas ONTEM pede passado.", "como"),
    ("futuro", "tempos_verbais", "COMEREI está no futuro.", "comerei"),
    ("infinitivo", "tempos_verbais", "Usou o verbo sem conjugar.", "comer"),
])
texto("tempos_verbais", "A frase 'Eles cantaram no coral' está no:", "Passado", [
    ("ram_rao", "tempos_verbais", "Confundiu -RAM (passado: cantaram) com -RÃO (futuro: cantarão).", "Futuro"),
    ("presente", "tempos_verbais", "O presente seria 'cantam'.", "Presente"),
    ("infinitivo", "tempos_verbais", "O infinitivo seria 'cantar'.", "Infinitivo (sem tempo)"),
])
texto("tempos_verbais", "Complete: 'Amanhã nós ___ à praia.'", "iremos", [
    ("passado", "tempos_verbais", "FOMOS está no passado, mas AMANHÃ pede futuro.", "fomos"),
    ("pessoa_errada", "concordancia_verbal", "IRÃO é para 'eles', não para 'nós'.", "irão"),
    ("pessoa_e_tempo", "tempos_verbais", "FORAM está no passado e é para 'eles'.", "foram"),
])

# --- Concordância nominal ---------------------------------------------------- #
texto("concordancia_nominal", "Qual frase está de acordo com a norma-padrão?", "As meninas estão cansadas.", [
    ("plural_so_no_artigo", "concordancia_nominal", "Marcou o plural só no artigo, como em muitas falas.",
     "As menina estão cansada."),
    ("genero", "concordancia_nominal", "O adjetivo ficou no masculino.", "As meninas estão cansados."),
    ("artigo_singular", "concordancia_nominal", "O artigo ficou no singular.", "A meninas estão cansadas."),
])
texto("concordancia_nominal", "Complete: 'Comprei duas camisas ___.'", "amarelas", [
    ("singular", "concordancia_nominal", "O adjetivo precisa ir para o plural, como CAMISAS.", "amarela"),
    ("masculino_plural", "concordancia_nominal", "CAMISAS é feminino.", "amarelos"),
    ("masculino_singular", "concordancia_nominal", "Errou gênero e número.", "amarelo"),
])
texto("concordancia_nominal", "Complete: 'Ela ficou ___ cansada depois do jogo.'", "meio", [
    ("meia", "concordancia_nominal", "MEIO, no sentido de 'um pouco', não varia.", "meia"),
    ("meios", "concordancia_nominal", "MEIO, no sentido de 'um pouco', não vai para o plural.", "meios"),
    ("meias", "concordancia_nominal", "Errou gênero e número de uma palavra que não varia.", "meias"),
])

# --- Concordância verbal ----------------------------------------------------- #
texto("concordancia_verbal", "Complete: 'Os alunos ___ a lição.'", "fizeram", [
    ("verbo_singular", "concordancia_verbal", "O sujeito está no plural; o verbo também precisa estar.", "fez"),
    ("regularizou", "tempos_verbais", "Conjugou FAZER como um verbo regular.", "fazeram"),
    ("pessoa_errada", "concordancia_verbal", "FIZEMOS é para 'nós'.", "fizemos"),
])
texto("concordancia_verbal", "Complete: '___ muitos problemas na prova.' (no sentido de 'existiam')", "Havia", [
    ("haver_plural", "concordancia_verbal", "HAVER no sentido de existir não vai para o plural.", "Haviam"),
    ("haver_plural", "concordancia_verbal", "HAVER no sentido de existir não vai para o plural.", "Houveram"),
    ("pessoa_errada", "concordancia_verbal", "HAVÍAMOS é para 'nós'.", "Havíamos"),
    ("sem_h", "ortografia_irregular", "Esqueceu o H inicial de HAVER.", "Avia"),
])
texto("concordancia_verbal", "Complete: 'Nós ___ ao cinema ontem.'", "fomos", [
    ("a_gente_foi", "concordancia_verbal", "FOI combina com 'a gente', não com 'nós'.", "foi"),
    ("escreveu_como_fala", "ortografia_regular", "Escreveu do jeito que se fala.", "fumos"),
    ("tempo_errado", "tempos_verbais", "VAMOS é presente; ONTEM pede passado.", "vamos"),
])

# --- Coesão referencial ------------------------------------------------------ #
texto("coesao_referencial", "'Os gatos dormiam no sofá. Eles acordaram com o barulho.' A palavra ELES se refere a:",
      "os gatos", [
          ("referente_singular", "concordancia_nominal", "SOFÁ é singular; ELES retoma algo no plural.", "o sofá"),
          ("ultimo_nome", "coesao_referencial", "Pegou a palavra mais próxima, sem ver o sentido.", "o barulho"),
          ("fora_do_texto", "inferencia", "Buscou alguém que não está no texto.", "as pessoas da casa"),
      ])
texto("coesao_referencial", "'O leão rugiu alto. O felino assustou os visitantes.' A expressão O FELINO retoma:",
      "o leão", [
          ("outro_animal", "coesao_referencial", "Não percebeu que O FELINO é outro jeito de dizer O LEÃO.",
           "um outro animal"),
          ("ultimo_nome", "coesao_referencial", "Pegou a palavra mais próxima.", "os visitantes"),
          ("acao", "classes_palavras", "Confundiu um ser com uma ação.", "o rugido"),
      ])
texto("coesao_referencial", "'Lia comprou uma bicicleta e deu-a de presente ao irmão.' A palavra A (em 'deu-a') se refere a:",
      "a bicicleta", [
          ("artigo", "classes_palavras", "Achou que A é só artigo, mas aqui é pronome que retoma algo.",
           "a nada: é só um artigo"),
          ("pessoa", "coesao_referencial", "Confundiu com quem praticou a ação.", "Lia"),
          ("recebedor", "coesao_referencial", "Confundiu com quem recebeu.", "o irmão"),
      ])

# --- Conectivos -------------------------------------------------------------- #
texto("conectivos", "Complete: 'Estudei muito, ___ não passei na prova.'", "mas", [
    ("causa", "conectivos", "PORQUE indica causa, não oposição.", "porque"),
    ("conclusao", "conectivos", "PORTANTO indica conclusão.", "portanto"),
    ("adicao", "conectivos", "ALÉM DISSO indica soma de ideias.", "além disso"),
])
texto("conectivos", "Complete: 'Não fui à escola ___ estava doente.'", "porque", [
    ("oposicao", "conectivos", "MAS indica oposição, não causa.", "mas"),
    ("conclusao", "conectivos", "PORTANTO indica conclusão.", "portanto"),
    ("concessao", "conectivos", "EMBORA indica contraste (concessão).", "embora"),
])
texto("conectivos", "Complete: 'Choveu muito; ___, o jogo foi adiado.'", "por isso", [
    ("oposicao", "conectivos", "PORÉM indica oposição.", "porém"),
    ("causa", "conectivos", "PORQUE introduz a causa, não a consequência.", "porque"),
    ("concessao", "conectivos", "EMBORA indica contraste.", "embora"),
])
texto("conectivos", "Em 'Embora estivesse cansado, ele foi ao treino', a palavra EMBORA indica:", "Contraste (concessão)", [
    ("causa", "conectivos", "O cansaço não é a causa de ele ir; é algo que poderia impedir.", "Causa"),
    ("conclusao", "conectivos", "Não há conclusão.", "Conclusão"),
    ("tempo", "conectivos", "EMBORA não indica tempo.", "Tempo"),
])

# --- Localizar informação ---------------------------------------------------- #
FEIRA = ("Leia: 'A Feira de Ciências da escola será no sábado, dia 12, às 9 horas, no ginásio. "
         "Cada turma vai apresentar um experimento.'")
texto("localizar_informacao", FEIRA + " Onde será a feira?", "No ginásio", [
    ("inventou", "localizar_informacao", "A informação não está no texto.", "Na sala de aula"),
    ("quando_no_lugar_de_onde", "localizar_informacao", "Respondeu QUANDO em vez de ONDE.", "No sábado"),
    ("horario", "localizar_informacao", "Respondeu o horário.", "Às 9 horas"),
])
texto("localizar_informacao", FEIRA + " O que cada turma vai fazer?", "Apresentar um experimento", [
    ("inventou", "localizar_informacao", "A informação não está no texto.", "Vender comida"),
    ("fora_do_texto", "localizar_informacao", "O texto não fala de visita a outra escola.", "Visitar outra escola"),
    ("generalizou", "inferencia", "Tirou uma conclusão que o texto não diz.", "Ganhar um prêmio"),
])
texto("localizar_informacao",
      "Leia: 'Tomás tem 10 anos e mora em Recife com a avó. Todas as tardes ele joga bola na praça.' Com quem Tomás mora?",
      "Com a avó", [
          ("inventou", "localizar_informacao", "O texto não fala dos pais.", "Com os pais"),
          ("lugar", "localizar_informacao", "Respondeu ONDE ele mora, não com quem.", "Em Recife"),
          ("outra_informacao", "localizar_informacao", "Pegou outra informação do texto.", "Na praça"),
      ])

# --- Inferência -------------------------------------------------------------- #
texto("inferencia", "Leia: 'Lia olhou o céu escuro, pegou o guarda-chuva e saiu.' O que provavelmente ia acontecer?",
      "Ia chover", [
          ("pista_parcial", "inferencia", "Usou só a pista do céu escuro e ignorou o guarda-chuva.", "Era de noite"),
          ("contradiz", "inferencia", "A resposta não combina com as pistas do texto.", "Ela ia à praia tomar sol"),
          ("sem_base", "inferencia", "Não há pista no texto para isso.", "Ela estava atrasada"),
      ])
texto("inferencia",
      "Leia: 'O menino ficou eufórico com o presente: pulava e gritava de alegria.' A palavra EUFÓRICO quer dizer:",
      "muito animado", [
          ("oposto", "inferencia", "É o contrário do que o texto mostra (pulava de alegria).", "triste"),
          ("emocao_errada", "inferencia", "Não usou a pista 'de alegria'.", "assustado"),
          ("sem_contexto", "inferencia", "Chutou sem olhar o contexto.", "cansado"),
      ])
texto("inferencia", "Na frase 'Ele sentou no banco da praça', a palavra BANCO significa:", "assento", [
    ("outro_sentido", "inferencia", "BANCO também é instituição financeira, mas não neste contexto.",
     "instituição que guarda dinheiro"),
    ("outro_sentido_2", "inferencia", "BANCO de dados é outro sentido, sem relação com a praça.",
     "conjunto de dados"),
    ("sem_contexto", "inferencia", "Não usou o contexto da frase.", "lugar de guardar sangue"),
])

# --- Ideia central ----------------------------------------------------------- #
texto("ideia_central",
      "Leia: 'As abelhas levam o pólen de uma flor para outra e ajudam as plantas a produzir frutos. "
      "Sem elas, muitos alimentos ficariam escassos.' Qual é a ideia principal do texto?",
      "As abelhas são importantes para a produção de alimentos", [
          ("fora_do_texto", "localizar_informacao", "O texto não fala de mel.", "As abelhas fazem mel"),
          ("detalhe", "ideia_central", "Pegou um detalhe, não a ideia que organiza o texto.",
           "As flores têm pólen"),
          ("contradiz", "ideia_central", "O texto não diz isso.", "As abelhas são perigosas"),
      ])
texto("ideia_central",
      "Leia: 'Dormir bem ajuda a memória, melhora o humor e fortalece o corpo. Por isso, crianças devem dormir "
      "de 9 a 11 horas por noite.' O texto quer principalmente:",
      "Mostrar a importância de dormir bem", [
          ("detalhe", "ideia_central", "A memória é um dos benefícios citados, não a ideia central.",
           "Explicar como funciona a memória"),
          ("numero", "localizar_informacao", "Pegou um número do texto como se fosse o assunto.",
           "Dizer que 9 é o número ideal"),
          ("fora_do_texto", "ideia_central", "O texto não fala disso.", "Ensinar exercícios físicos"),
      ])

# --- Fato e opinião ---------------------------------------------------------- #
texto("fato_opiniao", "Qual frase expressa uma OPINIÃO?", "Esse é o melhor filme do ano.", [
    ("data_e_fato", "fato_opiniao", "A data de estreia pode ser verificada: é fato.", "O filme estreou em março."),
    ("medida_e_fato", "fato_opiniao", "A duração pode ser medida: é fato.", "O filme tem duas horas de duração."),
    ("informacao_verificavel", "fato_opiniao", "Quem dirigiu pode ser confirmado: é fato.",
     "O filme foi dirigido por uma brasileira."),
])
texto("fato_opiniao", "Qual frase apresenta um FATO?", "A água ferve a 100 °C ao nível do mar.", [
    ("gosto_pessoal", "fato_opiniao", "'Mais gostosa' é gosto pessoal: é opinião.", "Água com gás é mais gostosa."),
    ("recomendacao", "fato_opiniao", "'Deveria' expressa um conselho: é opinião.",
     "Todo mundo deveria beber mais água."),
    ("julgamento", "fato_opiniao", "'A melhor' é um julgamento: é opinião.", "Água de coco é a melhor bebida."),
])

# --- Finalidade do texto ----------------------------------------------------- #
texto("finalidade_texto", "Um texto com lista de ingredientes e modo de preparo serve para:", "Ensinar a fazer uma comida", [
    ("narrativa", "finalidade_texto", "Contar história é função de contos e fábulas.", "Contar uma história"),
    ("noticia", "finalidade_texto", "Informar um fato é função da notícia.", "Informar um acontecimento"),
    ("convite", "finalidade_texto", "Chamar alguém para um evento é função do convite.", "Convidar para uma festa"),
])
texto("finalidade_texto", "O que um convite de aniversário precisa informar?", "Data, horário e local da festa", [
    ("narrativa", "finalidade_texto", "Personagens e conflito são de narrativas.", "Personagens e conflito"),
    ("receita", "finalidade_texto", "Ingredientes são de receitas.", "Ingredientes e modo de preparo"),
    ("opiniao", "fato_opiniao", "Convite não serve para dar opinião.", "A opinião de quem convida sobre festas"),
])
texto("finalidade_texto", "Uma placa com 'Cuidado: piso molhado' tem a finalidade de:", "Avisar sobre um perigo", [
    ("divertir", "finalidade_texto", "Não é um texto para divertir.", "Divertir quem passa"),
    ("vender", "finalidade_texto", "Não é um anúncio.", "Vender um produto de limpeza"),
    ("contar", "finalidade_texto", "Não conta uma história.", "Contar o que aconteceu no local"),
])
