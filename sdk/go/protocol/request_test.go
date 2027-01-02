package protocol

import "testing"

func TestValidRequest(t *testing.T) {
	r := ChatRequest{Model:"highnode-n1", Messages:[]Message{{Role:"user", Content:"مرحبا"}}}
	if err := r.Validate(); err != nil { t.Fatalf("unexpected error: %v", err) }
}

func TestRejectsUnknownRole(t *testing.T) {
	r := ChatRequest{Model:"highnode-n1", Messages:[]Message{{Role:"tool", Content:"result"}}}
	if err := r.Validate(); err == nil { t.Fatal("expected invalid role") }
}

func TestRejectsOutOfRangeGenerationSettings(t *testing.T) {
	r := ChatRequest{Model:"highnode-n1", Messages:[]Message{{Role:"user", Content:"hello"}}, Temperature:2.1}
	if err := r.Validate(); err == nil { t.Fatal("expected temperature validation error") }
}
