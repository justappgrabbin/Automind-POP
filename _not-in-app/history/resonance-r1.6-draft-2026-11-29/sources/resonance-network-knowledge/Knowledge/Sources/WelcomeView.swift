import SwiftUI

struct WelcomeView: View {
    @AppStorage("isLoggedIn") private var isLoggedIn = false
    @AppStorage("userId") private var userId = ""
    @State private var email = ""
    @State private var password = ""
    @State private var isLoading = false
    @State private var showingAlert = false
    @State private var alertMessage = ""
    @State private var isSignUp = false
    
    var body: some View {
        ZStack {
            ThemeManager.background
                .ignoresSafeArea()
            
            ScrollView {
                VStack(spacing: 40) {
                    Spacer(minLength: 60)
                    
                    // Logo and Welcome Text
                    VStack(spacing: 20) {
                        Image(systemName: "sparkles")
                            .font(.system(size: 60))
                            .foregroundColor(ThemeManager.accent)
                        
                        Text("Welcome to\nResonance Network")
                            .font(.largeTitle)
                            .fontWeight(.bold)
                            .foregroundColor(ThemeManager.primaryText)
                            .multilineTextAlignment(.center)
                        
                        Text("Discover your cosmic patterns and connect with your resonance community")
                            .font(.body)
                            .foregroundColor(ThemeManager.secondaryText)
                            .multilineTextAlignment(.center)
                            .padding(.horizontal, 40)
                    }
                    
                    // Authentication Form
                    VStack(spacing: 20) {
                        VStack(spacing: 16) {
                            TextField("Email", text: $email)
                                .textFieldStyle(CustomTextFieldStyle())
                                .keyboardType(.emailAddress)
                                .autocapitalization(.none)
                            
                            SecureField("Password", text: $password)
                                .textFieldStyle(CustomTextFieldStyle())
                        }
                        
                        Button(action: handleAuthentication) {
                            HStack {
                                if isLoading {
                                    ProgressView()
                                        .progressViewStyle(CircularProgressViewStyle(tint: .white))
                                        .scaleEffect(0.8)
                                } else {
                                    Text(isSignUp ? "Create Account" : "Sign In")
                                        .fontWeight(.semibold)
                                }
                            }
                            .frame(maxWidth: .infinity)
                            .frame(height: 50)
                            .background(ThemeManager.accent)
                            .foregroundColor(.white)
                            .cornerRadius(12)
                        }
                        .disabled(isLoading || email.isEmpty || password.isEmpty)
                        
                        Button(action: {
                            isSignUp.toggle()
                        }) {
                            Text(isSignUp ? "Already have an account? Sign In" : "Don't have an account? Sign Up")
                                .foregroundColor(ThemeManager.accent)
                        }
                    }
                    .padding(.horizontal, 40)
                    
                    Spacer(minLength: 40)
                }
            }
        }
        .alert("Authentication Error", isPresented: $showingAlert) {
            Button("OK") { }
        } message: {
            Text(alertMessage)
        }
    }
    
    private func handleAuthentication() {
        guard !email.isEmpty, !password.isEmpty else { return }
        
        isLoading = true
        
        Task {
            do {
                let user: AppUser
                
                if isSignUp {
                    // Try to create account
                    user = try await NetworkService.shared.createUser(email: email, password: password)
                } else {
                    // Try to login
                    do {
                        user = try await NetworkService.shared.loginUser(email: email, password: password)
                    } catch {
                        // If login fails, try to create account
                        user = try await NetworkService.shared.createUser(email: email, password: password)
                    }
                }
                
                await MainActor.run {
                    userId = user.id ?? ""
                    UserDefaults.standard.set(user.id, forKey: "user_id")
                    UserDefaults.standard.set(user.email, forKey: "user_email")
                    UserDefaults.standard.set("email", forKey: "login_provider")
                    isLoggedIn = true
                    isLoading = false
                }
            } catch {
                await MainActor.run {
                    isLoading = false
                    alertMessage = "Authentication failed. Please check your credentials and try again."
                    showingAlert = true
                }
            }
        }
    }
}

struct CustomTextFieldStyle: TextFieldStyle {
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
    WelcomeView()
}