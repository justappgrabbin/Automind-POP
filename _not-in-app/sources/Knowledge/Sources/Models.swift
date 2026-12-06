import Foundation

// MARK: - User Models
struct AppUser: Codable, Identifiable {
    let id: String?
    let email: String?
    let provider: String?
    let createdAt: String?
    
    enum CodingKeys: String, CodingKey {
        case id, email, provider
        case createdAt = "created_at"
    }
}

struct UserProfile: Codable, Identifiable {
    let id: String?
    let userId: String?
    let birthDate: String?
    let birthTime: String?
    let birthLocation: String?
    let currentState: String?
    let challenge: String?
    let dream: String?
    let skills: [String]?
    let needs: [String]?
    let availability: [String: String]?
    let natalGates: [NatalGate]?
    
    enum CodingKeys: String, CodingKey {
        case id
        case userId = "user_id"
        case birthDate = "birth_date"
        case birthTime = "birth_time"
        case birthLocation = "birth_location"
        case currentState = "current_state"
        case challenge, dream, skills, needs, availability
        case natalGates = "natal_gates"
    }
}

struct NatalGate: Codable {
    let gate: Int?
    let line: Int?
    let color: Int?
    let tone: Int?
    let base: Int?
    let description: String?
}

// MARK: - Forecast Models
struct GlobalForecast: Codable, Identifiable {
    let id: String?
    let forecastDate: String?
    let resonanceIndex: Double?
    let textSummary: String?
    let activeGates: [String]?
    let suggestedTags: [String]?
    let ruleVersion: String?
    
    enum CodingKeys: String, CodingKey {
        case id
        case forecastDate = "forecast_date"
        case resonanceIndex = "resonance_index"
        case textSummary = "text_summary"
        case activeGates = "active_gates"
        case suggestedTags = "suggested_tags"
        case ruleVersion = "rule_version"
    }
}

struct PersonalForecast: Codable, Identifiable {
    let id: String?
    let userId: String?
    let forecastDate: String?
    let textSummary: String?
    let activeGates: [String]?
    let transitEffects: String?
    let suggestedTags: [String]?
    let ruleVersion: String?
    
    enum CodingKeys: String, CodingKey {
        case id
        case userId = "user_id"
        case forecastDate = "forecast_date"
        case textSummary = "text_summary"
        case activeGates = "active_gates"
        case transitEffects = "transit_effects"
        case suggestedTags = "suggested_tags"
        case ruleVersion = "rule_version"
    }
}

// MARK: - Log Models
struct DailyLog: Codable, Identifiable {
    let id: String?
    let userId: String?
    let logDate: String?
    let resonanceScore: Int?
    let moodScore: Int?
    let note: String?
    let selectedTags: [String]?
    
    enum CodingKeys: String, CodingKey {
        case id
        case userId = "user_id"
        case logDate = "log_date"
        case resonanceScore = "resonance_score"
        case moodScore = "mood_score"
        case note
        case selectedTags = "selected_tags"
    }
}

// MARK: - Pod Models
struct Pod: Codable, Identifiable {
    let id: String?
    let name: String?
    let description: String?
    let startDate: String?
    let endDate: String?
    let status: String?
    let resonanceTheme: String?
    let cynthiaGuidance: String?
    
    enum CodingKeys: String, CodingKey {
        case id, name, description, status
        case startDate = "start_date"
        case endDate = "end_date"
        case resonanceTheme = "resonance_theme"
        case cynthiaGuidance = "cynthia_guidance"
    }
}

struct PodMember: Codable, Identifiable {
    let id: String?
    let podId: String?
    let userId: String?
    let joinedAt: String?
    let leftAt: String?
    let feedback: String?
    
    enum CodingKeys: String, CodingKey {
        case id
        case podId = "pod_id"
        case userId = "user_id"
        case joinedAt = "joined_at"
        case leftAt = "left_at"
        case feedback
    }
}

struct PodMessage: Codable, Identifiable {
    let id: String?
    let podId: String?
    let userId: String?
    let message: String?
    
    enum CodingKeys: String, CodingKey {
        case id
        case podId = "pod_id"
        case userId = "user_id"
        case message
    }
}

// MARK: - API Models
struct APIResponse<T: Codable>: Codable {
    let data: T?
    let message: String?
    let success: Bool?
}

struct CreateUserRequest: Codable {
    let appId: String
    let tableName: String
    let data: UserData
    
    enum CodingKeys: String, CodingKey {
        case appId = "app_id"
        case tableName = "table_name"
        case data
    }
}

struct UserData: Codable {
    let email: String
    let password: String
    let provider: String
}

struct LoginRequest: Codable {
    let appId: String
    let email: String
    let password: String
    let provider: String
    
    enum CodingKeys: String, CodingKey {
        case appId = "app_id"
        case email, password, provider
    }
}

struct AIQueryRequest: Codable {
    let appId: String
    let query: String
    
    enum CodingKeys: String, CodingKey {
        case appId = "app_id"
        case query
    }
}

struct AIResponse: Codable {
    let message: String?
    let gates: [String]?
    let tags: [String]?
    let suggestion: String?
}