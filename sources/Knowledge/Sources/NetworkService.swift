import Foundation

class NetworkService: ObservableObject {
    static let shared = NetworkService()
    
    private init() {}
    
    private func makeRequest<T: Codable>(
        url: URL,
        method: String = "GET",
        body: Data? = nil,
        responseType: T.Type
    ) async throws -> T {
        var request = URLRequest(url: url)
        request.httpMethod = method
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        
        if let body = body {
            request.httpBody = body
        }
        
        print("-> Request: \(method) \(url.absoluteString)")
        if let body = body, let bodyString = String(data: body, encoding: .utf8) {
            print("-> Parameters: \(bodyString)")
        }
        
        let (data, response) = try await URLSession.shared.data(for: request)
        
        if let httpResponse = response as? HTTPURLResponse {
            print("<- Status Code: \(httpResponse.statusCode)")
        }
        
        if let responseString = String(data: data, encoding: .utf8) {
            print("<- Response Body: \(responseString)")
        }
        
        let decoder = JSONDecoder()
        return try decoder.decode(responseType, from: data)
    }
    
    // MARK: - Authentication
    func createUser(email: String, password: String) async throws -> AppUser {
        let url = URL(string: "\(AppConstants.baseUrl)/data")!
        
        let requestData = CreateUserRequest(
            appId: AppConstants.appId,
            tableName: "users",
            data: UserData(email: email, password: password, provider: "email")
        )
        
        let body = try JSONEncoder().encode(requestData)
        return try await makeRequest(url: url, method: "POST", body: body, responseType: AppUser.self)
    }
    
    func loginUser(email: String, password: String) async throws -> AppUser {
        let url = URL(string: "\(AppConstants.baseUrl)/data/login")!
        
        let requestData = LoginRequest(
            appId: AppConstants.appId,
            email: email,
            password: password,
            provider: "email"
        )
        
        let body = try JSONEncoder().encode(requestData)
        return try await makeRequest(url: url, method: "POST", body: body, responseType: AppUser.self)
    }
    
    // MARK: - User Profile
    func createUserProfile(_ profile: UserProfile) async throws -> UserProfile {
        let url = URL(string: "\(AppConstants.baseUrl)/data")!
        
        let natalGatesData = profile.natalGates?.map { gate in
            [
                "gate": gate.gate ?? 0,
                "line": gate.line ?? 0,
                "color": gate.color ?? 0,
                "tone": gate.tone ?? 0,
                "base": gate.base ?? 0,
                "description": gate.description ?? ""
            ]
        } ?? []
        
        let profileData: [String: Any] = [
            "user_id": profile.userId ?? "",
            "birth_date": profile.birthDate ?? "",
            "birth_time": profile.birthTime ?? "",
            "birth_location": profile.birthLocation ?? "",
            "current_state": profile.currentState ?? "",
            "challenge": profile.challenge ?? "",
            "dream": profile.dream ?? "",
            "skills": profile.skills ?? [],
            "needs": profile.needs ?? [],
            "availability": profile.availability ?? [:],
            "natal_gates": natalGatesData
        ]
        
        let requestData: [String: Any] = [
            "app_id": AppConstants.appId,
            "table_name": "user_profiles",
            "data": profileData
        ]
        
        let body = try JSONSerialization.data(withJSONObject: requestData)
        return try await makeRequest(url: url, method: "POST", body: body, responseType: UserProfile.self)
    }
    
    func getUserProfile(userId: String) async throws -> [UserProfile] {
        var components = URLComponents(string: "\(AppConstants.baseUrl)/data")!
        components.queryItems = [
            URLQueryItem(name: "app_id", value: AppConstants.appId),
            URLQueryItem(name: "table_name", value: "user_profiles"),
            URLQueryItem(name: "user_id", value: userId)
        ]
        
        let url = components.url!
        return try await makeRequest(url: url, responseType: [UserProfile].self)
    }
    
    // MARK: - Forecasts
    func getGlobalForecasts() async throws -> [GlobalForecast] {
        var components = URLComponents(string: "\(AppConstants.baseUrl)/data")!
        components.queryItems = [
            URLQueryItem(name: "app_id", value: AppConstants.appId),
            URLQueryItem(name: "table_name", value: "global_forecasts")
        ]
        
        let url = components.url!
        return try await makeRequest(url: url, responseType: [GlobalForecast].self)
    }
    
