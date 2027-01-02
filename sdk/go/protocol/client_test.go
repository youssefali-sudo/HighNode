package protocol

import (
	"context"
	"encoding/json"
	"errors"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
	"time"
)

func validChatRequest() ChatRequest {
	return ChatRequest{Model: "highnode-n1", Messages: []Message{{Role: "user", Content: "مرحبا"}}}
}

func TestClientSendsAuthenticatedChatRequest(t *testing.T) {
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost || r.URL.Path != "/v1/chat/completions" {
			t.Fatalf("unexpected request: %s %s", r.Method, r.URL.Path)
		}
		if got := r.Header.Get("Authorization"); got != "Bearer test-secret" {
			t.Fatalf("authorization = %q", got)
		}
		var body ChatRequest
		if err := json.NewDecoder(r.Body).Decode(&body); err != nil {
			t.Fatal(err)
		}
		if body.Model != "highnode-n1" {
			t.Fatalf("model = %q", body.Model)
		}
		w.Header().Set("Content-Type", "application/json")
		_, _ = w.Write([]byte(`{"choices":[]}`))
	}))
	defer server.Close()

	client, err := NewClient(server.URL, "test-secret", time.Second)
	if err != nil { t.Fatal(err) }
	got, err := client.CreateChatCompletion(context.Background(), validChatRequest())
	if err != nil { t.Fatal(err) }
	if string(got) != `{"choices":[]}` { t.Fatalf("response = %s", got) }
}

func TestClientRejectsInvalidRequestBeforeNetwork(t *testing.T) {
	client, err := NewClient("https://example.com", "", time.Second)
	if err != nil { t.Fatal(err) }
	request := validChatRequest()
	request.Messages[0].Role = "tool"
	_, err = client.CreateChatCompletion(context.Background(), request)
	if err == nil || !strings.Contains(err.Error(), "invalid_chat_request:") {
		t.Fatalf("expected validation error, got %v", err)
	}
}

func TestClientReturnsBoundedAPIError(t *testing.T) {
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.WriteHeader(http.StatusBadGateway)
		_, _ = w.Write([]byte(strings.Repeat("x", maxErrorBodyBytes+100)))
	}))
	defer server.Close()
	client, err := NewClient(server.URL, "", time.Second)
	if err != nil { t.Fatal(err) }
	_, err = client.CreateChatCompletion(context.Background(), validChatRequest())
	var apiErr *APIError
	if !errors.As(err, &apiErr) { t.Fatalf("expected APIError, got %v", err) }
	if apiErr.StatusCode != http.StatusBadGateway { t.Fatalf("status = %d", apiErr.StatusCode) }
	if len(apiErr.Body) != maxErrorBodyBytes { t.Fatalf("body length = %d", len(apiErr.Body)) }
}

func TestClientRejectsInvalidURLAndTimeout(t *testing.T) {
	for _, tc := range []struct{ url string; timeout time.Duration }{
		{"ftp://example.com", time.Second},
		{"https://example.com", -time.Second},
		{"https://example.com", 301 * time.Second},
	} {
		if _, err := NewClient(tc.url, "", tc.timeout); err == nil {
			t.Fatalf("expected constructor error for %q / %s", tc.url, tc.timeout)
		}
	}
}

func TestClientHonorsContextCancellation(t *testing.T) {
	started := make(chan struct{})
	release := make(chan struct{})
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		close(started)
		<-release
	}))
	defer server.Close()
	client, err := NewClient(server.URL, "", 5*time.Second)
	if err != nil { t.Fatal(err) }
	ctx, cancel := context.WithCancel(context.Background())
	done := make(chan error, 1)
	go func() { _, callErr := client.CreateChatCompletion(ctx, validChatRequest()); done <- callErr }()
	<-started
	cancel()
	if err := <-done; !errors.Is(err, context.Canceled) {
		t.Fatalf("expected context cancellation, got %v", err)
	}
	close(release)
}
