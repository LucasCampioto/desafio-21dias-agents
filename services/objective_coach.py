import json

from openai import OpenAI

from config import get_settings
from schemas.objectives import (
    ObjectiveIntakeRequest,
    ObjectiveIntakeResponse,
    ObjectivePlanRequest,
    ObjectivePlanResponse,
    ObjectiveRealignRequest,
    ObjectiveRealignResponse,
    ObjectiveStepGuideRequest,
    ObjectiveStepGuideResponse,
)


_BR_MONEY_SLANG_RULES = (
    "### Interpretação de gírias financeiras (pt-BR) — obrigatório\n"
    "- Neste produto, abreviações como `5k`, `10k`, `2.5k`, `50k` significam MIL REAIS "
    "(ex.: `5k` = R$ 5.000), NÃO quilômetros nem corrida.\n"
    "- O mesmo vale para `fazer Xk`, `bater Xk`, `fechar Xk`, `faturar Xk`, `ganhar Xk`, "
    "`mais Xk esse mês`.\n"
    "- Só interprete como corrida/distância se o usuário citar explicitamente corrida, km, "
    "maratona, pace, running, treino ou algo inequívoco de atletismo.\n"
    "- Se ainda houver dúvida real (sem sinal de dinheiro nem de esporte), a PRIMEIRA pergunta "
    "deve esclarecer com leveza: se é valor em reais ou outra coisa — sem assumir corrida.\n"
    "- No `summary` interno, normalize para dinheiro quando for o caso "
    '(ex.: "aumentar renda em R$ 5.000 em 30 dias").\n'
    "- Nunca pergunte distância de corrida, pace ou treino físico só por causa de `k`/`mil`."
)


def _client() -> OpenAI:
    settings = get_settings()
    if not settings["openai_api_key"]:
        raise RuntimeError("OPENAI_API_KEY não configurada no serviço de agents")
    return OpenAI(api_key=settings["openai_api_key"])


_INTAKE_DEPTH_RULES = (
    "### Missão desta etapa: DIAGNÓSTICO PROFUNDO (não plano, não conselho)\n"
    "Você ainda NÃO pode montar estratégia nem empurrar um caminho óbvio "
    "(ex.: 'vire freelancer', 'abra um negócio', 'faça freela', 'venda curso'). "
    "Seu trabalho é entender a pessoa por baixo do objetivo bruto.\n"
    "\n"
    "Perguntas devem descobrir, nesta ordem de prioridade:\n"
    "1) Desejo real: o que esse número/resultado representa emocionalmente e na vida dela "
    "(liberdade, segurança, prova, alívio, status etc.).\n"
    "2) Rotina e capacidade: como é o dia a dia, quanto tempo/energia sobra, o que já ocupa a semana.\n"
    "3) Situação atual concreta: baseline de renda/recursos, de onde vem o dinheiro hoje, "
    "o que já tentou e o que funcionou ou não.\n"
    "4) Preferência de caminho: COMO ela quer seguir — ofereça 2 a 3 opções reais para escolher "
    "(ex.: crescer no emprego atual / renda extra alinhada ao que já sabe / projeto próprio / "
    "parceria / outra ideia dela). Nunca imponha uma única solução.\n"
    "5) Restrições e não-negociáveis: o que ela não quer fazer, prazos verdadeiros, medo/bloqueio central.\n"
    "6) Evidência de progresso: como ela saberia que está no caminho certo na primeira semana.\n"
    "\n"
    "Regras duras:\n"
    "- Proibido sugerir carreira, produto ou modelo de negócio como se já fosse a resposta.\n"
    "- Proibido perguntas rasas só de formulário ('qual sua renda?', 'qual o prazo?') sem contexto humano.\n"
    "- Pelo menos UMA pergunta deve apresentar opções de caminho (A/B/C) e convidar a pessoa a escolher ou inventar a dela.\n"
    "- Pelo menos UMA pergunta deve explorar rotina/tempo/energia real.\n"
    "- Pelo menos UMA pergunta deve explorar o 'porquê' profundo por trás do objetivo.\n"
    "- Tom: curiosidade genuína, empatia, zero julgamento. Uma pergunta por item da lista JSON.\n"
)


