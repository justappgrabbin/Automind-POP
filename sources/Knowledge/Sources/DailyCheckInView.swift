import SwiftUI

struct DailyCheckInView: View {
    @AppStorage("userId") private var userId = ""
    @Environment(\.dismiss) var dismiss
    
    @State private var resonanceScore = 2.0
    @State private var moodScore = 2.0
    @State private var note = ""
    @State private var selectedTags: Set<String> = []
    @State private var isLoading = false
    @State private var showingAlert = false
    @State private var alertMessage = ""
    @State private var aiResponse: AIResponse?
    @State private var showingAIInsight = false
    
    private let availableTags = [
        "clarity", "friction", "creativity", "connection", "growth",
        "reflection", "energy", "peace", "challenge", "inspiration"
    ]
    
    var body: some View {
        ZStack {
            ThemeManager.background
                .ignoresSafeArea()
            
            ScrollView {
                VStack(spacing: 30) {
                    // Header
                    VStack(spacing: 16) {
                        Image(systemName: "square.and.pencil")
                            .font(.system(size: 50))
                            .foregroundColor(ThemeManager.accent)
                        
                        Text("Daily Check-in")
                            .font(.largeTitle)
                            .fontWeight(.bold)
                            .foregroundColor(ThemeManager.primaryText)
                        
                        Text("How are you resonating today?")
                            .font(.body)
                            .foregroundColor(ThemeManager.secondaryText)
                    }
                    .padding(.top, 20)
                    
                    VStack(spacing: 32) {
                        // Resonance Score
                        VStack(alignment: .leading, spacing: 12) {
                            Text("Resonance Score")
                                .font(.headline)
                                .foregroundColor(ThemeManager.primaryText)
                            
                            VStack(spacing: 8) {
                                HStack {
                                    Text("Low")
                                        .font(.caption)
                                        .foregroundColor(ThemeManager.secondaryText)
                                    Spacer()
                                    Text("High")
                                        .font(.caption)
                                        .foregroundColor(ThemeManager.secondaryText)
                                }
                                
                                Slider(value: $resonanceScore, in: 0...4, step: 1)
                                    .accentColor(ThemeManager.accent)
                                
                                Text("\(Int(resonanceScore))")
                                    .font(.title2)
                                    .fontWeight(.bold)
                                    .foregroundColor(ThemeManager.accent)
                            }
                            .padding()
                            .background(ThemeManager.surface)
                            .cornerRadius(12)
                        }
                        
                        // Mood Score
                        VStack(alignment: .leading, spacing: 12) {
                            Text("Mood Score")
                                .font(.headline)
                                .foregroundColor(ThemeManager.primaryText)
                            
                            VStack(spacing: 8) {
                                HStack {
                                    Text("😔")
                                        .font(.caption)
                                    Spacer()
                                    Text("😊")
                                        .font(.caption)
                                }
                                
                                Slider(value: $moodScore, in: 0...4, step: 1)
                                    .accentColor(ThemeManager.secondary)
                                
                                Text("\(Int(moodScore))")
                                    .font(.title2)
                                    .fontWeight(.bold)
                                    .foregroundColor(ThemeManager.secondary)
                            }
                            .padding()
                            .background(ThemeManager.surface)
                            .cornerRadius(12)
                        }
                        
                        // Note
                        VStack(alignment: .leading, spacing: 12) {
                            Text("Reflection Note (Optional)")
                                .font(.headline)
                                .foregroundColor(ThemeManager.primaryText)
                            
                            TextField("Share your thoughts and insights...", text: $note, axis: .vertical)
                                .textFieldStyle(CustomTextAreaStyle())
                                .lineLimit(3...6)
                        }
                        
                        // Tags
                        VStack(alignment: .leading, spacing: 12) {
                            Text("How does today feel?")
                                .font(.headline)
                                .foregroundColor(ThemeManager.primaryText)
                            
                            LazyVGrid(columns: Array(repeating: GridItem(.flexible()), count: 2), spacing: 8) {
                                ForEach(availableTags, id: \.self) { tag in
                                    Button(action: {
                                        if selectedTags.contains(tag) {
                                            selectedTags.remove(tag)
                                        } else {
                                            selectedTags.insert(tag)
                                        }
                                    }) {
                                        Text(tag)
                                            .font(.caption)
                                            .padding(.horizontal, 12)
                                            .padding(.vertical, 6)
                                            .background(selectedTags.contains(tag) ? ThemeManager.accent : ThemeManager.surface)
                                            .foregroundColor(selectedTags.contains(tag) ? .white : ThemeManager.primaryText)
                                            .cornerRadius(16)
                                    }
                                }
                            }
                        }
                    }
                    .padding(.horizontal, 20)
                    
                    // Submit Button
                    Button(action: submitLog) {
                        HStack {
                            if isLoading {
                                ProgressView()
                                    .progressViewStyle(CircularProgressViewStyle(tint: .white))
                                    .scaleEffect(0.8)
                            } else {
                                Text("Submit Log")
                                    .fontWeight(.semibold)
                                Image(systemName: "paperplane.fill")
                            }
                        }
                        .frame(maxWidth: .infinity)
                        .frame(height: 50)
                        .background(ThemeManager.accent)
                        .foregroundColor(.white)
                        .cornerRadius(12)
                    }
                    .disabled(isLoading)
                    .padding(.horizontal, 20)
                    
                    Spacer(minLength: 40)
                }
            }
        }
        .navigationTitle("Check-in")
        .navigationBarTitleDisplayMode(.inline)
        .alert("Success", isPresented: $showingAlert) {
            Button("OK") {
                dismiss()
            }
        } message: {
            Text(alertMessage)
        }
        .sheet(isPresented: $showingAIInsight) {
            AIInsightView(response: aiResponse)
        }
    }
    
