using HighNode.Protocol;

var valid = new ChatRequest("highnode-n1", new[] { new ChatMessage("user", "مرحبا") }, 0.7, 256);
if (valid.Validate().Count != 0) throw new Exception("valid request rejected");

var invalid = new ChatRequest("highnode-n1", new[] { new ChatMessage("tool", "output") }, 3.0, 9000);
var errors = invalid.Validate();
if (!errors.Contains("messages[0].role_invalid")) throw new Exception("role was not rejected");
if (!errors.Contains("temperature_out_of_range")) throw new Exception("temperature was not rejected");
if (!errors.Contains("max_tokens_out_of_range")) throw new Exception("max_tokens was not rejected");

Console.WriteLine("HighNode protocol contracts passed.");