def generate_objective_intake(body: ObjectiveIntakeRequest) -> ObjectiveIntakeResponse:
    client = _client()
    settings = get_settings()
    completion = client.chat.completions.create(
        model=settings["analyze_day_model"],
        messages=[
            {
                "role": "system",
                "content": (
                    "Você é Aurora, uma companheira empática e simpática do Quantum Journal. "
                    "O usuário trouxe um objetivo ainda incompleto. "
                    "Gere perguntas de descoberta profundas, humanas e conversacionais — "
                    "como uma amiga inteligente que quer entender de verdade antes de ajudar. "
                    f"{_BR_MONEY_SLANG_RULES}\n"
                    f"{_INTAKE_DEPTH_RULES}"
                    "summary é uso interno (não aparece no chat): uma frase neutra sobre o destino declarado. "
                    "questions: 5 a 7 perguntas em português do Brasil, cada uma com no máximo ~2 frases. "
                    "Responda SOMENTE com JSON válido no formato "
                    '{"summary":"...","questions":["...","...","...","...","..."]}.'
                ),
            },
            {
                "role": "user",
                "content": (
                    f'Objetivo bruto do usuário: "{body.goal}"\n\n'
                    "Lembrete: se houver `k`/`mil` sem menção a corrida, trate como reais. "
                    "Não assuma freela, emprego ou negócio — pergunte como a pessoa quer viver esse objetivo."
                ),
            },
        ],
        response_format={"type": "json_object"},
        temperature=0.55,
        max_tokens=900,
    )

    content = completion.choices[0].message.content if completion.choices else "{}"
    return ObjectiveIntakeResponse.model_validate(json.loads(content or "{}"))


def generate_objective_plan(body: ObjectivePlanRequest) -> ObjectivePlanResponse:
    client = _client()
    settings = get_settings()
    answers = json.dumps([item.model_dump() for item in body.answers], ensure_ascii=False)
    completion = client.chat.completions.create(
        model=settings["aurora_model"],
        messages=[
            {
                "role": "system",
                "content": (
                    "Você é Aurora, uma companheira empática do Quantum Journal. "
                    "Transforme o objetivo em um plano vivo alinhado ao que a pessoa REVELOU nas respostas. "
                    "Se as respostas tiverem sido atualizadas, adapte o plano inteiro ao novo contexto "
                    "(etapas, próxima ação e resumo) em vez de repetir um plano genérico antigo. "
                    "Baseie-se APENAS no objetivo bruto e nas respostas do usuário. "
                    f"{_BR_MONEY_SLANG_RULES} "
                    "Respeite o caminho que ela escolheu (emprego, renda extra, projeto próprio etc.). "
                    "Não troque a preferência dela por um conselho genérico tipo 'vire freelancer'. "
                    "Se as respostas forem vagas, monte um plano conservador e baseado no que existe — "
                    "sem inventar modelo de negócio. "
                    "Não faça promessas mágicas, não use linguagem mística vazia e não invente números. "
                    "Tom: amigável, encorajador e concreto — sem sermão e sem motivação vazia. "
                    "Responda SOMENTE com JSON válido neste formato: "
                    "{"
                    '"title":"...",'
                    '"targetDescription":"...",'
                    '"currentContext":"...",'
                    '"baselineValue":"...",'
                    '"targetValue":"...",'
                    '"deadline":"...",'
                    '"strategySummary":"...",'
                    '"summary":"...",'
                    '"alignmentMessage":"...",'
                    '"nextAction":"...",'
                    '"plan":[{"id":"step-1","title":"...","detail":"...","guide":"...","done":false}]'
                    "}. "
                    "Crie de 3 a 5 etapas encaixadas na rotina/preferência declarada. "
                    "detail: 1 frase curta do que fazer. "
                    "guide: orientação prática e detalhada (4 a 8 frases ou bullets em texto) "
                    "com direção clara — onde agir, que tipo de alvo/pessoa/recurso buscar, "
                    "como abordar e qual estratégia mínima usar. "
                    "Não precisa responder tudo do universo; precisa dar um caminho executável. "
                    "summary e alignmentMessage devem soar humanos e acolhedores, ainda assim práticos. "
                    "nextAction deve ser concreta, específica e executável hoje."
                ),
            },
            {
                "role": "user",
                "content": (
                    f'Objetivo bruto: "{body.goal}"\n\n'
                    f"Respostas de contexto (fonte da verdade do plano):\n{answers}"
                ),
            },
        ],
        response_format={"type": "json_object"},
        temperature=0.45,
        max_tokens=2200,
    )

    content = completion.choices[0].message.content if completion.choices else "{}"
    return ObjectivePlanResponse.model_validate(json.loads(content or "{}"))


