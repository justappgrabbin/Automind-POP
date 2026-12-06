import SwiftUI
import Charts

struct LogsView: View {
    @AppStorage("userId") private var userId = ""
    @State private var logs: [DailyLog] = []
    @State private var isLoading = true
    @State private var selectedTimeRange = 0
    
    private let timeRanges = ["7 Days", "30 Days", "90 Days"]
    
    var body: some View {
        ZStack {
            ThemeManager.background
                .ignoresSafeArea()
            
            VStack(spacing: 0) {
                // Time Range Picker
                Picker("Time Range", selection: $selectedTimeRange) {
                    ForEach(0..<timeRanges.count, id: \.self) { index in
                        Text(timeRanges[index]).tag(index)
                    }
                }
                .pickerStyle(SegmentedPickerStyle())
                .padding(.horizontal, 20)
                .padding(.top, 10)
                
                if isLoading {
                    Spacer()
                    ProgressView("Loading logs...")
                        .progressViewStyle(CircularProgressViewStyle(tint: ThemeManager.accent))
                        .foregroundColor(ThemeManager.primaryText)
                    Spacer()
                } else if logs.isEmpty {
                    Spacer()
                    VStack(spacing: 16) {
                        Image(systemName: "chart.line.uptrend.xyaxis")
                            .font(.system(size: 50))
                            .foregroundColor(ThemeManager.secondaryText)
                        
                        Text("No logs yet")
                            .font(.headline)
                            .foregroundColor(ThemeManager.primaryText)
                        
                        Text("Start logging your daily resonance to see patterns emerge")
                            .font(.body)
                            .foregroundColor(ThemeManager.secondaryText)
                            .multilineTextAlignment(.center)
                            .padding(.horizontal, 40)
                    }
                    Spacer()
                } else {
                    ScrollView {
                        VStack(spacing: 24) {
                            // Charts Section
                            VStack(spacing: 20) {
                                // Resonance Chart
                                ChartCard(
                                    title: "Resonance Trend",
                                    color: ThemeManager.accent
                                ) {
                                    ResonanceChart(logs: filteredLogs)
                                }
                                
                                // Mood Chart
                                ChartCard(
                                    title: "Mood Trend",
                                    color: ThemeManager.secondary
                                ) {
                                    MoodChart(logs: filteredLogs)
                                }
                            }
                            
                            // Recent Logs
                            VStack(alignment: .leading, spacing: 16) {
                                Text("Recent Logs")
                                    .font(.headline)
                                    .foregroundColor(ThemeManager.primaryText)
                                    .padding(.horizontal, 20)
                                
                                LazyVStack(spacing: 12) {
                                    ForEach(filteredLogs.prefix(10)) { log in
                                        LogCard(log: log)
                                    }
                                }
                                .padding(.horizontal, 20)
                            }
                            
                            Spacer(minLength: 100)
                        }
                        .padding(.top, 20)
                    }
                }
            }
        }
        .navigationTitle("Your Logs")
        .navigationBarTitleDisplayMode(.large)
        .onAppear {
            loadLogs()
        }
        .onChange(of: selectedTimeRange) { _ in
            // Trigger chart updates when time range changes
        }
    }
    
    private var filteredLogs: [DailyLog] {
        let calendar = Calendar.current
        let now = Date()
        let daysBack: Int
        
        switch selectedTimeRange {
        case 0: daysBack = 7
        case 1: daysBack = 30
        case 2: daysBack = 90
        default: daysBack = 7
        }
        
        let cutoffDate = calendar.date(byAdding: .day, value: -daysBack, to: now) ?? now
        
        return logs.filter { log in
            guard let logDateString = log.logDate else { return false }
            let formatter = DateFormatter()
            formatter.dateFormat = "yyyy-MM-dd"
            guard let logDate = formatter.date(from: logDateString) else { return false }
            return logDate >= cutoffDate
        }.sorted { log1, log2 in
            guard let date1 = log1.logDate, let date2 = log2.logDate else { return false }
            return date1 > date2
        }
    }
    
