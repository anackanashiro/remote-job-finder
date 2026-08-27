import streamlit as st
import requests
import re


# =========================================================
# CONFIGURAÇÃO
# =========================================================

st.set_page_config(
    page_title="Remote Job Finder",
    page_icon="🇺🇸",
    layout="wide"
)

st.title("🇺🇸 Remote Job Finder")

st.subheader(
    "Encontre vagas remotas em empresas dos EUA "
    "trabalhando do Brasil"
)


# =========================================================
# SESSION STATE
# =========================================================

if "vagas_reais" not in st.session_state:
    st.session_state.vagas_reais = []

if "vagas_salvas" not in st.session_state:
    st.session_state.vagas_salvas = []


# =========================================================
# FUNÇÕES AUXILIARES
# =========================================================

def normalizar(texto):

    if not texto:
        return ""

    texto = str(texto).lower().strip()

    texto = (
        texto
        .replace("–", "-")
        .replace("—", "-")
    )

    return texto


def limpar_html(texto):

    if not texto:
        return ""

    texto = re.sub(
        r"<[^>]+>",
        " ",
        str(texto)
    )

    texto = re.sub(
        r"\s+",
        " ",
        texto
    )

    return texto.strip()


# =========================================================
# CARGOS RELACIONADOS A ASSISTÊNCIA
# =========================================================

CARGOS_ASSISTENCIA = [

    "virtual assistant",
    "executive assistant",
    "administrative assistant",
    "executive administrative assistant",
    "personal assistant",
    "virtual administrative assistant",
    "virtual executive assistant",
    "operations assistant",
    "administrative coordinator",
    "executive coordinator",
    "office coordinator",
    "administrative specialist",
    "executive support"

]


# =========================================================
# CARGOS QUE NÃO QUEREMOS
# =========================================================

CARGOS_EXCLUIDOS = [

    # Jurídico
    "legal assistant",
    "contract legal assistant",
    "attorney assistant",
    "legal counsel",
    "paralegal",
    "lawyer",
    "attorney",

    # Saúde
    "medical assistant",
    "dental assistant",
    "nursing assistant",
    "pharmacy assistant",

    # Educação
    "teaching assistant",
    "teacher assistant",

    # Pesquisa
    "research assistant",
    "laboratory assistant",
    "lab assistant",

    # Tecnologia
    "data engineer",
    "software engineer",
    "software developer",
    "developer",
    "devops",
    "data scientist",
    "machine learning",
    "solutions consultant",
    "senior solutions consultant",
    "cybersecurity",

    # Vendas
    "account director",
    "account executive",
    "sales director",
    "sales manager",
    "sales representative",

    # Defesa
    "defence",
    "defense"

]


# =========================================================
# VERIFICAR TÍTULO
# =========================================================

def titulo_compativel(titulo, busca):

    titulo = normalizar(titulo)

    busca = normalizar(busca)

    if not titulo:
        return False

    if not busca:
        return False


    # -----------------------------------------------------
    # BUSCA POR ASSISTANT
    # -----------------------------------------------------

    if "assistant" in busca:

        # Primeiro eliminamos cargos errados.

        for termo in CARGOS_EXCLUIDOS:

            if termo in titulo:

                return False


        # Depois procuramos cargos válidos.

        for termo in CARGOS_ASSISTENCIA:

            if termo in titulo:

                return True


        return False


    # -----------------------------------------------------
    # OPERATIONS COORDINATOR
    # -----------------------------------------------------

    if "operations coordinator" in busca:

        if (
            "operations" in titulo
            and "coordinator" in titulo
        ):

            return True

        return False


    # -----------------------------------------------------
    # MARKETING
    # -----------------------------------------------------

    if "marketing" in busca:

        if "marketing" in titulo:

            return True

        return False


    # -----------------------------------------------------
    # BUSCA GENÉRICA
    # -----------------------------------------------------

    palavras = [

        palavra

        for palavra in busca.split()

        if len(palavra) >= 4

    ]

    if not palavras:

        return False

    return all(

        palavra in titulo

        for palavra in palavras

    )


