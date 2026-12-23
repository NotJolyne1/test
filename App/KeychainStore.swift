import Foundation
import LyricsCore
import Security

struct KeychainError: LocalizedError {
    let status: OSStatus
    var errorDescription: String? {
        "Keychain error: \(SecCopyErrorMessageString(status, nil) as String? ?? "\(status)")"
    }
}

struct KeychainStore: Sendable {
    var service = "LyricLane"

    private func query(_ account: String) -> [CFString: Any] {
        [kSecClass: kSecClassGenericPassword, kSecAttrService: service, kSecAttrAccount: account]
    }

    func data(_ account: String) throws -> Data? {
        var request = query(account)
        request[kSecReturnData] = true
        var result: CFTypeRef?
        let status = SecItemCopyMatching(request as CFDictionary, &result)
        if status == errSecItemNotFound { return nil }
        guard status == errSecSuccess else { throw KeychainError(status: status) }
        return result as? Data
    }

    func set(_ data: Data, _ account: String) throws {
        let values: [CFString: Any] = [
            kSecValueData: data,
            // Readable while locked, for background refresh. Never leaves this device.
            kSecAttrAccessible: kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly,
        ]
        var status = SecItemUpdate(query(account) as CFDictionary, values as CFDictionary)
        if status == errSecItemNotFound {
            status = SecItemAdd(query(account).merging(values) { $1 } as CFDictionary, nil)
        }
        guard status == errSecSuccess else { throw KeychainError(status: status) }
    }

    func delete(_ account: String) throws {
        let status = SecItemDelete(query(account) as CFDictionary)
        guard status == errSecSuccess || status == errSecItemNotFound else {
            throw KeychainError(status: status)
        }
    }
}

struct KeychainTokenStorage: TokenStorage {
    var keychain = KeychainStore()
    private let account = "spotify-tokens"

    init(keychain: KeychainStore = KeychainStore()) { self.keychain = keychain }

    func load() throws -> SpotifyTokens? {
        try keychain.data(account).flatMap { try? JSONDecoder().decode(SpotifyTokens.self, from: $0) }
    }
    func save(_ tokens: SpotifyTokens) throws { try keychain.set(JSONEncoder().encode(tokens), account) }
    func delete() throws { try keychain.delete(account) }
}
