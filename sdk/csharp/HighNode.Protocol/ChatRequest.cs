namespace HighNode.Protocol;

public sealed record ChatMessage(string Role, string Content);

public sealed record ChatRequest(
    string Model,
    IReadOnlyList<ChatMessage> Messages,
    double Temperature = 0,
    int MaxTokens = 0)
{
    public IReadOnlyList<string> Validate()
    {
        var errors = new List<string>();
        if (string.IsNullOrWhiteSpace(Model)) errors.Add("model_required");
        if (Messages is null || Messages.Count is < 1 or > 256)
        {
            errors.Add("messages_count_invalid");
        }
        else
        {
            for (var i = 0; i < Messages.Count; i++)
            {
                var message = Messages[i];
                if (message is null || message.Role is not ("system" or "user" or "assistant"))
                    errors.Add($"messages[{i}].role_invalid");
                if (message is null || string.IsNullOrWhiteSpace(message.Content))
                    errors.Add($"messages[{i}].content_required");
            }
        }
        if (!double.IsFinite(Temperature) || Temperature is < 0 or > 2)
            errors.Add("temperature_out_of_range");
        if (MaxTokens is < 0 or > 8192) errors.Add("max_tokens_out_of_range");
        return errors;
    }
}