# =========================================================
# LOCALIZAÇÃO COMPATÍVEL COM BRASIL
# =========================================================

def localizacao_compativel(localizacao):

    texto = normalizar(localizacao)

    if not texto:
        return False


    # -----------------------------------------------------
    # ACEITAMOS
    # -----------------------------------------------------

    locais_aceitos = [

        "brazil",
        "brasil",

        "latam",
        "latin america",

        "south america",
        "south-america",

        "americas",

        "worldwide",
        "world wide",

        "anywhere",

        "global",

        "remote worldwide",
        "remote - worldwide",
        "remote – worldwide"

    ]


    # -----------------------------------------------------
    # REGIÕES ESPECÍFICAS QUE NÃO SERVEM
    # -----------------------------------------------------

    locais_rejeitados = [

        "canada",
        "united states",
        "usa",
        "u.s.",

        "uk",
        "united kingdom",

        "europe",
        "emea",

        "asia",
        "apac",

        "philippines",

        "australia",
        "new zealand",

        "czechia",

        "germany",
        "france",
        "spain",
        "italy",

        "india",

        "mexico",

        "china",
        "japan",
        "south korea"

    ]


    # -----------------------------------------------------
    # PRIMEIRO ACEITAMOS BRASIL / LATAM / WORLDWIDE
    # -----------------------------------------------------

    for termo in locais_aceitos:

        if termo in texto:

            return True


    # -----------------------------------------------------
    # DEPOIS REJEITAMOS REGIÕES EXCLUSIVAS
    # -----------------------------------------------------

    for termo in locais_rejeitados:

        if termo in texto:

            return False


    return False


# =========================================================
# NOME AMIGÁVEL DA LOCALIZAÇÃO
# =========================================================

def mostrar_localizacao(localizacao):

    texto = normalizar(localizacao)


    if (
        "brazil" in texto
        or "brasil" in texto
    ):

        return "🇧🇷 Brasil"


    if (
        "latam" in texto
        or "latin america" in texto
        or "south america" in texto
    ):

        return "🌎 América Latina"


    if "americas" in texto:

        return "🌎 Americas"


    if (
        "worldwide" in texto
        or "world wide" in texto
    ):

        return "🌍 Worldwide"


    if "anywhere" in texto:

        return "🌍 Anywhere"


    if "global" in texto:

        return "🌍 Global"


    return localizacao


# =========================================================
# BUSCAR JOBICY
# =========================================================

def buscar_jobicy(cargo):

    url = (
        "https://jobicy.com/api/v2/remote-jobs"
    )


    # Para cargos de assistência,
    # fazemos várias buscas relacionadas.

    if "assistant" in cargo.lower():

        termos = [

            "Virtual Assistant",

            "Executive Assistant",

            "Administrative Assistant",

            "Personal Assistant",

            "Operations Assistant"

        ]

    else:

        termos = [cargo]


    vagas = []


    # Regiões específicas que queremos pesquisar.

    geos = [

        "brazil",
        "latam"

    ]


    for termo in termos:

        for geo in geos:

            try:

                parametros = {

                    "count": 100,

                    "tag": termo,

                    "geo": geo

                }


                resposta = requests.get(

                    url,

                    params=parametros,

                    timeout=20,

                    headers={
                        "User-Agent":
                        "Mozilla/5.0"
                    }

                )


                if resposta.status_code != 200:

                    continue


                dados = resposta.json()


                resultados = dados.get(
                    "jobs",
                    []
                )


                vagas.extend(
                    resultados
                )


            except Exception:

                continue


    # Também fazemos uma busca geral.
    # Isso permite encontrar vagas Worldwide/Anywhere.

    for termo in termos:

        try:

            parametros = {

                "count": 100,

                "tag": termo

            }


            resposta = requests.get(

                url,

                params=parametros,

                timeout=20,

                headers={
                    "User-Agent":
                    "Mozilla/5.0"
                }

            )


            if resposta.status_code != 200:

                continue


            dados = resposta.json()


            resultados = dados.get(
                "jobs",
                []
            )


            vagas.extend(
                resultados
            )


        except Exception:

            continue


    return vagas