    func getPersonalForecasts(userId: String) async throws -> [PersonalForecast] {
        var components = URLComponents(string: "\(AppConstants.baseUrl)/data")!
        components.queryItems = [
            URLQueryItem(name: "app_id", value: AppConstants.appId),
            URLQueryItem(name: "table_name", value: "personal_forecasts"),
            URLQueryItem(name: "user_id", value: userId)
        ]
        
        let url = components.url!
        return try await makeRequest(url: url, responseType: [PersonalForecast].self)
    }
    
    // MARK: - Daily Logs
    func createDailyLog(_ log: DailyLog) async throws -> DailyLog {
        let url = URL(string: "\(AppConstants.baseUrl)/data")!
        
        let requestData: [String: Any] = [
            "app_id": AppConstants.appId,
            "table_name": "daily_logs",
            "data": [
                "user_id": log.userId ?? "",
                "log_date": log.logDate ?? "",
                "resonance_score": log.resonanceScore ?? 0,
                "mood_score": log.moodScore ?? 0,
                "note": log.note ?? "",
                "selected_tags": log.selectedTags ?? []
            ]
        ]
        
        let body = try JSONSerialization.data(withJSONObject: requestData)
        return try await makeRequest(url: url, method: "POST", body: body, responseType: DailyLog.self)
    }
    
    func getDailyLogs(userId: String) async throws -> [DailyLog] {
        var components = URLComponents(string: "\(AppConstants.baseUrl)/data")!
        components.queryItems = [
            URLQueryItem(name: "app_id", value: AppConstants.appId),
            URLQueryItem(name: "table_name", value: "daily_logs"),
            URLQueryItem(name: "user_id", value: userId)
        ]
        
        let url = components.url!
        return try await makeRequest(url: url, responseType: [DailyLog].self)
    }
    
    // MARK: - Pods
    func getPods() async throws -> [Pod] {
        var components = URLComponents(string: "\(AppConstants.baseUrl)/data")!
        components.queryItems = [
            URLQueryItem(name: "app_id", value: AppConstants.appId),
            URLQueryItem(name: "table_name", value: "pods")
        ]
        
        let url = components.url!
        return try await makeRequest(url: url, responseType: [Pod].self)
    }
    
    func getPodMembers(podId: String) async throws -> [PodMember] {
        var components = URLComponents(string: "\(AppConstants.baseUrl)/data")!
        components.queryItems = [
            URLQueryItem(name: "app_id", value: AppConstants.appId),
            URLQueryItem(name: "table_name", value: "pod_members"),
            URLQueryItem(name: "pod_id", value: podId)
        ]
        
        let url = components.url!
        return try await makeRequest(url: url, responseType: [PodMember].self)
    }
    
    func getPodMessages(podId: String) async throws -> [PodMessage] {
        var components = URLComponents(string: "\(AppConstants.baseUrl)/data")!
        components.queryItems = [
            URLQueryItem(name: "app_id", value: AppConstants.appId),
            URLQueryItem(name: "table_name", value: "pod_messages"),
            URLQueryItem(name: "pod_id", value: podId)
        ]
        
        let url = components.url!
        return try await makeRequest(url: url, responseType: [PodMessage].self)
    }
    
    func createPodMessage(podId: String, userId: String, message: String) async throws -> PodMessage {
        let url = URL(string: "\(AppConstants.baseUrl)/data")!
        
        let requestData: [String: Any] = [
            "app_id": AppConstants.appId,
            "table_name": "pod_messages",
            "data": [
                "pod_id": podId,
                "user_id": userId,
                "message": message
            ]
        ]
        
        let body = try JSONSerialization.data(withJSONObject: requestData)
        return try await makeRequest(url: url, method: "POST", body: body, responseType: PodMessage.self)
    }
    
    // MARK: - AI Query
    func queryAI(query: String) async throws -> AIResponse {
        let url = URL(string: "\(AppConstants.baseUrl)/aiapi/answertext")!
        
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.setValue("application/x-www-form-urlencoded", forHTTPHeaderField: "Content-Type")
        
        let bodyString = "app_id=\(AppConstants.appId)&query=\(query.addingPercentEncoding(withAllowedCharacters: .urlQueryAllowed) ?? "")"
        request.httpBody = bodyString.data(using: .utf8)
        
        print("-> Request: AI Query")
        print("-> POST: \(url.absoluteString)")
        print("-> Parameters: \(bodyString)")
        
        let (data, response) = try await URLSession.shared.data(for: request)
        
        if let httpResponse = response as? HTTPURLResponse {
            print("<- Status Code: \(httpResponse.statusCode)")
        }
        
        if let responseString = String(data: data, encoding: .utf8) {
            print("<- Response Body: \(responseString)")
        }
        
        let decoder = JSONDecoder()
        return try decoder.decode(AIResponse.self, from: data)
    }
}