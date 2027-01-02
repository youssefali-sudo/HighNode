package ai.highnode.protocol;

import java.util.ArrayList;
import java.util.List;
import java.util.Set;

public record ChatRequest(String model, List<Message> messages, double temperature, int maxTokens) {
    public record Message(String role, String content) {}

    public List<String> validate() {
        List<String> errors = new ArrayList<>();
        if (model == null || model.isBlank()) errors.add("model_required");
        if (messages == null || messages.isEmpty() || messages.size() > 256) {
            errors.add("messages_count_invalid");
        } else {
            for (int i = 0; i < messages.size(); i++) {
                Message message = messages.get(i);
                if (message == null || message.role() == null || !Set.of("system", "user", "assistant").contains(message.role()))
                    errors.add("messages[" + i + "].role_invalid");
                if (message == null || message.content() == null || message.content().isBlank())
                    errors.add("messages[" + i + "].content_required");
            }
        }
        if (!Double.isFinite(temperature) || temperature < 0 || temperature > 2)
            errors.add("temperature_out_of_range");
        if (maxTokens < 0 || maxTokens > 8192) errors.add("max_tokens_out_of_range");
        return List.copyOf(errors);
    }
}
