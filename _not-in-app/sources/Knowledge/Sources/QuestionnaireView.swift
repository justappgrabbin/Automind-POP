import SwiftUI

struct QuestionnaireView: View {
    @AppStorage("hasCompletedOnboarding") private var hasCompletedOnboarding = false
    @AppStorage("userId") private var userId = ""
    @Environment(\.dismiss) var dismiss
    
    @State private var currentState = "neutral"
    @State private var challenge = ""
    @State private var dream = ""
    @State private var selectedSkills: Set<String> = []
    @State private var selectedNeeds: Set<String> = []
    @State private var availability: [String: String] = [:]
    @State private var isLoading = false
    @State private var showingAlert = false
    @State private var alertMessage = ""
    
    private let states = ["happy", "neutral", "stuck"]
    private let availableSkills = ["communication", "problem-solving", "empathy", "leadership", "creativity", "analysis", "organization", "teaching"]
    private let availableNeeds = ["connection", "clarity", "support", "inspiration", "growth", "collaboration", "guidance", "motivation"]
    private let weekdays = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    
    var body: some View {
        ZStack {
            ThemeManager.background
                .ignoresSafeArea()
            
            ScrollView {
                VStack(spacing: 30) {
                    // Header
                    VStack(spacing: 16) {
                        Image(systemName: "clipboard.fill")
                            .font(.system(size: 50))
                            .foregroundColor(ThemeManager.accent)
                        
                        Text("Tell Us About You")
                            .font(.largeTitle)
                            .fontWeight(.bold)
                            .foregroundColor(ThemeManager.primaryText)
                        
                        Text("Help us personalize your experience and connect you with the right pod")
                            .font(.body)
                            .foregroundColor(ThemeManager.secondaryText)
                            .multilineTextAlignment(.center)
                            .padding(.horizontal, 20)
                    }
                    .padding(.top, 20)
                    
                    VStack(spacing: 32) {
                        // Current State
                        QuestionSection(title: "How are you feeling right now?") {
                            HStack(spacing: 12) {
                                ForEach(states, id: \.self) { state in
                                    Button(action: {
                                        currentState = state
                                    }) {
                                        Text(state.capitalized)
                                            .padding(.horizontal, 16)
                                            .padding(.vertical, 8)
                                            .background(currentState == state ? ThemeManager.accent : ThemeManager.surface)
                                            .foregroundColor(currentState == state ? .white : ThemeManager.primaryText)
                                            .cornerRadius(20)
                                    }
                                }
                            }
                        }
                        
                        // Challenge
                        QuestionSection(title: "What's your biggest challenge right now?") {
                            TextField("Share what's holding you back...", text: $challenge, axis: .vertical)
                                .textFieldStyle(CustomTextAreaStyle())
                                .lineLimit(3...6)
                        }
                        
                        // Dream
                        QuestionSection(title: "What's your biggest dream?") {
                            TextField("Share your aspirations...", text: $dream, axis: .vertical)
                                .textFieldStyle(CustomTextAreaStyle())
                                .lineLimit(3...6)
                        }
                        
                        // Skills
                        QuestionSection(title: "What skills can you offer?") {
                            LazyVGrid(columns: Array(repeating: GridItem(.flexible()), count: 2), spacing: 8) {
                                ForEach(availableSkills, id: \.self) { skill in
                                    Button(action: {
                                        if selectedSkills.contains(skill) {
                                            selectedSkills.remove(skill)
                                        } else {
                                            selectedSkills.insert(skill)
                                        }
                                    }) {
                                        Text(skill)
                                            .font(.caption)
                                            .padding(.horizontal, 12)
                                            .padding(.vertical, 6)
                                            .background(selectedSkills.contains(skill) ? ThemeManager.accent : ThemeManager.surface)
                                            .foregroundColor(selectedSkills.contains(skill) ? .white : ThemeManager.primaryText)
                                            .cornerRadius(16)
                                    }
                                }
                            }
                        }
                        
                        // Needs
                        QuestionSection(title: "What do you need support with?") {
                            LazyVGrid(columns: Array(repeating: GridItem(.flexible()), count: 2), spacing: 8) {
                                ForEach(availableNeeds, id: \.self) { need in
                                    Button(action: {
                                        if selectedNeeds.contains(need) {
                                            selectedNeeds.remove(need)
                                        } else {
                                            selectedNeeds.insert(need)
                                        }
                                    }) {
                                        Text(need)
                                            .font(.caption)
                                            .padding(.horizontal, 12)
                                            .padding(.vertical, 6)
                                            .background(selectedNeeds.contains(need) ? ThemeManager.accent : ThemeManager.surface)
                                            .foregroundColor(selectedNeeds.contains(need) ? .white : ThemeManager.primaryText)
                                            .cornerRadius(16)
                                    }
                                }
                            }
                        }
                    }
                    .padding(.horizontal, 20)
                    
                    // Submit Button
                    Button(action: saveQuestionnaire) {
                        HStack {
                            if isLoading {
                                ProgressView()
                                    .progressViewStyle(CircularProgressViewStyle(tint: .white))
                                    .scaleEffect(0.8)
                            } else {
                                Text("Complete Setup")
                                    .fontWeight(.semibold)
                                Image(systemName: "checkmark")
                            }
                        }
                        .frame(maxWidth: .infinity)
                        .frame(height: 50)
                        .background(canSubmit ? ThemeManager.accent : ThemeManager.secondaryText.opacity(0.3))
                        .foregroundColor(.white)
                        .cornerRadius(12)
                    }
                    .disabled(!canSubmit || isLoading)
                    .padding(.horizontal, 20)
                    .padding(.top, 20)
                    
                    Spacer(minLength: 40)
                }
            }
        }
        .navigationTitle("Questionnaire")
        .navigationBarTitleDisplayMode(.inline)
        .alert("Error", isPresented: $showingAlert) {
            Button("OK") { }
        } message: {
            Text(alertMessage)
        }
    }
    
