import Foundation

public struct ChatMessage: Codable, Sendable {
    public let role: String
    public let content: String

    public init(role: String, content: String) {
        self.role = role
        self.content = content
    }
}

public struct ChatRequest: Codable, Sendable {
    public let model: String
    public let messages: [ChatMessage]
    public let temperature: Double?
    public let maxTokens: Int?

    enum CodingKeys: String, CodingKey {
        case model, messages, temperature
        case maxTokens = "max_tokens"
    }

    public init(model: String, messages: [ChatMessage], temperature: Double? = nil, maxTokens: Int? = nil) {
        self.model = model
        self.messages = messages
        self.temperature = temperature
        self.maxTokens = maxTokens
    }

    /// Returns stable client-side validation errors; performs no network or inference work.
    public func validate() -> [String] {
        var errors: [String] = []
        if model.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
            errors.append("model_required")
        }
        if messages.isEmpty || messages.count > 256 {
            errors.append("messages_count_invalid")
        } else {
            for (index, message) in messages.enumerated() {
                if !["system", "user", "assistant"].contains(message.role) {
                    errors.append("messages[\(index)].role_invalid")
                }
                if message.content.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty {
                    errors.append("messages[\(index)].content_required")
                }
            }
        }
        if let temperature, !temperature.isFinite || temperature < 0 || temperature > 2 {
            errors.append("temperature_out_of_range")
        }
        if let maxTokens, maxTokens < 0 || maxTokens > 8192 {
            errors.append("max_tokens_out_of_range")
        }
        return errors
    }
}
