from database.models import AgentConversation


def get_conversation(conversation_id, user):
    try:
        conversation = AgentConversation.objects.get(pk=conversation_id)
    except AgentConversation.DoesNotExist:
        return None
    if str(conversation.user_id) != str(user.pk):
        return None
    return conversation


def append_message(conversation, role, content):
    messages = list(conversation.messages or [])
    messages.append({"role": role, "content": content})
    conversation.messages = messages
    conversation.save(update_fields=["messages", "timestamp"])
    return messages