    private func submitLog() {
        isLoading = true
        
        Task {
            do {
                let dateFormatter = DateFormatter()
                dateFormatter.dateFormat = "yyyy-MM-dd"
                let todayString = dateFormatter.string(from: Date())
                
                let log = DailyLog(
                    id: nil,
                    userId: userId,
                    logDate: todayString,
                    resonanceScore: Int(resonanceScore),
                    moodScore: Int(moodScore),
                    note: note.isEmpty ? nil : note,
                    selectedTags: Array(selectedTags)
                )
                
                _ = try await NetworkService.shared.createDailyLog(log)
                
                // Get AI insight if note is provided
                if !note.isEmpty {
                    let aiQuery = "Based on my daily log: Resonance: \(Int(resonanceScore)), Mood: \(Int(moodScore)), Note: \(note), Tags: \(Array(selectedTags).joined(separator: ", ")). Please provide insights."
                    
                    do {
                        let response = try await NetworkService.shared.queryAI(query: aiQuery)
                        await MainActor.run {
                            self.aiResponse = response
                            self.showingAIInsight = true
                        }
                    } catch {
                        // Continue without AI insight if it fails
                    }
                }
                
                await MainActor.run {
                    isLoading = false
                    alertMessage = "Your daily log has been saved successfully!"
                    showingAlert = true
                }
            } catch {
                await MainActor.run {
                    isLoading = false
                    alertMessage = "Failed to save log. Please try again."
                    showingAlert = true
                }
            }
        }
    }
}

struct AIInsightView: View {
    let response: AIResponse?
    @Environment(\.dismiss) var dismiss
    
    var body: some View {
        NavigationStack {
            ZStack {
                ThemeManager.background
                    .ignoresSafeArea()
                
                ScrollView {
                    VStack(alignment: .leading, spacing: 20) {
                        // AI Message
                        if let message = response?.message {
                            VStack(alignment: .leading, spacing: 12) {
                                Text("Cynthia's Insight")
                                    .font(.headline)
                                    .foregroundColor(ThemeManager.primaryText)
                                
                                Text(message)
                                    .font(.body)
                                    .foregroundColor(ThemeManager.primaryText)
                                    .padding()
                                    .background(ThemeManager.surface)
                                    .cornerRadius(12)
                            }
                        }
                        
                        // Gates
                        if let gates = response?.gates, !gates.isEmpty {
                            VStack(alignment: .leading, spacing: 12) {
                                Text("Active Gates")
                                    .font(.headline)
                                    .foregroundColor(ThemeManager.primaryText)
                                
                                ForEach(gates, id: \.self) { gate in
                                    Text(gate)
                                        .font(.caption)
                                        .padding(.horizontal, 8)
                                        .padding(.vertical, 4)
                                        .background(ThemeManager.accent.opacity(0.2))
                                        .foregroundColor(ThemeManager.accent)
                                        .cornerRadius(8)
                                }
                            }
                        }
                        
                        // Suggestion
                        if let suggestion = response?.suggestion {
                            VStack(alignment: .leading, spacing: 12) {
                                Text("Suggestion")
                                    .font(.headline)
                                    .foregroundColor(ThemeManager.primaryText)
                                
                                Text(suggestion)
                                    .font(.body)
                                    .foregroundColor(ThemeManager.primaryText)
                                    .padding()
                                    .background(ThemeManager.cardBackground)
                                    .cornerRadius(12)
                            }
                        }
                    }
                    .padding(20)
                }
            }
            .navigationTitle("AI Insight")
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
    }
}

#Preview {
    NavigationStack {
        DailyCheckInView()
    }
}