import SwiftUI

struct ProfileView: View {
    @AppStorage("isLoggedIn") private var isLoggedIn = false
    @AppStorage("userId") private var userId = ""
    @AppStorage("user_email") private var userEmail = ""
    @AppStorage("login_provider") private var loginProvider = ""
    @Environment(\.dismiss) var dismiss
    
    @State private var userProfile: UserProfile?
    @State private var isLoading = true
    @State private var showingLogoutAlert = false
    @State private var showingEditProfile = false
    
    var body: some View {
        NavigationStack {
            ZStack {
                ThemeManager.background
                    .ignoresSafeArea()
                
                if isLoading {
                    ProgressView("Loading profile...")
                        .progressViewStyle(CircularProgressViewStyle(tint: ThemeManager.accent))
                        .foregroundColor(ThemeManager.primaryText)
                } else {
                    ScrollView {
                        VStack(spacing: 24) {
                            // Profile Header
                            VStack(spacing: 16) {
                                Image(systemName: "person.circle.fill")
                                    .font(.system(size: 80))
                                    .foregroundColor(ThemeManager.accent)
                                
                                VStack(spacing: 4) {
                                    Text(userEmail)
                                        .font(.title2)
                                        .fontWeight(.semibold)
                                        .foregroundColor(ThemeManager.primaryText)
                                    
                                    Text("User ID: \(String(userId.prefix(8)))")
                                        .font(.caption)
                                        .foregroundColor(ThemeManager.secondaryText)
                                }
                            }
                            .padding(.top, 20)
                            
                            // Profile Information
                            if let profile = userProfile {
                                VStack(spacing: 16) {
                                    ProfileSection(title: "Birth Information") {
                                        ProfileRow(label: "Date", value: profile.birthDate ?? "Not set")
                                        ProfileRow(label: "Time", value: profile.birthTime ?? "Not set")
                                        ProfileRow(label: "Location", value: profile.birthLocation ?? "Not set")
                                    }
                                    
                                    ProfileSection(title: "Current State") {
                                        ProfileRow(label: "State", value: profile.currentState?.capitalized ?? "Not set")
                                        if let challenge = profile.challenge, !challenge.isEmpty {
                                            ProfileRow(label: "Challenge", value: challenge)
                                        }
                                        if let dream = profile.dream, !dream.isEmpty {
                                            ProfileRow(label: "Dream", value: dream)
                                        }
                                    }
                                    
                                    if let skills = profile.skills, !skills.isEmpty {
                                        ProfileSection(title: "Skills") {
                                            TagsView(tags: skills, color: ThemeManager.accent)
                                        }
                                    }
                                    
                                    if let needs = profile.needs, !needs.isEmpty {
                                        ProfileSection(title: "Needs") {
                                            TagsView(tags: needs, color: ThemeManager.secondary)
                                        }
                                    }
                                    
                                    if let natalGates = profile.natalGates, !natalGates.isEmpty {
                                        ProfileSection(title: "Natal Gates") {
                                            VStack(alignment: .leading, spacing: 8) {
                                                ForEach(natalGates.indices, id: \.self) { index in
                                                    let gate = natalGates[index]
                                                    HStack {
                                                        Text("Gate \(gate.gate ?? 0)")
                                                            .font(.caption)
                                                            .fontWeight(.semibold)
                                                            .foregroundColor(ThemeManager.accent)
                                                        
                                                        Text(gate.description ?? "")
                                                            .font(.caption)
                                                            .foregroundColor(ThemeManager.primaryText)
                                                        
                                                        Spacer()
                                                    }
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                            
                            // Action Buttons
                            VStack(spacing: 12) {
                                Button(action: {
                                    showingEditProfile = true
                                }) {
                                    HStack {
                                        Image(systemName: "pencil")
                                        Text("Edit Profile")
                                    }
                                    .frame(maxWidth: .infinity)
                                    .frame(height: 44)
                                    .background(ThemeManager.accent)
                                    .foregroundColor(.white)
                                    .cornerRadius(12)
                                }
                                
                                Button(action: {
                                    showingLogoutAlert = true
                                }) {
                                    HStack {
                                        Image(systemName: "arrow.right.square")
                                        Text("Logout")
                                    }
                                    .frame(maxWidth: .infinity)
                                    .frame(height: 44)
                                    .background(ThemeManager.error)
                                    .foregroundColor(.white)
                                    .cornerRadius(12)
                                }
                            }
                            
                            Spacer(minLength: 40)
                        }
                        .padding(.horizontal, 20)
                    }
                }
            }
            .navigationTitle("Profile")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItemGroup(placement: .navigationBarTrailing) {
                    Button("Done") {
                        dismiss()
                    }
                    .foregroundColor(ThemeManager.accent)
                }
            }
        }
        .onAppear {
            loadProfile()
        }
        .alert("Logout", isPresented: $showingLogoutAlert) {
            Button("Cancel", role: .cancel) { }
            Button("Logout", role: .destructive) {
                logout()
            }
        } message: {
            Text("Are you sure you want to logout?")
        }
        .sheet(isPresented: $showingEditProfile) {
            if let profile = userProfile {
                EditProfileView(profile: profile) { updatedProfile in
                    self.userProfile = updatedProfile
                }
            }
        }
    }
    
    private func loadProfile() {
        Task {
            do {
                let profiles = try await NetworkService.shared.getUserProfile(userId: userId)
                await MainActor.run {
                    self.userProfile = profiles.first
                    self.isLoading = false
                }
            } catch {
                await MainActor.run {
                    self.isLoading = false
                }
            }
        }
    }
    
    private func logout() {
        // Clear user data
        UserDefaults.standard.removeObject(forKey: "user_id")
        UserDefaults.standard.removeObject(forKey: "user_email")
        UserDefaults.standard.removeObject(forKey: "login_provider")
        
        // Update login state
        isLoggedIn = false
        
        dismiss()
    }
}

struct ProfileSection<Content: View>: View {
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
            
            VStack(alignment: .leading, spacing: 8) {
                content
            }
            .padding()
            .background(ThemeManager.cardBackground)
            .cornerRadius(12)
        }
    }
}

struct ProfileRow: View {
    let label: String
    let value: String
    
    var body: some View {
        HStack {
            Text(label)
                .font(.body)
                .foregroundColor(ThemeManager.secondaryText)
            
            Spacer()
            
            Text(value)
                .font(.body)
                .foregroundColor(ThemeManager.primaryText)
                .multilineTextAlignment(.trailing)
        }
    }
}

struct TagsView: View {
    let tags: [String]
    let color: Color
    
    var body: some View {
        LazyVGrid(columns: Array(repeating: GridItem(.flexible()), count: 2), spacing: 8) {
            ForEach(tags, id: \.self) { tag in
                Text(tag)
                    .font(.caption)
                    .padding(.horizontal, 8)
                    .padding(.vertical, 4)
                    .background(color.opacity(0.2))
                    .foregroundColor(color)
                    .cornerRadius(8)
            }
        }
    }
}

struct EditProfileView: View {
    let profile: UserProfile
    let onSave: (UserProfile) -> Void
    @Environment(\.dismiss) var dismiss
    
    @State private var currentState: String
    @State private var challenge: String
    @State private var dream: String
    @State private var isLoading = false
    
    init(profile: UserProfile, onSave: @escaping (UserProfile) -> Void) {
        self.profile = profile
        self.onSave = onSave
        self._currentState = State(initialValue: profile.currentState ?? "neutral")
        self._challenge = State(initialValue: profile.challenge ?? "")
        self._dream = State(initialValue: profile.dream ?? "")
    }
    
    var body: some View {
        NavigationStack {
            ZStack {
                ThemeManager.background
                    .ignoresSafeArea()
                
                ScrollView {
                    VStack(spacing: 24) {
                        VStack(alignment: .leading, spacing: 16) {
                            Text("Current State")
                                .font(.headline)
                                .foregroundColor(ThemeManager.primaryText)
                            
                            HStack(spacing: 12) {
                                ForEach(["happy", "neutral", "stuck"], id: \.self) { state in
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
                        
                        VStack(alignment: .leading, spacing: 12) {
                            Text("Challenge")
                                .font(.headline)
                                .foregroundColor(ThemeManager.primaryText)
                            
                            TextField("What's holding you back?", text: $challenge, axis: .vertical)
                                .textFieldStyle(CustomTextAreaStyle())
                                .lineLimit(3...6)
                        }
                        
                        VStack(alignment: .leading, spacing: 12) {
                            Text("Dream")
                                .font(.headline)
                                .foregroundColor(ThemeManager.primaryText)
                            
                            TextField("What's your biggest dream?", text: $dream, axis: .vertical)
                                .textFieldStyle(CustomTextAreaStyle())
                                .lineLimit(3...6)
                        }
                    }
                    .padding(.horizontal, 20)
                    .padding(.top, 20)
                }
            }
            .navigationTitle("Edit Profile")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItemGroup(placement: .navigationBarLeading) {
                    Button("Cancel") {
                        dismiss()
                    }
                    .foregroundColor(ThemeManager.secondaryText)
                }
                
                ToolbarItemGroup(placement: .navigationBarTrailing) {
                    Button("Save") {
                        saveProfile()
                    }
                    .foregroundColor(ThemeManager.accent)
                    .disabled(isLoading)
                }
            }
        }
    }
    
    private func saveProfile() {
        isLoading = true
        
        let updatedProfile = UserProfile(
            id: profile.id,
            userId: profile.userId,
            birthDate: profile.birthDate,
            birthTime: profile.birthTime,
            birthLocation: profile.birthLocation,
            currentState: currentState,
            challenge: challenge,
            dream: dream,
            skills: profile.skills,
            needs: profile.needs,
            availability: profile.availability,
            natalGates: profile.natalGates
        )
        
        Task {
            do {
                let savedProfile = try await NetworkService.shared.createUserProfile(updatedProfile)
                await MainActor.run {
                    self.onSave(savedProfile)
                    self.isLoading = false
                    self.dismiss()
                }
            } catch {
                await MainActor.run {
                    self.isLoading = false
                }
            }
        }
    }
}

#Preview {
    ProfileView()
}