    private var canSubmit: Bool {
        !challenge.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty &&
        !dream.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty &&
        !selectedSkills.isEmpty &&
        !selectedNeeds.isEmpty
    }
    
    private func saveQuestionnaire() {
        guard canSubmit else { return }
        
        isLoading = true
        
        Task {
            do {
                // First get existing profile
                let profiles = try await NetworkService.shared.getUserProfile(userId: userId)
                
                if let existingProfile = profiles.first {
                    // Update existing profile with questionnaire data
                    let updatedProfile = UserProfile(
                        id: existingProfile.id,
                        userId: userId,
                        birthDate: existingProfile.birthDate,
                        birthTime: existingProfile.birthTime,
                        birthLocation: existingProfile.birthLocation,
                        currentState: currentState,
                        challenge: challenge,
                        dream: dream,
                        skills: Array(selectedSkills),
                        needs: Array(selectedNeeds),
                        availability: availability,
                        natalGates: existingProfile.natalGates
                    )
                    
                    _ = try await NetworkService.shared.createUserProfile(updatedProfile)
                }
                
                await MainActor.run {
                    hasCompletedOnboarding = true
                    isLoading = false
                }
            } catch {
                await MainActor.run {
                    isLoading = false
                    alertMessage = "Failed to save questionnaire. Please try again."
                    showingAlert = true
                }
            }
        }
    }
}

struct QuestionSection<Content: View>: View {
    let title: String
    let content: Content
    
    init(title: String, @ViewBuilder content: () -> Content) {
        self.title = title
        self.content = content()
    }
    
    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text(title)
                .font(.headline)
                .foregroundColor(ThemeManager.primaryText)
            
            content
        }
    }
}

struct CustomTextAreaStyle: TextFieldStyle {
    func _body(configuration: TextField<Self._Label>) -> some View {
        configuration
            .padding()
            .background(ThemeManager.surface)
            .foregroundColor(ThemeManager.primaryText)
            .cornerRadius(12)
            .overlay(
                RoundedRectangle(cornerRadius: 12)
                    .stroke(ThemeManager.secondaryText.opacity(0.3), lineWidth: 1)
            )
    }
}

#Preview {
    NavigationStack {
        QuestionnaireView()
    }
}