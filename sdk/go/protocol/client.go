package protocol

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"net/url"
	"strings"
	"time"
)

const maxErrorBodyBytes = 8_192
const maxResponseBodyBytes = 16 << 20

// APIError represents a non-successful HighNode API response.
type APIError struct {
	StatusCode int
	Body       string
}

func (e *APIError) Error() string { return "highnode_api_request_failed" }

// Client sends requests to an OpenAI-compatible HighNode endpoint.
type Client struct {
	baseURL string
	apiKey  string
	http    *http.Client
}

// NewClient creates a transport client. A zero timeout selects 30 seconds.
func NewClient(baseURL, apiKey string, timeout time.Duration) (*Client, error) {
	normalized := strings.TrimRight(strings.TrimSpace(baseURL), "/")
	parsed, err := url.Parse(normalized)
	if err != nil || parsed.Host == "" || (parsed.Scheme != "http" && parsed.Scheme != "https") || parsed.RawQuery != "" || parsed.Fragment != "" {
		return nil, fmt.Errorf("base_url_must_be_http_or_https")
	}
	if timeout == 0 {
		timeout = 30 * time.Second
	}
	if timeout < time.Millisecond || timeout > 300_000*time.Millisecond {
		return nil, fmt.Errorf("timeout_out_of_range")
	}
	return &Client{
		baseURL: normalized,
		apiKey:  apiKey,
		http:    &http.Client{Timeout: timeout},
	}, nil
}

// CreateChatCompletion validates and sends one chat request. The returned JSON
// is left untyped so callers can decode provider-specific response fields.
func (c *Client) CreateChatCompletion(ctx context.Context, request ChatRequest) (json.RawMessage, error) {
	if err := request.Validate(); err != nil {
		return nil, fmt.Errorf("invalid_chat_request:%w", err)
	}
	payload, err := json.Marshal(request)
	if err != nil {
		return nil, fmt.Errorf("highnode_api_encode_request: %w", err)
	}
	httpRequest, err := http.NewRequestWithContext(ctx, http.MethodPost, c.baseURL+"/v1/chat/completions", bytes.NewReader(payload))
	if err != nil {
		return nil, fmt.Errorf("highnode_api_create_request: %w", err)
	}
	httpRequest.Header.Set("Content-Type", "application/json")
	if c.apiKey != "" {
		httpRequest.Header.Set("Authorization", "Bearer "+c.apiKey)
	}
	response, err := c.http.Do(httpRequest)
	if err != nil {
		if ctx.Err() != nil {
			return nil, ctx.Err()
		}
		return nil, fmt.Errorf("highnode_api_transport_error: %w", err)
	}
	defer response.Body.Close()

	if response.StatusCode < 200 || response.StatusCode >= 300 {
		body, readErr := io.ReadAll(io.LimitReader(response.Body, maxErrorBodyBytes))
		if readErr != nil {
			return nil, fmt.Errorf("highnode_api_read_error_body: %w", readErr)
		}
		return nil, &APIError{StatusCode: response.StatusCode, Body: string(body)}
	}
	body, err := io.ReadAll(io.LimitReader(response.Body, maxResponseBodyBytes+1))
	if err != nil {
		return nil, fmt.Errorf("highnode_api_read_response: %w", err)
	}
	if len(body) > maxResponseBodyBytes {
		return nil, fmt.Errorf("highnode_api_response_too_large")
	}
	if !json.Valid(body) {
		return nil, fmt.Errorf("highnode_api_invalid_json_response")
	}
	return json.RawMessage(body), nil
}
