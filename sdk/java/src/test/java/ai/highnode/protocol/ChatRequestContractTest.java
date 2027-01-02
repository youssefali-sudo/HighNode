package ai.highnode.protocol;

public final class ChatRequestContractTest {
    public static void main(String[] args) {
        var valid = new ChatRequest("highnode-n1",
            java.util.List.of(new ChatRequest.Message("user", "مرحبا")), 0.7, 256);
        if (!valid.validate().isEmpty()) throw new AssertionError("valid request rejected");

        var invalid = new ChatRequest("highnode-n1",
            java.util.List.of(new ChatRequest.Message("tool", "output")), 3.0, 9000);
        var errors = invalid.validate();
        if (!errors.contains("messages[0].role_invalid")) throw new AssertionError("role was not rejected");
        if (!errors.contains("temperature_out_of_range")) throw new AssertionError("temperature was not rejected");
        if (!errors.contains("max_tokens_out_of_range")) throw new AssertionError("max_tokens was not rejected");
    }
}
