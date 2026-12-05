import SwiftUI

struct PodsView: View {
    let pods: [Pod]
    @State private var userPods: [Pod] = []
    @State private var isLoading = true
    
    var body: some View {
        ZStack {
            ThemeManager.background
                .ignoresSafeArea()
            
            if isLoading {
                ProgressView("Loading pods...")
                    .progressViewStyle(CircularProgressViewStyle(tint: ThemeManager.accent))
                    .foregroundColor(ThemeManager.primaryText)
            } else if userPods.isEmpty {
                VStack(spacing: 20) {
                    Image(systemName: "person.3.fill")
                        .font(.system(size: 60))
                        .foregroundColor(ThemeManager.secondaryText)
                    
                    Text("No Active Pods")
                        .font(.headline)
                        .foregroundColor(ThemeManager.primaryText)
                    
                    Text("Cynthia will invite you to pods based on your resonance patterns and compatibility with other members.")
                        .font(.body)
                        .foregroundColor(ThemeManager.secondaryText)
                        .multilineTextAlignment(.center)
                        .padding(.horizontal, 40)
                    
                    Text("Keep logging your daily experiences to improve pod matching!")
                        .font(.caption)
                        .foregroundColor(ThemeManager.accent)
                        .multilineTextAlignment(.center)
                        .padding(.horizontal, 40)
                }
            } else {
                ScrollView {
                    LazyVStack(spacing: 16) {
                        ForEach(userPods) { pod in
                            NavigationLink(destination: PodSpaceView(pod: pod)) {
                                PodRowCard(pod: pod)
                            }
                        }
                    }
                    .padding(.horizontal, 20)
                    .padding(.top, 20)
                    .padding(.bottom, 100)
                }
            }
        }
        .navigationTitle("Your Pods")
        .navigationBarTitleDisplayMode(.large)
        .onAppear {
            loadUserPods()
        }
    }
    
    private func loadUserPods() {
        // For now, show all available pods
        // In a real app, this would filter based on user membership
        DispatchQueue.main.asyncAfter(deadline: .now() + 1) {
            userPods = pods
            isLoading = false
        }
    }
}

struct PodRowCard: View {
    let pod: Pod
    
    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            HStack {
                VStack(alignment: .leading, spacing: 4) {
                    Text(pod.name ?? "Unknown Pod")
                        .font(.headline)
                        .foregroundColor(ThemeManager.primaryText)
                    
                    Text(pod.resonanceTheme ?? "")
                        .font(.subheadline)
                        .foregroundColor(ThemeManager.accent)
                }
                
                Spacer()
                
                VStack {
                    Text(pod.status?.capitalized ?? "Active")
                        .font(.caption)
                        .fontWeight(.semibold)
                        .padding(.horizontal, 8)
                        .padding(.vertical, 4)
                        .background(statusColor.opacity(0.2))
                        .foregroundColor(statusColor)
                        .cornerRadius(8)
                    
                    Image(systemName: "chevron.right")
                        .font(.caption)
                        .foregroundColor(ThemeManager.secondaryText)
                }
            }
            
            if let description = pod.description {
                Text(description)
                    .font(.body)
                    .foregroundColor(ThemeManager.primaryText)
                    .lineLimit(2)
            }
            
            if let guidance = pod.cynthiaGuidance {
                HStack(spacing: 8) {
                    Image(systemName: "sparkles")
                        .font(.caption)
                        .foregroundColor(ThemeManager.accent)
                    
                    Text(guidance)
                        .font(.caption)
                        .foregroundColor(ThemeManager.secondaryText)
                        .lineLimit(2)
                }
                .padding(.top, 4)
            }
            
            HStack {
                if let startDate = pod.startDate {
                    Text("Started: \(formatDate(startDate))")
                        .font(.caption2)
                        .foregroundColor(ThemeManager.secondaryText)
                }
                
                Spacer()
                
                if let endDate = pod.endDate {
                    Text("Ends: \(formatDate(endDate))")
                        .font(.caption2)
                        .foregroundColor(ThemeManager.secondaryText)
                }
            }
        }
        .padding()
        .background(ThemeManager.cardBackground)
        .cornerRadius(12)
    }
    
    private var statusColor: Color {
        switch pod.status?.lowercased() {
        case "active":
            return ThemeManager.success
        case "extended":
            return ThemeManager.accent
        case "completed":
            return ThemeManager.secondaryText
        default:
            return ThemeManager.accent
        }
    }
    
    private func formatDate(_ dateString: String) -> String {
        let formatter = DateFormatter()
        formatter.dateFormat = "yyyy-MM-dd"
        guard let date = formatter.date(from: dateString) else { return dateString }
        
        formatter.dateFormat = "MMM d"
        return formatter.string(from: date)
    }
}

#Preview {
    NavigationStack {
        PodsView(pods: [])
    }
}