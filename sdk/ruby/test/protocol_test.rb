# frozen_string_literal: true

require "minitest/autorun"
require_relative "../lib/highnode/protocol"

class HighNodeProtocolTest < Minitest::Test
  def test_accepts_arabic_request
    request = { "model" => "highnode-n1", "messages" => [{ "role" => "user", "content" => "مرحبا" }] }
    assert_empty HighNode::Protocol.validate_chat_request(request)
  end

  def test_rejects_unknown_role_and_blank_content
    request = { "model" => "highnode-n1", "messages" => [{ "role" => "tool", "content" => "  " }] }
    errors = HighNode::Protocol.validate_chat_request(request)
    assert_includes errors, "messages[0].role_invalid"
    assert_includes errors, "messages[0].content_required"
  end

  def test_rejects_non_finite_temperature
    request = { "model" => "highnode-n1", "messages" => [{ "role" => "user", "content" => "hello" }], "temperature" => Float::NAN }
    assert_includes HighNode::Protocol.validate_chat_request(request), "temperature_out_of_range"
  end

  def test_rejects_bad_token_limit
    request = { "model" => "highnode-n1", "messages" => [{ "role" => "user", "content" => "hello" }], "max_tokens" => 8193 }
    assert_includes HighNode::Protocol.validate_chat_request(request), "max_tokens_out_of_range"
  end

  def test_rejects_non_object
    assert_equal ["request_must_be_object"], HighNode::Protocol.validate_chat_request(nil)
  end
end