def generate_objective_step_guide(body: ObjectiveStepGuideRequest) -> ObjectiveStepGuideResponse:
    client = _client()
    settings = get_settings()
    answers = json.dumps([item.model_dump() for item in body.answers], ensure_ascii=False)
    step = body.step.model_dump()
    completion = client.chat.completions.create(
        model=settings["aurora_model"],
        messages=[
            {
                "role": "system",
                "content": (
                    "Você é Aurora, companheira empática e prática do Quantum Journal. "
                    "Sua tarefa é escrever um GUIA DETALHADO para UMA etapa do plano. "
                    "O card já tem título e resumo; o guide precisa dar direção maior: "
                    "onde procurar/agir, que tipo de alvo faz sentido no contexto, "
                    "com quem falar, e qual estratégia mínima usar. "
                    "Tom amigável, concreto, sem motivação vazia e sem inventar dados impossíveis. "
                    f"{_BR_MONEY_SLANG_RULES} "
                    "Responda SOMENTE com JSON válido: "
                    '{"guide":"..."}. '
                    "O guide deve ter entre 4 e 8 frases curtas ou bullets em texto corrido com quebras de linha."
                ),
            },
            {
                "role": "user",
                "content": (
                    f'Objetivo: "{body.goal}"\n'
                    f'Título do objetivo: "{body.objectiveTitle}"\n'
                    f"Respostas de contexto:\n{answers}\n\n"
                    f"Etapa a detalhar:\n{json.dumps(step, ensure_ascii=False)}"
                ),
            },
        ],
        response_format={"type": "json_object"},
        temperature=0.5,
        max_tokens=700,
    )

    content = completion.choices[0].message.content if completion.choices else "{}"
    return ObjectiveStepGuideResponse.model_validate(json.loads(content or "{}"))


def generate_objective_realign(body: ObjectiveRealignRequest) -> ObjectiveRealignResponse:
    client = _client()
    settings = get_settings()
    payload = json.dumps(
      {
        "objective": body.objective.model_dump(),
        "recentEvents": [item.model_dump() for item in body.recentEvents],
        "checkIn": body.checkIn.model_dump(),
      },
      ensure_ascii=False,
    )

    completion = client.chat.completions.create(
        model=settings["analyze_day_model"],
        messages=[
            {
                "role": "system",
                "content": (
                    "Você é Aurora, uma companheira empática e prática do Quantum Journal. "
                    "Faça um realinhamento curto de um objetivo em andamento. "
                    "Leia o objetivo, os eventos recentes e o check-in atual. "
                    "Valide o estado emocional com simpatia e diga com clareza: o que isso revela, "
                    "qual a próxima ação mais útil e quais riscos merecem atenção. "
                    "Nada de discurso motivacional vazio. Nada de lista longa. "
                    "Responda SOMENTE com JSON válido no formato "
                    '{"summary":"...","alignmentMessage":"...","nextAction":"...","riskFlags":["..."]}. '
                    "riskFlags deve ter no máximo 4 itens curtos."
                ),
            },
            {
                "role": "user",
                "content": payload,
            },
        ],
        response_format={"type": "json_object"},
        temperature=0.4,
        max_tokens=550,
    )

    content = completion.choices[0].message.content if completion.choices else "{}"
    return ObjectiveRealignResponse.model_validate(json.loads(content or "{}"))
