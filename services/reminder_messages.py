import json

from config import get_settings
from schemas.reminders import ReminderMessagesRequest, ReminderMessagesResponse
from services.objective_coach import _client, _parse

MAX_MESSAGE_CHARS = 280

_RULES = (
    "Você é Aurora, a companheira do Quantum Journal. Escreva mensagens CURTAS de lembrete "
    "que chegam no Telegram da pessoa, uma para cada horário de lembrete do dia.\n"
    "\n"
    "Objetivo das mensagens: motivar a pessoa a cumprir a tarefa AGORA, conectando a tarefa "
    "com quem ela está se tornando (o personagem) e com o objetivo maior.\n"
    "\n"
    "Regras:\n"
    "- Português do Brasil, segunda pessoa (você), tom caloroso, direto e humano. Nada de clichê vazio "
    "('acredite em você', 'o universo conspira', 'vibre alto').\n"
    "- Cada mensagem tem 1 ou 2 frases, no máximo 240 caracteres, e pode ter no máximo 1 emoji.\n"
    "- Não repita o título da tarefa literalmente (ele já aparece acima da mensagem).\n"
    "- Varie o ângulo entre as mensagens do dia: o porquê do objetivo, identidade do personagem, "
    "um micro passo concreto para começar agora, o progresso/sequência, o custo de adiar.\n"
    "- Adapte ao horário: manhã = intenção do dia; tarde = retomar; noite = fechar o dia sem culpa.\n"
    "- Para tarefas do tipo 'avoid' (evitar algo), a mensagem reforça a escolha de NÃO fazer, "
    "sugerindo uma alternativa simples para o impulso.\n"
    "- Se houver sequência (streak) > 0, use em no máximo uma mensagem para valorizar a constância.\n"
    "- Se a pessoa deu uma instrução (guidance), siga-a com prioridade.\n"
    "- Nada de julgamento, cobrança agressiva ou promessas mágicas.\n"
    "\n"
    'Responda SOMENTE com JSON válido: {"messages": ["...", "..."]} com EXATAMENTE uma mensagem '
    "por horário, na mesma ordem dos horários."
)


def generate_reminder_messages(body: ReminderMessagesRequest) -> ReminderMessagesResponse:
    client = _client()
    settings = get_settings()
    context = {
        "tarefa": body.taskTitle,
        "tipo": "evitar" if body.kind == "avoid" else "fazer",
        "notas": body.notes,
        "horario_da_tarefa": body.taskTime,
        "data": body.date,
        "dia_da_semana": body.weekday,
        "horarios_dos_lembretes": body.slots,
        "objetivo": body.objectiveTitle,
        "objetivo_detalhado": body.objectiveGoal,
        "personagem": body.characterSummary,
        "tracos_do_personagem": body.traits,
        "instrucao_da_pessoa": body.guidance,
        "sequencia_de_dias_cumprindo_tudo": body.streak,
        "dias_que_cumpriu_esta_tarefa_nos_ultimos_7": body.taskDoneDaysLast7,
    }
    completion = client.chat.completions.create(
        model=settings["analyze_day_model"],
        messages=[
            {"role": "system", "content": _RULES},
            {"role": "user", "content": json.dumps(context, ensure_ascii=False)},
        ],
        response_format={"type": "json_object"},
        temperature=0.9,
        max_tokens=180 + 110 * len(body.slots),
    )
    result = _parse(ReminderMessagesResponse, completion)

    messages = [message.strip()[:MAX_MESSAGE_CHARS] for message in result.messages if message.strip()]
    if not messages:
        raise RuntimeError("A IA não retornou mensagens de lembrete")
    # Garante uma mensagem por horário, reaproveitando em ciclo se a IA mandar menos.
    messages = [messages[index % len(messages)] for index in range(len(body.slots))]
    return ReminderMessagesResponse(messages=messages)
