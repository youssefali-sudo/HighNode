# frozen_string_literal: true

module HighNode
  module Protocol
    ROLES = %w[system user assistant].freeze

    # Returns stable error identifiers; does not send requests or run inference.
    def self.validate_chat_request(request)
      errors = []
      unless request.is_a?(Hash)
        return ["request_must_be_object"]
      end

      model = request["model"]
      errors << "model_required" unless model.is_a?(String) && !model.strip.empty?

      messages = request["messages"]
      unless messages.is_a?(Array) && messages.length.between?(1, 256)
        errors << "messages_count_invalid"
      else
        messages.each_with_index do |message, index|
          unless message.is_a?(Hash) && ROLES.include?(message["role"])
            errors << "messages[#{index}].role_invalid"
          end
          content = message.is_a?(Hash) ? message["content"] : nil
          errors << "messages[#{index}].content_required" unless content.is_a?(String) && !content.strip.empty?
        end
      end

      temperature = request.fetch("temperature", 0)
      unless temperature.is_a?(Numeric) && temperature.finite? && temperature.between?(0, 2)
        errors << "temperature_out_of_range"
      end

      max_tokens = request.fetch("max_tokens", 0)
      unless max_tokens.is_a?(Integer) && max_tokens.between?(0, 8192)
        errors << "max_tokens_out_of_range"
      end
      errors
    end
  end
end