# =========================================================
# BUSCAR REMOTIVE
# =========================================================

def buscar_remotive(cargo):

    url = (
        "https://remotive.com/api/remote-jobs"
    )


    if "assistant" in cargo.lower():

        termos = [

            "Virtual Assistant",

            "Executive Assistant",

            "Administrative Assistant",

            "Personal Assistant",

            "Operations Assistant"

        ]

    else:

        termos = [cargo]


    vagas = []


    for termo in termos:

        try:

            parametros = {

                "search": termo,

                "limit": 100

            }


            resposta = requests.get(

                url,

                params=parametros,

                timeout=20,

                headers={
                    "User-Agent":
                    "Mozilla/5.0"
                }

            )


            if resposta.status_code != 200:

                continue


            dados = resposta.json()


            resultados = dados.get(
                "jobs",
                []
            )


            vagas.extend(
                resultados
            )


        except Exception:

            continue


    return vagas


# =========================================================
# CONVERTER JOBICY
# =========================================================

def converter_jobicy(vaga):

    salario_min = vaga.get(
        "salaryMin"
    )

    salario_max = vaga.get(
        "salaryMax"
    )

    moeda = vaga.get(
        "salaryCurrency",
        "USD"
    )

    periodo = vaga.get(
        "salaryPeriod",
        ""
    )


    salario = ""


    try:

        if salario_min and salario_max:

            salario = (

                f"{moeda} "
                f"{float(salario_min):,.0f}"
                f" - "
                f"{float(salario_max):,.0f}"

            )


        elif salario_min:

            salario = (

                f"{moeda} "
                f"{float(salario_min):,.0f}"

            )


        elif salario_max:

            salario = (

                f"{moeda} "
                f"{float(salario_max):,.0f}"

            )

    except Exception:

        salario = ""


    if salario and periodo:

        salario += (
            f" / {periodo}"
        )


    return {

        "id": (
            "jobicy_"
            + str(
                vaga.get(
                    "id",
                    ""
                )
            )
        ),

        "fonte": "Jobicy",

        "cargo": vaga.get(
            "jobTitle",
            "Cargo não informado"
        ),

        "empresa": vaga.get(
            "companyName",
            "Empresa não informada"
        ),

        "localizacao": vaga.get(
            "jobGeo",
            ""
        ),

        "tipo": "Remoto",

        "salario": salario,

        "descricao": limpar_html(
            vaga.get(
                "jobDescription",
                ""
            )
        ),

        "url": vaga.get(
            "url",
            ""
        ),

        "publicacao": vaga.get(
            "pubDate",
            ""
        )

    }


# =========================================================
# CONVERTER REMOTIVE
# =========================================================

def converter_remotive(vaga):

    return {

        "id": (
            "remotive_"
            + str(
                vaga.get(
                    "id",
                    ""
                )
            )
        ),

        "fonte": "Remotive",

        "cargo": vaga.get(
            "title",
            "Cargo não informado"
        ),

        "empresa": vaga.get(
            "company_name",
            "Empresa não informada"
        ),

        "localizacao": vaga.get(
            "candidate_required_location",
            ""
        ),

        "tipo": "Remoto",

        "salario": vaga.get(
            "salary",
            ""
        ),

        "descricao": limpar_html(
            vaga.get(
                "description",
                ""
            )
        ),

        "url": vaga.get(
            "url",
            ""
        ),

        "publicacao": vaga.get(
            "publication_date",
            ""
        )

    }


# =========================================================
# BUSCAR VAGAS REAIS
# =========================================================

st.divider()

st.header(
    "🔎 Buscar vagas reais"
)

st.write(
    "Busque oportunidades reais compatíveis "
    "com trabalho a partir do Brasil."
)


cargo_busca = st.text_input(

    "Cargo para buscar",

    value="Virtual Assistant",

    placeholder=(
        "Ex.: Virtual Assistant"
    )

)


