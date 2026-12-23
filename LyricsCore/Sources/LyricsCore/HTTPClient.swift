import Foundation
#if canImport(FoundationNetworking)
import FoundationNetworking
#endif

public struct HTTPResponse: Sendable {
    public var status: Int
    public var data: Data
    /// Keys are lowercased.
    public var headers: [String: String]

    public init(status: Int, data: Data = Data(), headers: [String: String] = [:]) {
        self.status = status
        self.data = data
        self.headers = headers
    }

    /// Spotify and LRCLIB send Retry-After in seconds.
    public var retryAfter: TimeInterval? {
        headers["retry-after"].flatMap(TimeInterval.init).map { max(0, $0) }
    }
}

public protocol HTTPClient: Sendable {
    func send(_ request: URLRequest) async throws -> HTTPResponse
}

public struct URLSessionHTTPClient: HTTPClient {
    private let session: URLSession

    public init(timeout: TimeInterval = 10) {
        let configuration = URLSessionConfiguration.ephemeral
        configuration.timeoutIntervalForRequest = timeout
        configuration.timeoutIntervalForResource = timeout * 2
        configuration.requestCachePolicy = .reloadIgnoringLocalCacheData
        session = URLSession(configuration: configuration)
    }

    public func send(_ request: URLRequest) async throws -> HTTPResponse {
        let (data, response) = try await session.data(for: request)
        guard let http = response as? HTTPURLResponse else { throw URLError(.badServerResponse) }
        var headers: [String: String] = [:]
        for (name, value) in http.allHeaderFields {
            headers["\(name)".lowercased()] = "\(value)"
        }
        return HTTPResponse(status: http.statusCode, data: data, headers: headers)
    }
}

/// Retries idempotent requests on connection failures, 429 and 5xx, with exponential backoff.
public struct RetryingHTTPClient: HTTPClient {
    private let base: HTTPClient
    private let attempts: Int
    private let maximumWait: TimeInterval
    private let sleep: @Sendable (TimeInterval) async throws -> Void

    public init(base: HTTPClient, attempts: Int = 3, maximumWait: TimeInterval = 10,
                sleep: @escaping @Sendable (TimeInterval) async throws -> Void = {
                    try await Task.sleep(for: .seconds($0))
                }) {
        self.base = base
        self.attempts = max(1, attempts)
        self.maximumWait = maximumWait
        self.sleep = sleep
    }

    public func send(_ request: URLRequest) async throws -> HTTPResponse {
        guard (request.httpMethod ?? "GET") == "GET" else { return try await base.send(request) }
        var attempt = 1
        while true {
            let backoff = pow(2, Double(attempt - 1)) * Double.random(in: 0.5...1)
            do {
                let response = try await base.send(request)
                guard response.status == 429 || response.status >= 500, attempt < attempts else {
                    return response
                }
                let wait = response.retryAfter ?? backoff
                // A long server-imposed wait belongs to the caller, not to this loop.
                guard wait <= maximumWait else { return response }
                try await sleep(wait)
            } catch let error as URLError where error.isTransient && attempt < attempts {
                try await sleep(backoff)
            }
            attempt += 1
        }
    }
}

extension URLError {
    public var isTransient: Bool {
        switch code {
        case .timedOut, .cannotFindHost, .cannotConnectToHost, .networkConnectionLost,
             .dnsLookupFailed, .notConnectedToInternet:
            true
        default:
            false
        }
    }
}

extension URL {
    /// Builds a query that also escapes "+", which servers decode as a space.
    static func build(_ base: String, _ query: [(String, String)]) -> URL {
        var allowed = CharacterSet.alphanumerics
        allowed.insert(charactersIn: "-._~")
        let encoded = query.map { name, value in
            "\(name)=\(value.addingPercentEncoding(withAllowedCharacters: allowed) ?? "")"
        }.joined(separator: "&")
        return URL(string: encoded.isEmpty ? base : "\(base)?\(encoded)")!
    }
}
