export type MessageRole = "system" | "user" | "assistant";

export interface Message {
  role: MessageRole;
  content: string;
}

export interface ChatRequest {
  model: string;
  messages: Message[];
  temperature?: number;
  max_tokens?: number;
}

export function validateChatRequest(request: ChatRequest): string[] {
  const errors: string[] = [];
  if (!request.model?.trim()) errors.push("model_required");
  if (!Array.isArray(request.messages) || request.messages.length < 1 || request.messages.length > 256) {
    errors.push("messages_count_invalid");
  } else {
    request.messages.forEach((message, index) => {
      if (!["system", "user", "assistant"].includes(message.role)) {
        errors.push(`messages[${index}].role_invalid`);
      }
      if (!message.content?.trim()) errors.push(`messages[${index}].content_required`);
    });
  }
  const temperature = request.temperature ?? 0;
  if (!Number.isFinite(temperature) || temperature < 0 || temperature > 2) {
    errors.push("temperature_out_of_range");
  }
  const maxTokens = request.max_tokens ?? 0;
  if (!Number.isInteger(maxTokens) || maxTokens < 0 || maxTokens > 8192) {
    errors.push("max_tokens_out_of_range");
  }
  return errors;
}