if st.button(
    "🔍 Buscar vagas",
    type="primary"
):

    if not cargo_busca.strip():

        st.warning(
            "Digite um cargo para buscar."
        )

    else:

        vagas_brutas = []


        with st.spinner(
            "🔎 Procurando vagas reais..."
        ):


            # =============================================
            # JOBICY
            # =============================================

            resultados_jobicy = (
                buscar_jobicy(
                    cargo_busca
                )
            )


            for vaga in resultados_jobicy:

                vagas_brutas.append(

                    converter_jobicy(
                        vaga
                    )

                )


            # =============================================
            # REMOTIVE
            # =============================================

            resultados_remotive = (
                buscar_remotive(
                    cargo_busca
                )
            )


            for vaga in resultados_remotive:

                vagas_brutas.append(

                    converter_remotive(
                        vaga
                    )

                )


        # ================================================
        # FILTRO DE CARGO
        # ================================================

        vagas_cargo = []


        for vaga in vagas_brutas:

            if titulo_compativel(

                vaga["cargo"],

                cargo_busca

            ):

                vagas_cargo.append(
                    vaga
                )


        # ================================================
        # FILTRO DE LOCALIZAÇÃO
        # ================================================

        vagas_brasil = []


        for vaga in vagas_cargo:

            if localizacao_compativel(

                vaga["localizacao"]

            ):

                vagas_brasil.append(
                    vaga
                )


        # ================================================
        # REMOVER DUPLICADAS
        # ================================================

        vagas_finais = []

        identificadores = set()


        for vaga in vagas_brasil:

            url = vaga.get(
                "url",
                ""
            )


            if url:

                identificador = url

            else:

                identificador = (

                    vaga["cargo"]
                    + "|"
                    + vaga["empresa"]

                )


            if identificador not in identificadores:

                identificadores.add(
                    identificador
                )

                vagas_finais.append(
                    vaga
                )


        # ================================================
        # SALVAR RESULTADOS
        # ================================================

        st.session_state.vagas_reais = (
            vagas_finais
        )


        # ================================================
        # RESULTADO
        # ================================================

        if vagas_finais:

            st.success(

                f"🎯 Encontramos "
                f"**{len(vagas_finais)}** "
                f"vagas compatíveis com "
                f"**{cargo_busca}** "
                f"para trabalho a partir "
                f"do Brasil."

            )

        else:

            st.warning(

                f"Não encontrei vagas de "
                f"**{cargo_busca}** "
                f"compatíveis com trabalho "
                f"a partir do Brasil."

            )


# =========================================================
# PERFIL PROFISSIONAL
# =========================================================

st.divider()

st.header(
    "👤 Meu perfil profissional"
)


nome = st.text_input(
    "Nome"
)


cargo_desejado = st.text_input(

    "Cargos desejados",

    placeholder=(
        "Ex.: Virtual Assistant, "
        "Executive Assistant, "
        "Administrative Assistant"
    )

)


localizacao_usuario = st.text_input(

    "Onde você está",

    value="Brasil 🇧🇷"

)


areas_interesse = st.text_input(

    "Áreas de interesse",

    placeholder=(
        "Ex.: Administration, "
        "Operations, Executive Support"
    )

)


tipo_trabalho = st.selectbox(

    "Tipo de trabalho",

    [
        "Remoto"
    ]

)


objetivo_empresa = st.selectbox(

    "Empresa desejada",

    [
        "Empresa dos Estados Unidos 🇺🇸",

        "Qualquer empresa internacional"
    ]

)


pretensao_salarial = st.number_input(

    "Pretensão salarial anual (USD)",

    min_value=0,

    step=1000

)


idiomas = st.text_input(

    "Idiomas",

    placeholder=(
        "Ex.: Inglês, Português"
    )

)


fuso_horario = st.selectbox(

    "Disponibilidade de horário",

    [
        "Flexível",

        "Horário dos EUA",

        "Horário comercial do Brasil"
    ]

)


