import SwiftUI

struct HomeDashboardView: View {
    @AppStorage("userId") private var userId = ""
    @AppStorage("isLoggedIn") private var isLoggedIn = false
    @State private var selectedTab = 0
    @State private var globalForecasts: [GlobalForecast] = []
    @State private var personalForecasts: [PersonalForecast] = []
    @State private var pods: [Pod] = []
    @State private var isLoading = true
    @State private var showingProfile = false
    
    var body: some View {
        TabView(selection: $selectedTab) {
            // Home Tab
            NavigationStack {
                HomeContentView(
                    globalForecasts: globalForecasts,
                    personalForecasts: personalForecasts,
                    pods: pods,
                    isLoading: isLoading
                )
                .navigationTitle("Resonance Network")
                .navigationBarTitleDisplayMode(.large)
                .toolbar {
                    ToolbarItemGroup(placement: .navigationBarTrailing) {
                        Button(action: {
                            showingProfile = true
                        }) {
                            Image(systemName: "person.circle")
                                .foregroundColor(ThemeManager.accent)
                        }
                    }
                }
            }
            .tabItem {
                Image(systemName: "house.fill")
                Text("Home")
            }
            .tag(0)
            
            // Logs Tab
            NavigationStack {
                LogsView()
            }
            .tabItem {
                Image(systemName: "chart.line.uptrend.xyaxis")
                Text("Logs")
            }
            .tag(1)
            
            // Pods Tab
            NavigationStack {
                PodsView(pods: pods)
            }
            .tabItem {
                Image(systemName: "person.3.fill")
                Text("Pods")
            }
            .tag(2)
        }
        .accentColor(ThemeManager.accent)
        .onAppear {
            loadData()
        }
        .sheet(isPresented: $showingProfile) {
            ProfileView()
        }
    }
    
    private func loadData() {
        Task {
            do {
                async let globalForecastsTask = NetworkService.shared.getGlobalForecasts()
                async let personalForecastsTask = NetworkService.shared.getPersonalForecasts(userId: userId)
                async let podsTask = NetworkService.shared.getPods()
                
                let (globalResults, personalResults, podResults) = try await (globalForecastsTask, personalForecastsTask, podsTask)
                
                await MainActor.run {
                    self.globalForecasts = globalResults
                    self.personalForecasts = personalResults
                    self.pods = podResults
                    self.isLoading = false
                }
            } catch {
                await MainActor.run {
                    self.isLoading = false
                }
            }
        }
    }
}

struct HomeContentView: View {
    let globalForecasts: [GlobalForecast]
    let personalForecasts: [PersonalForecast]
    let pods: [Pod]
    let isLoading: Bool
    
    var body: some View {
        ZStack {
            ThemeManager.background
                .ignoresSafeArea()
            
            if isLoading {
                ProgressView("Loading...")
                    .progressViewStyle(CircularProgressViewStyle(tint: ThemeManager.accent))
                    .foregroundColor(ThemeManager.primaryText)
            } else {
                ScrollView {
                    VStack(spacing: 24) {
                        // Global Forecast Card
                        if let globalForecast = globalForecasts.first {
                            ForecastCard(
                                title: "Global Resonance",
                                subtitle: "Resonance Index: \(String(format: "%.1f", globalForecast.resonanceIndex ?? 0.0))",
                                content: globalForecast.textSummary ?? "No forecast available",
                                tags: globalForecast.suggestedTags ?? [],
                                icon: "globe",
                                color: ThemeManager.accent
                            )
                        }
                        
                        // Personal Forecast Card
                        if let personalForecast = personalForecasts.first {
                            ForecastCard(
                                title: "Personal Forecast",
                                subtitle: "Today's Energy",
                                content: personalForecast.textSummary ?? "No personal forecast available",
                                tags: personalForecast.suggestedTags ?? [],
                                icon: "person.circle",
                                color: ThemeManager.secondary
                            )
                        } else {
                            ForecastCard(
                                title: "Personal Forecast",
                                subtitle: "Premium Feature",
                                content: "Upgrade to get personalized daily forecasts based on your unique energy patterns.",
                                tags: [],
                                icon: "star.circle",
                                color: ThemeManager.secondary
                            )
                        }
                        
                        // Daily Check-in Button
                        NavigationLink(destination: DailyCheckInView()) {
                            HStack {
                                Image(systemName: "square.and.pencil")
                                    .font(.title2)
                                
                                VStack(alignment: .leading) {
                                    Text("Daily Check-in")
                                        .font(.headline)
                                        .fontWeight(.semibold)
                                    Text("Log your resonance and mood")
                                        .font(.caption)
                                        .opacity(0.8)
                                }
                                
                                Spacer()
                                
                                Image(systemName: "chevron.right")
                            }
                            .foregroundColor(.white)
                            .padding()
                            .background(ThemeManager.primary)
                            .cornerRadius(12)
                        }
                        
                        // Active Pods
                        if !pods.isEmpty {
                            VStack(alignment: .leading, spacing: 12) {
                                Text("Active Pods")
                                    .font(.headline)
                                    .foregroundColor(ThemeManager.primaryText)
                                
                                ScrollView(.horizontal, showsIndicators: false) {
                                    HStack(spacing: 12) {
                                        ForEach(pods.prefix(5)) { pod in
                                            NavigationLink(destination: PodSpaceView(pod: pod)) {
                                                PodCard(pod: pod)
                                            }
                                        }
                                    }
                                    .padding(.horizontal, 20)
                                }
                                .padding(.horizontal, -20)
                            }
                        }
                        
                        Spacer(minLength: 100)
                    }
                    .padding(.horizontal, 20)
                    .padding(.top, 20)
                }
            }
        }
    }
}

struct ForecastCard: View {
    let title: String
    let subtitle: String
    let content: String
    let tags: [String]
    let icon: String
    let color: Color
    
    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack {
                Image(systemName: icon)
                    .foregroundColor(color)
                    .font(.title2)
                
                VStack(alignment: .leading) {
                    Text(title)
                        .font(.headline)
                        .foregroundColor(ThemeManager.primaryText)
                    Text(subtitle)
                        .font(.caption)
                        .foregroundColor(ThemeManager.secondaryText)
                }
                
                Spacer()
            }
            
            Text(content)
                .font(.body)
                .foregroundColor(ThemeManager.primaryText)
                .lineLimit(nil)
            
            if !tags.isEmpty {
                ScrollView(.horizontal, showsIndicators: false) {
                    HStack(spacing: 8) {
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
        }
        .padding()
        .background(ThemeManager.cardBackground)
        .cornerRadius(12)
    }
}

struct PodCard: View {
    let pod: Pod
    
    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text(pod.name ?? "Unknown Pod")
                .font(.headline)
                .foregroundColor(ThemeManager.primaryText)
                .lineLimit(1)
            
            Text(pod.resonanceTheme ?? "")
                .font(.caption)
                .foregroundColor(ThemeManager.secondaryText)
                .lineLimit(2)
            
            HStack {
                Text(pod.status?.capitalized ?? "Active")
                    .font(.caption2)
                    .padding(.horizontal, 6)
                    .padding(.vertical, 2)
                    .background(ThemeManager.accent.opacity(0.2))
                    .foregroundColor(ThemeManager.accent)
                    .cornerRadius(4)
                
                Spacer()
            }
        }
        .padding()
        .frame(width: 160, height: 100)
        .background(ThemeManager.cardBackground)
        .cornerRadius(12)
    }
}

#Preview {
    HomeDashboardView()
}