import SwiftUI

struct BirthDataInputView: View {
    @AppStorage("hasCompletedOnboarding") private var hasCompletedOnboarding = false
    @AppStorage("userId") private var userId = ""
    
    @State private var birthDate = Date()
    @State private var birthTime = Date()
    @State private var birthLocation = ""
    @State private var isLoading = false
    @State private var showingAlert = false
    @State private var alertMessage = ""
    
    var body: some View {
        ZStack {
            ThemeManager.background
                .ignoresSafeArea()
            
            ScrollView {
                VStack(spacing: 30) {
                    // Header
                    VStack(spacing: 16) {
                        Image(systemName: "calendar")
                            .font(.system(size: 50))
                            .foregroundColor(ThemeManager.accent)
                        
                        Text("Birth Information")
                            .font(.largeTitle)
                            .fontWeight(.bold)
                            .foregroundColor(ThemeManager.primaryText)
                        
                        Text("We need your birth details to calculate your natal gates and provide personalized forecasts")
                            .font(.body)
                            .foregroundColor(ThemeManager.secondaryText)
                            .multilineTextAlignment(.center)
                            .padding(.horizontal, 20)
                    }
                    .padding(.top, 40)
                    
                    // Form
                    VStack(spacing: 24) {
                        // Birth Date
                        VStack(alignment: .leading, spacing: 8) {
                            Text("Birth Date")
                                .font(.headline)
                                .foregroundColor(ThemeManager.primaryText)
                            
                            DatePicker(
                                "Select Date",
                                selection: $birthDate,
                                displayedComponents: .date
                            )
                            .datePickerStyle(CompactDatePickerStyle())
                            .background(ThemeManager.surface)
                            .cornerRadius(12)
                        }
                        
                        // Birth Time
                        VStack(alignment: .leading, spacing: 8) {
                            Text("Birth Time")
                                .font(.headline)
                                .foregroundColor(ThemeManager.primaryText)
                            
                            DatePicker(
                                "Select Time",
                                selection: $birthTime,
                                displayedComponents: .hourAndMinute
                            )
                            .datePickerStyle(CompactDatePickerStyle())
                            .background(ThemeManager.surface)
                            .cornerRadius(12)
                        }
                        
                        // Birth Location
                        VStack(alignment: .leading, spacing: 8) {
                            Text("Birth Location")
                                .font(.headline)
                                .foregroundColor(ThemeManager.primaryText)
                            
                            TextField("City, State/Country", text: $birthLocation)
                                .textFieldStyle(CustomTextFieldStyle())
                        }
                    }
                    .padding(.horizontal, 20)
                    
                    // Continue Button
                    Button(action: saveBirthData) {
                        HStack {
                            if isLoading {
                                ProgressView()
                                    .progressViewStyle(CircularProgressViewStyle(tint: .white))
                                    .scaleEffect(0.8)
                            } else {
                                Text("Continue")
                                    .fontWeight(.semibold)
                                Image(systemName: "arrow.right")
                            }
                        }
                        .frame(maxWidth: .infinity)
                        .frame(height: 50)
                        .background(canContinue ? ThemeManager.accent : ThemeManager.secondaryText.opacity(0.3))
                        .foregroundColor(.white)
                        .cornerRadius(12)
                    }
                    .disabled(!canContinue || isLoading)
                    .padding(.horizontal, 20)
                    .padding(.top, 20)
                    
                    Spacer(minLength: 40)
                }
            }
        }
        .navigationTitle("Birth Data")
        .navigationBarTitleDisplayMode(.inline)
        .alert("Error", isPresented: $showingAlert) {
            Button("OK") { }
        } message: {
            Text(alertMessage)
        }
    }
    
    private var canContinue: Bool {
        !birthLocation.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
    }
    
    private func saveBirthData() {
        guard canContinue else { return }
        
        isLoading = true
        
        Task {
            do {
                let dateFormatter = DateFormatter()
                dateFormatter.dateFormat = "yyyy-MM-dd"
                let birthDateString = dateFormatter.string(from: birthDate)
                
                let timeFormatter = DateFormatter()
                timeFormatter.dateFormat = "HH:mm:ss"
                let birthTimeString = timeFormatter.string(from: birthTime)
                
                // Create sample natal gates (in a real app, this would be calculated)
                let sampleNatalGates = [
                    NatalGate(gate: 24, line: 4, color: 2, tone: 3, base: 5, description: "Gate of Returning"),
                    NatalGate(gate: 61, line: 1, color: 1, tone: 6, base: 2, description: "Gate of Inner Truth")
                ]
                
                let profile = UserProfile(
                    id: nil,
                    userId: userId,
                    birthDate: birthDateString,
                    birthTime: birthTimeString,
                    birthLocation: birthLocation,
                    currentState: nil,
                    challenge: nil,
                    dream: nil,
                    skills: nil,
                    needs: nil,
                    availability: nil,
                    natalGates: sampleNatalGates
                )
                
                _ = try await NetworkService.shared.createUserProfile(profile)
                
                await MainActor.run {
                    isLoading = false
                }
            } catch {
                await MainActor.run {
                    isLoading = false
                    alertMessage = "Failed to save birth data. Please try again."
                    showingAlert = true
                }
            }
        }
    }
}

#Preview {
    NavigationStack {
        BirthDataInputView()
    }
}