# =========================================================
# CURRÍCULO
# =========================================================

st.header(
    "📄 Meu currículo"
)


curriculo = st.file_uploader(

    "Envie seu currículo",

    type=[
        "pdf",
        "docx"
    ]

)


if curriculo:

    st.success(

        f"Currículo carregado: "
        f"{curriculo.name}"

    )


# =========================================================
# MATCH
# =========================================================

def calcular_match(vaga):

    score = 0


    # -----------------------------------------------------
    # CARGO
    # -----------------------------------------------------

    if cargo_desejado:

        cargos = [

            cargo.strip()

            for cargo
            in cargo_desejado.split(",")

            if cargo.strip()

        ]


        if any(

            titulo_compativel(

                vaga["cargo"],

                cargo

            )

            for cargo in cargos

        ):

            score += 35


    # -----------------------------------------------------
    # LOCALIZAÇÃO
    # -----------------------------------------------------

    if localizacao_compativel(

        vaga["localizacao"]

    ):

        score += 20


    # -----------------------------------------------------
    # REMOTO
    # -----------------------------------------------------

    if vaga["tipo"] == "Remoto":

        score += 5


    # -----------------------------------------------------
    # ÁREA
    # -----------------------------------------------------

    if areas_interesse:

        texto = normalizar(

            vaga["cargo"]
            + " "
            + vaga["descricao"]

        )


        areas = [

            area.strip().lower()

            for area
            in areas_interesse.split(",")

            if len(
                area.strip()
            ) > 2

        ]


        if any(

            area in texto

            for area in areas

        ):

            score += 15


    # -----------------------------------------------------
    # IDIOMAS
    # -----------------------------------------------------

    if idiomas:

        texto = normalizar(
            vaga["descricao"]
        )


        idiomas_lista = [

            idioma.strip().lower()

            for idioma
            in idiomas.split(",")

            if len(
                idioma.strip()
            ) > 2

        ]


        if (
            (
                "english" in texto
                or "inglês" in texto
            )

            and

            (
                "english" in idiomas_lista
                or "inglês" in idiomas_lista
            )
        ):

            score += 5


    # -----------------------------------------------------
    # SALÁRIO
    # -----------------------------------------------------

    if (
        pretensao_salarial > 0
        and vaga.get("salario")
    ):

        numeros = re.findall(

            r"\d[\d,]*",

            str(
                vaga["salario"]
            )

        )


        valores = []


        for numero in numeros:

            try:

                valores.append(

                    float(

                        numero.replace(
                            ",",
                            ""
                        )

                    )

                )

            except ValueError:

                pass


        if valores:

            maior_valor = max(
                valores
            )


            if (
                maior_valor
                >= pretensao_salarial
            ):

                score += 5


            elif (
                maior_valor
                >= pretensao_salarial * 0.8
            ):

                score += 2


    return min(
        score,
        100
    )


# =========================================================
# CALCULAR MATCH DAS VAGAS
# =========================================================

for vaga in st.session_state.vagas_reais:

    vaga["match_calculado"] = (
        calcular_match(
            vaga
        )
    )


# =========================================================
# PAINEL
# =========================================================

st.divider()

st.header(
    "📊 Meu acompanhamento"
)


total_vagas = len(
    st.session_state.vagas_reais
)


total_salvas = len(
    st.session_state.vagas_salvas
)


total_candidaturas = sum(

    1

    for vaga
    in st.session_state.vagas_salvas

    if vaga.get("status")
    == "🟡 Candidatura enviada"

)


total_entrevistas = sum(

    1

    for vaga
    in st.session_state.vagas_salvas

    if vaga.get("status")
    == "🔵 Entrevista"

)


total_aprovadas = sum(

    1

    for vaga
    in st.session_state.vagas_salvas

    if vaga.get("status")
    == "🟢 Aprovada"

)


col1, col2, col3, col4, col5 = (
    st.columns(5)
)


with col1:

    st.metric(
        "💼 Vagas",
        total_vagas
    )


