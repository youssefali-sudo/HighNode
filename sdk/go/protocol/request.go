package protocol

import (
	"fmt"
	"math"
	"strings"
)

type Message struct {
	Role    string `json:"role"`
	Content string `json:"content"`
}

type ChatRequest struct {
	Model       string    `json:"model"`
	Messages    []Message `json:"messages"`
	Temperature float64   `json:"temperature,omitempty"`
	MaxTokens   int       `json:"max_tokens,omitempty"`
}

// Validate checks the portable HighNode chat request contract. It performs no network or tool action.
func (r ChatRequest) Validate() error {
	if strings.TrimSpace(r.Model) == "" {
		return fmt.Errorf("model_required")
	}
	if len(r.Messages) == 0 || len(r.Messages) > 256 {
		return fmt.Errorf("messages_count_invalid")
	}
	for i, message := range r.Messages {
		switch message.Role {
		case "system", "user", "assistant":
		default:
			return fmt.Errorf("messages[%d].role_invalid", i)
		}
		if strings.TrimSpace(message.Content) == "" {
			return fmt.Errorf("messages[%d].content_required", i)
		}
	}
	if math.IsNaN(r.Temperature) || math.IsInf(r.Temperature, 0) || r.Temperature < 0 || r.Temperature > 2 {
		return fmt.Errorf("temperature_out_of_range")
	}
	if r.MaxTokens < 0 || r.MaxTokens > 8192 {
		return fmt.Errorf("max_tokens_out_of_range")
	}
	return nil
}
