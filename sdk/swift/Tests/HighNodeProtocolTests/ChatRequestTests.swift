import XCTest
@testable import HighNodeProtocol

final class ChatRequestTests: XCTestCase {
    func testAcceptsArabicRequest() {
        let request = ChatRequest(model: "highnode-n1", messages: [.init(role: "user", content: "مرحبا")])
        XCTAssertTrue(request.validate().isEmpty)
    }

    func testRejectsUnknownRoleAndBlankContent() {
        let request = ChatRequest(model: "highnode-n1", messages: [.init(role: "tool", content: "  ")])
        XCTAssertTrue(request.validate().contains("messages[0].role_invalid"))
        XCTAssertTrue(request.validate().contains("messages[0].content_required"))
    }

    func testRejectsNonFiniteTemperature() {
        let request = ChatRequest(model: "highnode-n1", messages: [.init(role: "user", content: "hello")], temperature: .infinity)
        XCTAssertTrue(request.validate().contains("temperature_out_of_range"))
    }

    func testRejectsTokenLimitAboveContract() {
        let request = ChatRequest(model: "highnode-n1", messages: [.init(role: "user", content: "hello")], maxTokens: 8193)
        XCTAssertTrue(request.validate().contains("max_tokens_out_of_range"))
    }
}