with col2:

    st.metric(
        "⭐ Salvas",
        total_salvas
    )


with col3:

    st.metric(
        "📤 Candidaturas",
        total_candidaturas
    )


with col4:

    st.metric(
        "🔵 Entrevistas",
        total_entrevistas
    )


with col5:

    st.metric(
        "🟢 Aprovadas",
        total_aprovadas
    )


# =========================================================
# VAGAS ENCONTRADAS
# =========================================================

st.divider()

st.header(
    "💼 Vagas encontradas"
)


if not st.session_state.vagas_reais:

    st.info(
        "Faça uma busca acima para encontrar vagas."
    )


else:

    vagas_ordenadas = sorted(

        st.session_state.vagas_reais,

        key=lambda vaga:
            vaga.get(
                "match_calculado",
                0
            ),

        reverse=True

    )


    columns = st.columns(3)


    for index, vaga in enumerate(
        vagas_ordenadas
    ):

        with columns[
            index % 3
        ]:

            st.subheader(
                vaga["cargo"]
            )


            st.write(

                f"🏢 **{vaga['empresa']}**"

            )


            st.write(

                "📍 "
                + mostrar_localizacao(
                    vaga["localizacao"]
                )

            )


            if vaga.get("salario"):

                st.write(

                    "💰 "
                    + vaga["salario"]

                )


            st.caption(

                f"Fonte: {vaga['fonte']}"

            )


            st.metric(

                "🎯 Match",

                f"{vaga.get('match_calculado', 0)}%"

            )


            with st.expander(
                "🔎 Ver descrição"
            ):

                if vaga.get("descricao"):

                    st.write(
                        vaga["descricao"]
                    )

                else:

                    st.write(
                        "Descrição não disponível."
                    )


            if vaga.get("url"):

                st.link_button(

                    "🔗 Ver vaga e candidatar-se",

                    vaga["url"]

                )


            if st.button(

                "⭐ Salvar vaga",

                key=f"salvar_{index}"

            ):

                ja_salva = any(

                    salva.get("url")
                    == vaga.get("url")

                    for salva
                    in st.session_state.vagas_salvas

                )


                if not ja_salva:

                    vaga_salva = (
                        vaga.copy()
                    )


                    vaga_salva[
                        "status"
                    ] = "⭐ Salva"


                    st.session_state.vagas_salvas.append(

                        vaga_salva

                    )


                    st.success(
                        "Vaga salva! ⭐"
                    )


                    st.rerun()


                else:

                    st.warning(
                        "Essa vaga já está salva."
                    )


# =========================================================
# VAGAS SALVAS
# =========================================================

st.divider()

st.header(
    "⭐ Minhas vagas salvas"
)


if not st.session_state.vagas_salvas:

    st.info(
        "Você ainda não salvou nenhuma vaga."
    )


else:

    for index, vaga in enumerate(

        st.session_state.vagas_salvas

    ):

        st.markdown(

            f"""
### {vaga.get('status', '⭐ Salva')} {vaga['cargo']}

**Empresa:** {vaga['empresa']}

**Localização:** {vaga['localizacao']}

**Match:** {vaga.get('match_calculado', 0)}%
"""

        )


        status_opcoes = [

            "⭐ Salva",

            "🟡 Candidatura enviada",

            "🔵 Entrevista",

            "🟢 Aprovada",

            "🔴 Rejeitada"

        ]


        status_atual = vaga.get(

            "status",

            "⭐ Salva"

        )


        novo_status = st.selectbox(

            "Status da candidatura",

            status_opcoes,

            index=status_opcoes.index(
                status_atual
            ),

            key=f"status_{index}"

        )


        st.session_state.vagas_salvas[
            index
        ]["status"] = novo_status


        if vaga.get("url"):

            st.link_button(

                "🔗 Abrir vaga",

                vaga["url"]

            )


        if st.button(

            "🗑️ Remover vaga",

            key=f"remover_{index}"

        ):

            st.session_state.vagas_salvas.pop(
                index
            )

            st.rerun()


        st.divider()