    private func loadLogs() {
        Task {
            do {
                let fetchedLogs = try await NetworkService.shared.getDailyLogs(userId: userId)
                await MainActor.run {
                    self.logs = fetchedLogs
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

struct ChartCard<Content: View>: View {
    let title: String
    let color: Color
    let content: Content
    
    init(title: String, color: Color, @ViewBuilder content: () -> Content) {
        self.title = title
        self.color = color
        self.content = content()
    }
    
    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text(title)
                .font(.headline)
                .foregroundColor(ThemeManager.primaryText)
            
            content
                .frame(height: 200)
        }
        .padding()
        .background(ThemeManager.cardBackground)
        .cornerRadius(12)
        .padding(.horizontal, 20)
    }
}

struct ResonanceChart: View {
    let logs: [DailyLog]
    
    var body: some View {
        if logs.isEmpty {
            Text("No data available")
                .foregroundColor(ThemeManager.secondaryText)
                .frame(maxWidth: .infinity, maxHeight: .infinity)
        } else {
            Chart(logs) { log in
                LineMark(
                    x: .value("Date", log.logDate ?? ""),
                    y: .value("Resonance", log.resonanceScore ?? 0)
                )
                .foregroundStyle(ThemeManager.accent)
                
                PointMark(
                    x: .value("Date", log.logDate ?? ""),
                    y: .value("Resonance", log.resonanceScore ?? 0)
                )
                .foregroundStyle(ThemeManager.accent)
            }
            .chartYScale(domain: 0...4)
        }
    }
}

struct MoodChart: View {
    let logs: [DailyLog]
    
    var body: some View {
        if logs.isEmpty {
            Text("No data available")
                .foregroundColor(ThemeManager.secondaryText)
                .frame(maxWidth: .infinity, maxHeight: .infinity)
        } else {
            Chart(logs) { log in
                LineMark(
                    x: .value("Date", log.logDate ?? ""),
                    y: .value("Mood", log.moodScore ?? 0)
                )
                .foregroundStyle(ThemeManager.secondary)
                
                PointMark(
                    x: .value("Date", log.logDate ?? ""),
                    y: .value("Mood", log.moodScore ?? 0)
                )
                .foregroundStyle(ThemeManager.secondary)
            }
            .chartYScale(domain: 0...4)
        }
    }
}

struct LogCard: View {
    let log: DailyLog
    
    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack {
                Text(formatDate(log.logDate ?? ""))
                    .font(.headline)
                    .foregroundColor(ThemeManager.primaryText)
                
                Spacer()
                
                HStack(spacing: 16) {
                    VStack {
                        Text("\(log.resonanceScore ?? 0)")
                            .font(.title3)
                            .fontWeight(.bold)
                            .foregroundColor(ThemeManager.accent)
                        Text("Resonance")
                            .font(.caption2)
                            .foregroundColor(ThemeManager.secondaryText)
                    }
                    
                    VStack {
                        Text("\(log.moodScore ?? 0)")
                            .font(.title3)
                            .fontWeight(.bold)
                            .foregroundColor(ThemeManager.secondary)
                        Text("Mood")
                            .font(.caption2)
                            .foregroundColor(ThemeManager.secondaryText)
                    }
                }
            }
            
            if let note = log.note, !note.isEmpty {
                Text(note)
                    .font(.body)
                    .foregroundColor(ThemeManager.primaryText)
                    .lineLimit(3)
            }
            
            if let tags = log.selectedTags, !tags.isEmpty {
                ScrollView(.horizontal, showsIndicators: false) {
                    HStack(spacing: 8) {
                        ForEach(tags, id: \.self) { tag in
                            Text(tag)
                                .font(.caption)
                                .padding(.horizontal, 8)
                                .padding(.vertical, 4)
                                .background(ThemeManager.accent.opacity(0.2))
                                .foregroundColor(ThemeManager.accent)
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
    
    private func formatDate(_ dateString: String) -> String {
        let formatter = DateFormatter()
        formatter.dateFormat = "yyyy-MM-dd"
        guard let date = formatter.date(from: dateString) else { return dateString }
        
        formatter.dateFormat = "MMM d, yyyy"
        return formatter.string(from: date)
    }
}

#Preview {
    NavigationStack {
        LogsView()
    }
}