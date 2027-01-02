// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "HighNodeProtocol",
    products: [.library(name: "HighNodeProtocol", targets: ["HighNodeProtocol"])],
    targets: [
        .target(name: "HighNodeProtocol"),
        .testTarget(name: "HighNodeProtocolTests", dependencies: ["HighNodeProtocol"])
    ]
)
