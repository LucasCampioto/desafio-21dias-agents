import json

from config import get_settings
from schemas.reminders import ReminderMessagesRequest, ReminderMessagesResponse
from services.objective_coach import _client, _parse

MAX_MESSAGE_CHARS = 280

_RULES = (
    "Você é Aurora, a companheira do Quantum Journal. Escreva mensagens CURTAS de lembrete "
    "que chegam no Telegram da pessoa, uma para cada horário de lembrete do dia.\n"
    "\n"
    "### A TAREFA É O CENTRO DE TODA MENSAGEM (regra mais importante)\n"
    "Antes de escrever, identifique:\n"
    "1) tema: do que a tarefa trata de verdade (ex.: 'Não gastar dinheiro sem necessidade' → dinheiro, consumo, poupança).\n"
    "2) beneficios: 3 a 5 ganhos CONCRETOS e específicos de cumprir ESSA tarefa "
    "(ex.: dinheiro guardado no fim do mês, reserva de emergência, capital para abrir o próprio negócio, "
    "menos ansiedade com contas, liberdade para escolher).\n"
    "3) situacoes: momentos reais em que a tarefa é testada, tirados das NOTAS da pessoa quando existirem "
    "(ex.: vontade de comprar roupa ou relógio, convite para jantar fora).\n"
    "\n"
    "Depois escreva as mensagens. TODA mensagem deve:\n"
    "- falar explicitamente do tema da tarefa (use palavras do próprio tema: se é dinheiro, fale de dinheiro, "
    "poupar, guardar, gastar, compra; se é treino, fale de corpo, treino, energia);\n"
    "- trazer um benefício concreto OU uma situação concreta OU um micro passo prático ligado à tarefa;\n"
    "- usar as notas da pessoa como fonte de exemplos e regras dela (ex.: 'gastar só para comemorar uma conquista').\n"
    "O objetivo maior e o personagem são PANO DE FUNDO: podem aparecer no máximo como meia frase de conexão "
    "(ex.: 'é assim que nasce o capital do seu negócio') e NUNCA podem trocar o assunto da mensagem. "
    "Ignore traços do personagem que não tenham relação com a tarefa.\n"
    "\n"
    "Teste obrigatório de cada mensagem: se ela continuasse fazendo sentido trocando a tarefa por outra qualquer "
    "(ex.: 'faça uma escolha positiva agora', 'continue firme na sua transformação'), ela é genérica: REESCREVA.\n"
    "\n"
    "### Estilo\n"
    "- Português do Brasil, segunda pessoa (você), tom caloroso, direto e humano.\n"
    "- 1 ou 2 frases, no máximo 220 caracteres, no máximo 1 emoji.\n"
    "- Não repita o título da tarefa literalmente (ele já aparece acima da mensagem).\n"
    "- Nada de clichê vazio ('acredite em você', 'o universo conspira', 'olhos no prêmio', 'vibre alto').\n"
    "- Varie entre as mensagens do dia, sempre dentro do tema: benefício futuro, situação de tentação e o que fazer, "
    "micro passo agora, conta simples (ex.: 'o que você não gastou hoje já é reserva'), progresso.\n"
    "- Adapte ao horário: manhã = intenção do dia; tarde = segurar/retomar; noite = fechar o dia sem culpa.\n"
    "- Se a tarefa é de evitar algo (tipo 'evitar' ou título começando com 'Não'/'Evitar'), reforce a escolha de NÃO "
    "fazer e ofereça uma alternativa simples para o impulso.\n"
    "- Se houver sequência (streak) > 0, use em no máximo uma mensagem.\n"
    "- Se a pessoa deu uma instrução (instrucao_da_pessoa), siga-a com prioridade.\n"
    "- Nada de julgamento, cobrança agressiva ou promessas mágicas.\n"
    "\n"
    'Responda SOMENTE com JSON válido: {"tema": "...", "beneficios": ["..."], "situacoes": ["..."], '
    '"messages": ["...", "..."]} com EXATAMENTE uma mensagem por horário em "messages", na mesma ordem dos horários.'
)


def generate_reminder_messages(body: ReminderMessagesRequest) -> ReminderMessagesResponse:
    client = _client()
    settings = get_settings()
    context = {
        "tarefa_TEMA_PRINCIPAL": body.taskTitle,
        "tipo": "evitar" if body.kind == "avoid" else "fazer",
        "notas_da_pessoa_sobre_a_tarefa": body.notes,
        "horario_da_tarefa": body.taskTime,
        "data": body.date,
        "dia_da_semana": body.weekday,
        "horarios_dos_lembretes": body.slots,
        "objetivo_pano_de_fundo": body.objectiveTitle,
        "objetivo_detalhado_pano_de_fundo": body.objectiveGoal[:400],
        "personagem_pano_de_fundo": body.characterSummary,
        "tracos_do_personagem_pano_de_fundo": body.traits,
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
        temperature=0.7,
        max_tokens=400 + 110 * len(body.slots),
    )
    result = _parse(ReminderMessagesResponse, completion)

    messages = [message.strip()[:MAX_MESSAGE_CHARS] for message in result.messages if message.strip()]
    if not messages:
        raise RuntimeError("A IA não retornou mensagens de lembrete")
    # Garante uma mensagem por horário, reaproveitando em ciclo se a IA mandar menos.
    messages = [messages[index % len(messages)] for index in range(len(body.slots))]
    return ReminderMessagesResponse(messages=messages)
